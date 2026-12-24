"""Single parser, schema and resolution policy for project configuration.

The Bash hooks call this module; build tooling imports the same functions.
Parsing never executes configuration content. Local overrides are deliberately
excluded from CI and cannot change project facts in developer sessions.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
from pathlib import Path, PurePosixPath
import re
import sys
from typing import Any

import yaml


class ConfigError(ValueError):
    """An invalid, ambiguous or unsupported configuration."""


SCHEMA_VERSION = 1
TARGETS = ("windows-x64", "linux-x64", "macos", "android", "ios", "web")
HOSTS = ("linux", "windows", "macos")
LOCAL_KEYS = frozenset({
    "modes.review_mode", "modes.automation", "modes.automation_always_ask",
    "team.size", "testing.strict.logic", "testing.strict.integration",
    "testing.strict.visual", "testing.strict.ui", "testing.strict.config",
    "performance.enforce", "features.session_state", "features.token_budget_warn_at",
    "assets.codeverse.python", "assets.codeverse.checkout",
})
DEFAULTS = {
    "modes.automation": "collaborative", "modes.rigor": "minimal",
    "performance.enforce": "warn",
    "modes.automation_always_ask": ["scope_changes", "file_deletions", "schema_changes"],
}
RIGOR_KEYS = (
    "modes.workflow", "docs.density", "qa.level", "modes.story_granularity",
    "modes.review_mode", "team.size",
)
RIGOR = {
    "minimal": dict(zip(RIGOR_KEYS, ("minimal", "terse", "minimal", "coarse", "solo", "individual"))),
    "standard": dict(zip(RIGOR_KEYS, ("standard", "balanced", "standard", "balanced", "lean", "individual"))),
    "full": dict(zip(RIGOR_KEYS, ("full", "thorough", "full", "fine", "full", "studio"))),
}
ENUMS = {
    "modes.rigor": ("minimal", "standard", "full"),
    "modes.review_mode": ("full", "lean", "solo"),
    "modes.workflow": ("minimal", "standard", "full"),
    "modes.automation": ("collaborative", "guided", "autonomous"),
    "modes.story_granularity": ("coarse", "balanced", "fine"),
    "docs.density": ("terse", "balanced", "thorough"),
    "qa.level": ("minimal", "standard", "full"),
    "team.size": ("individual", "small", "studio"),
    "performance.enforce": ("warn", "block", "off"),
    "platform.cert_tier": ("none", "itch", "steam", "console"),
    "platform.primary_test_target": TARGETS,
    "platform.gamepad_support": ("Full", "Partial", "None"),
    "platform.touch_support": ("Full", "Partial", "None"),
    "accessibility.target": ("none", "standard", "aaa"),
    "engine.name": ("Godot", "Unity", "Unreal", "ThreeNative"),
    "engine.language": ("GDScript", "C#", "C++", "Blueprint", "TypeScript"),
    "project.kind": ("game", "tool", "engine", "mod", "library"),
    "project.stage": ("Concept", "Systems Design", "Technical Setup", "Pre-Production", "Production", "Polish", "Release"),
    "features.session_state": ("on", "off"),
}
BOOLEAN_KEYS = frozenset({
    "testing.strict.logic", "testing.strict.integration", "testing.strict.visual",
    "testing.strict.ui", "testing.strict.config", "platform.multiplayer",
    "platform.online", "workflow_overrides.edge_cases", "workflow_overrides.tuning_knobs",
    "workflow_overrides.art_bible_strict", "strict_gate_checks", "assets.enabled",
})
STRING_KEYS = frozenset({
    "framework.version", "framework.last_upgraded", "project.name", "project.version",
    "framework.plugin.name", "framework.plugin.display_name", "framework.plugin.description",
    "framework.plugin.author", "framework.plugin.repository", "framework.plugin.license",
    "project.genre", "engine.version", "engine.path", "engine.rendering", "engine.physics",
    "specialists.code", "specialists.shader", "specialists.ui", "specialists.primary",
    "specialists.routing_notes", "naming.classes", "naming.variables", "naming.constants",
    "naming.signals", "naming.files", "naming.scenes", "platform.primary_input",
    "platform.notes", "testing.framework", "testing.report", "cadence.sprint_length",
    "cadence.milestone_length", "assets.codeverse.python", "assets.codeverse.checkout",
    "assets.codeverse.revision",
})
PLUGIN_FIELDS = {"name", "display_name", "description", "author", "repository", "license"}
LIST_KEYS = frozenset({
    "platform.targets", "platform.input_methods", "engine.secondary_languages",
    "specialists.additional", "modes.automation_always_ask", "assets.allowed_licenses",
})
NUMBER_RANGES = {
    "assets.timeout_seconds": (1, 3600),
    "qa.coverage_minimum": (0, 100), "performance.target_framerate": (1, None),
    "performance.frame_budget_ms": (0, None), "performance.draw_call_limit": (0, None),
    "performance.memory_ceiling_mb": (0, None), "features.token_budget_warn_at": (0, 1),
}
INTEGER_KEYS = frozenset({"qa.coverage_minimum", "performance.target_framerate", "performance.draw_call_limit", "assets.timeout_seconds"})


class StrictLoader(yaml.SafeLoader):
    """Safe YAML with explicit booleans, unique string keys and no aliases."""

    def compose_node(self, parent: Any, index: Any) -> Any:
        if self.check_event(yaml.AliasEvent):
            event = self.peek_event()
            raise ConfigError(f"YAML aliases are unsupported (line {event.start_mark.line + 1})")
        return super().compose_node(parent, index)

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict:
        if not isinstance(node, yaml.MappingNode):
            raise ConfigError("Expected a YAML mapping")
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or not key or key == "<<":
                raise ConfigError(f"Mapping keys must be nonempty strings (line {key_node.start_mark.line + 1})")
            if key in result:
                raise ConfigError(f"Duplicate key {key!r} (line {key_node.start_mark.line + 1})")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


# SafeLoader is YAML 1.1: remove its surprising on/off and date coercions.
# Copy the table so importing this module cannot change another YAML reader.
StrictLoader.yaml_implicit_resolvers = {
    char: [(tag, regex) for tag, regex in entries
           if tag not in ("tag:yaml.org,2002:bool", "tag:yaml.org,2002:timestamp")]
    for char, entries in yaml.SafeLoader.yaml_implicit_resolvers.items()
}
StrictLoader.add_implicit_resolver(
    "tag:yaml.org,2002:bool", re.compile(r"^(?:true|false)$"), list("tf")
)


def load_config(path: str | Path) -> dict:
    """Parse one UTF-8 YAML mapping; never infer a schema or repair input."""
    path = Path(path)
    try:
        content = path.read_text(encoding="utf-8-sig")
        data = yaml.load(content, Loader=StrictLoader)
    except (OSError, UnicodeError, yaml.YAMLError, ConfigError, RecursionError) as exc:
        # RecursionError: deeply nested input exhausts the composer's stack.
        raise ConfigError(f"{path}: {exc}") from exc
    if not isinstance(data, dict) or not data:
        raise ConfigError(f"{path}: expected a nonempty YAML mapping")
    return data


def get_path(data: dict, path: str, default: Any = None) -> Any:
    """Read a dotted mapping path without confusing null with a parent map."""
    current: Any = data
    for key in path.split("."):
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current


def framework_version(data: dict) -> str:
    """Return the version from validated committed configuration for distribution."""
    version = get_path(data, "framework.version")
    if version is None:
        raise ConfigError("framework.version: required for framework distribution")
    return version


def _set_path(data: dict, path: str, value: Any) -> None:
    parts = path.split(".")
    current = data
    for key in parts[:-1]:
        current = current.setdefault(key, {})
    current[parts[-1]] = copy.deepcopy(value)


def _string(value: Any, path: str) -> None:
    if not isinstance(value, str) or not value.strip() or any(ord(c) < 32 for c in value):
        raise ConfigError(f"{path}: expected a nonempty single-line string")


def _strings(value: Any, path: str) -> None:
    if not isinstance(value, list):
        raise ConfigError(f"{path}: expected a list of strings")
    for item in value:
        _string(item, path)
    if len(set(value)) != len(value):
        raise ConfigError(f"{path}: duplicate list entries are unsupported")


def _relative_path(value: Any, path: str, prefix: tuple[str, ...] = ()) -> None:
    _string(value, path)
    parts = value.split("/")
    if "\\" in value or ":" in value or PurePosixPath(value).is_absolute() or any(p in ("", ".", "..") for p in parts):
        raise ConfigError(f"{path}: expected a safe relative path using / separators")
    if prefix and (tuple(parts[:len(prefix)]) != prefix or len(parts) <= len(prefix)):
        raise ConfigError(f"{path}: must be under {'/'.join(prefix)}/")


def _validate_value(path: str, value: Any) -> None:
    if path in ENUMS:
        if not isinstance(value, str) or value not in ENUMS[path]:
            raise ConfigError(f"{path}: expected one of {', '.join(ENUMS[path])}")
    elif path in BOOLEAN_KEYS:
        if type(value) is not bool:
            raise ConfigError(f"{path}: expected true or false")
    elif path in STRING_KEYS:
        _string(value, path)
        if path == "assets.codeverse.revision" and not re.fullmatch(r"[0-9a-f]{40}", value):
            raise ConfigError("assets.codeverse.revision: expected the reviewed full lowercase Git commit SHA")
        if path == "testing.report":
            _relative_path(value, path)
            if not value.endswith(".xml"):
                raise ConfigError("testing.report: expected a relative JUnit XML path or glob ending .xml")
        elif path == "framework.version" and not re.fullmatch(r"\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.-]+)?", value):
            raise ConfigError("framework.version: expected a semantic version string")
        elif path == "framework.last_upgraded" and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ConfigError("framework.last_upgraded: expected YYYY-MM-DD")
    elif path in LIST_KEYS:
        _strings(value, path)
        if path == "assets.allowed_licenses" and any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+-]*", item) for item in value):
            raise ConfigError("assets.allowed_licenses: expected explicit license identifiers")
        if path == "platform.targets" and any(item not in TARGETS for item in value):
            raise ConfigError(f"platform.targets: supported target IDs are {', '.join(TARGETS)}")
        if path == "engine.secondary_languages" and any(item not in ENUMS["engine.language"] for item in value):
            raise ConfigError("engine.secondary_languages: unsupported language")
    elif path in NUMBER_RANGES:
        low, high = NUMBER_RANGES[path]
        # isfinite only for floats: an int is always finite, and isfinite on a
        # 400-digit int raises OverflowError instead of a ConfigError.
        if type(value) not in (int, float) or (type(value) is float and not math.isfinite(value)) \
                or value < low or (high is not None and value > high):
            raise ConfigError(f"{path}: expected a finite number from {low} to {high if high is not None else 'unbounded'}")
        if path in INTEGER_KEYS and type(value) is not int:
            raise ConfigError(f"{path}: expected an integer")
    else:
        raise ConfigError(f"Unknown configuration key: {path}")


_LEAVES = set(ENUMS) | BOOLEAN_KEYS | STRING_KEYS | LIST_KEYS | set(NUMBER_RANGES)
_MAPPINGS = {
    ".".join(path.split(".")[:i])
    for path in _LEAVES
    for i in range(1, len(path.split(".")))
} | {"commands", "workflow_overrides", "workflow_overrides.system_overrides", "build", "build.targets"}


def _walk_schema(data: Any, prefix: str = "") -> None:
    if not isinstance(data, dict):
        raise ConfigError(f"{prefix or 'project'}: expected a mapping")
    for key, value in data.items():
        if not isinstance(key, str) or "." in key:
            raise ConfigError(f"{prefix or 'project'}: keys must be strings without dots")
        path = f"{prefix}.{key}" if prefix else key
        if path == "schema_version":
            if type(value) is not int or value != SCHEMA_VERSION:
                raise ConfigError(f"schema_version: expected {SCHEMA_VERSION}; automatic migration is not supported")
        elif path in _LEAVES:
            _validate_value(path, value)
        elif path == "commands":
            if not isinstance(value, dict):
                raise ConfigError("commands: expected a mapping")
            for command, spec in value.items():
                if command not in ("run", "test", "smoke"):
                    raise ConfigError(f"commands.{command}: unsupported command; target builds belong in build.targets")
                if isinstance(spec, dict):
                    if not spec or any(host not in (*HOSTS, "default") for host in spec):
                        raise ConfigError(f"commands.{command}: expected a nonempty host map ({', '.join(HOSTS)}, default)")
                    for host, text in spec.items():
                        _string(text, f"commands.{command}.{host}")
                else:
                    _string(spec, f"commands.{command}")
        elif path == "workflow_overrides.system_overrides":
            if not isinstance(value, dict):
                raise ConfigError(f"{path}: expected a mapping")
            for system, tier in value.items():
                if not isinstance(system, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", system) or not isinstance(tier, str) or tier not in RIGOR:
                    raise ConfigError(f"{path}.{system}: expected a named system and minimal, standard or full")
        elif path == "build.targets":
            if not isinstance(value, dict):
                raise ConfigError("build.targets: expected a mapping")
            for target, profile in value.items():
                if target not in TARGETS:
                    raise ConfigError(f"build.targets: unsupported target {target!r}")
                if not isinstance(profile, dict) or not profile:
                    raise ConfigError(f"build.targets.{target}: expected a nonempty profile mapping")
                if set(profile) - {"preset", "command", "artifact"}:
                    raise ConfigError(f"build.targets.{target}: allowed keys are preset, command, artifact")
                if "artifact" not in profile:
                    raise ConfigError(f"build.targets.{target}.artifact: required")
                _relative_path(profile["artifact"], f"build.targets.{target}.artifact", ("build", target))
                if any(c in profile["artifact"] for c in "*?[]"):
                    raise ConfigError(f"build.targets.{target}.artifact: must name one artifact, not a glob")
                if ("preset" in profile) == ("command" in profile):
                    raise ConfigError(f"build.targets.{target}: configure exactly one of preset or command")
                if "preset" in profile:
                    _string(profile["preset"], f"build.targets.{target}.preset")
                if "command" in profile:
                    argv = profile["command"]
                    if not isinstance(argv, list) or not argv:
                        raise ConfigError(f"build.targets.{target}.command: expected a nonempty argv list")
                    for arg in argv:
                        if not isinstance(arg, str) or "\x00" in arg or "\n" in arg or "\r" in arg:
                            raise ConfigError(f"build.targets.{target}.command: arguments must be single-line strings")
                    _string(argv[0], f"build.targets.{target}.command executable")
        elif path in _MAPPINGS:
            _walk_schema(value, path)
        else:
            raise ConfigError(f"Unknown configuration key: {path}")


def validate_project(data: dict, require_game: bool = False) -> None:
    """Validate committed schema and its cross-field constraints.

    An unconfigured framework template is valid. ``require_game`` additionally
    requires a pinned engine, selected targets and a profile for every target.
    Actual export presets, toolchains and artifacts are verified by the builder.
    """
    if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
        raise ConfigError(f"schema_version: required integer {SCHEMA_VERSION}")
    _walk_schema(data)
    plugin = get_path(data, "framework.plugin")
    if plugin is not None:
        missing = PLUGIN_FIELDS - plugin.keys()
        if missing:
            raise ConfigError(f"framework.plugin: missing {', '.join(sorted(missing))}")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", plugin["name"]) or len(plugin["name"]) > 64:
            raise ConfigError("framework.plugin.name: expected a lowercase slug of at most 64 characters")
        for field in ("display_name", "description", "author"):
            maximum = 80 if field == "author" else 30
            if len(plugin[field]) > maximum:
                raise ConfigError(f"framework.plugin.{field}: limit is {maximum} characters")
        if not plugin["repository"].startswith("https://"):
            raise ConfigError("framework.plugin.repository: expected an HTTPS URL")
    if get_path(data, "assets.enabled", False):
        if not get_path(data, "assets.codeverse.revision"):
            raise ConfigError("assets.codeverse.revision: pin a reviewed commit before enabling generation")
        if not get_path(data, "assets.allowed_licenses"):
            raise ConfigError("assets.allowed_licenses: approve explicit asset license identifiers")
    targets = get_path(data, "platform.targets", [])
    primary = get_path(data, "platform.primary_test_target")
    profiles = get_path(data, "build.targets", {})
    engine = get_path(data, "engine.name")
    if engine == "ThreeNative":
        if any(target != "web" for target in targets):
            raise ConfigError("Only web has a verified ThreeNative build adapter")
        if get_path(data, "engine.secondary_languages", []) or get_path(data, "engine.path"):
            raise ConfigError("ThreeNative uses TypeScript and the project-local npm runtime")
        if get_path(data, "engine.rendering", "WebGPU") != "WebGPU":
            raise ConfigError("ThreeNative requires WebGPU")
        version = get_path(data, "engine.version")
        if version and not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
            raise ConfigError("ThreeNative requires an exact stable engine.version")
    elif "web" in targets:
        raise ConfigError("The web adapter requires ThreeNative")
    if primary is not None and primary not in targets:
        raise ConfigError("platform.primary_test_target: must be a member of platform.targets")
    for target, profile in profiles.items():
        if target not in targets:
            raise ConfigError(f"build.targets.{target}: target is not selected in platform.targets")
        if engine is None:
            raise ConfigError("engine.name: required when build profiles exist")
        if engine == "Godot" and "preset" not in profile:
            raise ConfigError(f"build.targets.{target}: Godot requires an export preset")
        if engine in ("Unity", "Unreal", "ThreeNative") and "command" not in profile:
            raise ConfigError(f"build.targets.{target}: {engine} requires an explicit command argv list")
    language = get_path(data, "engine.language")
    allowed_languages = {"Godot": {"GDScript", "C#", "C++"}, "Unity": {"C#"}, "Unreal": {"C++", "Blueprint"},
                         "ThreeNative": {"TypeScript"}}
    if engine and language and language not in allowed_languages[engine]:
        raise ConfigError(f"engine.language: {language!r} is not supported for {engine}")
    if require_game:
        for key in ("engine.name", "engine.version", "engine.language", "platform.primary_test_target"):
            if not get_path(data, key):
                raise ConfigError(f"{key}: required for a game build; run /setup-engine")
        version = get_path(data, "engine.version")
        if not re.fullmatch(r"\d+\.\d+\.\d+(?:[A-Za-z0-9.+_-]*)", version):
            raise ConfigError("engine.version: a game build requires an exact major.minor.patch version, including editor suffix when applicable")
        if not targets:
            raise ConfigError("platform.targets: select at least one target")
        missing = set(targets) - set(profiles)
        if missing:
            raise ConfigError(f"build.targets: missing configured profiles for {', '.join(sorted(missing))}")


def _leaves(data: dict, prefix: str = "") -> list[tuple[str, Any]]:
    result = []
    for key, value in data.items():
        path = f"{prefix}.{key}" if prefix else key
        if isinstance(value, dict):
            result.extend(_leaves(value, path))
        else:
            result.append((path, value))
    return result


def validate_local(data: dict) -> None:
    """Reject out-of-scope overrides instead of accepting and ignoring them."""
    _walk_schema(data)
    for path, _ in _leaves(data):
        if path not in LOCAL_KEYS and path not in ("schema_version", "framework.version", "framework.last_upgraded"):
            raise ConfigError(f"project.local.yaml: {path} is not locally overridable; move it to project.yaml")
    # An empty locked block must not evade the leaf whitelist.
    allowed_prefixes = {".".join(key.split(".")[:i]) for key in LOCAL_KEYS for i in range(1, len(key.split(".")))}
    def visit(node: dict, prefix: str = "") -> None:
        for key, value in node.items():
            path = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                if path not in allowed_prefixes and path != "framework":
                    raise ConfigError(f"project.local.yaml: {path} is not locally overridable")
                visit(value, path)
    visit(data)


def _load_sources(root: str | Path, ci: bool = False) -> tuple[dict, dict]:
    root = Path(root)
    base = load_config(root / "project.yaml")
    validate_project(base)
    local = {}
    if not ci and (root / "project.local.yaml").exists():
        local = load_config(root / "project.local.yaml")
        validate_local(local)
    return base, local


def load_project(root: str | Path, *, ci: bool = False, require_game: bool = False) -> dict:
    """Return validated explicit configuration; derived defaults are not stored."""
    base, local = _load_sources(root, ci)
    result = copy.deepcopy(base)
    for path, value in _leaves(local):
        if path in LOCAL_KEYS:
            _set_path(result, path, value)
    validate_project(result, require_game=require_game)
    return result


def _resolve(base: dict, local: dict, path: str) -> tuple[Any, str]:
    if path in LOCAL_KEYS and get_path(local, path) is not None:
        return get_path(local, path), "project.local.yaml"
    value = get_path(base, path)
    if value is not None:
        return value, "project.yaml"
    if path in RIGOR_KEYS:
        rigor = get_path(base, "modes.rigor", DEFAULTS["modes.rigor"])
        return RIGOR[rigor][path], f"rigor:{rigor}"
    if path in DEFAULTS:
        return copy.deepcopy(DEFAULTS[path]), "default"
    return None, "unset"


def resolve_setting(root: str | Path, path: str, *, ci: bool = False) -> tuple[Any, str]:
    """Resolve one setting with its provenance and rigor-derived defaults."""
    return _resolve(*_load_sources(root, ci), path)


def inspect_settings(root: str | Path, *, ci: bool = False) -> list[dict]:
    """Batch the settings view, including derived values and typed overrides."""
    base, local = _load_sources(root, ci)
    paths = list(dict.fromkeys([
        *(path for path, _ in _leaves(base)),
        *(path for path, _ in _leaves(local) if path in LOCAL_KEYS),
        "modes.rigor", *RIGOR_KEYS, *DEFAULTS,
    ]))
    result = []
    for path in paths:
        value, source = _resolve(base, local, path)
        result.append({
            "path": path, "value": value, "source": source,
            "project_value": get_path(base, path),
            "local_value": get_path(local, path) if path in LOCAL_KEYS else None,
            "locally_overridable": path in LOCAL_KEYS,
        })
    return result


def resolve_code_root(root: str | Path, *, ci: bool = False) -> tuple[str | None, str]:
    """Use the committed engine, then exact-case unambiguous directory evidence."""
    base, _ = _load_sources(root, ci)
    engine = get_path(base, "engine.name")
    if engine:
        return {"Godot": "src", "Unity": "Assets", "Unreal": "Source", "ThreeNative": "src"}[engine], "engine.name"
    candidates = [path.name for path in Path(root).iterdir() if path.is_dir() and path.name in ("src", "Assets", "Source")]
    return (candidates[0], "detected") if len(candidates) == 1 else (None, "unset")


def resolve_command(data: dict, command: str, host: str | None = None) -> str | None:
    """Choose a configured command for a host without treating it as a target."""
    host = host or ("windows" if sys.platform == "win32" else "macos" if sys.platform == "darwin" else "linux")
    value = get_path(data, f"commands.{command}")
    return value.get(host, value.get("default")) if isinstance(value, dict) else value


def _text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value).lower()
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return str(value)


def _config_block(root: Path, keys: str | None, system: str | None, ci: bool) -> None:
    # The skill bootstrap stays renderable on failure, but never reports usable
    # defaults for a broken file. Mutations/builds must stop at CONFIG ERROR.
    try:
        base, local = _load_sources(root, ci)
    except ConfigError as exc:
        print(f"CONFIG ERROR: {exc}\nConfiguration is invalid. Stop configuration-dependent writes and builds; repair project.yaml first.")
        return
    labels = {
        "rigor": "modes.rigor", "review_mode": "modes.review_mode",
        "automation": "modes.automation", "workflow": "modes.workflow",
        "docs.density": "docs.density", "story_granularity": "modes.story_granularity",
        "qa.level": "qa.level", "team.size": "team.size", "project.stage": "project.stage",
        "automation_always_ask": "modes.automation_always_ask", "performance.enforce": "performance.enforce",
        "platform.cert_tier": "platform.cert_tier", "platform.targets": "platform.targets",
        "platform.primary_test_target": "platform.primary_test_target",
    }
    wanted = keys.split(",") if keys else [*labels, "engine", "testing.strict", "system_overrides"]
    if len(wanted) > 2:
        print("=== Gamestudio Config (local -> project.yaml -> rigor -> default; use as-is) ===")
    for label in wanted:
        if label == "engine":
            name = get_path(base, "engine.name")
            print(f"engine: {name or 'unset'} {_text(get_path(base, 'engine.version'))} (project.yaml; /setup-engine configures it)")
        elif label == "testing.strict":
            settings = [_resolve(base, local, f"testing.strict.{kind}") for kind in ("logic", "integration", "visual", "ui", "config")]
            print("testing.strict: " + " ".join(f"{kind}={_text(value) if value is not None else 'unset'}" for kind, (value, _) in zip(("logic", "integration", "visual", "ui", "config"), settings)))
        elif label == "system_overrides":
            print(f"system_overrides: {_text(get_path(base, 'workflow_overrides.system_overrides')) or 'none'}")
        else:
            path = labels.get(label, "platform.cert_tier" if label == "cert_tier" else label)
            value, source = _resolve(base, local, path)
            print(f"{label}: {_text(value) if value is not None else 'unset'} ({source})")
    if system:
        tier = get_path(base, f"workflow_overrides.system_overrides.{system}")
        value, source = (tier, "system_overrides") if tier else _resolve(base, local, "modes.workflow")
        print(f"workflow[{system}]: {value} ({source})")
    if len(wanted) > 2:
        print("=== end ===")


def main(argv: list[str] | None = None) -> int:
    """Internal read-only command surface used by the Bash compatibility API."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--ci", action="store_true")
    parser.add_argument("operation", choices=("get", "array", "children", "effective", "effective-array", "resolve", "inspect", "code-root", "validate", "validate-local", "validate-value", "local-key", "default", "command", "constants", "block", "always-ask"))
    parser.add_argument("args", nargs="*")
    parser.add_argument("--keys")
    # Intermixed: the documented `block --keys a,b <system>` puts the positional
    # after the option, which plain parse_args rejects as unrecognized.
    options = parser.parse_intermixed_args(argv)
    op, args, root, ci = options.operation, options.args, options.root, options.ci
    try:
        if op == "block":
            _config_block(root, options.keys, args[0] if args else None, ci)
        elif op in ("get", "array", "children"):
            file, path = args
            data = load_config(file)
            if Path(file).name == "project.yaml":
                validate_project(data)
            elif Path(file).name == "project.local.yaml":
                validate_local(data)
            value = get_path(data, path)
            if op == "get":
                if value is not None and not isinstance(value, (list, dict)):
                    print(_text(value), end="")
            elif op == "array" and isinstance(value, list):
                print("\n".join(_text(item) for item in value), end="")
            elif op == "children" and isinstance(value, dict):
                print("\n".join(value), end="")
        elif op in ("effective", "effective-array"):
            data = load_project(root, ci=ci)
            value = get_path(data, args[0])
            if op == "effective-array":
                if isinstance(value, list):
                    print("\n".join(_text(item) for item in value), end="")
            elif not isinstance(value, (list, dict)):
                print(_text(value), end="")
        elif op == "resolve":
            value, source = resolve_setting(root, args[0], ci=ci)
            print(f"{_text(value)}\t{source}", end="")
        elif op == "inspect":
            print(json.dumps(inspect_settings(root, ci=ci), ensure_ascii=False, indent=2))
        elif op == "code-root":
            value, source = resolve_code_root(root, ci=ci)
            print(f"{_text(value)}\t{source}", end="")
        elif op == "validate":
            file = Path(args[0])
            data = load_config(file)
            validate_local(data) if file.name == "project.local.yaml" else validate_project(data)
        elif op == "validate-local":
            validate_local(load_config(args[0]))
        elif op == "validate-value":
            path, raw = args
            value = yaml.load(raw, Loader=StrictLoader)
            _walk_schema(_single_value(path, value))
        elif op == "local-key":
            return 0 if args[0] in LOCAL_KEYS else 1
        elif op == "always-ask":
            value, _ = resolve_setting(root, "modes.automation_always_ask", ci=ci)
            return 0 if args[0] in value else 1
        elif op == "default":
            print(_text(DEFAULTS.get(args[0])), end="")
        elif op == "command":
            print(resolve_command(load_project(root, ci=ci), args[0], args[1] if len(args) > 1 else None) or "", end="")
        elif op == "constants":
            table = args[0]
            if table == "local":
                print("\n".join(sorted(LOCAL_KEYS)))
            elif table == "defaults":
                print("\n".join(f"{key}::{_text(value)}" for key, value in DEFAULTS.items() if not isinstance(value, list)))
            elif table == "enums":
                print("\n".join(f"{key}::{'|'.join(value)}" for key, value in ENUMS.items()))
            elif table == "rigor":
                print("\n".join(f"{level}::" + ",".join(f"{key}={value}" for key, value in row.items()) for level, row in RIGOR.items()))
            else:
                raise ConfigError(f"Unknown constants table: {table}")
        return 0
    except (ConfigError, yaml.YAMLError, ValueError) as exc:
        print(f"CONFIG ERROR: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001 - exit status is the contract
        # An uncaught crash exits 1, which always-ask and local-key read as a
        # definite "no": invalid input must never reduce an approval requirement.
        print(f"CONFIG ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


def _single_value(path: str, value: Any) -> dict:
    data: dict = {}
    _set_path(data, path, value)
    return data


if __name__ == "__main__":
    raise SystemExit(main())
