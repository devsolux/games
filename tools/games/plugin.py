"""Generate host metadata and package the shared read-only estimation skill."""

from __future__ import annotations

import json
from pathlib import Path
import re

import yaml

from .common import safe_path
from .config import StrictLoader, framework_version

PORTABLE_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
SKILL = "skills/estimate/SKILL.md"


def skill_payloads(root: Path) -> tuple[bytes, bytes]:
    # Other studio skills depend on Claude preprocessing, Bash or named agents.
    # Keep this opt-in narrow until another skill has a reviewed host contract.
    source = safe_path(root, f".claude/{SKILL}")
    files = sorted(path.relative_to(source.parent).as_posix() for path in source.parent.rglob("*")
                   if not path.is_dir() or path.is_symlink())
    if files != ["SKILL.md"] or not source.is_file():
        raise ValueError(f"{source.parent}: review the portable skill payload before adding resources")
    skill = source.read_bytes()
    frontmatter = re.fullmatch(r"---\r?\n(.*?)\r?\n---\r?\n(.*)", skill.decode("utf-8"), re.DOTALL)
    if frontmatter is None:
        raise ValueError(f"{source}: expected skill frontmatter")
    header_text, body = frontmatter.groups()
    header = yaml.load(header_text, Loader=StrictLoader)
    if (not isinstance(header, dict)
            or set(header) != {"name", "description", "argument-hint", "user-invocable", "allowed-tools", "model"}
            or header["name"] != "estimate"
            or header["user-invocable"] is not True
            or header["allowed-tools"] != "Read, Glob, Grep"
            or not all(isinstance(header[key], str) and header[key].strip()
                       for key in ("description", "argument-hint", "model"))
            or len(header["description"]) > 1024
            or "CLAUDE_SKILL_DIR" in body or "CLAUDE_PROJECT_DIR" in body
            or any(line.lstrip().startswith("!`") for line in body.splitlines())):
        raise ValueError(f"{source}: review the read-only portable skill contract after changing host requirements")
    # Native skill metadata belongs to the native package. Portable clients
    # inherit their own permissions and receive the same authored instructions.
    portable_header = yaml.safe_dump({key: header[key] for key in ("name", "description")}, sort_keys=False)
    return skill, f"---\n{portable_header}---\n{body}".encode("utf-8")


def contents(root: Path, data: dict) -> dict[str, dict[str, bytes]]:
    """Render the native and portable archive payloads from shared sources."""
    config = data["framework"]["plugin"]
    display = config["display_name"]
    identity = {key: config[key] for key in ("name", "description", "repository", "license")}
    identity["version"] = framework_version(data)
    identity["author"] = {"name": config["author"]}
    identity["homepage"] = identity["repository"]
    name = identity["name"]
    interface = {
        "displayName": display, "shortDescription": identity["description"],
        "longDescription": f"Estimate effort, dependencies and risk for a task in your {display} project.",
        "developerName": config["author"], "category": "Productivity", "websiteURL": identity["homepage"],
    }
    entry = {"name": name, "source": "./", "description": identity["description"]}
    catalog = {"name": name, "owner": identity["author"], "plugins": [entry]}
    native_manifests = {
        ".claude-plugin/plugin.json": {**identity, "displayName": display},
        ".claude-plugin/marketplace.json": {**catalog, "description": identity["description"]},
        # Preserve these existing integrations pending a release-matched
        # Cursor and Windsurf migration. The portable package excludes them.
        ".cursor-plugin/plugin.json": {**identity, "skills": "./skills/"},
        ".cursor-plugin/marketplace.json": catalog,
    }
    portable_manifests = {
        "plugin.json": {"$schema": PORTABLE_SCHEMA, **identity, "extensions": {"com.openai": {"interface": interface}}},
        ".agents/plugins/marketplace.json": {
            "name": name, "interface": {"displayName": display},
            "plugins": [{
                "name": name, "source": {"source": "local", "path": "./"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": interface["category"],
            }],
        },
    }
    native_skill, portable_skill = skill_payloads(root)
    license_text = safe_path(root, "LICENSE").read_bytes()
    packages = {}
    for package, manifests, skill, hosts in (
        ("games-plugin", native_manifests, native_skill, "Claude Code"),
        ("games-portable-plugin", portable_manifests, portable_skill,
         "Codex CLI, Antigravity CLI, GitHub Copilot CLI and VS Code"),
    ):
        files = {path: (json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
                 for path, manifest in manifests.items()}
        files[SKILL] = skill
        files["LICENSE"] = license_text
        files["README.md"] = (
            f"# {display}\n\n"
            f"Use the read-only estimate skill in {hosts} with access to your {display} project.\n\n"
            f"See the [{display} installation guide]({identity['repository']}#installation).\n"
        ).encode("utf-8")
        packages[package] = files

    native = packages["games-plugin"]
    native[f".windsurf/rules/{name}.md"] = (
        "---\ntrigger: model_decision\ndescription: Route read-only game task estimates.\n---\n\n"
        f"For a task estimate, read `{SKILL}` and follow its read-only scope.\n"
        "Use the game workspace as context. Preserve approval and stop conditions.\n"
        "The package grants no permissions and provides no MCP servers. Never edit Windsurf settings.\n"
    ).encode("utf-8")
    native[".windsurf/workflows/estimate.md"] = (
        "---\ndescription: Estimate a game task from available project evidence.\n---\n\n"
        f"Read `{SKILL}` and follow it with read-only access to the game workspace.\n"
    ).encode("utf-8")
    return packages
