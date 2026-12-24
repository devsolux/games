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

from games import cleanup

ROOT = Path(__file__).resolve().parents[1]


def clean(root: Path = ROOT) -> None:
    cleanup.clean(root)


def clean_all(root: Path = ROOT) -> None:
    cleanup.clean_all(root)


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
    rows = [(line.split(":", 1)[0], line.split("##", 1)[1].strip())
            for line in (ROOT / "Makefile").read_text(encoding="utf-8").splitlines()
            if ":" in line and "##" in line and not line.startswith(("\t", "#"))]
    width = max(len(name) for name, _ in rows)
    for name, text in rows:
        print(f"{name:{width}}  {text}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("help", "install", "clean", "clean-all"))
    args = parser.parse_args()
    try:
        {"help": show_help, "install": install, "clean": clean, "clean-all": clean_all}[args.command]()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
