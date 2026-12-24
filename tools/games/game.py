"""Deterministic game validation, unsigned builds, tests and evidence checks.

Engine projects own compilation. This module validates their declared inputs,
runs their real commands and checks results; it never performs AI planning.
"""

from __future__ import annotations

from .process import run_command as _run
from .assets import check_staged
from . import threenative

from datetime import datetime, timezone
import gzip
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import platform
import plistlib
import re
import shutil
import stat
import struct
import subprocess
import tarfile
import tempfile
import xml.etree.ElementTree as ET
import zipfile

from .common import (EXCLUDED_PARTS, EXCLUDED_ROOTS, atomic_json, generated_dir, is_private, output_lock,
                     revision, safe_path, sha256, source_digest)
from .config import ConfigError, get_path, load_project, resolve_command

GODOT_PLATFORMS = {
    "windows-x64": {"Windows Desktop"}, "linux-x64": {"Linux", "Linux/X11"},
    "macos": {"macOS"}, "android": {"Android"}, "ios": {"iOS"},
}
NATIVE_HOST = {"windows-x64": "windows", "linux-x64": "linux", "macos": "macos", "ios": "macos"}
MACHO = {b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa\xcf", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xce", b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca", b"\xca\xfe\xba\xbf"}
ENGINE_ERRORS = re.compile(r"(?m)^(?:SCRIPT ERROR:|ERROR:|Parse Error:)")
# Release export template the Godot editor needs per target (export_templates/<build>/).
GODOT_TEMPLATES = {"linux-x64": "linux_release.x86_64", "windows-x64": "windows_release_x86_64.exe",
                   "macos": "macos.zip", "android": "android_release.apk", "ios": "ios.zip"}


def host_name() -> str:
    return {"Linux": "linux", "Darwin": "macos", "Windows": "windows"}.get(platform.system(), "unsupported")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class GodotConfig:
    """Sections of a Godot ConfigFile (project.godot, export_presets.cfg) as raw value text."""

    def __init__(self, sections: dict[str, dict[str, str]]):
        self._sections = sections

    def sections(self) -> list[str]:
        return list(self._sections)

    def has_section(self, name: str) -> bool:
        return name in self._sections

    def __getitem__(self, name: str) -> dict[str, str]:
        return self._sections[name]


def _open_brackets(text: str, depth: int, quoted: bool) -> tuple[int, bool]:
    escaped = False
    for char in text:
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char in "[{(":
            depth += 1
        elif char in "]})":
            depth -= 1
    return depth, quoted


def _cfg(path: Path) -> GodotConfig:
    """Parse Godot's ConfigFile format, not INI.

    A value continues onto later lines while a bracket or string is open: an
    [input] action is a multi-line dictionary whose inner lines are not
    key=value pairs, which configparser rejected for every real input map.
    """
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        raise ConfigError(f"Cannot read {path.name}: {error}") from error
    # project.godot has config_version before its first named section.
    sections: dict[str, dict[str, str]] = {"__root__": {}}
    current = sections["__root__"]
    key, parts, depth, quoted = None, [], 0, False
    for number, line in enumerate(lines, 1):
        if key is not None:
            parts.append(line)
            depth, quoted = _open_brackets(line, depth, quoted)
            if depth <= 0 and not quoted:
                current[key], key = "\n".join(parts).strip(), None
            continue
        text = line.strip()
        if not text or text[0] in ";#":
            continue
        if text.startswith("[") and text.endswith("]"):
            name = text[1:-1].strip()
            if not name or name in sections:
                raise ConfigError(f"Cannot read {path.name}: empty or duplicate section [{name}] at line {number}")
            current = sections[name] = {}
            continue
        name, separator, value = text.partition("=")
        name = name.strip()
        if not separator or not name:
            raise ConfigError(f"Cannot read {path.name}: line {number} is not key=value")
        if name in current:
            raise ConfigError(f"Cannot read {path.name}: duplicate key {name!r} at line {number}")
        depth, quoted = _open_brackets(value, 0, False)
        if depth > 0 or quoted:
            key, parts = name, [value]
        else:
            current[name] = value.strip()
    if key is not None:
        raise ConfigError(f"Cannot read {path.name}: the value of {key!r} is never closed")
    return GodotConfig(sections)


def _value(section: dict[str, str], key: str, default=None):
    raw = section.get(key)
    if raw is None:
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def godot_presets(root: Path, data: dict) -> dict[str, dict]:
    parser = _cfg(safe_path(root, "export_presets.cfg"))
    by_name = {}
    for name in parser.sections():
        if not re.fullmatch(r"preset\.\d+", name):
            continue
        section = parser[name]
        preset = _value(section, "name")
        if not isinstance(preset, str) or not preset or preset in by_name:
            raise ConfigError("Every export preset must have a unique nonempty name")
        by_name[preset] = (section, parser[name + ".options"] if parser.has_section(name + ".options") else {})
    resolved = {}
    for target in get_path(data, "platform.targets"):
        profile = get_path(data, f"build.targets.{target}")
        name = profile["preset"]
        if name not in by_name:
            raise ConfigError(f"{target}: configured preset {name!r} is absent from export_presets.cfg")
        section, options = by_name[name]
        actual = _value(section, "platform")
        if actual not in GODOT_PLATFORMS[target]:
            raise ConfigError(f"{target}: preset {name!r} exports {actual!r}, not this target")
        read = lambda key, default=None: _value(options, key, default) if options else default
        if target in ("windows-x64", "linux-x64") and read("binary_format/architecture") != "x86_64":
            raise ConfigError(f"{target}: preset must explicitly select binary_format/architecture=\"x86_64\"")
        if target == "windows-x64" and read("codesign/enable", False) is not False:
            raise ConfigError("Candidate Windows builds require codesign/enable=false")
        if target == "macos" and (read("codesign/codesign") != 0 or read("notarization/notarization", 0) != 0):
            raise ConfigError("Candidate macOS builds require codesign/codesign=0 and notarization/notarization=0")
        if target == "android":
            if read("package/signed") is not False:
                raise ConfigError("Candidate Android builds require package/signed=false; signing is a separate release step")
            package = read("package/unique_name", "")
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+", package):
                raise ConfigError("Android preset requires an explicit valid package/unique_name (no placeholders)")
            if read("architectures/arm64-v8a") is not True:
                raise ConfigError("Android preset must explicitly enable architectures/arm64-v8a")
        if target == "ios":
            if read("application/export_project_only") is not True:
                raise ConfigError("iOS candidate preset requires application/export_project_only=true")
            if not re.fullmatch(r"[A-Za-z0-9]{10}", read("application/app_store_team_id", "")):
                raise ConfigError("iOS requires the approved 10-character application/app_store_team_id")
            if not re.fullmatch(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", read("application/bundle_identifier", "")):
                raise ConfigError("iOS requires an explicit application/bundle_identifier")
            if Path(profile["artifact"]).suffix != ".xcodeproj":
                raise ConfigError("Godot iOS artifact must name the generated .xcodeproj directory; it is not an IPA")
        suffix = Path(profile["artifact"]).suffix
        required = {"windows-x64": {".exe"}, "macos": {".app", ".zip"}, "android": {".apk"}}
        if target in required and suffix not in required[target]:
            raise ConfigError(f"{target}: artifact extension must be one of {sorted(required[target])}")
        if read("encrypt_pck", False) or _value(section, "encrypt_pck", False):
            raise ConfigError("Encrypted exports require a separate reviewed release procedure")
        resolved[target] = {"name": name, "platform": actual, "embed_pck": read("binary_format/embed_pck", False),
                            "custom_template": read("custom_template/release", "") or "",
                            "gradle_build": read("gradle_build/use_gradle_build", False) is True}
    return resolved


def _scene_for_uid(root: Path, uid: str) -> str | None:
    """Godot 4.4+ saves run/main_scene as uid://; find the .tscn whose header declares it."""
    for path in sorted(root.rglob("*.tscn"), key=Path.as_posix):
        relative = path.relative_to(root)
        if set(relative.parts) & EXCLUDED_PARTS or relative.parts[0] in EXCLUDED_ROOTS:
            continue
        try:
            with path.open(encoding="utf-8", errors="replace") as stream:
                header = stream.readline()
        except OSError:
            continue
        match = re.match(r'\[gd_scene\b[^\]]*\buid="([^"]+)"', header)
        if match and match.group(1) == uid:
            return "res://" + relative.as_posix()
    return None


def validate_game(root: Path, *, ci: bool = False) -> dict:
    """Check committed project/profile existence; no installed engine is required."""
    data = load_project(root, ci=ci, require_game=True)
    engine = get_path(data, "engine.name")
    if not safe_path(root, "LICENSE").is_file():
        raise ConfigError("A game distribution must retain LICENSE and separately track asset rights")
    if engine == "Godot":
        project = _cfg(safe_path(root, "project.godot"))
        if not project.has_section("application"):
            raise ConfigError("project.godot has no application section")
        scene = _value(project["application"], "run/main_scene", "")
        if isinstance(scene, str) and scene.startswith("uid://"):
            scene = _scene_for_uid(root, scene) or scene
        if not isinstance(scene, str) or not scene.startswith("res://"):
            raise ConfigError("Set run/main_scene to an existing res:// scene (or the uid:// of a committed .tscn) for deterministic fresh-checkout validation")
        if not safe_path(root, scene.removeprefix("res://")).is_file():
            raise ConfigError("Godot main scene is missing")
        godot_presets(root, data)
    elif engine == "ThreeNative":
        threenative.validate(root, data)
    elif engine == "Unity":
        pin = safe_path(root, "ProjectSettings/ProjectVersion.txt")
        if not pin.is_file() or f"m_EditorVersion: {get_path(data, 'engine.version')}" not in pin.read_text(encoding="utf-8-sig").splitlines():
            raise ConfigError("Unity ProjectSettings/ProjectVersion.txt must match the exact engine.version")
        if not safe_path(root, "Assets").is_dir():
            raise ConfigError("Unity source belongs under Assets/")
    elif engine == "Unreal":
        if len(list(root.glob("*.uproject"))) != 1 or not safe_path(root, "Source").is_dir():
            raise ConfigError("Unreal requires one root .uproject and its Source/ tree")
    for target in get_path(data, "platform.targets"):
        profile = get_path(data, f"build.targets.{target}")
        safe_path(root, profile["artifact"], prefix=f"build/{target}")
        if "command" in profile:
            # Adapters are real repository files, not an arbitrary absent editor method.
            scripts = [arg for arg in profile["command"] if isinstance(arg, str) and arg.startswith("tools/")]
            if not scripts or not any(safe_path(root, script).is_file() for script in scripts):
                raise ConfigError(f"{engine}/{target}: command must invoke an existing committed tools/ build adapter")
    check_staged(root)
    return data


def engine_binary(data: dict) -> str:
    engine = get_path(data, "engine.name")
    candidate = os.environ.get("GODOT") if engine == "Godot" else None
    candidate = candidate or get_path(data, "engine.path") or {"Godot": "godot", "Unity": "Unity", "Unreal": "UnrealEditor-Cmd"}[engine]
    resolved = shutil.which(candidate)
    if not resolved:
        raise ConfigError(f"BLOCKED: {engine} executable not found: {candidate}; install the approved editor")
    return resolved


def engine_version(data: dict) -> tuple[str, str]:
    binary = engine_binary(data)
    flag = "--version" if get_path(data, "engine.name") == "Godot" else "-version"
    result = subprocess.run([binary, flag], capture_output=True, text=True, errors="replace", timeout=60, check=False)
    output = (result.stdout + result.stderr).strip()
    expected = get_path(data, "engine.version")
    pattern = r"(?<![0-9.])" + re.escape(expected) + r"(?=$|[^0-9A-Za-z])"
    if get_path(data, "engine.name") == "Godot" and expected.endswith(".0"):
        # Godot omits a zero patch: 4.3.0 reports itself as 4.3.stable.official.<hash>.
        pattern += r"|(?<![0-9.])" + re.escape(expected[:-2]) + r"\.[A-Za-z]"
    if result.returncode or not re.search(pattern, output):
        raise ConfigError(f"BLOCKED: installed engine did not confirm configured version {expected}; exit={result.returncode}, output={output[:300]!r}")
    return binary, output


def preflight(root: Path, data: dict, target: str | None = None) -> dict:
    if get_path(data, "engine.name") == "ThreeNative":
        binary, actual = threenative.probe(root, data)
    else:
        binary, actual = engine_version(data)
    host = host_name()
    if target:
        if target not in get_path(data, "platform.targets"):
            raise ConfigError(f"Target is not selected: {target}")
        # Exports can cross-compile desktop binaries, but CI deliberately uses
        # native runners; iOS always requires the Apple toolchain.
        if target == "ios":
            if host != "macos" or not shutil.which("xcodebuild"):
                raise ConfigError("BLOCKED: iOS requires macOS with Xcode (an Xcode project alone is not a build)")
        if target == "android":
            sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
            java = os.environ.get("JAVA_HOME")
            if not sdk or not java or not (Path(sdk) / "platform-tools" / ("adb.exe" if host == "windows" else "adb")).is_file():
                raise ConfigError("BLOCKED: Android requires ANDROID_HOME with platform-tools/adb and JAVA_HOME")
            if not (Path(java) / "bin" / ("java.exe" if host == "windows" else "java")).is_file():
                raise ConfigError("BLOCKED: JAVA_HOME does not contain a Java executable")
            if get_path(data, "engine.name") == "Godot" and host != "linux":
                raise ConfigError("BLOCKED: automated Godot Android export currently uses an isolated Linux editor configuration; run the build on a Linux machine or container")
        if get_path(data, "engine.name") == "Godot":
            _require_godot_template(root, data, target, binary, actual)
    # Preflight never opens a window, so it cannot say whether this host can
    # run the game windowed; a constant "headless-only" here read like a probe.
    return {"engine": get_path(data, "engine.name"), "engine_version": get_path(data, "engine.version"), "actual_engine_version": actual,
            "engine_binary": binary, "host": host, "architecture": platform.machine(),
            "runtime_capability": "NOT ASSESSED: preflight does not launch the game; record it from an actual windowed run"}


def godot_template_dirs(binary: str, actual: str) -> list[Path]:
    """Directories where this exact Godot build looks for its export templates."""
    match = re.match(r"(\d+(?:\.\d+)+\.[A-Za-z0-9]+)", actual)
    if not match:
        return []
    build = match.group(1) + (".mono" if ".mono." in actual + "." else "")
    host = host_name()
    if host == "macos":
        base = Path.home() / "Library/Application Support/Godot"
    elif host == "windows":
        base = Path(os.environ.get("APPDATA") or Path.home() / "AppData/Roaming") / "Godot"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "godot"
    directories = [base / "export_templates" / build]
    # Self-contained mode keeps editor data beside the binary.
    executable = Path(binary).resolve().parent
    if (executable / "._sc_").exists() or (executable / "_sc_").exists():
        directories.insert(0, executable / "editor_data/export_templates" / build)
    return directories


def _require_godot_template(root: Path, data: dict, target: str, binary: str, actual: str) -> None:
    """A missing export template is a BLOCKED toolchain, never a failed (or passing) build."""
    preset = godot_presets(root, data)[target]
    if preset["custom_template"]:
        custom = Path(preset["custom_template"]).expanduser()
        if not (custom if custom.is_absolute() else root / custom).is_file():
            raise ConfigError(f"BLOCKED: preset {preset['name']!r} names a custom export template that is missing: {preset['custom_template']}")
        return
    name = "android_source.zip" if target == "android" and preset["gradle_build"] else GODOT_TEMPLATES[target]
    directories = godot_template_dirs(binary, actual)
    if not any((directory / name).is_file() for directory in directories):
        searched = ", ".join(str(directory) for directory in directories) or "no location (unrecognized version string)"
        raise ConfigError(f"BLOCKED: Godot export templates for this build are not installed: {name} not found in {searched}. "
                          "Install them (Editor > Manage Export Templates); a missing toolchain is not a failed build")


def _ensure_run(root: Path, result: dict, *, godot: bool = False) -> None:
    if result["exit_code"] != 0:
        raise ConfigError(f"Command failed with exit {result['exit_code']}; see {result['log']}")
    if godot and ENGINE_ERRORS.search((root / result["log"]).read_text(encoding="utf-8", errors="replace")):
        raise ConfigError(f"Godot reported script/export errors despite exit 0; see {result['log']}")


def junit_counts(paths: list[Path]) -> dict:
    """Count executed test cases, not a possibly stale tests='N' headline."""
    executed = failures = skipped = 0
    if not paths:
        raise ConfigError("No JUnit XML reports matched testing.report")
    for path in paths:
        raw = path.read_bytes()
        if b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
            raise ConfigError(f"Unsupported XML declarations in {path}")
        try:
            tree = ET.fromstring(raw)
        except ET.ParseError as error:
            raise ConfigError(f"Malformed JUnit XML: {path}: {error}") from error
        if tree.tag not in ("testsuite", "testsuites"):
            raise ConfigError(f"Expected JUnit testsuite/testsuites in {path}")
        for case in tree.iter("testcase"):
            if case.find("skipped") is not None:
                skipped += 1
            else:
                executed += 1
            failures += len(case.findall("failure")) + len(case.findall("error"))
        for suite in (node for node in tree.iter() if node.tag in ("testsuite", "testsuites")):
            # Some runner-level errors have no corresponding testcase.
            try:
                counters = {key: int(suite.get(key, "0")) for key in ("tests", "failures", "errors", "skipped")}
                if any(value < 0 for value in counters.values()):
                    raise ValueError("Negative counters")
                if counters["failures"] > 0 or counters["errors"] > 0:
                    failures = max(failures, 1)
            except ValueError as error:
                raise ConfigError(f"Invalid JUnit counters in {path}") from error
    if executed <= 0:
        raise ConfigError("Zero tests executed (empty or entirely skipped suite)")
    if failures:
        raise ConfigError(f"JUnit reports contain {failures} failure/error records")
    return {"tests_executed": executed, "tests_skipped": skipped, "failures": failures}


def _record(root: Path, name: str, data: dict, info: dict, digest: str) -> dict:
    return {"schema_version": 1, "kind": name, "status": "FAIL", "recorded_at": utc_now(), "revision": revision(root), "source_digest": digest,
            "engine": info["engine"], "engine_version": info["engine_version"], "actual_engine_version": info["actual_engine_version"],
            "host": info["host"], "architecture": info["architecture"], "steps": [], "files": []}


def _import_kept_inputs(root: Path, digest: str) -> None:
    """Godot 4.4+ writes *.uid and *.import sidecars for files the editor never saw.

    Those are project source. Left untracked they changed the input identity mid
    run, which only surfaced as an unexplained "source changed" failure.
    """
    if source_digest(root) != digest:
        raise ConfigError("Godot's import step created or changed project files (typically *.uid and *.import "
                          "sidecars for scripts and assets never opened in the editor). They are project source: "
                          "commit them, then rerun so the evidence describes a stable input set.")


def game_test(root: Path, *, ci: bool = False) -> dict:
    # An unconfigured project is rejected before the lock creates build/.
    load_project(root, ci=ci, require_game=True)
    with output_lock(root):
        return _game_test(root, ci=ci)


def _game_test(root: Path, *, ci: bool = False) -> dict:
    data = validate_game(root, ci=ci)
    info = preflight(root, data)
    generated_dir(root, "build")
    record_path = safe_path(root, "build/evidence/tests.json")
    # Invalidate the previous success before any command or report handling.
    digest = source_digest(root)
    record = _record(root, "tests", data, info, digest)
    record["target"] = "headless"
    atomic_json(record_path, record)
    try:
        pattern = get_path(data, "testing.report")
        if not pattern:
            raise ConfigError("testing.report must point to the configured runner's JUnit XML output")
        # Only declared report output is removed, never tests or user documents.
        if not pattern.startswith(("reports/", "test-results/", "build/test-results/")):
            raise ConfigError("testing.report must be under reports/, test-results/, or build/test-results/")
        for old in root.glob(pattern):
            safe_path(root, old.relative_to(root).as_posix())
            if old.is_file():
                old.unlink()
        bash = shutil.which("bash")
        if not bash:
            raise ConfigError("Bash is required to execute configured test/smoke commands consistently")
        if info["engine"] == "Godot":
            result = _run(root, "import", [info["engine_binary"], "--headless", "--path", str(root), "--editor", "--import"])
            record["steps"].append(result)
            _ensure_run(root, result, godot=True)
            _import_kept_inputs(root, digest)
        for kind in ("test", "smoke"):
            command = resolve_command(data, kind, host_name())
            if not command:
                raise ConfigError(f"commands.{kind} is required for the delivery baseline")
            result = _run(root, kind, [bash, "--noprofile", "--norc", "-e", "-o", "pipefail", "-c", command])
            record["steps"].append(result)
            _ensure_run(root, result, godot=info["engine"] == "Godot")
            reports = sorted((path for path in root.glob(pattern) if path.is_file()), key=Path.as_posix)
            for report in reports:
                safe_path(root, report.relative_to(root).as_posix())
            record.update(junit_counts(reports))
        # Hash the final reports after smoke too, preventing a later command
        # from leaving an invalid report next to an earlier passing count.
        record["files"] = [{"path": p.relative_to(root).as_posix(), "sha256": sha256(p)} for p in reports]
        if source_digest(root) != digest:
            raise ConfigError("Source changed during test execution; rerun against a stable worktree")
        record["status"] = "PASS"
        print(f"PASS: {record['tests_executed']} tests executed; smoke command passed. Runtime observation remains separate.")
        return record
    except (ValueError, OSError) as error:
        record["error"] = str(error)
        raise
    finally:
        record["recorded_at"] = utc_now()
        atomic_json(record_path, record)


def _zip_members(path: Path) -> dict[str, bytes]:
    """Read bounded inspection data, not entire multi-gigabyte game payloads."""
    with zipfile.ZipFile(path) as archive:
        members = {}
        names = set()
        for entry in archive.infolist():
            parts = PurePosixPath(entry.filename).parts
            if not parts or entry.filename.startswith("/") or ".." in parts or "\\" in entry.filename or ":" in entry.filename:
                raise ConfigError("Artifact archive contains an unsafe path")
            if entry.filename in names or stat.S_ISLNK(entry.external_attr >> 16):
                raise ConfigError("Artifact archive contains duplicate paths or symlinks")
            names.add(entry.filename)
            if not entry.is_dir():
                with archive.open(entry) as stream:
                    members[entry.filename] = _inspection_bytes(entry.filename, stream, entry.file_size)
        return members


def _inspection_bytes(name: str, stream, size: int) -> bytes:
    if name.endswith("Info.plist"):
        if size > 1024 * 1024:
            raise ConfigError("App Info.plist exceeds the 1 MiB inspection bound")
        return stream.read()
    return stream.read(64)


def _app_files(path: Path) -> dict[str, bytes]:
    files = {}
    for member in path.rglob("*"):
        if member.is_file() and not member.is_symlink():
            name = member.relative_to(path.parent).as_posix()
            with member.open("rb") as stream:
                files[name] = _inspection_bytes(name, stream, member.stat().st_size)
    return files


def _validate_app(files: dict[str, bytes], *, ios: bool = False) -> None:
    suffix = ".app/Info.plist" if ios else ".app/Contents/Info.plist"
    plists = [name for name in files if name.endswith(suffix)]
    if not plists:
        raise ConfigError("App bundle is missing Info.plist")
    for name in plists:
        try:
            info = plistlib.loads(files[name])
        except (ValueError, plistlib.InvalidFileException) as error:
            raise ConfigError("App bundle has invalid Info.plist") from error
        executable = info.get("CFBundleExecutable")
        if not isinstance(executable, str) or not executable or "/" in executable:
            raise ConfigError("App Info.plist must identify its executable")
        prefix = name.rsplit("/", 1)[0] + ("/" if ios else "/MacOS/")
        if files.get(prefix + executable, b"")[:4] not in MACHO:
            raise ConfigError("App bundle is missing a Mach-O executable")


def inspect_artifact(root: Path, target: str, artifact: Path, *, engine: str, embed_pck: bool = False) -> list[dict]:
    if not artifact.exists() or (artifact.is_file() and artifact.stat().st_size == 0):
        raise ConfigError(f"No nonempty artifact was produced: {artifact.relative_to(root)}")
    paths = [artifact] if artifact.is_file() else list(artifact.rglob("*"))
    if any(path.is_symlink() for path in paths):
        raise ConfigError("Artifact contains a symlink; normalize it in the platform adapter")
    if target == "web":
        threenative.inspect_web(artifact)
    elif target == "windows-x64":
        with artifact.open("rb") as stream:
            raw = stream.read(64)
            offset = struct.unpack_from("<I", raw, 0x3C)[0] if len(raw) >= 0x40 else 0
            stream.seek(offset)
            signature = stream.read(6)
        if raw[:2] != b"MZ" or offset < 0x40 or signature != b"PE\0\0d\x86":
            raise ConfigError("Windows artifact is not an x86-64 PE executable")
    elif target == "linux-x64":
        with artifact.open("rb") as stream:
            raw = stream.read(64)
        if len(raw) < 20 or raw[:6] != b"\x7fELF\x02\x01" or raw[18:20] != b">\0":
            raise ConfigError("Linux artifact is not an x86-64 ELF executable")
        if os.name != "nt" and artifact.stat().st_mode & 0o111 == 0:
            raise ConfigError("Linux artifact lacks executable permission")
    elif target == "macos":
        files = _zip_members(artifact) if artifact.suffix == ".zip" else _app_files(artifact)
        _validate_app(files)
        if engine == "Godot" and not any(name.endswith(".pck") and data for name, data in files.items()):
            raise ConfigError("Godot app is missing its game resource pack")
    elif target == "android":
        files = _zip_members(artifact)
        libraries = [data for name, data in files.items() if name.startswith("lib/arm64-v8a/") and name.endswith(".so")]
        if not files.get("AndroidManifest.xml") or not libraries or any(data[:6] != b"\x7fELF\x02\x01" or data[18:20] != b"\xb7\0" for data in libraries):
            raise ConfigError("APK must contain AndroidManifest.xml and arm64 native libraries")
        if engine == "Godot" and not any(name.startswith("assets/") and data for name, data in files.items()):
            raise ConfigError("APK contains no game assets")
    elif target == "ios":
        if artifact.suffix == ".xcodeproj":
            if not (artifact / "project.pbxproj").is_file():
                raise ConfigError("iOS candidate is missing project.pbxproj")
            apps = list((root / "build/ios/unsigned").glob("*.app"))
            if len(apps) != 1:
                raise ConfigError("iOS export lacks one successful unsigned Xcode device build")
            _validate_app(_app_files(apps[0]), ios=True)
        else:
            _validate_app(_app_files(artifact), ios=True)
    if engine == "Godot" and target in ("windows-x64", "linux-x64") and not embed_pck:
        pack = artifact.with_suffix(".pck")
        if not pack.is_file() or pack.stat().st_size == 0:
            raise ConfigError("Godot executable is missing its companion .pck resource pack")
    elif engine == "Godot" and target in ("windows-x64", "linux-x64") and embed_pck:
        with artifact.open("rb") as stream:
            stream.seek(-4, os.SEEK_END)
            if stream.read(4) != b"GDPC":
                raise ConfigError("Godot executable is missing the embedded PCK footer")
    target_dir = root / "build" / target
    result = []
    for path in sorted(target_dir.rglob("*"), key=Path.as_posix):
        safe_path(root, path.relative_to(root).as_posix())
        if path.is_file():
            if is_private(path):
                raise ConfigError("Candidate contains signing material or environment files")
            result.append({"path": path.relative_to(root).as_posix(), "sha256": sha256(path)})
    return result


def _android_environment(root: Path, data: dict) -> dict:
    """Use Linux's documented config override; leave installed templates alone."""
    env = dict(os.environ)
    directory = safe_path(root, "build/toolchain/godot-config/godot")
    directory.mkdir(parents=True, exist_ok=True)
    major, minor = get_path(data, "engine.version").split(".")[:2]
    # Godot 4.0–4.2 share editor_settings-4.tres; 4.3+ isolate minor versions.
    settings_version = major if major == "4" and int(minor) < 3 else f"{major}.{minor}"
    settings = directory / f"editor_settings-{settings_version}.tres"
    sdk = env.get("ANDROID_HOME") or env["ANDROID_SDK_ROOT"]
    settings.write_text(
        '[gd_resource type="EditorSettings" format=3]\n\n[resource]\n'
        + "export/android/android_sdk_path = " + json.dumps(sdk) + "\n"
        + "export/android/java_sdk_path = " + json.dumps(env["JAVA_HOME"]) + "\n", encoding="utf-8",
    )
    env["XDG_CONFIG_HOME"] = str(directory.parent)
    return env


def game_build(root: Path, target: str, *, ci: bool = False) -> dict:
    load_project(root, ci=ci, require_game=True)
    with output_lock(root):
        return _game_build(root, target, ci=ci)


def _game_build(root: Path, target: str, *, ci: bool = False) -> dict:
    data = validate_game(root, ci=ci)
    info = preflight(root, data, target)
    generated_dir(root, "build")
    record_path = safe_path(root, f"build/evidence/{target}.json")
    digest = source_digest(root)
    record = _record(root, "build", data, info, digest)
    record.update({"target": target, "candidate": "unsigned; not release-ready"})
    atomic_json(record_path, record)
    try:
        profile = get_path(data, f"build.targets.{target}")
        output = safe_path(root, profile["artifact"], prefix=f"build/{target}")
        directory = safe_path(root, f"build/{target}")
        if directory.exists():
            if any(path.is_symlink() for path in directory.rglob("*")):
                raise ConfigError("Refusing to replace target output containing symlinks")
            shutil.rmtree(directory)
        output.parent.mkdir(parents=True, exist_ok=True)
        env = dict(os.environ)
        env.update({"GAMES_TARGET": target, "GAMES_ARTIFACT": str(output), "GAMES_UNSIGNED": "1"})
        embedded = False
        if info["engine"] == "Godot":
            preset = godot_presets(root, data)[target]
            embedded = preset["embed_pck"]
            if target == "android":
                env.update(_android_environment(root, data))
            result = _run(root, f"{target}-import", [info["engine_binary"], "--headless", "--path", str(root), "--editor", "--import"], env=env)
            record["steps"].append(result)
            _ensure_run(root, result, godot=True)
            _import_kept_inputs(root, digest)
            export_path = output.with_suffix(".zip") if target == "ios" else output
            argv = [info["engine_binary"], "--headless", "--path", str(root), "--export-release", preset["name"], str(export_path)]
        else:
            argv = list(profile["command"])
        result = _run(root, f"{target}-build", argv, env=env)
        record["steps"].append(result)
        _ensure_run(root, result, godot=info["engine"] == "Godot")
        if target == "ios" and output.suffix == ".xcodeproj":
            schemes = list((output / "xcshareddata/xcschemes").glob("*.xcscheme"))
            if len(schemes) != 1:
                raise ConfigError("Expected one explicit shared Xcode scheme in the generated iOS project")
            argv = ["xcodebuild", "-project", str(output), "-scheme", schemes[0].stem, "-configuration", "Release", "-sdk", "iphoneos",
                    "-destination", "generic/platform=iOS", "-derivedDataPath", str(directory / "DerivedData"),
                    "CODE_SIGNING_ALLOWED=NO", "CODE_SIGNING_REQUIRED=NO", "CODE_SIGN_IDENTITY=", "build"]
            result = _run(root, "ios-xcode", argv, env=env)
            record["steps"].append(result)
            _ensure_run(root, result)
            products = directory / "DerivedData/Build/Products/Release-iphoneos"
            apps = list(products.glob("*.app"))
            if len(apps) != 1:
                raise ConfigError("Xcode did not produce one Release-iphoneos app")
            unsigned = directory / "unsigned"
            unsigned.mkdir()
            shutil.copytree(apps[0], unsigned / apps[0].name, symlinks=True)
            # Retain the Xcode project and actual app, not caches or build logs.
            shutil.rmtree(directory / "DerivedData")
        shutil.copyfile(root / "LICENSE", directory / "LICENSE")
        record["artifact"] = profile["artifact"]
        record["files"] = inspect_artifact(root, target, output, engine=info["engine"], embed_pck=embedded)
        if source_digest(root) != digest:
            raise ConfigError("Source changed during build; the artifact does not have a stable input identity")
        record["status"] = "PASS"
        record["verification_stage"] = "ARTIFACT_VERIFIED"
        print(f"PASS: {target} candidate built and inspected. Native/device/release acceptance remains separate.")
        return record
    except (ValueError, OSError, zipfile.BadZipFile) as error:
        record["error"] = str(error)
        raise
    finally:
        record["recorded_at"] = utc_now()
        atomic_json(record_path, record)


def evidence_check(root: Path, *, target: str | None = None, tests_only: bool = False, ci: bool = False) -> None:
    data = validate_game(root, ci=ci)
    if target and target not in get_path(data, "platform.targets"):
        raise ConfigError(f"Unselected evidence target: {target}")
    names = ["tests"] + ([target] if target and not tests_only else [])
    digest = source_digest(root)
    for name in names:
        path = safe_path(root, f"build/evidence/{name}.json")
        if not path.is_file():
            raise ConfigError(f"NOT VERIFIED: missing {path.relative_to(root)}")
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError) as error:
            raise ConfigError(f"Invalid evidence {path}: {error}") from error
        if not isinstance(record, dict) or record.get("schema_version") != 1 or record.get("status") != "PASS" or record.get("source_digest") != digest:
            raise ConfigError(f"NOT VERIFIED: failed or stale {name} evidence")
        if record.get("engine") != get_path(data, "engine.name") or record.get("engine_version") != get_path(data, "engine.version"):
            raise ConfigError(f"NOT VERIFIED: engine changed since {name} evidence")
        if not isinstance(record.get("steps"), list) or not record["steps"] or not isinstance(record.get("files"), list) or not record["files"]:
            raise ConfigError(f"NOT VERIFIED: incomplete {name} evidence")
        if name == "tests":
            if record.get("kind") != "tests" or record.get("target") != "headless":
                raise ConfigError("NOT VERIFIED: invalid test evidence identity")
            if type(record.get("tests_executed")) is not int or record["tests_executed"] <= 0:
                raise ConfigError("NOT VERIFIED: zero tests in retained evidence")
            for kind in ("test", "smoke"):
                expected = resolve_command(data, kind, record.get("host"))
                if not any(isinstance(step, dict) and step.get("name") == kind and isinstance(step.get("command"), list) and step["command"] and step["command"][-1] == expected for step in record["steps"]):
                    raise ConfigError(f"NOT VERIFIED: {kind} command changed or did not run")
            reports = sorted((path for path in root.glob(get_path(data, "testing.report")) if path.is_file()), key=Path.as_posix)
            actual = [{"path": p.relative_to(root).as_posix(), "sha256": sha256(p)} for p in reports]
            counts = junit_counts(reports)
            if actual != record["files"] or any(record.get(key) != value for key, value in counts.items()):
                raise ConfigError("NOT VERIFIED: JUnit report inventory or executed results changed")
        elif record.get("target") != target or record.get("artifact") != get_path(data, f"build.targets.{target}.artifact"):
            raise ConfigError("NOT VERIFIED: artifact target/path mismatch")
        else:
            if record.get("kind") != "build" or record.get("verification_stage") != "ARTIFACT_VERIFIED":
                raise ConfigError("NOT VERIFIED: invalid build evidence identity")
            profile = get_path(data, f"build.targets.{target}")
            embedded = godot_presets(root, data)[target]["embed_pck"] if get_path(data, "engine.name") == "Godot" else False
            actual = inspect_artifact(root, target, safe_path(root, profile["artifact"]), engine=get_path(data, "engine.name"), embed_pck=embedded)
            if actual != record["files"]:
                raise ConfigError("NOT VERIFIED: artifact inventory changed or retained manifest was truncated")
        for step in record["steps"]:
            if not isinstance(step, dict):
                raise ConfigError("NOT VERIFIED: malformed execution step")
            log = safe_path(root, step.get("log", ""))
            if step.get("exit_code") != 0 or not log.is_file() or sha256(log) != step.get("log_sha256"):
                raise ConfigError(f"NOT VERIFIED: missing/changed or failed execution log for {name}")
        for item in record["files"]:
            if not isinstance(item, dict):
                raise ConfigError("NOT VERIFIED: malformed file manifest")
            output = safe_path(root, item.get("path", ""))
            if not output.is_file() or sha256(output) != item.get("sha256"):
                raise ConfigError(f"NOT VERIFIED: missing or changed output {item.get('path')}")
    print("PASS: current deterministic evidence verified. Human/native/device evidence is a separate gate.")


class _DigestReader:
    """Hash the bytes tarfile actually consumes without buffering game assets."""

    def __init__(self, stream):
        self.stream = stream
        self.digest = hashlib.sha256()

    def read(self, size: int = -1) -> bytes:
        payload = self.stream.read(size)
        self.digest.update(payload)
        return payload


def package_candidate(root: Path, target: str, *, ci: bool = False) -> list[Path]:
    """Preserve inspected native file modes and complete evidence during transfer."""
    load_project(root, ci=ci, require_game=True)
    with output_lock(root):
        evidence_check(root, target=target, ci=ci)
        expected = {}
        receipts = {}
        for name in ("tests", target):
            relative = f"build/evidence/{name}.json"
            path = safe_path(root, relative, prefix="build/evidence")
            raw = path.read_bytes()
            record = json.loads(raw)
            receipts[relative] = raw
            expected[relative] = hashlib.sha256(raw).hexdigest()
            for item in record["files"]:
                previous = expected.setdefault(item["path"], item["sha256"])
                if previous != item["sha256"]:
                    raise ConfigError("Candidate evidence contains conflicting output hashes")
            for step in record["steps"]:
                safe_path(root, step["log"], prefix="build/evidence")
                previous = expected.setdefault(step["log"], step["log_sha256"])
                if previous != step["log_sha256"]:
                    raise ConfigError("Candidate evidence contains conflicting log hashes")

        output = safe_path(root, f"build/packages/game-{target}-unsigned.tar.gz", prefix="build/packages")
        checksum = safe_path(root, f"build/packages/{output.name}.sha256", prefix="build/packages")
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=output.parent, delete=False) as raw_output:
                temporary = Path(raw_output.name)
                # The gzip header and tar metadata are stable for unchanged evidence.
                with gzip.GzipFile(filename="", mode="wb", fileobj=raw_output, mtime=0) as compressed:
                    with tarfile.open(mode="w", fileobj=compressed, format=tarfile.PAX_FORMAT) as archive:
                        for relative, digest in sorted(expected.items()):
                            path = safe_path(root, relative)
                            if not path.is_file():
                                raise ConfigError(f"Candidate file is missing or not regular: {relative}")
                            payload = receipts.get(relative)
                            info = tarfile.TarInfo(relative)
                            info.size = len(payload) if payload is not None else path.stat().st_size
                            info.mode = path.stat().st_mode & 0o777
                            info.uid = info.gid = info.mtime = 0
                            info.uname = info.gname = ""
                            with io.BytesIO(payload) if payload is not None else path.open("rb") as input_stream:
                                reader = _DigestReader(input_stream)
                                archive.addfile(info, reader)
                                if reader.digest.hexdigest() != digest:
                                    raise ConfigError(f"Candidate file changed during packaging: {relative}")
            if source_digest(root) != record["source_digest"]:
                raise ConfigError("Source changed during candidate packaging; regenerate evidence")
            os.replace(temporary, output)
            temporary = None
            checksum.write_text(f"{sha256(output)}  {output.name}\n", encoding="utf-8", newline="\n")
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        for path in (output, checksum):
            print(path.relative_to(root))
        print("Packaged verified unsigned candidate and prerequisite evidence; native/device/release acceptance remains separate.")
        return [output, checksum]
