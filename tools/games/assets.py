"""Optional 3DCodeVerse execution and deterministic asset intake.

Gamestudio owns approved specifications and delivery gates. The external harness owns
only creation of the requested asset. Generation never runs from build or CI.
"""

from __future__ import annotations

from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import subprocess
import sys
import tempfile

from .common import (PRIVATE_NAMES, atomic_json, is_private, output_lock,
                     parse_json, safe_path, sha256)
from .config import get_path, load_config, load_project
from .glb import MAX_BYTES, image_dimensions, inspect_glb
from .process import run_command, utc_now

TOOLS = Path(__file__).resolve().parents[1]
TRACK_LANGUAGES = {
    "static_object": ("blender", "cadquery", "threejs"),
    "articulated_object": ("urdf_blender",),
    "scene": ("scene_threejs",),
    "graphics": ("glsl_shader", "opengl_python"),
}
SOURCE_SUFFIXES = {".py", ".js", ".mjs", ".ts", ".json", ".yaml", ".yml", ".toml",
                   ".md", ".txt", ".glsl", ".vert", ".frag", ".urdf", ".xml", ".obj", ".mtl"}
MAX_BUNDLE_BYTES = 128 * 1024 * 1024
# Desktop metadata Finder/Explorer write while a reviewer browses renders. Only
# these exact names (any case) are ignored; every other extra file still fails.
OS_JUNK_NAMES = frozenset({".ds_store", "thumbs.db", "desktop.ini"})
# One ISO-8601 subset that Python 3.10 through 3.13 parse identically after
# normalization (3.11+ fromisoformat accepts many forms 3.10 rejects).
REVIEW_TIMESTAMP = re.compile(
    r"([0-9]{4}-[0-9]{2}-[0-9]{2})[T ]([0-9]{2}:[0-9]{2}(?::[0-9]{2}(?:\.[0-9]{1,6})?)?)"
    r"(Z|[+-][0-9]{2}:?[0-9]{2})")


def _os_junk(path: Path) -> bool:
    return path.name.lower() in OS_JUNK_NAMES and path.is_file() and not path.is_symlink()


def _finite(value) -> bool:
    try:
        return math.isfinite(value)
    except OverflowError:  # a huge YAML/JSON integer cannot become a float
        return False


def _remove_partial(path: Path) -> None:
    """Remove a directory this call created without masking the original failure."""
    shutil.rmtree(path, ignore_errors=True)
    if path.exists():
        print(f"WARNING: could not remove partial output {path}; inspect and delete it", file=sys.stderr)


def _godot_ignore(root: Path, data: dict, relative: str) -> None:
    """Godot imports everything under res:// and writes *.import sidecars beside
    each file unless the folder holds a .gdignore; evidence must stay byte-exact."""
    if get_path(data, "engine.name") != "Godot":
        return
    marker = safe_path(root, relative + "/.gdignore")
    marker.parent.mkdir(parents=True, exist_ok=True)
    try:
        with marker.open("x"):
            pass
    except FileExistsError:
        pass


def _keys(data, required: set, optional: set | None = None, *, label: str) -> None:
    if not isinstance(data, dict):
        raise ValueError(f"{label}: expected a mapping")
    missing = required - set(data)
    extra = set(data) - required - (optional or set())
    if missing or extra:
        raise ValueError(f"{label}: missing={sorted(missing)}, unknown={sorted(extra)}")


def _text(value, label: str, *, multiline: bool = False, limit: int = 12000) -> str:
    if (not isinstance(value, str) or not value.strip() or len(value) > limit
            or "\x00" in value or not multiline and any(ord(c) < 32 for c in value)):
        raise ValueError(f"{label}: expected nonempty {'text' if multiline else 'single-line text'}")
    return value


def _schema(data: dict, label: str) -> None:
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise ValueError(f"{label}.schema_version must be 1")


def _json(path: Path, *, limit: int = 4*1024*1024) -> dict:
    if not path.is_file() or path.stat().st_size > limit:
        raise ValueError(f"Missing or oversized JSON record: {path}")
    value = parse_json(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def _hash(value, label: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError(f"{label}: expected lowercase SHA-256")
    return value


def _reference(root: Path, reference: dict, label: str) -> Path:
    _keys(reference, {"path", "sha256"}, label=label)
    path = safe_path(root, reference["path"], prefix="design")
    _hash(reference["sha256"], label+".sha256")
    if not path.is_file() or path.stat().st_size == 0 or sha256(path) != reference["sha256"]:
        raise ValueError(f"{label}: missing or changed canonical input: {reference['path']}")
    return path


def _destination(root: Path, data: dict, destination: str) -> Path:
    engine = get_path(data, "engine.name")
    prefixes = {"Godot": "assets/art/generated", "Unity": "Assets/Art/Generated",
                "Unreal": "art-source/generated"}
    if engine not in prefixes:
        raise ValueError("Select the approved engine before preparing a game asset request")
    path = safe_path(root, destination, prefix=prefixes[engine])
    if path.suffix != ".glb":
        raise ValueError("The supported staging contract is one self-contained .glb asset")
    return path


def load_request(root: Path, relative: str, data: dict | None = None) -> dict:
    """Validate an execution request derived from hash-pinned canonical specs."""
    path = safe_path(root, relative, prefix="design/assets/requests")
    if not path.is_file() or path.stat().st_size > 64*1024:
        raise ValueError("Missing or oversized asset request")
    request = load_config(path)
    _keys(request, {"schema_version", "id", "spec", "art_bible", "prompt", "track",
                    "language", "budgets", "destination"}, label="asset request")
    _schema(request, "asset request")
    if not isinstance(request["id"], str) or not re.fullmatch(r"ASSET-[0-9]{3,6}", request["id"]):
        raise ValueError("Asset id must use the existing ASSET-NNN manifest identifier")
    _reference(root, request["spec"], "spec")
    _reference(root, request["art_bible"], "art_bible")
    prompt = _text(request["prompt"], "prompt", multiline=True)
    if prompt.lstrip().startswith("-"):
        raise ValueError("Prompt must start with task text, not a command-line option")
    track, language = request["track"], request["language"]
    if not isinstance(track, str) or track not in TRACK_LANGUAGES or language not in TRACK_LANGUAGES[track]:
        raise ValueError("Unsupported 3DCodeVerse track/language pair")
    budgets = request["budgets"]
    _keys(budgets, {"max_file_bytes", "max_triangles", "max_materials",
                    "max_texture_dimension", "max_extent_m"}, label="asset budgets")
    for key, low, high in (("max_file_bytes", 28, MAX_BYTES), ("max_triangles", 1, 1_000_000),
                           ("max_materials", 0, 4096), ("max_texture_dimension", 1, 32768)):
        if type(budgets[key]) is not int or not low <= budgets[key] <= high:
            raise ValueError(f"budgets.{key}: expected integer in {low}..{high}")
    extents = budgets["max_extent_m"]
    if not isinstance(extents, list) or len(extents) != 3:
        raise ValueError("budgets.max_extent_m: expected [x, y, z] in metres")
    if any(type(v) not in (int, float) or not _finite(v) or v <= 0 for v in extents):
        raise ValueError("budgets.max_extent_m: extents must be finite and positive")
    _destination(root, data or load_project(root), request["destination"])
    return request


def policy_digest(data: dict) -> str:
    """Bind decisions, never a developer's machine paths or unrelated game code."""
    values = {key: get_path(data, key) for key in (
        "assets.codeverse.revision", "assets.allowed_licenses", "engine.name",
        "engine.version", "engine.language",
    )}
    return hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()


def _provider_command(root: Path, data: dict, tail: list[str], *, inspect: bool = False) -> list[str]:
    paths = {}
    for name in ("python", "checkout"):
        value = get_path(data, "assets.codeverse."+name)
        if not value:
            raise ValueError(f"Configure assets.codeverse.{name}, normally in project.local.yaml")
        path = Path(value).expanduser()
        if not path.is_absolute():
            path = root / path
        paths[name] = path.absolute()
    if paths["checkout"].resolve().is_relative_to(root.resolve()):
        raise ValueError("Keep the external provider checkout outside the game repository")
    revision = get_path(data, "assets.codeverse.revision")
    if not revision:
        raise ValueError("Pin assets.codeverse.revision before invoking the provider")
    command = [str(paths["python"]), str(TOOLS / "codeverse_bridge.py"),
               "--checkout", str(paths["checkout"]), "--revision", revision]
    return command + (["--inspect"] if inspect else ["--", *tail])


def _public_path(root: Path, value: str) -> str:
    path = Path(value)
    if not path.is_absolute():
        return value
    try:
        return Path(os.path.abspath(path)).relative_to(os.path.abspath(root)).as_posix()
    except ValueError:
        return path.name


def _public_command(root: Path, argv: list[str]) -> list[str]:
    """Keep the retained argv structure without the operator's machine paths.

    Only the interpreter, the bridge script and the --checkout value are paths;
    everything after "--" is literal provider input and is left unchanged.
    """
    public = list(argv)
    end = public.index("--") if "--" in public else len(public)
    for index in range(min(2, end)):
        public[index] = _public_path(root, public[index])
    for index in range(2, end - 1):
        if public[index] == "--checkout":
            public[index + 1] = _public_path(root, public[index + 1])
    return public


def _probe(root: Path, data: dict) -> dict:
    if platform.system() != "Linux" or platform.machine().lower() not in ("x86_64", "amd64"):
        raise ValueError("3DCodeVerse authoring is supported here only on Linux x86-64; game targets are separate")
    result = subprocess.run(_provider_command(root, data, [], inspect=True),
                            cwd=root, capture_output=True, text=True, timeout=30, check=False)
    if result.returncode:
        raise ValueError("Provider inspection failed: " + (result.stderr or result.stdout).strip())
    info = parse_json(result.stdout)
    if not isinstance(info, dict) or info.get("revision") != get_path(data, "assets.codeverse.revision"):
        raise ValueError("Provider inspection returned an inconsistent revision")
    # Do not publish developer-specific paths in asset provenance.
    return {key: info[key] for key in ("provider", "revision", "version", "python", "entrypoint")}


def doctor(root: Path) -> dict:
    """Local inspection only: does not ask models to generate or judge anything."""
    data = load_project(root)
    result = _probe(root, data)
    node = shutil.which("node")
    if not node:
        raise ValueError("The documented provider environment requires Node.js 20.6+")
    output = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=10, check=True).stdout.strip()
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", output)
    if not match or tuple(map(int, match.groups())) < (20, 6, 0):
        raise ValueError("Node.js 20.6 or newer is required")
    result.update({"node": output, "blender": shutil.which("blender"),
                   "status": "PROVIDER_IMPORT_VERIFIED",
                   "not_verified": ["credentials/model access", "renderer execution", "asset generation"]})
    print(json.dumps(result, indent=2, sort_keys=True))
    return result


def _in_ci() -> bool:
    return any(os.environ.get(key, "").lower() not in ("", "0", "false")
               for key in ("CI", "GITHUB_ACTIONS"))


def generate(root: Path, request_path: str, *, execute: bool = False) -> dict:
    """Preview by default. A paid, code-executing provider needs explicit opt-in."""
    data = load_project(root)
    request = load_request(root, request_path, data)
    if not get_path(data, "assets.enabled", False):
        raise ValueError("Asset generation is disabled; review the provider and enable assets.enabled explicitly")
    argv = _provider_command(root, data, ["make", request["prompt"], "--track", request["track"],
                                          "--language", request["language"]])
    timeout = get_path(data, "assets.timeout_seconds", 900)
    plan = {"request": request_path, "asset": request["id"], "command": argv,
            "timeout_seconds": timeout, "execute": execute,
            "warning": "External model cost and generated code execution. A timeout is not a monetary budget or OS sandbox."}
    if not execute:
        print(json.dumps(plan, indent=2))
        return plan
    if _in_ci():
        raise ValueError("Live asset generation is forbidden in CI; verify committed assets instead")
    # Capability/pin checks happen before any paid generation.
    provider = _probe(root, data)
    input_hash = sha256(safe_path(root, request_path))
    policy_hash = policy_digest(data)
    with output_lock(root):
        parent = safe_path(root, "build/asset-runs")
        parent.mkdir(exist_ok=True)
        run = Path(tempfile.mkdtemp(prefix=request["id"].lower()+"-", dir=parent))
        workspace = run / "workspace"
        workspace.mkdir()
        (workspace / "APPROVED_ASSET_REQUEST.txt").write_text(request["prompt"], encoding="utf-8")
        env = dict(os.environ)
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "PYTHONPATH", "PYTHONHOME"):
            env.pop(key, None)
        env.update({"CLAUDE_PROJECT_DIR": str(workspace), "PWD": str(workspace), "PYTHONNOUSERSITE": "1"})
        execution = run_command(root, "asset-"+run.name, argv, cwd=workspace, env=env, timeout=timeout)
        source_log = safe_path(root, execution["log"])
        shutil.copyfile(source_log, run / "generation.log")
        # generation.json is retained in committed artifacts; like _probe, do
        # not publish developer-specific interpreter/bridge/checkout paths.
        execution = {**execution, "log": "generation.log", "command": _public_command(root, argv)}
        receipt = {"schema_version": 1, "asset": request["id"], "request": {"path": request_path, "sha256": input_hash},
                   "policy_sha256": policy_hash, "provider": provider, "execution": execution,
                   "status": "RUN_EXECUTED" if execution["exit_code"] == 0 else "EXECUTION_FAILED"}
        try:
            load_request(root, request_path, load_project(root))
            if sha256(safe_path(root, request_path)) != input_hash or policy_digest(load_project(root)) != policy_hash:
                raise ValueError("Asset request or policy changed during generation")
        except ValueError:
            receipt["status"] = "INPUT_CHANGED"
        atomic_json(run / "generation.json", receipt)
        print("Generation receipt:", (run / "generation.json").relative_to(root))
        if receipt["status"] != "RUN_EXECUTED":
            raise ValueError(f"Asset generation did not complete with stable inputs: {receipt['status']}; see {run.relative_to(root)}")
        # Exit zero alone never marks an asset accepted or even technically valid.
        return receipt


def _payload_file(root: Path, run: Path, relative: str, *, max_bytes: int = MAX_BYTES) -> Path:
    path = safe_path(run, relative, prefix="workspace")
    for part in Path(relative).parts:
        if part.startswith(".") or part.lower() in PRIVATE_NAMES:
            raise ValueError("Hidden/private files cannot enter an asset handoff")
    if is_private(path):  # case-insensitive name/suffix policy
        raise ValueError("Private material cannot enter an asset handoff")
    if not path.is_file() or not 0 < path.stat().st_size <= max_bytes:
        raise ValueError(f"Missing, empty or oversized asset payload: {relative}")
    return path


def _paths(value, label: str, *, minimum: int = 1, maximum: int = 128) -> list[str]:
    if not isinstance(value, list) or not minimum <= len(value) <= maximum:
        raise ValueError(f"{label}: expected {minimum}..{maximum} explicit file paths")
    for item in value:
        _text(item, label, limit=1000)
    if len(set(value)) != len(value):
        raise ValueError(f"{label}: duplicate paths")
    return value


def collect(root: Path, request_path: str, handoff_path: str) -> Path:
    """Intake explicitly selected output files; never guess a run or execute source."""
    data = load_project(root)
    request = load_request(root, request_path, data)
    if request["track"] not in ("static_object", "scene"):
        raise ValueError("Only static-object/static-scene GLB intake is implemented; articulated/graphics outputs require their own verifier")
    handoff_file = safe_path(root, handoff_path)
    if not handoff_file.is_file() or handoff_file.stat().st_size > 64*1024:
        raise ValueError("Missing or oversized asset handoff")
    handoff = load_config(handoff_file)
    _keys(handoff, {"schema_version", "run", "artifact", "sources", "renders", "record", "rights"},
          {"measurements"}, label="asset handoff")
    _schema(handoff, "asset handoff")
    run = safe_path(root, handoff["run"], prefix="build/asset-runs")
    # Generated code can write anywhere below its workspace, so only a direct
    # child of build/asset-runs is a Gamestudio-created run with a Gamestudio receipt.
    if len(PurePosixPath(handoff["run"]).parts) != 3 or not run.is_dir():
        raise ValueError("Handoff run must name a direct generation run build/asset-runs/<run> as printed by asset-generate")
    receipt = _json(safe_path(run, "generation.json"))
    _schema(receipt, "generation receipt")
    if (receipt.get("status") != "RUN_EXECUTED" or receipt.get("asset") != request["id"]
            or receipt.get("request") != {"path": request_path, "sha256": sha256(safe_path(root, request_path))}
            or receipt.get("policy_sha256") != policy_digest(data)):
        raise ValueError("Generation receipt is missing, unsuccessful or stale")
    execution = receipt.get("execution", {})
    if not isinstance(execution, dict) or type(execution.get("exit_code")) is not int:
        raise ValueError("Malformed generation execution record")
    if execution["exit_code"] != 0:
        raise ValueError("A failed provider execution cannot produce an accepted asset")
    log = safe_path(run, "generation.log")
    if not log.is_file() or sha256(log) != execution.get("log_sha256"):
        raise ValueError("Generation log is missing or changed")
    provider = receipt.get("provider", {})
    if not isinstance(provider, dict):
        raise ValueError("Malformed generation provider record")
    if provider.get("revision") != get_path(data, "assets.codeverse.revision"):
        raise ValueError("Generation provider pin differs from the approved revision")
    rights = handoff["rights"]
    _keys(rights, {"license_id", "provenance"}, label="asset rights")
    if rights["license_id"] not in get_path(data, "assets.allowed_licenses", []):
        raise ValueError("Asset license has not been explicitly permitted by project policy")
    provenance = safe_path(root, rights["provenance"], prefix="design/assets")
    if not provenance.is_file() or not 0 < provenance.stat().st_size <= 256*1024:
        raise ValueError("An explicit asset provenance/rights record is required")
    artifact = _payload_file(root, run, handoff["artifact"])
    if artifact.suffix != ".glb":
        raise ValueError("The current intake supports .glb candidates, not HTML, GLSL, URDF or renamed engine binaries")
    metrics = inspect_glb(artifact, request["budgets"])
    files = {"model.glb": artifact, "generation.json": run / "generation.json",
             "generation.log": log, "provenance.md": provenance,
             "request.yaml": safe_path(root, request_path)}
    source_names = []
    for index, name in enumerate(_paths(handoff["sources"], "sources")):
        path = _payload_file(root, run, name, max_bytes=4*1024*1024)
        if path.suffix.lower() not in SOURCE_SUFFIXES:
            raise ValueError(f"Unsupported editable-source type: {path.name}")
        destination = f"source/{index:03d}-{path.name}"
        files[destination] = path
        source_names.append(destination)
    code_suffixes = {".py"} if request["language"] in ("blender", "cadquery") else {".js", ".mjs", ".ts"}
    if not any(Path(name).suffix in code_suffixes for name in source_names):
        raise ValueError("The handoff must retain executable generation source for the selected language")
    render_names, render_hashes = [], set()
    for index, name in enumerate(_paths(handoff["renders"], "renders", minimum=2, maximum=8)):
        path = _payload_file(root, run, name, max_bytes=8*1024*1024)
        if path.suffix.lower() not in (".png", ".jpg", ".jpeg"):
            raise ValueError("Retain PNG or JPEG multiview renders")
        image_dimensions(path.read_bytes())
        digest = sha256(path)
        if digest in render_hashes:
            raise ValueError("Multiview evidence cannot repeat the same image bytes")
        render_hashes.add(digest)
        destination = f"renders/{index:02d}-{path.name}"
        files[destination] = path
        render_names.append(destination)
    record = _payload_file(root, run, handoff["record"], max_bytes=4*1024*1024)
    _json(record)
    files["reports/provider-record.json"] = record
    report_names = ["reports/provider-record.json"]
    for index, name in enumerate(_paths(handoff.get("measurements", []), "measurements", minimum=0, maximum=16)):
        path = _payload_file(root, run, name, max_bytes=4*1024*1024)
        _json(path)
        destination = f"reports/measurement-{index:02d}.json"
        files[destination] = path
        report_names.append(destination)
    if sum(path.stat().st_size for path in files.values()) > MAX_BUNDLE_BYTES:
        raise ValueError("Asset evidence bundle exceeds 128 MiB")
    with output_lock(root):
        parent = safe_path(root, "build/asset-candidates")
        parent.mkdir(exist_ok=True)
        _godot_ignore(root, data, "build/asset-candidates")
        destination = Path(tempfile.mkdtemp(prefix=request["id"].lower()+"-", dir=parent))
        try:
            for name, source in files.items():
                target = safe_path(destination, name)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
                target.chmod(0o644)
            evidence = {
                "schema_version": 1, "kind": "asset-candidate", "asset": request["id"],
                "request": receipt["request"], "policy_sha256": policy_digest(data),
                "license_id": rights["license_id"], "provider": provider,
                "artifact": "model.glb", "sources": source_names, "renders": render_names,
                "reports": report_names, "measurements": metrics,
                "files": {name: sha256(destination / name) for name in sorted(files)},
                "status": "TECHNICAL_PREFLIGHT_PASSED",
                "upstream_reports": "Retained untrusted evidence; not independently rerun or a substitute for Gamestudio gates",
            }
            atomic_json(destination / "evidence.json", evidence)
            verify_bundle(root, destination)
        except BaseException:  # including KeyboardInterrupt: never leave a partial candidate
            _remove_partial(destination)
            raise
    print("Candidate:", destination.relative_to(root))
    print("Visual/rights review and actual engine/runtime verification are still required.")
    return destination


def _same_measurements(stored, actual) -> bool:
    """Floats may differ in the last bits between interpreters; nothing else may."""
    if isinstance(actual, dict):
        return (isinstance(stored, dict) and stored.keys() == actual.keys()
                and all(_same_measurements(stored[key], value) for key, value in actual.items()))
    if isinstance(actual, list):
        return (isinstance(stored, list) and len(stored) == len(actual)
                and all(_same_measurements(a, b) for a, b in zip(stored, actual)))
    if type(actual) is float:
        return type(stored) is float and math.isclose(stored, actual, rel_tol=1e-9, abs_tol=1e-12)
    return type(stored) is type(actual) and stored == actual


def _inventory_difference(actual: dict, inventory: dict) -> str:
    def names(items):
        items = sorted(items)
        return ", ".join(items[:5]) + (f" (+{len(items) - 5} more)" if len(items) > 5 else "")
    extra = set(actual) - set(inventory)
    parts = [f"{label}: {names(items)}" for label, items in (
        ("extra", extra), ("missing", set(inventory) - set(actual)),
        ("changed", {name for name in actual if name in inventory and actual[name] != inventory[name]}),
    ) if items]
    if any(name.endswith(".import") for name in extra):
        parts.append("Godot import sidecars: keep an empty artifacts/.gdignore and remove the .import files")
    return "; ".join(parts)


def verify_bundle(root: Path, bundle: Path) -> dict:
    """Recompute measurements and all payload hashes; do not trust stored verdicts."""
    relative = bundle.relative_to(root).as_posix()
    bundle = safe_path(root, relative)
    if not (relative.startswith("build/asset-candidates/") or relative.startswith("artifacts/assets/")):
        raise ValueError("Asset evidence is outside a managed candidate or staged bundle")
    evidence_path = safe_path(bundle, "evidence.json")
    evidence = _json(evidence_path)
    _schema(evidence, "asset evidence")
    if evidence.get("kind") != "asset-candidate" or evidence.get("artifact") != "model.glb":
        raise ValueError("Unsupported asset evidence kind/artifact")
    reference = evidence.get("request")
    _keys(reference, {"path", "sha256"}, label="request reference")
    request_path = safe_path(root, reference["path"], prefix="design/assets/requests")
    if not request_path.is_file() or sha256(request_path) != reference["sha256"]:
        raise ValueError("Asset execution request has changed; existing evidence is stale")
    data = load_project(root, ci=True)
    request = load_request(root, reference["path"], data)
    if evidence.get("asset") != request["id"] or evidence.get("policy_sha256") != policy_digest(data):
        raise ValueError("Asset id or approved policy has changed")
    if evidence.get("license_id") not in get_path(data, "assets.allowed_licenses", []):
        raise ValueError("Asset license is no longer permitted")
    inventory = evidence.get("files")
    if not isinstance(inventory, dict) or not inventory:
        raise ValueError("Missing asset file inventory")
    actual = {}
    total = 0
    for path in bundle.rglob("*"):
        if path.is_symlink():
            raise ValueError("Symlinks are forbidden in asset evidence")
        if path.is_file() and path != evidence_path and not _os_junk(path):
            name = path.relative_to(bundle).as_posix()
            total += path.stat().st_size
            if total > MAX_BUNDLE_BYTES:
                raise ValueError("Asset bundle exceeds 128 MiB")
            actual[name] = sha256(path)
    if actual != inventory:
        raise ValueError("Asset bundle inventory changed, contains extra files or is incomplete ("
                         + _inventory_difference(actual, inventory) + ")")
    required = {"model.glb", "request.yaml", "generation.json", "generation.log",
                "provenance.md", "reports/provider-record.json"}
    if not required.issubset(inventory):
        raise ValueError("Required source/provenance/execution evidence is missing")
    for key, minimum in (("sources", 1), ("renders", 2), ("reports", 1)):
        entries = _paths(evidence.get(key), key, minimum=minimum)
        expected_prefix = {"sources": "source/", "renders": "renders/", "reports": "reports/"}[key]
        if any(name not in inventory or not name.startswith(expected_prefix) for name in entries):
            raise ValueError(f"Invalid {key} evidence paths")
    if sha256(safe_path(bundle, "request.yaml")) != reference["sha256"]:
        raise ValueError("Bundled request differs from its canonical execution request")
    generation = _json(safe_path(bundle, "generation.json"))
    if (not isinstance(generation.get("execution"), dict)
            or type(generation["execution"].get("exit_code")) is not int
            or not isinstance(generation.get("provider"), dict)):
        raise ValueError("Malformed retained generation metadata")
    if (generation.get("status") != "RUN_EXECUTED" or generation.get("asset") != request["id"]
            or generation.get("request") != reference or generation.get("policy_sha256") != policy_digest(data)
            or generation.get("provider") != evidence.get("provider")
            or generation.get("provider", {}).get("revision") != get_path(data, "assets.codeverse.revision")
            or generation.get("execution", {}).get("exit_code") != 0
            or generation.get("execution", {}).get("log_sha256") != sha256(safe_path(bundle, "generation.log"))):
        raise ValueError("Retained generation execution/provenance binding is invalid")
    code_suffixes = {".py"} if request["language"] in ("blender", "cadquery") else {".js", ".mjs", ".ts"}
    if not any(Path(name).suffix in code_suffixes for name in evidence["sources"]):
        raise ValueError("Editable generation source is missing")
    render_hashes = set()
    for name in evidence["renders"]:
        image_dimensions(safe_path(bundle, name).read_bytes())
        if inventory[name] in render_hashes:
            raise ValueError("Duplicate multiview render bytes")
        render_hashes.add(inventory[name])
    for name in evidence["reports"]:
        _json(safe_path(bundle, name))
    metrics = inspect_glb(safe_path(bundle, "model.glb"), request["budgets"])
    if not _same_measurements(evidence.get("measurements"), metrics):
        raise ValueError("Stored geometry measurements do not match recomputed values")
    return evidence


def _review(root: Path, relative: str, candidate_digest: str) -> dict:
    path = safe_path(root, relative)
    if not path.is_file() or path.stat().st_size > 64*1024:
        raise ValueError("Missing or oversized visual/rights review")
    review = load_config(path)
    _keys(review, {"schema_version", "candidate_sha256", "decision", "reviewer",
                   "reviewed_at", "notes"}, label="asset review")
    _schema(review, "asset review")
    if review["decision"] != "approved" or review["candidate_sha256"] != candidate_digest:
        raise ValueError("Review is not approved for these exact candidate bytes/evidence")
    _text(review["reviewer"], "reviewer")
    _text(review["notes"], "review notes", multiline=True)
    _text(review["reviewed_at"], "reviewed_at")
    try:
        _review_time(review["reviewed_at"])
    except ValueError as error:
        raise ValueError("Review requires an ISO-8601 timestamp with timezone, e.g. "
                         "2026-10-17T12:00:00+00:00, 2026-10-17T12:00Z or 2026-10-17 12:00:00+0530") from error
    return review


def _review_time(value: str) -> datetime:
    """Parse the human-written review time identically on Python 3.10-3.13."""
    match = REVIEW_TIMESTAMP.fullmatch(value)
    if not match:
        raise ValueError("Unsupported review timestamp form")
    date, time, zone = match.groups()
    if "." in time:  # Python 3.10 accepts only 3 or 6 fractional digits
        whole, fraction = time.split(".")
        time = f"{whole}.{fraction.ljust(6, '0')}"
    # Python 3.10 rejects a trailing Z and +HHMM offsets.
    zone = "+00:00" if zone == "Z" else f"{zone[:3]}:{zone[-2:]}"
    return datetime.fromisoformat(f"{date}T{time}{zone}")


def stage(root: Path, candidate_path: str, review_path: str) -> Path:
    """Stage reviewed data without overwriting assets or asserting engine acceptance."""
    candidate = safe_path(root, candidate_path, prefix="build/asset-candidates")
    with output_lock(root):
        evidence = verify_bundle(root, candidate)
        digest = sha256(candidate / "evidence.json")
        _review(root, review_path, digest)
        data = load_project(root, ci=True)
        request = load_request(root, evidence["request"]["path"], data)
        target = _destination(root, data, request["destination"])
        destination = safe_path(root, f"artifacts/assets/{request['id']}")
        if target.exists() or destination.exists():
            raise ValueError("Refusing to overwrite an existing staged asset or provenance bundle")
        _godot_ignore(root, data, "artifacts")
        destination.mkdir(parents=True, exist_ok=False)
        target_created = False
        try:
            shutil.copytree(candidate, destination / "candidate")
            shutil.copyfile(safe_path(root, review_path), destination / "review.yaml")
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                target_created = True
                stream.write((candidate / "model.glb").read_bytes())
            atomic_json(destination / "staging.json", {
                "schema_version": 1, "asset": request["id"], "candidate_sha256": digest,
                "destination": request["destination"], "artifact_sha256": sha256(target),
                "review_sha256": sha256(destination / "review.yaml"), "staged_at": utc_now(),
                "status": "STAGED_NOT_ENGINE_VERIFIED",
            })
            check_staged(root)
        except BaseException:
            # Any interruption (KeyboardInterrupt included) removes only what
            # this call created; a half-built bundle would wedge every gate.
            if target_created:
                try:
                    target.unlink(missing_ok=True)
                except OSError:
                    print(f"WARNING: could not remove partial staged asset {target}", file=sys.stderr)
            _remove_partial(destination)
            raise
    print("Staged:", target.relative_to(root))
    print("Engine import, visual gameplay and platform/device acceptance remain separate checks.")
    return target


def check_staged(root: Path) -> dict:
    """Offline gate used by game validation/CI; never loads the external provider."""
    parent = safe_path(root, "artifacts/assets")
    if not parent.exists():
        return {"status": "NOT_CONFIGURED", "assets": 0}
    count = 0
    for folder in sorted(parent.iterdir()):
        if _os_junk(folder):
            continue
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError("Unexpected file/symlink in artifacts/assets")
        if {p.name for p in folder.iterdir() if not _os_junk(p)} != {"candidate", "review.yaml", "staging.json"}:
            raise ValueError("Incomplete or unexpected staged-asset evidence")
        for name in ("candidate", "review.yaml", "staging.json"):
            safe_path(folder, name)
        evidence = verify_bundle(root, folder / "candidate")
        digest = sha256(folder / "candidate/evidence.json")
        _review(root, (folder / "review.yaml").relative_to(root).as_posix(), digest)
        staging = _json(folder / "staging.json")
        _schema(staging, "asset staging")
        data = load_project(root, ci=True)
        request = load_request(root, evidence["request"]["path"], data)
        if (folder.name != request["id"] or staging.get("asset") != request["id"]
                or staging.get("destination") != request["destination"]
                or staging.get("candidate_sha256") != digest
                or staging.get("review_sha256") != sha256(folder / "review.yaml")):
            raise ValueError("Staged asset request/review binding has changed")
        target = _destination(root, data, staging["destination"])
        if (not target.is_file() or sha256(target) != evidence["files"]["model.glb"]
                or sha256(target) != staging.get("artifact_sha256")):
            raise ValueError("Staged engine asset is missing or changed")
        count += 1
    return {"status": "STAGED_EVIDENCE_VERIFIED" if count else "NOT_CONFIGURED", "assets": count}
