"""Clean only output and disposable caches in this checkout."""

from __future__ import annotations

from contextlib import ExitStack
import errno
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import tempfile

from .common import EXCLUDED_PARTS, EXCLUDED_PATHS, EXCLUDED_ROOTS, MANAGED_OUTPUTS, TOOL_CACHES, output_lock

CACHE_TAG = b"Signature: 8a477f597d28d172789f06886806bc55"
# Installed content: folder -> a file that proves what owns it.
INSTALLED = {".venv": ".venv/pyvenv.cfg", "node_modules": "package.json", ".threenative": "threenative.config.ts"}
# ThreeNative's deploy records. The key in share.json is the only way to update a published game.
KEEP = {".threenative": ("share.json", "store.json")}
SCRATCH = re.compile(r"framework-tests|clean-[a-z0-9_]{8}")  # Test fixtures and interrupted cleans.
BYTECODE = re.compile(r".+\.(?:cpython|pypy)-[a-zA-Z0-9_-]+(?:\.opt-[0-9]+)?\.pyc")


def _tracked_paths(root: Path) -> set[PurePosixPath]:
    git = root / ".git"
    if not git.exists() and not git.is_symlink():
        return set()
    result = subprocess.run(["git", "ls-files", "--cached", "-z"], cwd=root, capture_output=True, check=True)
    return {PurePosixPath(os.fsdecode(path).casefold()) for path in result.stdout.split(b"\0") if path}


def _is_link(path: Path) -> bool:
    info = path.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _protected_tree(root: Path, path: Path, tracked: set[PurePosixPath]) -> bool:
    relative = PurePosixPath(path.relative_to(root).as_posix().casefold())
    if any(entry.is_relative_to(relative) for entry in tracked) or _is_link(path) or not path.is_dir():
        return True
    for folder, directories, files in os.walk(path, followlinks=False):
        if os.path.ismount(folder):
            return True
        names = directories + files
        if any(name in (".git", "pyvenv.cfg") or _is_link(Path(folder) / name) for name in names):
            return True
    return False


def _tagged_cache(path: Path) -> bool:
    marker = path / "CACHEDIR.TAG"
    if not marker.is_file() or _is_link(marker):
        return False
    with marker.open("rb") as stream:
        return stream.readline(len(CACHE_TAG) + 2).rstrip(b"\r\n") == CACHE_TAG


def _clean_bytecode(root: Path, tracked: set[PurePosixPath]) -> int:
    count = 0
    excluded = EXCLUDED_PARTS - {"__pycache__"}
    for folder, directories, files in os.walk(root, followlinks=False):
        parent = Path(folder)
        if parent != root and (".git" in directories + files or "pyvenv.cfg" in files):
            directories.clear()
            continue
        directories[:] = [
            name for name in directories
            if name not in excluded
            and (parent != root or name not in EXCLUDED_ROOTS)
            and f"{(parent / name).relative_to(root).as_posix()}/" not in EXCLUDED_PATHS
            and not _is_link(parent / name)
        ]
        if parent.name != "__pycache__":
            continue
        directories.clear()
        for name in files:
            path = parent / name
            relative = PurePosixPath(path.relative_to(root).as_posix().casefold())
            if BYTECODE.fullmatch(name) and relative not in tracked and path.is_file() and not _is_link(path):
                path.unlink(missing_ok=True)
                count += 1
        try:
            parent.rmdir()
        except OSError as error:
            if error.errno not in (errno.ENOENT, errno.ENOTEMPTY, errno.EEXIST):
                raise
    return count


def clean(root: Path) -> None:
    tracked = _tracked_paths(root)
    removed = []
    with ExitStack() as locks:
        for name in MANAGED_OUTPUTS:
            path = root / name
            if not path.exists() and not path.is_symlink():
                continue
            if _is_link(path) or not path.is_dir() or os.path.ismount(path):
                raise ValueError(f"Refusing to clean protected output {name}/")
            locks.enter_context(output_lock(root, name, discard=True))
            if _protected_tree(root, path, tracked):
                raise ValueError(f"Refusing to clean protected output {name}/")
            removed.append(name)
        for name in TOOL_CACHES:
            path = root / name
            if path.exists() and not _protected_tree(root, path, tracked) and _tagged_cache(path):
                shutil.rmtree(path)
                print(f"Removed tagged cache {name}/")
        count = _clean_bytecode(root, tracked)
        if count:
            print(f"Removed {count} Python bytecode files")
    for name in removed:
        print(f"Removed tool-owned {name}/")


def _installed(root: Path, tracked: set[PurePosixPath]) -> list[Path]:
    """Installed folders that are safe to remove. Refuses all of them if one is not."""
    found = []
    for name, proof in INSTALLED.items():
        path = root / name
        if not path.exists() and not path.is_symlink():
            continue
        # Packages contain symlinks of their own; removal deletes those links and never follows them.
        if (_is_link(path) or not path.is_dir() or os.path.ismount(path) or not (root / proof).is_file()
                or any(entry.is_relative_to(PurePosixPath(name)) for entry in tracked)):
            raise ValueError(f"Refusing to remove {name}: it is a link, has tracked files, or {proof} is missing")
        found.append(path)
    if os.name == "nt" and Path(sys.prefix).resolve() == (root / ".venv").resolve():
        raise ValueError("Deactivate .venv first: Windows cannot remove the Python that is running")
    return found


def _writable(function, path, _error) -> None:
    """Retry a read-only file, which Windows refuses to delete."""
    os.chmod(path, stat.S_IWRITE)
    function(path)


def clean_all(root: Path) -> None:
    """Clean, then remove what make install and make game-install created."""
    installed = _installed(root, _tracked_paths(root))
    clean(root)
    scratch = root / ".scratch"
    if scratch.is_symlink() or (scratch.exists() and _is_link(scratch)):
        raise ValueError("Refusing to use a .scratch link")
    scratch.mkdir(exist_ok=True)
    for path in installed:
        # Move first: an interrupted delete then leaves no half-installed folder behind.
        moved = Path(tempfile.mkdtemp(prefix="clean-", dir=scratch)) / path.name
        path.rename(moved)
        kept = [name for name in KEEP.get(path.name, ()) if (moved / name).is_file()]
        for name in kept:
            path.mkdir(exist_ok=True)
            (moved / name).rename(path / name)
        print(f"Removed {path.name}/" + (f" (kept {', '.join(kept)})" if kept else ""))
    for path in scratch.iterdir():
        if SCRATCH.fullmatch(path.name) and path.is_dir() and not _is_link(path):
            shutil.rmtree(path, onerror=_writable)
    if not any(scratch.iterdir()):
        scratch.rmdir()
    print("Restore with: make install" + (" game-install" if (root / "package.json").is_file() else ""))
