"""Reproducible source distribution and non-overwriting template installation."""

from __future__ import annotations

import gzip
import hashlib
import io
import json
from pathlib import Path
import shutil
import tarfile
import zipfile

from . import plugin
from .common import atomic_json, input_files, output_lock, safe_path, sha256
from .config import framework_version, get_path, load_project


# The template's own planning records; a game made with make init plans itself
# (/create-stories writes the game's docs/IMPLEMENTATION_PLAN.md).
FRAMEWORK_ONLY = frozenset({"docs/ROADMAP.md", "docs/IMPLEMENTATION_PLAN.md"})

# The ThreeNative starter game. make init ships it; from then on the game owns it,
# so framework-sync never adds it to a game or replaces it. A game on another
# engine removes these files (setup-engine, 7.5-scaffold.md).
STARTER_FILES = frozenset({
    "index.html", "package.json", "package-lock.json", "threenative.config.ts", "tsconfig.json",
    "vite.config.mjs", ".github/workflows/game-ci.yml",
})
STARTER_ROOTS = ("assets/", "playtests/", "src/", "tests/unit/")


def starter(name: str) -> bool:
    """Whether a shipped file belongs to the game rather than the framework."""
    return name in STARTER_FILES or (name.startswith(STARTER_ROOTS) and name not in ("src/CLAUDE.md", "src/.gitkeep"))


def executable(name: str) -> bool:
    """Shell scripts and git hooks keep their executable bit: git ignores a hook without it."""
    return name.endswith(".sh") or name.startswith(".githooks/")


def version(root: Path) -> str:
    return framework_version(load_project(root, ci=True))


def contents(root: Path) -> dict[str, bytes]:
    # Retained asset receipts are source inputs, not disposable test output.
    from .assets import check_staged
    check_staged(root)
    # Older games may still have the retired root version file locally.
    result = {path.relative_to(root).as_posix(): path.read_bytes()
              for path in input_files(root) if path != root / "VERSION"}
    for required in ("LICENSE", "Makefile", "project.yaml", "tools/games_cli.py", ".claude/settings.json"):
        if required not in result:
            raise ValueError(f"Distribution missing {required}")
    return result


def build(root: Path) -> list[Path]:
    """Archive actual working-tree content with stable ordering, modes and time."""
    with output_lock(root, "dist"):
        return _build(root)


def _build(root: Path) -> list[Path]:
    config = load_project(root, ci=True)
    release = framework_version(config)
    stem = f"games-{release}"
    files = contents(root)
    manifest = {"version": release, "files": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}}
    files["MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    zip_path = safe_path(root, f"dist/{stem}.zip")
    tar_path = safe_path(root, f"dist/{stem}.tar.gz")
    checksums = safe_path(root, "dist/SHA256SUMS")
    archives = [zip_path, tar_path]
    if get_path(config, "framework.plugin") is not None:
        packages = plugin.contents(root, config)
        destinations = [(key, safe_path(root, f"dist/{key}-{release}.zip")) for key in packages]
        for key, path in destinations:
            _write_zip(path, path.stem, packages[key])
            archives.append(path)
    _write_zip(zip_path, stem, files)
    with tar_path.open("wb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as compressed:
        with tarfile.open(mode="w", fileobj=compressed, format=tarfile.PAX_FORMAT) as archive:
            for name, data in sorted(files.items()):
                info = tarfile.TarInfo(f"{stem}/{name}")
                info.size = len(data)
                info.mode = 0o755 if executable(name) else 0o644
                info.uid = info.gid = info.mtime = 0
                info.uname = info.gname = ""
                archive.addfile(info, io.BytesIO(data))
    # newline="\n": a CRLF SHA256SUMS from a Windows build fails `sha256sum -c` elsewhere.
    checksums.write_text("".join(f"{sha256(path)}  {path.name}\n" for path in archives), encoding="utf-8", newline="\n")
    outputs = [*archives, checksums]
    for path in outputs:
        print(path.relative_to(root))
    return outputs


def _write_zip(path: Path, stem: str, files: dict[str, bytes]) -> None:
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(f"{stem}/{name}", date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = ((0o100755 if executable(name) else 0o100644) << 16)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)


def initialize(root: Path, destination: str) -> None:
    """Copy the template to a new directory without changing any existing project."""
    if not destination.strip():
        raise ValueError("Provide a new destination with --dest or make init DEST=/path/my-game")
    target = Path(destination).expanduser().absolute()
    if target.exists() or target.is_symlink():
        raise ValueError(f"Destination already exists; refusing to overwrite: {target}")
    if target.resolve().is_relative_to(root.resolve()):
        raise ValueError("Create the new project outside this template checkout")
    for parent in target.parents:
        if parent.is_symlink():
            raise ValueError(f"Destination parent is a symlink: {parent}")
    files = {name: data for name, data in contents(root).items() if name not in FRAMEWORK_ONLY}
    target.mkdir(parents=True, exist_ok=False)
    try:
        for name, data in files.items():
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            path.chmod(0o755 if executable(name) else 0o644)
        # Record what the game received, so make framework-sync can later tell a
        # file the game changed from one it left as the framework shipped it.
        from .framework_sync import BASE_FILE, base_record
        atomic_json(target / BASE_FILE, base_record(root, files))
    except (OSError, ValueError):
        # This directory was created exclusively by this invocation.
        shutil.rmtree(target)
        raise
    print(f"Created {target.resolve()}. Run make install there, add your brief, then open Claude Code and run /start.")
