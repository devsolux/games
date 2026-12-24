"""ThreeNative adapter regressions. Fixtures are labeled bytes, not engine evidence."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import unittest

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from games import ci, distribution, threenative  # noqa: E402
from games.config import ConfigError, resolve_code_root, validate_project  # noqa: E402
from support import temporary_directory  # noqa: E402

PINNED = ("@threenative/core", "@threenative/runtime-native", "@threenative/assets",
          "@threenative/playtest", "create-threenative", "typescript", "vite")
SOURCES = ("index.html", "src/main.ts", "src/game.ts", "threenative.config.ts", "vite.config.mjs",
           "tsconfig.json", "tools/threenative/require-native.mjs")


def config() -> dict:
    return {
        "schema_version": 1, "framework": {"version": "1.0.0"},
        "engine": {"name": "ThreeNative", "version": "0.3.43", "language": "TypeScript", "rendering": "WebGPU"},
        "platform": {"targets": ["web"], "primary_test_target": "web"},
        "commands": {"test": "npm test", "smoke": "npm run typecheck"},
        "testing": {"report": "build/test-results/game.xml"},
        "build": {"targets": {"web": {"command": ["node", "tools/threenative/build.mjs"], "artifact": "build/web/game"}}},
    }


class Case(unittest.TestCase):
    def setUp(self):
        temporary = temporary_directory(prefix="games-threenative-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.data = config()

    def write(self, name: str, content: str | bytes) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content.encode() if isinstance(content, str) else content)
        return path


class ConfigTests(Case):
    def test_only_the_wasm_web_engine_is_a_valid_shape(self):
        validate_project(self.data)
        for section, key, value in (
            ("engine", "rendering", "WebGL2"), ("engine", "version", "^0.3.43"), ("engine", "language", "GDScript"),
            ("engine", "path", "node"), ("engine", "secondary_languages", ["C#"]), ("platform", "targets", ["web", "android"]),
        ):
            data = config()
            data[section][key] = value
            with self.subTest(key=key), self.assertRaises(ConfigError):
                validate_project(data)

    def test_other_engines_cannot_claim_the_web_adapter(self):
        self.data["engine"] = {"name": "Godot", "version": "4.7.2", "language": "GDScript"}
        self.data["build"]["targets"]["web"] = {"preset": "Web", "artifact": "build/web/game"}
        with self.assertRaisesRegex(ConfigError, "requires ThreeNative"):
            validate_project(self.data)

    def test_code_root_is_src(self):
        self.write("project.yaml", yaml.safe_dump(self.data))
        self.assertEqual(resolve_code_root(self.root), ("src", "engine.name"))

    def test_hosted_ci_installs_the_locked_engine_before_it_tests_or_builds(self):
        jobs = yaml.safe_load(ci.render(self.data))["jobs"]
        self.assertEqual(jobs["build"]["strategy"]["matrix"]["include"], [{"target": "web", "runner": "ubuntu-24.04"}])
        for job in ("tests", "build"):
            runs = [step.get("run", "") for step in jobs[job]["steps"]]
            install = runs.index("npm ci --ignore-scripts --no-audit --no-fund")
            self.assertLess(install, next(i for i, run in enumerate(runs) if "games_cli.py game-" in run))


class ProjectTests(Case):
    def setUp(self):
        super().setUp()
        for name in SOURCES:
            self.write(name, "fixture\n")
        self.package = {"dependencies": {name: "0.3.43" for name in PINNED}}
        self.lock = {"packages": {f"node_modules/{name}": {"version": "0.3.43", "integrity": "sha512-fixture"} for name in PINNED}}

    def validate(self):
        self.write("package.json", json.dumps(self.package))
        self.write("package-lock.json", json.dumps(self.lock))
        threenative.validate(self.root, self.data)

    def test_exact_locked_packages_validate(self):
        self.validate()

    def test_a_standalone_renderer_dependency_is_refused(self):
        for name in ("three", "threenative"):
            self.package["devDependencies"] = {name: "0.187.0"}
            with self.subTest(name=name), self.assertRaisesRegex(ConfigError, "Standalone renderer"):
                self.validate()

    def test_a_range_lock_drift_or_version_mismatch_is_refused(self):
        self.package["dependencies"]["vite"] = "^0.3.43"
        with self.assertRaisesRegex(ConfigError, "vite"):
            self.validate()
        self.package["dependencies"]["vite"] = "0.3.43"
        self.lock["packages"]["node_modules/vite"]["version"] = "0.3.42"
        with self.assertRaisesRegex(ConfigError, "vite"):
            self.validate()
        self.data["engine"]["version"] = "0.3.44"
        with self.assertRaisesRegex(ConfigError, "engine.version"):
            self.validate()

    def test_the_exclusive_engine_plugin_is_required(self):
        (self.root / "tools/threenative/require-native.mjs").unlink()
        with self.assertRaisesRegex(ConfigError, "require-native"):
            self.validate()


class ArtifactTests(Case):
    def setUp(self):
        super().setUp()
        self.write("index.html", '<script>globalThis.__TN_ENGINE__ = "threenative"</script>'
                                 '<script type="module" crossorigin src="/assets/index-a1.js"></script>')
        self.write("assets/index-a1.js", "fixture")
        self.write("assets/_threenative_web-engine-a1.js", "globalThis.__gamestudioNative = true")
        for variant in ("web", "web-threads"):
            self.write(f"assets/tn-native-engine-{variant}-a1.wasm", b"\0asm\1\0\0\0fixture")
        self.write("art/beacon.a1.glb", b"glb")
        self.write("assets.manifest.json", json.dumps(
            {"version": 1, "entries": {"art/beacon.glb": {"output": "art/beacon.a1.glb", "bytes": 3}}}))

    def test_complete_artifact_passes(self):
        threenative.inspect_web(self.root)

    def test_each_missing_or_damaged_part_is_refused(self):
        damage = {
            "assets/_threenative_web-engine-a1.js": b"unbound",
            "assets/tn-native-engine-web-a1.wasm": b"not wasm at all",
            "assets/tn-native-engine-web-threads-a1.wasm": b"\0asm\1\0\0\0",
            "art/beacon.a1.glb": b"truncated?",
            "index.html": b'<script>globalThis.__TN_ENGINE__ = "threejs"</script>',
        }
        for name, content in damage.items():
            path = self.root / name
            original = path.read_bytes()
            path.write_bytes(content)
            with self.subTest(name=name), self.assertRaises(ConfigError):
                threenative.inspect_web(self.root)
            path.write_bytes(original)
        threenative.inspect_web(self.root)


class StarterTests(unittest.TestCase):
    def test_starter_files_belong_to_the_game_and_adapters_to_the_framework(self):
        for name in ("package.json", "src/game.ts", "assets/art/beacon.glb", "playtests/spin.playtest.json",
                     "tests/unit/engine.test.mjs", ".github/workflows/game-ci.yml"):
            self.assertTrue(distribution.starter(name), name)
        for name in ("src/CLAUDE.md", "tools/threenative/require-native.mjs", "tools/games/threenative.py",
                     "tests/framework/test_threenative.py", ".github/workflows/framework-ci.yml"):
            self.assertFalse(distribution.starter(name), name)


if __name__ == "__main__":
    unittest.main()
