"""Update a game's framework-owned files from a template checkout, three-way.

A game records the framework files it received in .claude/framework-base.json,
written by `make init` and by every applied sync. A file is updated only when
the game has not changed it since that base; a file the game changed (CLAUDE.md
after /setup-engine, a customised README) is kept and reported, and replaced
only when the owner names it. Nothing is written without --apply, uncommitted
work is never overwritten, and the game's project.yaml is never touched.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

from .common import atomic_json, safe_path
from .distribution import FRAMEWORK_ONLY, contents, executable, starter, version

BASE_FILE = ".claude/framework-base.json"
# Game configuration and the base record itself: the template's copies are only
# a starting point, so a sync never compares or writes them.
NEVER_SYNC = frozenset({"project.yaml", BASE_FILE})
# Changing these frontmatter keys changes what Claude may do in the game, so the
# report names such files for the owner to review before committing.
PERMISSION_KEYS = ("allowed-tools:", "disable-model-invocation:", "tools:", "permissionMode:", "isolation:")
PERMISSION_PATHS = (".claude/settings.json", ".claude/hooks/", ".githooks/")


def _sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _git_blob(data: bytes) -> str:
    return "git-blob:" + hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def _matches(recorded: str, data: bytes | None) -> bool:
    if data is None:
        return False
    return recorded == (_git_blob(data) if recorded.startswith("git-blob:") else _sha256(data))


def _revision(root: Path) -> str | None:
    if not (root / ".git").exists():
        return None
    result = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
    return (result.stdout.strip() or None) if result.returncode == 0 else None


def base_record(source: Path, files: dict[str, bytes], previous: dict[str, str] | None = None) -> dict:
    """What a game received from the framework; `previous` keeps entries the game diverged from."""
    recorded = dict(previous or {})
    recorded.update({name: _sha256(data) for name, data in files.items() if name not in NEVER_SYNC})
    return {"schema_version": 1, "framework_version": version(source), "source_revision": _revision(source),
            "files": dict(sorted(recorded.items()))}


def load_base(game: Path, source: Path, base_ref: str | None) -> tuple[dict[str, str], str]:
    """The base the game started from: its recorded manifest, or a template git ref for older games."""
    if base_ref:
        result = subprocess.run(["git", "-C", str(source), "ls-tree", "-r", "-z", base_ref], capture_output=True, check=False)
        if result.returncode:
            raise ValueError(f"Cannot read base ref {base_ref!r} in {source}: {result.stderr.decode('utf-8', 'replace').strip()}")
        base = {}
        for entry in result.stdout.split(b"\0"):
            meta, _, name = entry.partition(b"\t")
            fields = meta.split()
            if len(fields) == 3 and fields[1] == b"blob":
                base[name.decode("utf-8")] = "git-blob:" + fields[2].decode("ascii")
        return base, f"template git ref {base_ref}"
    path = game / BASE_FILE
    if not path.is_file():
        raise ValueError(f"No {BASE_FILE} records what this game received from the framework. Pass the template "
                         "commit the game was created from: --base-ref <commit> (make framework-sync BASE=<commit>)")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        files = data["files"]
        if data.get("schema_version") != 1 or not isinstance(files, dict) or not all(
                isinstance(k, str) and isinstance(v, str) and v.startswith(("sha256:", "git-blob:")) for k, v in files.items()):
            raise ValueError("unexpected structure")
    except (ValueError, KeyError, TypeError) as error:
        raise ValueError(f"{BASE_FILE} is not a valid base record: {error}") from error
    return files, f"{BASE_FILE} (framework {data.get('framework_version')}, revision {data.get('source_revision') or 'unknown'})"


def _permission_keys(data: bytes | None) -> set[str]:
    if data is None:
        return set()
    text = data.decode("utf-8", "replace")
    if not text.startswith("---"):
        return set()
    header = text.split("---", 2)[1] if text.count("---") >= 2 else ""
    return {line.strip() for line in header.splitlines() if line.strip().startswith(PERMISSION_KEYS)}


def _uncommitted(game: Path, names: list[str]) -> set[str]:
    if not names or not (game / ".git").exists():
        return set()
    result = subprocess.run(["git", "-C", str(game), "status", "--porcelain", "-z", "--", *names], capture_output=True, check=False)
    dirty = set()
    for entry in result.stdout.split(b"\0"):
        if len(entry) > 3:
            dirty.add(entry[3:].decode("utf-8"))
    return dirty


def plan(game: Path, source: Path, base: dict[str, str], take: set[str] = frozenset()) -> dict:
    """Classify every framework file; writes nothing."""
    upstream = {name: data for name, data in contents(source).items()
                if name not in FRAMEWORK_ONLY and name not in NEVER_SYNC and not starter(name)}
    actions: dict[str, list] = {"update": [], "add": [], "delete": [], "keep": [], "same": [], "local": []}
    replacing: list[str] = []  # files that hold local changes and are replaced only because of --take
    for name in sorted(set(upstream) | set(base)):
        if name in NEVER_SYNC or name in FRAMEWORK_ONLY or starter(name):
            continue
        new = upstream.get(name)
        path = safe_path(game, name)
        if path.exists() and not path.is_file():
            actions["keep"].append((name, "not a regular file here"))
            continue
        current = path.read_bytes() if path.is_file() else None
        if new == current:
            if current is not None:
                actions["same"].append(name)
            continue
        recorded = base.get(name)
        unchanged_here = recorded is not None and _matches(recorded, current)
        forced = name in take
        # Only the game changed it (CLAUDE.md after /setup-engine): nothing to
        # merge, so it is not a conflict and is never touched.
        if recorded is not None and new is not None and _matches(recorded, new) and not forced:
            actions["local"].append(name)
            continue
        if new is None:
            if current is None:
                continue
            if unchanged_here or forced:
                actions["delete"].append(name)
                if not unchanged_here:
                    replacing.append(name)
            else:
                actions["keep"].append((name, "removed from the framework but changed here"))
        elif current is None:
            if recorded is not None and not forced:
                actions["keep"].append((name, "deleted here"))
            else:
                actions["add"].append(name)
        elif unchanged_here or forced:
            actions["update"].append(name)
            if not unchanged_here:
                replacing.append(name)
        else:
            actions["keep"].append((name, "changed here since the base" if recorded else "exists here but was not in the base"))
    # Never overwrite uncommitted work, even when named with --take. A file that
    # still matches the base holds none (an earlier sync not yet committed), so
    # only files carrying local changes are checked.
    dirty = _uncommitted(game, replacing)
    for kind in ("update", "delete"):
        for name in [n for n in actions[kind] if n in dirty]:
            actions[kind].remove(name)
            actions["keep"].append((name, "has uncommitted changes here"))
    actions["keep"].sort()
    actions["permissions"] = []
    for name in actions["update"] + actions["add"] + actions["delete"]:
        path = safe_path(game, name)
        current = path.read_bytes() if path.is_file() else None
        if name.startswith(PERMISSION_PATHS) or _permission_keys(current) != _permission_keys(upstream.get(name)):
            actions["permissions"].append(name)
    actions["upstream"] = upstream
    return actions


def sync(game: Path, source: Path, *, base_ref: str | None = None, take: list[str] | None = None, apply: bool = False) -> dict:
    game, source = game.resolve(), source.resolve()
    if game == source:
        raise ValueError("framework-sync updates a game from a separate template checkout; --root and --source are the same")
    if not (source / "tools/games_cli.py").is_file() or not (source / ".claude").is_dir():
        raise ValueError(f"Not a Gamestudio template checkout: {source}")
    base, described = load_base(game, source, base_ref)
    actions = plan(game, source, base, set(take or ()))
    upstream = actions.pop("upstream")
    print(f"Framework sync from {source} (framework {version(source)}, revision {_revision(source) or 'unknown'})")
    print(f"into {game}, base: {described}")
    for kind in ("update", "add", "delete"):
        for name in actions[kind]:
            print(f"  {kind:7} {name}")
    for name, reason in actions["keep"]:
        print(f"  keep    {name}  ({reason}; yours is kept — replace it with --take {name} / TAKE={name})")
    for name in actions["permissions"]:
        print(f"  REVIEW  {name}  changes what Claude or git hooks may do in this game; review it before committing")
    print(f"{len(actions['update'])} update, {len(actions['add'])} add, {len(actions['delete'])} delete, "
          f"{len(actions['keep'])} kept, {len(actions['local'])} changed only here, {len(actions['same'])} already current")
    if not apply:
        print("DRY RUN: nothing was written. Re-run with --apply (make framework-sync ... APPLY=1) to apply.")
        return actions
    for name in actions["update"] + actions["add"]:
        path = safe_path(game, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(upstream[name])
        path.chmod(0o755 if executable(name) else 0o644)
    for name in actions["delete"]:
        safe_path(game, name).unlink()
    applied = set(actions["update"]) | set(actions["add"]) | set(actions["same"])
    diverged = {name: base[name] for name in [n for n, _ in actions["keep"]] + actions["local"] if name in base}
    atomic_json(game / BASE_FILE, base_record(source, {n: d for n, d in upstream.items() if n in applied}, diverged))
    print(f"Applied. Updated {BASE_FILE}. Review with git diff, run make check, then commit, e.g.:")
    print(f'  git commit -m "chore(framework): sync from {(_revision(source) or version(source))[:12]}" -- .')
    return actions
