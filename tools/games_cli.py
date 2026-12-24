#!/usr/bin/env python3
"""Portable command surface for Gamestudio."""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import unittest
from xml.parsers.expat import ExpatError
import zipfile

ROOT = Path(__file__).resolve().parents[1]
# Engine API references go stale with every release; past this age an agent
# should refresh before trusting them (docs/ROADMAP.md 6.3).
REFERENCE_MAX_AGE_DAYS = 90
ENGINE_REFERENCES = {"Godot": "godot", "Unity": "unity", "Unreal": "unreal", "ThreeNative": "threenative"}

try:
    import yaml
    from games.config import TARGETS, ConfigError, framework_version, get_path, load_config, load_project
    from games import assets, distribution, framework_sync, game, plugin, release
except ModuleNotFoundError as error:
    print(f"Missing dependency: {error.name}. Run make install or python tools/bootstrap.py install.", file=sys.stderr)
    sys.exit(2)


def refuse_hosted_workflows(root: Path) -> None:
    """Checks, builds and releases run on the developer's machine, never on hosted runners."""
    hosted = sorted(path.name for path in (root / ".github/workflows").glob("*") if path.is_file())
    if hosted:
        raise ValueError(f"Remove .github/workflows ({', '.join(hosted)}): checks, builds and releases run locally "
                         "(make ci security, make release)")


def lint(root: Path) -> None:
    data = load_project(root, ci=True)
    framework_version(data)
    if get_path(data, "framework.plugin") is not None:
        plugin.contents(root, data)
    agents = list((root / ".claude/agents").glob("*.md"))
    skills = list((root / ".claude/skills").glob("*/SKILL.md"))
    if len(agents) != 49:
        raise ValueError(f"The preserved studio roster must contain 49 agents; found {len(agents)}")
    framework = root / "tests/behavioral"
    catalog = load_config(framework / "catalog.yaml")
    for kind, files in (("skills", skills), ("agents", agents)):
        raw_entries = catalog.get(kind) or []
        if not isinstance(raw_entries, list) or not all(isinstance(entry, dict) and "name" in entry for entry in raw_entries):
            raise ValueError(f"Behavioral catalog {kind} must be a list of entries with a name")
        entries = {entry["name"]: entry for entry in raw_entries}
        if len(entries) != len(raw_entries):
            raise ValueError(f"Duplicate {kind} entries in behavioral catalog")
        names = {p.parent.name if kind == "skills" else p.stem for p in files}
        if set(entries) != names:
            raise ValueError(f"{kind} catalog mismatch: missing={sorted(names-set(entries))}, stale={sorted(set(entries)-names)}")
        for name, entry in entries.items():
            spec = entry.get("spec")
            if not spec or not (root / spec).is_file():
                raise ValueError(f"{kind}/{name} has no behavioral specification: {spec}")
    for path in skills:
        text = path.read_text(encoding="utf-8")
        parts = text.split("---", 2)
        if len(parts) != 3 or parts[0].strip():
            raise ValueError(f"Invalid skill frontmatter: {path.relative_to(root)}")
        metadata = yaml.safe_load(parts[1])
        if not isinstance(metadata, dict):
            raise ValueError(f"Skill frontmatter is not a mapping: {path.relative_to(root)}")
        for key in ("name", "description", "argument-hint", "allowed-tools", "model"):
            if key not in metadata:
                raise ValueError(f"{path.relative_to(root)} is missing {key}")
        if metadata["name"] != path.parent.name:
            raise ValueError(f"Skill directory/name mismatch: {path}")
    settings = json.loads((root / ".claude/settings.json").read_text())
    if settings.get("permissions", {}).get("defaultMode") != "default":
        raise ValueError("The repository's default host permission mode must remain default")
    bash = shutil.which("bash")
    if not bash:
        raise ValueError("Bash is required for hook syntax validation")
    scripts = sorted((root / ".claude").rglob("*.sh"))
    # Git hooks have no extension but are shell too, and run for every tool.
    githooks = root / ".githooks"
    scripts += sorted(path for path in githooks.iterdir() if path.is_file()) if githooks.is_dir() else []
    for path in scripts:
        subprocess.run([bash, "-n", str(path)], check=True)
    refuse_hosted_workflows(root)
    assets.check_staged(root)
    print(f"PASS: strict config, {len(agents)} agents, {len(skills)} skills/catalog specs, {len(scripts)} shell scripts")


def run_tests(root: Path) -> None:
    directory = root / "tests/framework"
    suite = unittest.defaultTestLoader.discover(str(directory), pattern="test_*.py")
    count = suite.countTestCases()
    if not count:
        raise ValueError("Zero executable framework tests discovered")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.testsRun - len(result.skipped) <= 0:
        raise ValueError("Framework regression suite failed or executed no tests")


def _series(engine: str, version: str) -> list[str]:
    """major.minor; Unity editor 6000.3.x is the "Unity 6.3" series."""
    parts = version.split(".")[:2]
    if engine == "Unity" and parts and parts[0] == "6000":
        parts[0] = "6"
    return parts


def reference_freshness(root: Path, data: dict, today: date) -> list[str]:
    """Observations on docs/engine-reference: age, and whether it covers the configured engine version."""
    selected = get_path(data, "engine.name")
    notes = []
    for engine, folder in ENGINE_REFERENCES.items():
        if selected and engine != selected:
            continue
        relative = f"docs/engine-reference/{folder}/VERSION.md"
        path = root / relative
        if not path.is_file():
            notes.append(f"NOT ASSESSED: {relative} is missing, so the {engine} reference age is unknown")
            continue
        text = path.read_text(encoding="utf-8")
        verified = re.search(r"\*\*Last Docs Verified\*\*\s*\|\s*(\d{4}-\d{2}-\d{2})", text)
        pinned = re.search(r"\*\*Engine Version\*\*\s*\|[^|0-9]*(\d+(?:\.\d+)*)", text)
        if not verified:
            notes.append(f"NOT ASSESSED: {relative} has no Last Docs Verified date")
            continue
        age = (today - date.fromisoformat(verified.group(1))).days
        series = pinned.group(1) if pinned else "unknown version"
        if age > REFERENCE_MAX_AGE_DAYS:
            notes.append(f"WARNING: {engine} reference ({series}) was last verified {verified.group(1)}, {age} days ago "
                         f"(limit {REFERENCE_MAX_AGE_DAYS}); run /setup-engine refresh before relying on it")
        else:
            notes.append(f"OK: {engine} reference ({series}) verified {verified.group(1)}, {age} days ago")
        configured = str(get_path(data, "engine.version") or "")
        if selected and configured and pinned and _series(engine, configured) != _series(engine, pinned.group(1)):
            notes.append(f"WARNING: engine.version {configured} is not covered by the {engine} {pinned.group(1)} reference; "
                         "run /setup-engine refresh or upgrade")
    return notes


def doctor(root: Path, *, selected_game: bool, target: str | None = None, ci_mode: bool = False) -> None:
    if target and not selected_game:
        raise ValueError("--target checks a configured game's toolchain; use doctor --game --target <id>")
    if selected_game:
        data = game.validate_game(root, ci=ci_mode)
        print(json.dumps(game.preflight(root, data, target), indent=2))
        return
    checks = {"python": sys.version.split()[0], "PyYAML": yaml.__version__, "git": shutil.which("git"), "bash": shutil.which("bash"), "make": shutil.which("make"), "claude": shutil.which("claude")}
    print(json.dumps(checks, indent=2))
    if sys.version_info < (3, 10) or not checks["git"] or not checks["bash"]:
        raise ValueError("Framework requires Python >=3.10, Git and Bash")
    data = load_project(root)
    for note in reference_freshness(root, data, date.today()):
        print(note)
    if not checks["claude"]:
        print("Claude Code is not installed here; deterministic framework checks can run, semantic skill sessions cannot.")
    print("PASS: framework prerequisites available. Use doctor --game --target <id> for configured engine/SDK readiness.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root (defaults to this installed template)")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("lint", "test", "check", "build"):
        sub.add_parser(name)
    entry = sub.add_parser("release", help="Rehearse a GitHub release from this machine; --publish uploads it")
    entry.add_argument("--publish", action="store_true")
    initialize = sub.add_parser("init")
    initialize.add_argument("--dest", required=True)
    for name in ("validate", "doctor"):
        entry = sub.add_parser(name)
        entry.add_argument("--game", action="store_true")
        entry.add_argument("--ci", action="store_true")
        if name == "doctor":
            entry.add_argument("--target", choices=TARGETS)
    entry = sub.add_parser("game-test")
    entry.add_argument("--ci", action="store_true")
    for name in ("game-build", "game-package"):
        entry = sub.add_parser(name)
        entry.add_argument("--target", required=True, choices=TARGETS)
        entry.add_argument("--ci", action="store_true")
    entry = sub.add_parser("evidence-check")
    group = entry.add_mutually_exclusive_group(required=True)
    group.add_argument("--target", choices=TARGETS)
    group.add_argument("--tests", action="store_true")
    entry.add_argument("--ci", action="store_true")
    entry = sub.add_parser("framework-sync", help="Update a game's framework files from a template checkout (dry run unless --apply)")
    entry.add_argument("--source", type=Path, default=ROOT, help="Template checkout to take framework files from (default: the checkout running this command)")
    entry.add_argument("--base-ref", help="Template commit the game was created from, for games without .claude/framework-base.json")
    entry.add_argument("--take", action="append", default=[], help="Replace this locally changed framework file with the template's (repeatable)")
    entry.add_argument("--apply", action="store_true", help="Write the changes; default is a dry-run report")
    sub.add_parser("asset-doctor")
    sub.add_parser("assets-check")
    entry = sub.add_parser("asset-generate")
    entry.add_argument("--request", required=True)
    entry.add_argument("--execute", action="store_true", help="Authorize paid provider/code execution; default is a preview")
    entry = sub.add_parser("asset-collect")
    entry.add_argument("--request", required=True)
    entry.add_argument("--handoff", required=True)
    entry = sub.add_parser("asset-verify")
    entry.add_argument("--candidate", required=True)
    entry = sub.add_parser("asset-stage")
    entry.add_argument("--candidate", required=True)
    entry.add_argument("--review", required=True)
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        if args.command == "lint":
            lint(root)
        elif args.command == "test":
            run_tests(root)
        elif args.command == "check":
            lint(root)
            run_tests(root)
        elif args.command == "build":
            distribution.build(root)
        elif args.command == "release":
            release.release(root, publish=args.publish)
        elif args.command == "init":
            distribution.initialize(root, args.dest)
        elif args.command == "validate":
            game.validate_game(root, ci=args.ci) if args.game else load_project(root, ci=args.ci)
            print("PASS: " + ("game configuration and export profiles" if args.game else "framework configuration"))
        elif args.command == "doctor":
            doctor(root, selected_game=args.game, target=args.target, ci_mode=args.ci)
        elif args.command == "game-test":
            game.game_test(root, ci=args.ci)
        elif args.command == "game-build":
            game.game_build(root, args.target, ci=args.ci)
        elif args.command == "game-package":
            game.package_candidate(root, args.target, ci=args.ci)
        elif args.command == "framework-sync":
            framework_sync.sync(root, args.source, base_ref=args.base_ref, take=args.take, apply=args.apply)
        elif args.command == "asset-doctor":
            assets.doctor(root)
        elif args.command == "asset-generate":
            assets.generate(root, args.request, execute=args.execute)
        elif args.command == "asset-collect":
            assets.collect(root, args.request, args.handoff)
        elif args.command == "asset-verify":
            candidate = assets.safe_path(root, args.candidate)
            result = assets.verify_bundle(root, candidate)
            print(json.dumps({"asset": result["asset"], "measurements": result["measurements"],
                              "candidate_sha256": assets.sha256(candidate / "evidence.json")}, indent=2))
        elif args.command == "asset-stage":
            assets.stage(root, args.candidate, args.review)
        elif args.command == "assets-check":
            print(json.dumps(assets.check_staged(root), indent=2))
        elif args.command == "evidence-check":
            game.evidence_check(root, target=args.target, tests_only=args.tests, ci=args.ci)
    except (ValueError, OSError, subprocess.SubprocessError, KeyError, ArithmeticError, RecursionError,
            yaml.YAMLError, zipfile.BadZipFile, tarfile.TarError, ExpatError) as error:
        # Malformed inputs (truncated .apk/.zip, bad Info.plist XML, huge numbers,
        # nested YAML) are input errors, not crashes: report them the same way.
        print(f"ERROR: {type(error).__name__}: {error}" if not isinstance(error, ValueError) else f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
