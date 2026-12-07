#!/usr/bin/env python3
"""Invoke the documented external 3dcode console entry point, never private APIs.

Executed with the operator's provider Python, not the Gamestudio virtual environment.
Generation is not sandboxed: run with an appropriately restricted OS account.
"""

from __future__ import annotations

import argparse
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import subprocess
import sys


def inspect_provider(checkout: str, revision: str) -> dict:
    source = Path(checkout).expanduser().resolve(strict=True)
    if not (source / ".git").exists():
        raise ValueError("3DCodeVerse must be installed from the configured Git checkout")
    actual = subprocess.run(
        ["git", "-C", str(source), "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True, timeout=15,
    ).stdout.strip()
    if actual != revision:
        raise ValueError(f"3DCodeVerse revision mismatch: expected {revision}, got {actual}")
    dirty = subprocess.run(
        ["git", "-C", str(source), "status", "--porcelain", "--untracked-files=all", "--", "harness"],
        capture_output=True, text=True, check=True, timeout=15,
    ).stdout.strip()
    if dirty:
        raise ValueError("The pinned harness checkout has modified or untracked source; review and pin it first")
    # status hides gitignored files and index entries flagged assume-unchanged
    # or skip-worktree; either can carry code the pin does not describe.
    ignored = subprocess.run(
        ["git", "-C", str(source), "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--", "harness"],
        capture_output=True, text=True, check=True, timeout=15,
    ).stdout.split("\0")
    planted = sorted(path for path in ignored if path.lower().endswith((".py", ".pth")))
    if planted:
        raise ValueError(f"The pinned harness checkout has gitignored Python/.pth files (e.g. {planted[0]}); "
                         "remove them and keep virtual environments and build output outside harness/")
    entries = subprocess.run(
        ["git", "-C", str(source), "ls-files", "-z", "-v", "--", "harness"],
        capture_output=True, text=True, check=True, timeout=15,
    ).stdout.split("\0")
    # -v prints lowercase tags for assume-unchanged entries; S is skip-worktree.
    hidden = sorted(entry[2:] for entry in entries if entry and (entry[0].islower() or entry[0] == "S"))
    if hidden:
        raise ValueError(f"The pinned harness checkout has assume-unchanged/skip-worktree entries (e.g. {hidden[0]}); "
                         "clear those index flags so the pin covers the files that run")
    if sys.version_info[:2] != (3, 13):
        raise ValueError("This integration requires the upstream-documented Python 3.13 environment")
    package = importlib.metadata.distribution("3dcodeverse")
    entrypoints = [e for e in package.entry_points if e.group == "console_scripts" and e.name == "3dcode"]
    if len(entrypoints) != 1:
        raise ValueError("The installed distribution must expose exactly one 3dcode console entry point")
    entry = entrypoints[0]
    if entry.module.split(".")[0] != "codeverse3d":
        raise ValueError("Unexpected 3dcode console module")
    spec = importlib.util.find_spec("codeverse3d")
    if spec is None or spec.origin is None:
        raise ValueError("Cannot locate the installed codeverse3d package")
    origin = Path(spec.origin).resolve()
    if not origin.is_relative_to(source / "harness"):
        raise ValueError("The installed provider does not come from the pinned harness checkout")
    return {
        "provider": "3dcodeverse", "revision": actual, "version": package.version,
        "python": sys.version.split()[0], "source": str(source), "module": str(origin),
        "entrypoint": entry.value,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--inspect", action="store_true")
    parser.add_argument("provider_args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    try:
        info = inspect_provider(args.checkout, args.revision)
        if args.inspect:
            print(json.dumps(info, sort_keys=True))
            return 0
        tail = args.provider_args
        if tail and tail[0] == "--":
            tail = tail[1:]
        # The Gamestudio caller owns argument construction; no arbitrary module imports.
        if not tail or tail[0] not in ("make", "doctor"):
            raise ValueError("Only the documented make and doctor commands are supported")
        package = importlib.metadata.distribution("3dcodeverse")
        entry = next(e for e in package.entry_points if e.group == "console_scripts" and e.name == "3dcode")
        sys.argv = ["3dcode", *tail]
        result = entry.load()()
        # Mirror sys.exit(): None succeeds, an integer is the status, and any
        # other value is reported on stderr as a failure.
        if result is None:
            return 0
        if isinstance(result, int):
            return result
        print(result, file=sys.stderr)
        return 1
    except (ValueError, OSError, subprocess.SubprocessError, importlib.metadata.PackageNotFoundError) as error:
        print(f"PROVIDER ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
