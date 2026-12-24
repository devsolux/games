"""ThreeNative web project, toolchain and unsigned artifact checks."""

from __future__ import annotations

import json
from pathlib import Path
import re
import shutil
import subprocess

from .common import safe_path
from .config import ConfigError, get_path


def _json(root: Path, name: str) -> dict:
    path = safe_path(root, name)
    if not path.is_file():
        raise ConfigError(f"Missing ThreeNative input: {name}")
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ConfigError(f"Expected an object in {name}")
    return value


def _pins(root: Path) -> dict:
    package = _json(root, "package.json")
    pins = {}
    for key in ("dependencies", "devDependencies"):
        section = package.get(key, {})
        if not isinstance(section, dict):
            raise ConfigError(f"Invalid package.json {key}")
        pins.update(section)
    return pins


def validate(root: Path, data: dict) -> None:
    """Check committed inputs without running TypeScript or requiring npm install."""
    for name in ("index.html", "src/main.ts", "src/game.ts", "threenative.config.ts",
                 "vite.config.mjs", "tsconfig.json", "tools/threenative/require-native.mjs"):
        path = safe_path(root, name)
        if not path.is_file() or not path.stat().st_size:
            raise ConfigError(f"Missing ThreeNative source: {name}")
    pins = _pins(root)
    if pins.get("@threenative/core") != get_path(data, "engine.version"):
        raise ConfigError("@threenative/core must match engine.version")
    if "three" in pins or "threenative" in pins:
        raise ConfigError("Standalone renderer dependencies are not supported")
    packages = _json(root, "package-lock.json").get("packages")
    if not isinstance(packages, dict):
        raise ConfigError("Missing npm lockfile packages")
    for name in ("@threenative/core", "@threenative/runtime-native", "@threenative/assets",
                 "@threenative/playtest", "create-threenative", "typescript", "vite"):
        version = pins.get(name)
        locked = packages.get("node_modules/" + name)
        if (not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version)
                or not isinstance(locked, dict) or locked.get("version") != version or not locked.get("integrity")):
            raise ConfigError(f"Missing exact ThreeNative dependency or lock mismatch: {name}")
    profile = get_path(data, "build.targets.web")
    if profile != {"command": ["node", "tools/threenative/build.mjs"], "artifact": "build/web/game"}:
        raise ConfigError("ThreeNative requires the managed web build adapter and build/web/game")


def probe(root: Path, data: dict) -> tuple[str, str]:
    """Report actual local package versions and check the Node runtime."""
    node = shutil.which("node")
    if not node or not shutil.which("npm"):
        raise ConfigError("BLOCKED: install Node 24 and npm")
    result = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=15)
    if result.returncode or not result.stdout.startswith("v24."):
        raise ConfigError("BLOCKED: ThreeNative starter requires Node 24")
    pins = _pins(root)
    for name, version in pins.items():
        package = _json(root, f"node_modules/{name}/package.json")
        if package.get("version") != version:
            raise ConfigError(f"Installed {name} differs from {version}. Run npm ci --ignore-scripts")
    for variant in ("web", "web-threads"):
        runtime = safe_path(root, f"node_modules/@threenative/runtime-native/build/web/tn-native-engine-{variant}.wasm")
        if not runtime.is_file() or not runtime.stat().st_size:
            raise ConfigError(f"Missing ThreeNative Wasm runtime: {runtime.name}")
    return node, f"{pins['@threenative/core']} (runtime {pins['@threenative/runtime-native']}, Node {result.stdout.strip()})"


def inspect_web(artifact: Path) -> None:
    """Require a bound engine, both Wasm variants and the cooked asset inventory."""
    index = artifact / "index.html"
    if not index.is_file():
        raise ConfigError("ThreeNative web artifact lacks index.html")
    html = index.read_text(encoding="utf-8")
    entry = re.search(r'<script type="module"[^>]* src="/(assets/[^"]+\.js)"', html)
    if (not entry or '__TN_ENGINE__ = "threenative"' not in html
            or not safe_path(artifact, entry[1], prefix="assets").is_file()):
        raise ConfigError("Missing ThreeNative web entry or engine selection")
    assets = artifact / "assets"
    if not any(b"__gamestudioNative" in path.read_bytes() for path in assets.glob("_threenative_web-engine-*.js")):
        raise ConfigError("Missing exclusive ThreeNative engine binding")
    for variant in ("web", "web-threads"):
        files = [p for p in assets.glob(f"tn-native-engine-{variant}-*.wasm")
                 if re.fullmatch(f"tn-native-engine-{variant}-[A-Za-z0-9_-]+.wasm", p.name)
                 and (variant != "web" or "-threads-" not in p.name)]
        if len(files) != 1:
            raise ConfigError(f"Missing or ambiguous {variant} Wasm binary")
        with files[0].open("rb") as stream:
            if stream.read(8) != b"\0asm\1\0\0\0" or files[0].stat().st_size <= 8:
                raise ConfigError(f"Invalid {variant} Wasm binary")
    manifest = _json(artifact, "assets.manifest.json")
    if manifest.get("version") != 1 or not isinstance(manifest.get("entries"), dict):
        raise ConfigError("Malformed ThreeNative asset manifest")
    for name, item in manifest["entries"].items():
        if not isinstance(item, dict):
            raise ConfigError(f"Malformed asset entry: {name}")
        path = safe_path(artifact, item.get("output"))
        if not path.is_file() or not path.stat().st_size or path.stat().st_size != item.get("bytes"):
            raise ConfigError(f"Missing or truncated cooked asset: {name}")
