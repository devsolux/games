"""Build and publish a GitHub release from this machine. No hosted workflow is involved.

The template publishes its framework archives. A game publishes the verified,
unsigned package of every selected target. Without --publish nothing leaves the machine.
"""

from __future__ import annotations

from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from . import distribution
from .common import safe_path, sha256
from .config import get_path, load_project
from .framework_sync import BASE_FILE
from .game import package_candidate

VERSION = re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?")


def _run(root: Path, *argv: str) -> str:
    result = subprocess.run(argv, cwd=root, capture_output=True, text=True)
    if result.returncode:
        raise ValueError(f"{' '.join(argv[:3])} failed: {(result.stderr or result.stdout).strip()}")
    return result.stdout.strip()


def _section(path: Path, version: str) -> str:
    """The changelog section of one version; a release without notes is an error."""
    if not path.is_file():
        raise ValueError(f"Missing release notes: {path.name}")
    heading = re.compile(rf"## (?:\[?v?){re.escape(version)}\]?(?:\s|$)")
    lines = path.read_text(encoding="utf-8").splitlines()
    starts = [index for index, line in enumerate(lines) if heading.match(line)]
    if len(starts) != 1:
        raise ValueError(f"{path.name} needs exactly one '## v{version} — <date>' section, found {len(starts)}")
    body = lines[starts[0] + 1:]
    text = "\n".join(body[:next((i for i, line in enumerate(body) if line.startswith("## ")), len(body))]).strip()
    if not text:
        raise ValueError(f"The v{version} section of {path.name} is empty")
    return text + "\n"


def _patch_notes(root: Path, version: str) -> str:
    """The player-facing notes that /patch-notes writes for a game."""
    for name in (f"{version}.md", f"v{version}.md"):
        path = root / "docs/patch-notes" / name
        if path.is_file() and (text := path.read_text(encoding="utf-8").strip()):
            return text + "\n"
    raise ValueError(f"Missing docs/patch-notes/{version}.md; write it with /patch-notes {version}")


def describe(root: Path) -> dict:
    """What this checkout releases: the framework itself, or the game made from it."""
    data = load_project(root, ci=True)
    is_game = (root / BASE_FILE).is_file() or get_path(data, "project.version") is not None
    version = get_path(data, "project.version" if is_game else "framework.version")
    if not isinstance(version, str) or not VERSION.fullmatch(version):
        raise ValueError(f"Set {'project' if is_game else 'framework'}.version in project.yaml to a version such as 1.2.3")
    name = get_path(data, "project.name") if is_game else get_path(data, "framework.plugin.display_name")
    notes = _patch_notes(root, version) if is_game else _section(root / "CHANGELOG.md", version)
    targets = get_path(data, "platform.targets") or [] if is_game else []
    if is_game and not targets:
        raise ValueError("Select platform.targets with /setup-engine before a game release")
    return {"game": is_game, "version": version, "tag": f"v{version}", "title": f"{name or root.name} v{version}",
            "notes": notes, "targets": targets, "upstream": get_path(data, "framework.plugin.repository")}


def _repository(url: str) -> str:
    match = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?/?$", url)
    if not match:
        raise ValueError(f"origin is not a GitHub repository: {url}")
    return match[1]


def check_git(root: Path, plan: dict) -> tuple[str, str]:
    """A release is one pushed commit on main, under a tag nobody has used."""
    if _run(root, "git", "status", "--porcelain"):
        raise ValueError("Commit your changes first; a release is built from a committed tree")
    if _run(root, "git", "rev-parse", "--abbrev-ref", "HEAD") != "main":
        raise ValueError("Release from main")
    repository = _repository(_run(root, "git", "config", "--get", "remote.origin.url"))
    if plan["game"] and plan["upstream"] and repository.casefold() == _repository(plan["upstream"]).casefold():
        raise ValueError(f"origin is the upstream template {repository}; create the game's own repository with make github-bootstrap")
    commit = _run(root, "git", "rev-parse", "HEAD")
    remote = dict(reversed(line.split("\t")) for line in _run(root, "git", "ls-remote", "origin").splitlines())
    if remote.get("refs/heads/main") != commit:
        raise ValueError("main differs from origin/main; run make github-push first")
    if f"refs/tags/{plan['tag']}" in remote or _run(root, "git", "tag", "--list", plan["tag"]):
        raise ValueError(f"{plan['tag']} already exists; a released version is never reused. Raise the version")
    return commit, repository


def build_assets(root: Path, plan: dict) -> list[Path]:
    if not plan["game"]:
        return distribution.build(root)
    assets = [path for target in plan["targets"] for path in package_candidate(root, target, ci=True)]
    archives = [path for path in assets if path.suffix != ".sha256"]
    checksums = safe_path(root, "build/packages/SHA256SUMS", prefix="build/packages")
    checksums.write_text("".join(f"{sha256(path)}  {path.name}\n" for path in archives), encoding="utf-8", newline="\n")
    return [*archives, checksums]


def release(root: Path, *, publish: bool = False) -> None:
    plan = describe(root)
    commit, repository = check_git(root, plan)
    if publish and not shutil.which("gh"):
        raise ValueError("GitHub CLI (gh) is required to publish: https://cli.github.com")
    assets = build_assets(root, plan)
    print(f"\n{plan['title']}\n  repository {repository}\n  tag        {plan['tag']}\n  commit     {commit}")
    for path in assets:
        print(f"  upload     {path.name} ({path.stat().st_size:,} bytes)")
    print(f"\n{plan['notes']}")
    if not publish:
        print("REHEARSAL: nothing was published. Publish with: make release PUBLISH=1")
        return
    with tempfile.TemporaryDirectory(prefix="games-release-") as folder:
        notes = Path(folder) / "notes.md"
        notes.write_text(plan["notes"], encoding="utf-8")
        # gh creates the tag at this exact commit only after every upload succeeded.
        latest = ["--prerelease"] if "-" in plan["version"] else ["--latest"]
        url = _run(root, "gh", "release", "create", plan["tag"], "--repo", repository, "--target", commit,
                   "--title", plan["title"], "--notes-file", str(notes), *latest, *map(str, assets))
        downloaded = Path(folder) / "download"
        _run(root, "gh", "release", "download", plan["tag"], "--repo", repository, "--dir", str(downloaded))
        for path in assets:
            if not (downloaded / path.name).is_file() or sha256(downloaded / path.name) != sha256(path):
                raise ValueError(f"Published {url}, but {path.name} does not match the local file; inspect the release")
    print(f"PUBLISHED: {url}\nEvery uploaded file was downloaded again and matches.")
