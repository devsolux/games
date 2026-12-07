"""Generate host metadata and package the shared read-only estimation skill."""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from .common import safe_path
from .config import StrictLoader, framework_version

PORTABLE_SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
ANTIGRAVITY_SCHEMA = "https://antigravity.google/schemas/v1/plugin.json"
SKILL = "skills/estimate/SKILL.md"


def portable_skill(root: Path) -> bytes:
    # Other studio skills depend on Claude preprocessing, Bash or named agents.
    # Keep this opt-in narrow until another skill has a reviewed host contract.
    source = safe_path(root, f".claude/{SKILL}")
    files = sorted(path.relative_to(source.parent).as_posix() for path in source.parent.rglob("*")
                   if not path.is_dir() or path.is_symlink())
    if files != ["SKILL.md"]:
        raise ValueError(f"{source.parent}: review the portable skill payload before adding resources")
    skill = source.read_bytes()
    parts = skill.decode("utf-8").split("---", 2)
    if len(parts) != 3 or parts[0]:
        raise ValueError(f"{source}: expected skill frontmatter")
    header = yaml.load(parts[1], Loader=StrictLoader)
    if (not isinstance(header, dict)
            or set(header) != {"name", "description", "argument-hint", "user-invocable", "allowed-tools", "model"}
            or header["name"] != "estimate"
            or header["user-invocable"] is not True
            or header["allowed-tools"] != "Read, Glob, Grep"
            or "CLAUDE_SKILL_DIR" in parts[2] or "CLAUDE_PROJECT_DIR" in parts[2]
            or any(line.lstrip().startswith("!`") for line in parts[2].splitlines())):
        raise ValueError(f"{source}: review the read-only portable skill contract after changing host requirements")
    return skill


def contents(root: Path, data: dict) -> dict[str, bytes]:
    """Render a self-contained package without enabling hooks, agents or MCP."""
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
    manifests = {
        "plugin.json": {"$schema": PORTABLE_SCHEMA, **identity, "extensions": {"com.openai": {"interface": interface}}},
        ".claude-plugin/plugin.json": {**identity, "displayName": display},
        ".claude-plugin/marketplace.json": {**catalog, "description": identity["description"]},
        ".agents/plugins/marketplace.json": {
            "name": name, "interface": {"displayName": display},
            "plugins": [{
                "name": name, "source": {"source": "local", "path": "./"},
                "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                "category": interface["category"],
            }],
        },
        ".antigravity-plugin/plugin.json": {
            "$schema": ANTIGRAVITY_SCHEMA, **identity, "displayName": display,
        },
        ".cursor-plugin/plugin.json": {**identity, "skills": "./skills/"},
        ".cursor-plugin/marketplace.json": catalog,
        ".vscode/settings.json": {"chat.agentSkillsLocations": {"skills": True}},
    }
    files = {path: (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
             for path, manifest in manifests.items()}
    files[".plugin/plugin.json"] = files["plugin.json"]
    files[SKILL] = portable_skill(root)
    files["LICENSE"] = safe_path(root, "LICENSE").read_bytes()
    files["README.md"] = (
        f"# {display}\n\n"
        f"Use the shared estimate skill with read access to your {display} project.\n\n"
        f"See the [{display} installation guide]({identity['repository']}#installation).\n"
    ).encode("utf-8")
    files[f".windsurf/rules/{name}.md"] = (
        "---\ntrigger: model_decision\ndescription: Route read-only game task estimates.\n---\n\n"
        f"For a task estimate, read `{SKILL}` and follow its read-only scope.\n"
        "Use the game workspace as context. Preserve approval and stop conditions.\n"
        "The package grants no permissions and provides no MCP servers. Never edit Windsurf settings.\n"
    ).encode("utf-8")
    files[".windsurf/workflows/estimate.md"] = (
        "---\ndescription: Estimate a game task from available project evidence.\n---\n\n"
        f"Read `{SKILL}` and follow it with read-only access to the game workspace.\n"
    ).encode("utf-8")
    return files
