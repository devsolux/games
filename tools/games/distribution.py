"""Reproducible source distribution and non-overwriting template installation."""

from __future__ import annotations

import gzip
import io
import json
from pathlib import Path
import re
import shutil
import tarfile
import zipfile

from .common import atomic_json, input_files, output_lock, safe_path, sha256


# The template's own planning records; a game made with make init plans itself
# (/create-stories writes the game's docs/IMPLEMENTATION_PLAN.md).
FRAMEWORK_ONLY = frozenset({"docs/ROADMAP.md", "docs/IMPLEMENTATION_PLAN.md"})


def executable(name: str) -> bool:
    """Shell scripts and git hooks keep their executable bit: git ignores a hook without it."""
    return name.endswith(".sh") or name.startswith(".githooks/")


def version(root: Path) -> str:
    value = (root / "VERSION").read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", value):
        raise ValueError("VERSION must contain one semantic version")
    return value


def contents(root: Path) -> dict[str, bytes]:
    # Retained asset receipts are source inputs, not disposable test output.
    from .assets import check_staged
    check_staged(root)
    result = {path.relative_to(root).as_posix(): path.read_bytes() for path in input_files(root)}
    for required in ("LICENSE", "VERSION", "Makefile", "project.yaml", "tools/games_cli.py", ".claude/settings.json"):
        if required not in result:
            raise ValueError(f"Distribution missing {required}")
    return result


def build(root: Path) -> list[Path]:
    """Archive actual working-tree content with stable ordering, modes and time."""
    with output_lock(root, "dist"):
        return _build(root)


def _build(root: Path) -> list[Path]:
    release = version(root)
    stem = f"games-{release}"
    files = contents(root)
    import hashlib
    manifest = {"version": release, "files": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}}
    files["MANIFEST.json"] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode("utf-8")
    zip_path = safe_path(root, f"dist/{stem}.zip")
    tar_path = safe_path(root, f"dist/{stem}.tar.gz")
    checksums = safe_path(root, "dist/SHA256SUMS")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(f"{stem}/{name}", date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = ((0o100755 if executable(name) else 0o100644) << 16)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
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
    checksums.write_text("".join(f"{sha256(path)}  {path.name}\n" for path in (zip_path, tar_path)), encoding="utf-8", newline="\n")
    for path in (zip_path, tar_path, checksums):
        print(path.relative_to(root))
    return [zip_path, tar_path, checksums]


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
