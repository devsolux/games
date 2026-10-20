"""Regression tests for shared config parsing and hook resolution boundaries."""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

from games.config import (  # noqa: E402
    ConfigError, LOCAL_KEYS, RIGOR, get_path, inspect_settings, load_config, load_project,
    resolve_code_root, resolve_command, resolve_setting, validate_local,
    validate_project,
)
from support import temporary_directory


class ConfigFixture(unittest.TestCase):
    def setUp(self):
        self.temp = temporary_directory(prefix="games-config-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.base = {"schema_version": 1, "framework": {"version": "1.0.0"}}
        self.write(self.base)

    def write(self, data, name="project.yaml"):
        path = self.root / name
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
        return path

    def game(self, engine="Godot"):
        result = copy.deepcopy(self.base)
        result.update({
            "engine": {"name": engine, "version": "4.6.1", "language": "GDScript"},
            "platform": {"targets": ["linux-x64"], "primary_test_target": "linux-x64"},
            "build": {"targets": {"linux-x64": {"preset": "Linux Candidate", "artifact": "build/linux-x64/game.x86_64"}}},
        })
        if engine != "Godot":
            result["engine"].update(language="C#" if engine == "Unity" else "C++")
            profile = result["build"]["targets"]["linux-x64"]
            profile.pop("preset")
            profile["command"] = ["python3", "tools/export.py", "--target", "linux-x64"]
        return result


class ConfigTests(ConfigFixture):
    def test_sparse_template_and_all_rigor_expansions(self):
        validate_project(self.base)
        self.assertEqual(resolve_setting(self.root, "modes.rigor"), ("minimal", "default"))
        for rigor, expected in RIGOR.items():
            with self.subTest(rigor=rigor):
                self.base["modes"] = {"rigor": rigor}
                self.write(self.base)
                for key, value in expected.items():
                    self.assertEqual(resolve_setting(self.root, key), (value, f"rigor:{rigor}"))

    def test_local_committed_rigor_precedence_and_provenance(self):
        self.base.update(modes={"rigor": "full", "review_mode": "lean"}, docs={"density": "terse"})
        self.write(self.base)
        self.write({"modes": {"review_mode": "solo"}}, "project.local.yaml")
        self.assertEqual(resolve_setting(self.root, "modes.review_mode"), ("solo", "project.local.yaml"))
        self.assertEqual(resolve_setting(self.root, "docs.density"), ("terse", "project.yaml"))
        self.assertEqual(resolve_setting(self.root, "modes.workflow"), ("full", "rigor:full"))
        self.assertEqual(resolve_setting(self.root, "modes.review_mode", ci=True), ("lean", "project.yaml"))

    def test_local_deep_merge_keeps_sibling_settings(self):
        self.base["testing"] = {"strict": {"logic": True, "integration": True}}
        self.write(self.base)
        self.write({"testing": {"strict": {"logic": False}}}, "project.local.yaml")
        effective = load_project(self.root)
        self.assertEqual(effective["testing"]["strict"], {"logic": False, "integration": True})
        self.assertNotIn("modes", effective, "Reading config must not persist derived knobs")

    def test_settings_inspection_preserves_types_sources_and_locked_keys(self):
        self.base.update(
            modes={"rigor": "standard"},
            engine={"name": "Godot"},
            testing={"strict": {"logic": True}},
        )
        self.write(self.base)
        self.write({
            "modes": {"automation_always_ask": []},
            "testing": {"strict": {"logic": False}},
        }, "project.local.yaml")
        before = (self.root / "project.yaml").read_bytes()
        rows = {item["path"]: item for item in inspect_settings(self.root)}
        self.assertEqual(rows["modes.automation_always_ask"]["value"], [])
        self.assertEqual(rows["modes.automation_always_ask"]["source"], "project.local.yaml")
        self.assertIs(rows["testing.strict.logic"]["value"], False)
        self.assertIs(rows["testing.strict.logic"]["project_value"], True)
        self.assertIs(rows["testing.strict.logic"]["local_value"], False)
        self.assertFalse(rows["engine.name"]["locally_overridable"])
        self.assertIsNone(rows["engine.name"]["local_value"])
        self.assertEqual(rows["modes.workflow"]["source"], "rigor:standard")
        self.assertEqual(rows["modes.workflow"]["value"], "standard")
        ci_rows = {item["path"]: item for item in inspect_settings(self.root, ci=True)}
        self.assertIs(ci_rows["testing.strict.logic"]["value"], True)
        self.assertIsNone(ci_rows["testing.strict.logic"]["local_value"])
        self.assertEqual((self.root / "project.yaml").read_bytes(), before)

    def test_every_local_key_has_one_validated_value(self):
        examples = {
            "modes.review_mode": "solo", "modes.automation": "guided",
            "modes.automation_always_ask": ["schema_changes"], "team.size": "small",
            "performance.enforce": "block", "features.session_state": "off",
            "features.token_budget_warn_at": 0.9,
            "assets.codeverse.python": "/opt/codeverse/bin/python",
            "assets.codeverse.checkout": "/opt/3dcodeverse",
            **{f"testing.strict.{kind}": False for kind in ("logic", "integration", "visual", "ui", "config")},
        }
        self.assertEqual(set(examples), LOCAL_KEYS)
        for path, value in examples.items():
            data, node = {}, None
            node = data
            parts = path.split(".")
            for key in parts[:-1]:
                node = node.setdefault(key, {})
            node[parts[-1]] = value
            with self.subTest(path=path):
                validate_local(data)
                self.write(data, "project.local.yaml")
                self.assertEqual(get_path(load_project(self.root), path), value)

    def test_local_cannot_override_project_facts_even_with_empty_blocks(self):
        for override in (
            {"engine": {"name": "Unity"}}, {"engine": {}},
            {"platform": {"targets": ["ios"]}}, {"build": {}},
            {"commands": {"test": "true"}}, {"modes": {"rigor": "minimal"}},
            {"project": {"stage": "Release"}},
        ):
            with self.subTest(override=override):
                self.write(override, "project.local.yaml")
                with self.assertRaises(ConfigError):
                    load_project(self.root)

    def test_ci_does_not_read_conflicting_or_malformed_local_file(self):
        for text in ("engine:\n  name: Unity\n", "invalid: [\n", "!!python/object/apply:os.system ['false']"):
            with self.subTest(text=text):
                (self.root / "project.local.yaml").write_text(text)
                self.assertEqual(load_project(self.root, ci=True), self.base)

    def test_orphan_local_file_does_not_define_project(self):
        (self.root / "project.yaml").unlink()
        self.write({"modes": {"automation": "guided"}}, "project.local.yaml")
        with self.assertRaises(ConfigError):
            load_project(self.root)

    def test_duplicate_keys_and_unsafe_or_ambiguous_yaml_are_rejected(self):
        invalid = (
            "schema_version: 1\nschema_version: 1\n",
            "schema_version: 1\nmodes:\n  rigor: minimal\n  rigor: full\n",
            "schema_version: 1\nengine: [\n", "schema_version: 1\nengine:\n\tname: Godot\n",
            "schema_version: 1\nengine: !!python/object/apply:os.system ['echo bad']\n",
            "schema_version: 1\na: &shared {}\nb: *shared\n",
            "schema_version: 1\nengine: {name: Godot, name: Unity}\n",
            "schema_version: 1\n1: value\n", "schema_version: 1\n---\nschema_version: 1\n",
        )
        for text in invalid:
            with self.subTest(text=text):
                path = self.root / "project.yaml"
                path.write_text(text)
                with self.assertRaises(ConfigError):
                    load_config(path)

    def test_wrong_shapes_unknown_keys_and_versions_are_rejected(self):
        invalid = (
            {"schema_version": 2}, {"schema_version": "1"}, {"schema_version": True},
            {"schema_version": 1, "modes": {"rigor": ["standard"]}},
            {"schema_version": 1, "testing": {"strict": True}},
            {"schema_version": 1, "testing": {"strict": {"logic": "false"}}},
            {"schema_version": 1, "platforms": {"targets": ["ios"]}},
            {"schema_version": 1, "commands": {"build": "godot --export"}},
            {"schema_version": 1, "engine": {"name": None}},
            {"schema_version": 1, "performance": {"target_framerate": float("nan")}},
        )
        for data in invalid:
            with self.subTest(data=data), self.assertRaises(ConfigError):
                validate_project(data)

    def test_utf8_bom_crlf_on_off_dates_and_escaped_commands(self):
        path = self.root / "project.yaml"
        text = ('schema_version: 1\nframework:\n  version: "1.0.0"\n'
                '  last_upgraded: 2026-10-16\nfeatures:\n  session_state: off\n'
                'project:\n  name: "Grüße #1"\n'
                'commands:\n  test: "python -c \\"print(1)\\""\n')
        path.write_bytes(b"\xef\xbb\xbf" + text.replace("\n", "\r\n").encode("utf-8"))
        data = load_config(path)
        validate_project(data)
        self.assertEqual(data["features"]["session_state"], "off")
        self.assertEqual(data["framework"]["last_upgraded"], "2026-10-16")
        self.assertEqual(data["project"]["name"], "Grüße #1")
        self.assertEqual(data["commands"]["test"], 'python -c "print(1)"')

    def test_host_command_selection(self):
        self.base["commands"] = {"run": "run-game", "test": {"default": "common-test", "windows": "windows-test"}}
        validate_project(self.base)
        self.assertEqual(resolve_command(self.base, "run", "macos"), "run-game")
        self.assertEqual(resolve_command(self.base, "test", "windows"), "windows-test")
        self.assertEqual(resolve_command(self.base, "test", "linux"), "common-test")
        self.assertIsNone(resolve_command(self.base, "smoke", "linux"))

    def test_game_profiles_for_all_three_engines(self):
        for engine in ("Godot", "Unity", "Unreal"):
            with self.subTest(engine=engine):
                validate_project(self.game(engine), require_game=True)

    def test_game_requires_pinned_engine_and_complete_selected_profiles(self):
        variants = []
        game = self.game()
        game["engine"]["version"] = "4.6"
        variants.append(game)
        game = self.game()
        game["platform"]["targets"].append("ios")
        variants.append(game)
        game = self.game()
        game["platform"]["primary_test_target"] = "windows-x64"
        variants.append(game)
        game = self.game()
        game["platform"]["targets"] = ["PC"]
        variants.append(game)
        game = self.game()
        game["platform"]["targets"].append("linux-x64")
        variants.append(game)
        for data in variants:
            with self.subTest(data=data), self.assertRaises(ConfigError):
                validate_project(data, require_game=True)

    def test_artifact_paths_cannot_escape_or_name_globs(self):
        for artifact in ("/tmp/game", "C:/build/game", "../game", "build/linux-x64/../../game", "build/linux-x64", "build/ios/game", "build/linux-x64/*.zip", "build\\linux-x64\\game", "build/linux-x64//game"):
            game = self.game()
            game["build"]["targets"]["linux-x64"]["artifact"] = artifact
            with self.subTest(artifact=artifact), self.assertRaises(ConfigError):
                validate_project(game)

    def test_build_profile_has_one_correct_engine_strategy(self):
        for engine, profile in (
            ("Godot", {"command": ["godot"]}),
            ("Unity", {"preset": "Linux"}),
            ("Godot", {"preset": "Linux", "command": ["godot"]}),
            ("Unity", {"command": "Unity --build"}),
            ("Unity", {"command": []}),
        ):
            game = self.game(engine)
            game["build"]["targets"]["linux-x64"] = {"artifact": "build/linux-x64/game", **profile}
            with self.subTest(engine=engine, profile=profile), self.assertRaises(ConfigError):
                validate_project(game)

    def test_report_globs_are_relative_xml_paths(self):
        for report in ("test-results/**/*.xml", "reports/junit.xml"):
            validate_project({**self.base, "testing": {"report": report}})
        for report in ("../results.xml", "/tmp/results.xml", "reports/results.json", "C:/results.xml"):
            with self.subTest(report=report), self.assertRaises(ConfigError):
                validate_project({**self.base, "testing": {"report": report}})

    def test_code_roots_use_committed_engine_or_exact_case_evidence(self):
        for engine, expected in (("Godot", "src"), ("Unity", "Assets"), ("Unreal", "Source")):
            self.write({**self.base, "engine": {"name": engine}})
            self.assertEqual(resolve_code_root(self.root), (expected, "engine.name"))
        self.write(self.base)
        (self.root / "assets").mkdir()
        self.assertEqual(resolve_code_root(self.root), (None, "unset"))
        (self.root / "src").mkdir()
        self.assertEqual(resolve_code_root(self.root), ("src", "detected"))
        (self.root / "Source").mkdir()
        self.assertEqual(resolve_code_root(self.root), (None, "unset"))


@unittest.skipUnless(shutil.which("bash"), "Bash hook integration needs Bash")
class BashConfigTests(ConfigFixture):
    def shell(self, command):
        env = dict(os.environ, GAMES_PYTHON=sys.executable, CLAUDE_PROJECT_DIR=str(self.root))
        env.pop("GAMES_CONFIG_CI", None)
        helper = REPO / ".claude/hooks/yaml-helper.sh"
        return subprocess.run(["bash", "-c", 'source "$1"; ' + command, "games-test", str(helper)], cwd=self.root, env=env, text=True, capture_output=True)

    def test_public_wrappers_preserve_scalar_list_source_and_permissions(self):
        self.base["modes"] = {"rigor": "full", "automation_always_ask": ["a,b", "schema_changes"]}
        self.write(self.base)
        result = self.shell('get_yaml_key project.yaml modes.rigor; printf "\\n"; get_yaml_array project.yaml modes.automation_always_ask; printf "\\n"; resolve_setting modes.review_mode; printf "\\n"; is_always_ask_category schema_changes')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "full\na,b\nschema_changes\nfull\trigor:full\n")
        self.assertEqual(self.shell("is_locally_overridable engine.name").returncode, 1)

    def test_bootstrap_reports_invalid_config_without_defaulting_permissions(self):
        (self.root / "project.yaml").write_text("schema_version: 1\nmodes: {automation: banana}\n")
        result = self.shell("resolve_config --keys automation,review_mode")
        self.assertEqual(result.returncode, 0)
        self.assertIn("CONFIG ERROR", result.stdout)
        self.assertNotIn("automation: collaborative", result.stdout)
        self.assertNotEqual(self.shell("validate_yaml_enum project.yaml").returncode, 0)
        self.assertEqual(self.shell("is_always_ask_category scope_changes").returncode, 0)

    def test_huge_or_deeply_nested_values_are_config_errors(self):
        # A 400-digit int made math.isfinite raise OverflowError, not ConfigError.
        self.base["qa"] = {"coverage_minimum": 10 ** 400}
        with self.assertRaises(ConfigError):
            validate_project(self.base)
        nested = self.root / "nested.yaml"
        nested.write_text("x: " + "[" * 5000 + "]" * 5000 + "\n", encoding="utf-8")
        with self.assertRaises(ConfigError):
            load_config(nested)

    def test_crashing_config_never_reduces_an_approval_requirement(self):
        (self.root / "project.yaml").write_text("schema_version: 1\nqa:\n  coverage_minimum: " + "9" * 400 + "\n")
        self.assertEqual(self.shell("is_always_ask_category scope_changes").returncode, 0)

    def test_bootstrap_accepts_the_system_after_the_keys_option(self):
        result = self.shell("resolve_config --keys rigor combat")
        self.assertNotIn("CONFIG ERROR", result.stdout, result.stderr)
        self.assertIn("[combat]", result.stdout)

    def test_helper_works_under_nounset_shells(self):
        # bash 3.2 (stock macOS) treats an empty "${array[@]}" as unbound under set -u.
        result = self.shell("set -u; get_yaml_key project.yaml schema_version")
        self.assertEqual((result.returncode, result.stdout), (0, "1"), result.stderr)

    def test_raw_getter_cannot_bypass_locked_local_validation(self):
        self.write({"engine": {"name": "Unity"}}, "project.local.yaml")
        result = self.shell("get_effective_yaml_key engine.name")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("not locally overridable", result.stderr)
        self.assertNotEqual(self.shell("get_yaml_key project.local.yaml engine.name").returncode, 0)

    def test_settings_bridge_emits_json_and_rejects_malformed_local(self):
        self.write({"modes": {"automation_always_ask": []}}, "project.local.yaml")
        result = self.shell("inspect_config")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = {item["path"]: item for item in json.loads(result.stdout)}
        self.assertEqual(rows["modes.automation_always_ask"]["value"], [])
        (self.root / "project.local.yaml").write_text("modes: [\n")
        invalid = self.shell("inspect_config")
        self.assertNotEqual(invalid.returncode, 0)
        self.assertEqual(invalid.stdout, "")

    def test_bootstrap_finds_root_when_invoked_in_subdirectory(self):
        folder = self.root / "docs"
        folder.mkdir()
        env = dict(os.environ, GAMES_PYTHON=sys.executable, CLAUDE_PROJECT_DIR=str(self.root))
        result = subprocess.run(["bash", str(REPO / ".claude/hooks/yaml-helper.sh"), "resolve_config", "--keys", "rigor"], cwd=folder, env=env, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("rigor: minimal (default)", result.stdout)


if __name__ == "__main__":
    unittest.main()
