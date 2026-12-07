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

from .common import EXCLUDED_PARTS, EXCLUDED_PATHS, EXCLUDED_ROOTS, MANAGED_OUTPUTS, TOOL_CACHES, output_lock

CACHE_TAG = b"Signature: 8a477f597d28d172789f06886806bc55"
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
