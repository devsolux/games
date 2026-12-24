"""Shared filesystem and provenance primitives for deterministic studio tools."""

from __future__ import annotations

import hashlib
from contextlib import contextmanager
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import tempfile

GENERATED_MARKER = ".games-generated"
MANAGED_OUTPUTS = ("build", "dist")
TOOL_CACHES = (".pytest_cache", ".mypy_cache", ".ruff_cache")
# Output that nests: Unreal plugins carry their own Binaries/ and Intermediate/,
# every .NET project its own obj/.
EXCLUDED_PARTS = frozenset({
    ".git", ".venv", ".godot", "__pycache__", "node_modules", ".scratch",
    "Binaries", "Intermediate", "obj",
})
# Output only at the repository root. Generic names deeper down are game source:
# skipping src/build/ or src/reports/ left the digest unchanged after a real
# edit, so stale test and build evidence read as fresh.
EXCLUDED_ROOTS = frozenset({
    "build", "builds", "dist", "reports", "test-results", "Library", "Temp",
    "DerivedDataCache", "Saved", ".threenative", *TOOL_CACHES,
})
EXCLUDED_PATHS = (
    "production/session-logs/", "production/session-state/", "production/qa/evidence/",
    ".claude/agent-memory/", "tests/behavioral/results/",
)
# Lowercase: compare name.lower() / suffix.lower(), since macOS and Windows
# filesystems are case-insensitive and Credentials.json is the same secret.
PRIVATE_NAMES = {"project.local.yaml", "claude.local.md", "settings.local.json", "credentials.json", "secrets.json"}
PRIVATE_SUFFIXES = {".pem", ".key", ".keystore", ".jks", ".p12", ".pfx", ".mobileprovision"}


def is_private(path: Path) -> bool:
    """A local preference or credential file, matched case-insensitively."""
    name = path.name.lower()
    return name in PRIVATE_NAMES or name.startswith(".env") or path.suffix.lower() in PRIVATE_SUFFIXES


def safe_path(root: Path, relative: str, *, prefix: str | None = None) -> Path:
    """Resolve a repository-relative path without traversal or symlink parents."""
    if not isinstance(relative, str) or not relative or "\\" in relative or "\x00" in relative:
        raise ValueError(f"Invalid relative path: {relative!r}")
    path = PurePosixPath(relative)
    if path.is_absolute() or any(part in ("", "..", ".") or ":" in part for part in relative.split("/")):
        raise ValueError(f"Path must remain inside the repository: {relative!r}")
    if prefix and (len(path.parts) < len(PurePosixPath(prefix).parts) + 1 or path.parts[:len(PurePosixPath(prefix).parts)] != PurePosixPath(prefix).parts):
        raise ValueError(f"Path must be below {prefix}/: {relative!r}")
    candidate = root
    for part in path.parts:
        candidate = candidate / part
        if candidate.is_symlink():
            raise ValueError(f"Symlink is not an authorized input/output: {candidate}")
    resolved = candidate.resolve()
    if not resolved.is_relative_to(root.resolve()) or resolved == root.resolve():
        raise ValueError(f"Path escapes repository: {relative!r}")
    return candidate


def generated_dir(root: Path, name: str, *, require_owned: bool = False) -> Path:
    """Create or reuse an owned output directory without taking over user files."""
    if name not in MANAGED_OUTPUTS:
        raise ValueError(f"Unsupported generated directory: {name}")
    directory = safe_path(root, name)
    marker = directory / GENERATED_MARKER
    if directory.exists():
        if not directory.is_dir():
            raise ValueError(f"Output path is not a directory: {directory}")
        if marker.exists() or marker.is_symlink():
            if marker.is_symlink() or not marker.is_file() or marker.read_text(encoding="utf-8").strip() != "games-v1":
                raise ValueError(f"Invalid ownership marker in {name}/")
            return directory
        if not require_owned and any(directory.iterdir()):
            raise ValueError(f"Refusing to take ownership of existing nonempty {name}/")
    if require_owned:
        raise ValueError(f"Refusing to clean unowned {name}/; no valid {GENERATED_MARKER} marker")
    directory.mkdir(parents=True, exist_ok=True)
    marker.write_text("games-v1\n", encoding="utf-8")
    return directory


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def atomic_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(data, stream, indent=2, ensure_ascii=False, sort_keys=True)
        stream.write("\n")
    os.replace(temporary, path)


def input_files(root: Path) -> list[Path]:
    """Enumerate repository inputs, including uncommitted additions, never secrets."""
    candidates = None
    # Do not accidentally inherit an enclosing repository's ignore rules when
    # initializing a game from an archive or running a temporary fixture.
    if (root / ".git").exists():
        result = subprocess.run(
            ["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
            capture_output=True, check=False,
        )
        if result.returncode == 0:
            candidates = [root / p.decode("utf-8") for p in result.stdout.split(b"\0") if p]
    if candidates is None:
        candidates = []
        for directory, subdirs, filenames in os.walk(root, followlinks=False):
            at_root = not Path(directory).relative_to(root).parts
            subdirs[:] = [name for name in subdirs
                          if name not in EXCLUDED_PARTS and not (at_root and name in EXCLUDED_ROOTS)]
            for name in subdirs:
                path = Path(directory) / name
                if path.is_symlink():
                    raise ValueError(f"Symlink input requires explicit handling: {path.relative_to(root)}")
            candidates.extend(Path(directory) / name for name in filenames)
    output = []
    for candidate in candidates:
        relative = candidate.relative_to(root)
        posix = relative.as_posix()
        retained = (len(relative.parts) >= 5 and relative.parts[:2] == ("artifacts", "assets")
                    and relative.parts[3] == "candidate")
        if (set(relative.parts) & EXCLUDED_PARTS or relative.parts[0] in EXCLUDED_ROOTS
                or posix.startswith(EXCLUDED_PATHS)):
            continue
        if is_private(candidate):
            continue
        if posix in ("docs/platform-validation.md", "MANIFEST.json") or posix.startswith("bin/"):
            continue
        if candidate.suffix == ".pyc" or (candidate.suffix == ".log" and not (
                retained and relative.parts[4:] == ("generation.log",))):
            continue
        safe_path(root, posix)
        if candidate.is_symlink():
            raise ValueError(f"Symlink input requires explicit handling: {posix}")
        if candidate.is_file():
            output.append(candidate)
    return sorted(set(output), key=lambda item: item.relative_to(root).as_posix())


def source_digest(root: Path) -> str:
    """Fingerprint executable game/build inputs, not changing story status docs.

Design and production documents feed implementation decisions; they are not
compiler inputs. Their authoritative execution decisions live in project.yaml,
source, engine profiles and build/test scripts, all included here.
"""
    digest = hashlib.sha256()
    for path in input_files(root):
        relative = path.relative_to(root)
        if ((relative.parts[0] in ("production", "docs", "design", ".claude")
             or relative.parts[:2] == ("tests", "behavioral"))
                and path.suffix.lower() in (".md", ".markdown", ".rst", ".txt")):
            continue
        if len(relative.parts) == 1 and path.suffix == ".md":
            continue
        digest.update(relative.as_posix().encode("utf-8") + b"\0")
        digest.update(sha256(path).encode("ascii") + b"\n")
    return digest.hexdigest()


def revision(root: Path) -> str | None:
    if not (root / ".git").exists():
        return None
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
    return result.stdout.strip() if result.returncode == 0 else None


@contextmanager
def output_lock(root: Path, name: str = "build", *, discard: bool = False):
    """Lock a managed directory. Discard it on success when cleaning."""
    directory = generated_dir(root, name, require_owned=discard)
    path = safe_path(root, f"{name}/.games.lock")
    try:
        descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError as error:
        operation = "game operation" if name == "build" else "distribution operation"
        try:
            owner = "unknown"
            if path.is_file() and not path.is_symlink():
                with path.open(encoding="utf-8", errors="replace") as lock:
                    owner = lock.readline(64).strip() or owner
        except OSError:
            owner = "unknown"
        if discard:
            raise ValueError(f"Refusing to clean {name}/ locked by another operation (pid {owner})") from error
        raise ValueError(
            f"Another {operation} owns {name}/.games.lock (pid {owner}); use a separate checkout or wait. "
            f"If that process is no longer running, the lock is stale: inspect {name}/ and delete {name}/.games.lock."
        ) from error
    try:
        with os.fdopen(descriptor, "w") as stream:
            stream.write(str(os.getpid()) + "\n")
        yield
        if discard:
            # Move the locked tree before deleting it. A new build can safely
            # create the original path without sharing the tree being cleaned.
            scratch = safe_path(root, ".scratch")
            scratch.mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory(prefix="clean-", dir=scratch) as temporary:
                directory.rename(Path(temporary) / name)
                path = None  # The lock moved with the tree and is deleted with it.
    finally:
        if path is not None:
            path.unlink()


def parse_json(text: str) -> object:
    """Read data without duplicate-key ambiguity or non-finite JSON constants."""
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid(value):
        raise ValueError(f"Non-finite JSON constant: {value}")

    def finite_float(value):
        import math
        result = float(value)
        if not math.isfinite(result):
            invalid(value)
        return result

    try:
        return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid, parse_float=finite_float)
    except (json.JSONDecodeError, RecursionError) as error:
        raise ValueError(f"Invalid JSON data: {error}") from error
