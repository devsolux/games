#!/usr/bin/env python3
"""Dependency-free setup and guarded cleanup for the studio distribution."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parents[1]
MARKER = ".games-generated"


def clean(root: Path = ROOT) -> None:
    """Delete output only when its directory was explicitly marked by our tools."""
    for name in ("build", "dist"):
        path = root / name
        if not path.exists() and not path.is_symlink():
            continue
        if path.is_symlink() or not path.is_dir():
            raise ValueError(f"Refusing to clean non-directory or symlink: {path}")
        if (path / ".games.lock").exists():
            raise ValueError("Refusing to clean output locked by another operation")
        marker = path / MARKER
        if not marker.is_file() or marker.is_symlink() or marker.read_text().strip() != "games-v1":
            raise ValueError(f"Refusing to clean unowned {name}/; no valid {MARKER} marker")
        # Refuse nested symlinks too. No traversal of external output is intended.
        if any(p.is_symlink() for p in path.rglob("*")):
            raise ValueError(f"Refusing to clean {name}/ containing symlinks")
        shutil.rmtree(path)
        print(f"Removed tool-owned {name}/")


def install(root: Path = ROOT) -> None:
    """Install the declared dependency into this checkout, never globally."""
    if sys.version_info < (3, 10):
        raise ValueError("Python 3.10 or newer is required")
    target = root / ".venv"
    if target.is_symlink():
        raise ValueError("Refusing to install through a .venv symlink")
    if target.exists() and not (target / "pyvenv.cfg").is_file():
        raise ValueError(".venv exists but is not a virtual environment; preserve it and choose a clean checkout")
    if not target.exists():
        venv.EnvBuilder(with_pip=True).create(target)
    python = target / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    subprocess.run(
        [str(python), "-m", "pip", "install", "--disable-pip-version-check", "-r", str(root / "requirements.txt")],
        cwd=root, check=True,
    )
    subprocess.run([str(python), str(root / "tools/games_cli.py"), "validate"], cwd=root, check=True)
    # Real git hooks hold for every tool committing here, not only Claude Code.
    if (root / ".git").exists() and (root / ".githooks").is_dir() and shutil.which("git"):
        subprocess.run(["git", "-C", str(root), "config", "core.hooksPath", ".githooks"], check=True)
        print("Enabled repository git hooks (core.hooksPath=.githooks).")
    print("Installed pinned framework dependencies. Run make check.")


def show_help() -> None:
    for line in (ROOT / "Makefile").read_text().splitlines():
        if ":" in line and "##" in line and not line.startswith(("\t", "#")):
            name = line.split(":", 1)[0]
            print(f"{name:17} {line.split('##', 1)[1].strip()}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("help", "install", "clean"))
    args = parser.parse_args()
    try:
        {"help": show_help, "install": install, "clean": clean}[args.command]()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
