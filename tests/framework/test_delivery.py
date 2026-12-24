"""Regression tests for actual command execution and rejected false success."""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import plistlib
import shutil
import struct
import subprocess
import sys
import tarfile
import time
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from games import ci, game
from games.common import generated_dir, sha256, source_digest
from games.config import ConfigError
from support import game_fixture, python_command, temporary_directory


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = temporary_directory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.data = game_fixture(self.root)

    def write_config(self, data=None):
        import yaml
        (self.root / "project.yaml").write_text(yaml.safe_dump(data or self.data, sort_keys=False))

    def info(self):
        return {"engine": "Godot", "engine_version": "4.6.1", "actual_engine_version": "4.6.1.stable.fixture", "engine_binary": sys.executable, "host": game.host_name(), "architecture": "test-fixture"}

    def real_commands_with_import_stub(self):
        original = game._run
        def run(root, name, argv, **kwargs):
            if name == "import" or name.endswith("-import"):
                argv = [sys.executable, "-c", "print('fixture import, no actual engine')"]
            return original(root, name, argv, **kwargs)
        return run

    def execute_tests(self):
        with patch.object(game, "preflight", return_value=self.info()), patch.object(game, "_run", side_effect=self.real_commands_with_import_stub()):
            return game.game_test(self.root)

    def test_real_project_preamble_and_five_exact_presets_validate(self):
        other = self.root / "other"
        game_fixture(other, ("windows-x64", "linux-x64", "macos", "android", "ios"))
        self.assertEqual(len(game.validate_game(other)["platform"]["targets"]), 5)

    def test_project_with_a_multiline_input_map_validates(self):
        # Arrange: the [input] block exactly as the Godot editor saves it.
        project = self.root / "project.godot"
        project.write_text(project.read_text() + (
            '\n[input]\n\nmove_left={\n"deadzone": 0.5,\n'
            '"events": [Object(InputEventKey,"resource_local_to_scene":false,"keycode":0,"physical_keycode":65,"script":null)\n'
            ']\n}\n'))
        # Act
        parsed = game._cfg(project)
        # Assert
        self.assertEqual(game.validate_game(self.root)["engine"]["name"], "Godot")
        self.assertTrue(parsed["input"]["move_left"].startswith("{") and parsed["input"]["move_left"].endswith("}"))
        self.assertEqual(game._value(parsed["application"], "run/main_scene"), "res://src/main.tscn")

    def test_uid_main_scene_resolves_to_the_scene_that_declares_it(self):
        # Arrange: Godot 4.4+ stores the main scene by UID, not by path.
        (self.root / "src/main.tscn").write_text('[gd_scene format=3 uid="uid://b1fixture"]\n[node name="Main" type="Node"]\n')
        project = self.root / "project.godot"
        project.write_text(project.read_text().replace('"res://src/main.tscn"', '"uid://b1fixture"'))
        # Act / Assert
        self.assertEqual(game.validate_game(self.root)["engine"]["name"], "Godot")
        project.write_text(project.read_text().replace('"uid://b1fixture"', '"uid://missing"'))
        with self.assertRaisesRegex(ConfigError, "run/main_scene"):
            game.validate_game(self.root)

    def test_unclosed_or_duplicate_godot_config_is_rejected(self):
        project = self.root / "project.godot"
        original = project.read_text()
        for text in (original + '\n[input]\nmove_left={\n"deadzone": 0.5,\n',
                     original + 'config/name="Again"\n', original + "\n[application]\n"):
            with self.subTest(tail=text[len(original):][:20]):
                project.write_text(text)
                with self.assertRaisesRegex(ConfigError, "Cannot read project.godot"):
                    game.validate_game(self.root)

    def test_godot_zero_patch_version_matches_its_short_version_string(self):
        def confirms(expected, output):
            self.data["engine"]["version"] = expected
            completed = subprocess.CompletedProcess(["godot"], 0, stdout=output, stderr="")
            with patch.object(game, "engine_binary", return_value="godot"), patch.object(game.subprocess, "run", return_value=completed):
                try:
                    game.engine_version(self.data)
                    return True
                except ConfigError:
                    return False
        self.assertTrue(confirms("4.3.0", "4.3.stable.official.77dcf97d8\n"))
        self.assertTrue(confirms("4.2.2", "4.2.2.stable.official.15073afe3\n"))
        self.assertFalse(confirms("4.3.0", "4.3.1.stable.official.abc\n"))
        self.assertFalse(confirms("4.3.0", "4.30.stable.official.abc\n"))
        self.assertFalse(confirms("4.3.1", "4.3.stable.official.77dcf97d8\n"))

    def test_nested_folder_with_an_output_name_is_still_source(self):
        # Arrange: game code in a folder that happens to be called build/.
        placer = self.root / "src/build/placer.gd"
        placer.parent.mkdir(parents=True)
        placer.write_text("extends Node\n")
        before = source_digest(self.root)
        # Act / Assert: editing it changes the identity; root output does not.
        placer.write_text("extends Node2D\n")
        edited = source_digest(self.root)
        self.assertNotEqual(edited, before)
        (self.root / "build").mkdir()
        (self.root / "build/output.txt").write_text("generated")
        self.assertEqual(source_digest(self.root), edited)

    def test_private_files_are_excluded_in_any_letter_case(self):
        before = source_digest(self.root)
        for name in ("Credentials.json", "secret.PEM", "id.KEY", "server.P12", "CLAUDE.LOCAL.md"):
            (self.root / name).write_text("private\n")
        self.assertEqual(source_digest(self.root), before)

    def test_import_generated_sidecars_fail_with_their_cause(self):
        original = game._run
        def run(root, name, argv, **kwargs):
            if name == "import":
                argv = [sys.executable, "-c", "from pathlib import Path; Path('src/main.gd.uid').write_text('uid://fixture')"]
            return original(root, name, argv, **kwargs)
        with patch.object(game, "preflight", return_value=self.info()), patch.object(game, "_run", side_effect=run):
            with self.assertRaisesRegex(ConfigError, "commit them"):
                game.game_test(self.root)

    def test_unconfigured_project_is_rejected_without_creating_build(self):
        (self.root / "project.yaml").write_text('schema_version: 1\nframework:\n  version: "1.0.0"\n')
        for name, call in (("test", lambda: game.game_test(self.root)), ("build", lambda: game.game_build(self.root, "linux-x64")),
                           ("package", lambda: game.package_candidate(self.root, "linux-x64"))):
            with self.subTest(name):
                with self.assertRaises(ConfigError):
                    call()
        self.assertFalse((self.root / "build").exists())

    def test_held_lock_names_its_file_and_owner(self):
        generated_dir(self.root, "build")
        (self.root / "build/.games.lock").write_text("4242\n")
        with self.assertRaisesRegex(ValueError, r"pid 4242.*delete build/\.games\.lock"):
            game.game_test(self.root)

    def test_missing_export_template_blocks_the_target_before_any_build(self):
        templates = self.root / "templates/4.6.1.stable"
        with patch.object(game, "engine_version", return_value=("godot", "4.6.1.stable.official.fixture")), \
                patch.object(game, "godot_template_dirs", return_value=[templates]):
            with self.assertRaisesRegex(ConfigError, "BLOCKED: Godot export templates .*linux_release.x86_64"):
                game.preflight(self.root, self.data, "linux-x64")
            templates.mkdir(parents=True)
            (templates / "linux_release.x86_64").write_bytes(b"template")
            info = game.preflight(self.root, self.data, "linux-x64")
        # Preflight launches nothing, so it must not claim a runtime capability.
        self.assertTrue(info["runtime_capability"].startswith("NOT ASSESSED"))
        self.assertNotIn("capability", info)

    def test_custom_preset_template_is_checked_instead_of_the_default(self):
        presets = self.root / "export_presets.cfg"
        presets.write_text(presets.read_text() + 'custom_template/release="templates/custom.x86_64"\n')
        with patch.object(game, "engine_version", return_value=("godot", "4.6.1.stable.official.fixture")), \
                patch.object(game, "godot_template_dirs", return_value=[]):
            with self.assertRaisesRegex(ConfigError, "BLOCKED: .*custom export template that is missing"):
                game.preflight(self.root, self.data, "linux-x64")
            (self.root / "templates").mkdir()
            (self.root / "templates/custom.x86_64").write_bytes(b"template")
            game.preflight(self.root, self.data, "linux-x64")

    def test_template_directory_names_the_exact_build(self):
        with patch.object(game, "host_name", return_value="linux"), patch.dict(os.environ, {"XDG_DATA_HOME": "/data"}):
            self.assertEqual(game.godot_template_dirs("/usr/bin/godot", "4.7.2.stable.official.ed1daf0bf")[-1],
                             Path("/data/godot/export_templates/4.7.2.stable"))
            self.assertEqual(game.godot_template_dirs("/usr/bin/godot", "4.3.stable.official.77dcf97d8")[-1].name, "4.3.stable")
            self.assertEqual(game.godot_template_dirs("/usr/bin/godot", "4.7.2.stable.mono.official.x")[-1].name, "4.7.2.stable.mono")
            self.assertEqual(game.godot_template_dirs("/usr/bin/godot", "garbage"), [])
        with patch.object(game, "host_name", return_value="macos"):
            self.assertEqual(game.godot_template_dirs("/usr/bin/godot", "4.7.2.stable.official.x")[-1],
                             Path.home() / "Library/Application Support/Godot/export_templates/4.7.2.stable")

    def test_missing_and_wrong_platform_presets_fail(self):
        presets = self.root / "export_presets.cfg"
        original = presets.read_text()
        for text in (original.replace('platform="Linux"', 'platform="Windows Desktop"'), original.replace('name="Test linux-x64"', 'name="Missing"')):
            with self.subTest(text=text[:30]):
                presets.write_text(text)
                with self.assertRaises(ConfigError):
                    game.validate_game(self.root)

    def test_signing_and_wrong_target_architecture_are_rejected(self):
        other = self.root / "android"
        game_fixture(other, ("android",))
        presets = other / "export_presets.cfg"
        presets.write_text(presets.read_text().replace("package/signed=false", "package/signed=true"))
        with self.assertRaisesRegex(ConfigError, "package/signed=false"):
            game.validate_game(other)
        presets = self.root / "export_presets.cfg"
        presets.write_text(presets.read_text().replace('architecture="x86_64"', 'architecture="arm64"'))
        with self.assertRaisesRegex(ConfigError, "x86_64"):
            game.validate_game(self.root)

    def test_ci_never_reads_local_engine_or_target_override(self):
        (self.root / "project.local.yaml").write_text("engine:\n  name: Unity\n")
        self.assertEqual(game.validate_game(self.root, ci=True)["engine"]["name"], "Godot")
        with self.assertRaises(ConfigError):
            game.validate_game(self.root)

    def test_unknown_engine_toolchain_is_blocked_without_success_record(self):
        self.data["engine"]["path"] = "games-nonexistent-engine-123456789"
        self.write_config()
        with patch.dict("os.environ", {"GODOT": "games-nonexistent-engine-123456789"}):
            with self.assertRaisesRegex(ConfigError, "BLOCKED"):
                game.game_build(self.root, "linux-x64")
        self.assertFalse((self.root / "build/evidence/linux-x64.json").exists())

    def test_real_test_and_smoke_commands_produce_verified_evidence(self):
        result = self.execute_tests()
        self.assertEqual(result["tests_executed"], 1)
        self.assertEqual(result["target"], "headless")
        game.evidence_check(self.root, tests_only=True)
        self.assertIn("test fixture smoke executed", (self.root / "build/evidence/smoke.log").read_text())

    def test_source_change_invalidates_tests_but_story_status_does_not(self):
        self.execute_tests()
        story = self.root / "production/epics/EPIC-001/story-1.md"
        story.parent.mkdir(parents=True)
        story.write_text("Status: Complete\n")
        game.evidence_check(self.root, tests_only=True)
        (self.root / "src/main.tscn").write_text("changed executable scene\n")
        with self.assertRaisesRegex(ConfigError, "stale"):
            game.evidence_check(self.root, tests_only=True)

    def test_committed_addon_runner_is_part_of_game_input_identity(self):
        path = self.root / "addons/gdUnit4/bin/GdUnitCmdTool.gd"
        path.parent.mkdir(parents=True)
        path.write_text("original")
        before = source_digest(self.root)
        path.write_text("changed runner")
        self.assertNotEqual(before, source_digest(self.root))

    def test_callable_script_in_a_process_directory_stales_test_evidence(self):
        runner = self.root / ".claude/scripts/smoke.sh"
        runner.parent.mkdir(parents=True)
        runner.write_text("printf 'actual smoke adapter\\n'\n")
        self.data["commands"]["smoke"] = "bash .claude/scripts/smoke.sh"
        self.write_config()
        self.execute_tests()
        game.evidence_check(self.root, tests_only=True)
        runner.write_text("exit 8\n")
        with self.assertRaisesRegex(ConfigError, "stale"):
            game.evidence_check(self.root, tests_only=True)

    def test_nonzero_command_blocks_even_with_passing_report(self):
        self.data["commands"]["smoke"] = python_command("raise SystemExit(9)")
        self.write_config()
        with self.assertRaisesRegex(ConfigError, "exit 9"):
            self.execute_tests()
        record = json.loads((self.root / "build/evidence/tests.json").read_text())
        self.assertEqual(record["status"], "FAIL")
        with self.assertRaises(ConfigError):
            game.evidence_check(self.root, tests_only=True)

    def test_stale_report_cannot_make_zero_execution_pass(self):
        reports = self.root / "reports"
        reports.mkdir()
        (reports / "old.xml").write_text('<testsuite><testcase name="old"/></testsuite>')
        self.data["commands"]["test"] = python_command("print('no tests ran')")
        self.write_config()
        with self.assertRaisesRegex(ConfigError, "No JUnit"):
            self.execute_tests()

    def test_smoke_cannot_corrupt_an_earlier_passing_test_report(self):
        self.data["commands"]["smoke"] = python_command('from pathlib import Path; Path("reports/results.xml").write_text("<testsuite/>")')
        self.write_config()
        with self.assertRaisesRegex(ConfigError, "Zero tests"):
            self.execute_tests()

    def test_modified_log_or_new_report_invalidates_evidence(self):
        self.execute_tests()
        log = self.root / "build/evidence/smoke.log"
        log.write_text(log.read_text() + "tampered\n")
        with self.assertRaisesRegex(ConfigError, "log"):
            game.evidence_check(self.root, tests_only=True)
        self.execute_tests()
        (self.root / "reports/extra.xml").write_text('<testsuite><testcase name="extra"/></testsuite>')
        with self.assertRaisesRegex(ConfigError, "inventory"):
            game.evidence_check(self.root, tests_only=True)

    def test_junit_rejects_empty_skipped_failed_and_runner_errors(self):
        for xml in ('<testsuite tests="2"/>', '<testsuite><testcase><skipped/></testcase></testsuite>', '<testsuite><testcase><failure/></testcase></testsuite>', '<testsuites errors="1"><testsuite><testcase/></testsuite></testsuites>', '<testsuite tests="-1"><testcase/></testsuite>', '<!DOCTYPE x><testsuite><testcase/></testsuite>'):
            with self.subTest(xml=xml):
                path = self.root / "report.xml"
                path.write_text(xml)
                with self.assertRaises(ConfigError):
                    game.junit_counts([path])

    def test_timeout_is_a_failed_execution_with_a_retained_log(self):
        result = game._run(self.root, "timeout", [sys.executable, "-c", "import time; time.sleep(10)"], timeout=1)
        self.assertEqual(result["exit_code"], 124)
        self.assertIn("TIMEOUT", (self.root / result["log"]).read_text())

    def test_timeout_stops_shell_descendants_before_releasing_output(self):
        child = 'from pathlib import Path; import time; time.sleep(2); Path("build/escaped-child").write_text("still running")'
        parent = f"import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', {child!r}]); time.sleep(10)"
        result = game._run(self.root, "descendant-timeout", [shutil.which("bash"), "-c", python_command(parent)], timeout=1)
        self.assertEqual(result["exit_code"], 124)
        time.sleep(1.5)
        self.assertFalse((self.root / "build/escaped-child").exists())

    def test_native_executable_and_resources_are_required(self):
        directory = generated_dir(self.root, "build") / "linux-x64"
        directory.mkdir()
        executable = directory / "game.x86_64"
        raw = bytearray(64)
        raw[:6] = b"\x7fELF\x02\x01"
        raw[18:20] = b">\0"
        executable.write_bytes(raw)
        executable.chmod(0o755)
        with self.assertRaisesRegex(ConfigError, "pck"):
            game.inspect_artifact(self.root, "linux-x64", executable, engine="Godot")
        executable.with_suffix(".pck").write_bytes(b"GDPCfixture")
        self.assertEqual(len(game.inspect_artifact(self.root, "linux-x64", executable, engine="Godot")), 2)
        executable.write_bytes(b"not an ELF")
        with self.assertRaisesRegex(ConfigError, "ELF"):
            game.inspect_artifact(self.root, "linux-x64", executable, engine="Godot")

    def test_successful_exit_cannot_reuse_a_stale_target_artifact(self):
        directory = generated_dir(self.root, "build") / "linux-x64"
        directory.mkdir()
        (directory / "game.x86_64").write_bytes(b"old stale output")
        original = game._run
        def no_build(root, name, argv, **kwargs):
            return original(root, name, [sys.executable, "-c", "print('no artifact produced')"], **kwargs)
        with patch.object(game, "preflight", return_value=self.info()), patch.object(game, "_run", side_effect=no_build):
            with self.assertRaisesRegex(ConfigError, "No nonempty artifact"):
                game.game_build(self.root, "linux-x64")
        record = json.loads((self.root / "build/evidence/linux-x64.json").read_text())
        self.assertEqual(record["status"], "FAIL")
        self.assertFalse((directory / "game.x86_64").exists())

    def test_package_round_trip_preserves_modes_evidence_and_full_inventory(self):
        self.execute_tests()
        original = game._run
        def build_fixture(root, name, argv, **kwargs):
            code = "print('fixture import')"
            if name == "linux-x64-build":
                code = 'from pathlib import Path; p=Path("build/linux-x64/game.x86_64"); b=bytearray(64); b[:6]=bytes([127,69,76,70,2,1]); b[18:20]=bytes([62,0]); p.write_bytes(b); p.chmod(493); p.with_suffix(".pck").write_bytes(b"GDPCfixture")'
            return original(root, name, [sys.executable, "-c", code], **kwargs)
        with patch.object(game, "preflight", return_value=self.info()), patch.object(game, "_run", side_effect=build_fixture):
            game.game_build(self.root, "linux-x64")
        game.evidence_check(self.root, target="linux-x64")
        package, checksum = game.package_candidate(self.root, "linux-x64")
        before = package.read_bytes()
        self.assertEqual(checksum.read_text(), f"{sha256(package)}  {package.name}\n")
        game.package_candidate(self.root, "linux-x64")
        self.assertEqual(package.read_bytes(), before)
        with temporary_directory() as restored_directory:
            restored = Path(restored_directory)
            game_fixture(restored)
            with tarfile.open(package, "r:gz") as archive:
                members = archive.getmembers()
                self.assertTrue(all(member.isfile() for member in members))
                self.assertIn("reports/results.xml", archive.getnames())
                executable = archive.getmember("build/linux-x64/game.x86_64")
                self.assertEqual(executable.mode, (self.root / executable.name).stat().st_mode & 0o777)
                if os.name != "nt":
                    self.assertTrue(executable.mode & 0o111)
                # Members are produced by the reviewed packager above, and all
                # are regular files within these asserted output roots.
                self.assertTrue(all(member.name.startswith(("build/", "reports/")) and ".." not in Path(member.name).parts for member in members))
                if hasattr(tarfile, "data_filter"):
                    archive.extractall(restored, filter="data")
                else:
                    archive.extractall(restored)
            game.evidence_check(restored, target="linux-x64")
        record_path = self.root / "build/evidence/linux-x64.json"
        record = json.loads(record_path.read_text())
        record["files"] = [item for item in record["files"] if item["path"].endswith("LICENSE")]
        record_path.write_text(json.dumps(record))
        with self.assertRaisesRegex(ConfigError, "inventory"):
            game.evidence_check(self.root, target="linux-x64")
        with self.assertRaisesRegex(ConfigError, "inventory"):
            game.package_candidate(self.root, "linux-x64")
        (self.root / "build/linux-x64/game.x86_64").unlink()
        with self.assertRaisesRegex(ConfigError, "No nonempty artifact"):
            game.evidence_check(self.root, target="linux-x64")

    def test_unity_editor_version_pin_must_match_the_whole_line(self):
        self.data["engine"] = {"name": "Unity", "version": "6000.0.40f1", "language": "C#"}
        self.data["build"]["targets"]["linux-x64"] = {
            "command": [sys.executable, "tools/build.py"], "artifact": "build/linux-x64/game.x86_64",
        }
        self.write_config()
        (self.root / "Assets").mkdir()
        (self.root / "tools").mkdir()
        (self.root / "tools/build.py").write_text("# Native build adapter fixture\n")
        version = self.root / "ProjectSettings/ProjectVersion.txt"
        version.parent.mkdir()
        version.write_text("m_EditorVersion: 6000.0.40f1\n")
        game.validate_game(self.root)
        version.write_text("m_EditorVersion: 6000.0.40f10\n")
        with self.assertRaisesRegex(ConfigError, "exact engine.version"):
            game.validate_game(self.root)

    def test_windows_requires_amd64_pe_not_a_renamed_file(self):
        directory = generated_dir(self.root, "build") / "windows-x64"
        directory.mkdir()
        executable = directory / "game.exe"
        raw = bytearray(128)
        raw[:2] = b"MZ"
        struct.pack_into("<I", raw, 0x3C, 64)
        raw[64:70] = b"PE\0\0d\x86"
        executable.write_bytes(raw)
        game.inspect_artifact(self.root, "windows-x64", executable, engine="Unity")
        raw[68:70] = b"L\x01"
        executable.write_bytes(raw)
        with self.assertRaisesRegex(ConfigError, "x86-64"):
            game.inspect_artifact(self.root, "windows-x64", executable, engine="Unity")

    def test_android_zip_requires_manifest_native_library_and_content(self):
        directory = generated_dir(self.root, "build") / "android"
        directory.mkdir()
        apk = directory / "game.apk"
        with zipfile.ZipFile(apk, "w") as archive:
            archive.writestr("AndroidManifest.xml", b"fixture manifest")
            native = bytearray(64)
            native[:6] = b"\x7fELF\x02\x01"
            native[18:20] = b"\xb7\0"
            archive.writestr("lib/arm64-v8a/libgodot.so", native)
        with self.assertRaisesRegex(ConfigError, "game assets"):
            game.inspect_artifact(self.root, "android", apk, engine="Godot")
        with zipfile.ZipFile(apk, "a") as archive:
            archive.writestr("assets/game.pck", b"GDPCfixture")
        game.inspect_artifact(self.root, "android", apk, engine="Godot")
        with zipfile.ZipFile(apk, "w") as archive:
            archive.writestr("AndroidManifest.xml", b"fixture manifest")
            archive.writestr("lib/arm64-v8a/libgodot.so", b"not an arm64 executable")
            archive.writestr("assets/game.pck", b"GDPCfixture")
        with self.assertRaisesRegex(ConfigError, "arm64 native"):
            game.inspect_artifact(self.root, "android", apk, engine="Godot")

    def test_ci_has_exact_matrix_dependencies_pins_and_no_credentials(self):
        import yaml
        workflow = yaml.safe_load(ci.render(self.data))
        self.assertEqual(workflow["permissions"], {"contents": "read"})
        self.assertEqual(workflow["jobs"]["build"]["needs"], ["tests"])
        self.assertEqual(workflow["jobs"]["build"]["strategy"]["matrix"]["include"], [{"target": "linux-x64", "runner": "ubuntu-24.04"}])
        for job in workflow["jobs"].values():
            for step in job["steps"]:
                if "uses" in step:
                    self.assertRegex(step["uses"], r"@[a-f0-9]{40}$")
        self.assertNotIn("secrets.", ci.render(self.data))
        self.assertNotIn("claude ", ci.render(self.data))

    def test_generated_ci_passes_the_frameworks_own_strict_yaml_lint(self):
        # The engine step is shared by the tests and build jobs; it must not be
        # written as an anchor/alias, which load_config (and make lint) rejects.
        from games.config import load_config
        self.data["platform"]["targets"] = ["linux-x64"]
        text = ci.render(self.data)
        self.assertNotRegex(text, r"[&*]id\d+")
        path = self.root / "game-ci.yml"
        path.write_text(text, encoding="utf-8")
        workflow = load_config(path)
        self.assertEqual(workflow["jobs"]["tests"]["steps"][3], workflow["jobs"]["build"]["steps"][3])

    def test_ci_generation_is_idempotent_and_never_overwrites_custom_workflow(self):
        path = ci.generate(self.root)
        ci.generate(self.root, check=True)
        path.write_text(path.read_text() + "# drift\n")
        with self.assertRaisesRegex(ConfigError, "stale"):
            ci.generate(self.root, check=True)
        path.write_text("name: custom\n")
        with self.assertRaisesRegex(ConfigError, "user-owned"):
            ci.generate(self.root)
        self.assertEqual(path.read_text(), "name: custom\n")

    def test_previous_tests_workflow_requires_explicit_migration(self):
        folder = self.root / ".github/workflows"
        folder.mkdir(parents=True)
        (folder / "tests.yml").write_text("name: existing\n")
        with self.assertRaisesRegex(ConfigError, "Migrate"):
            ci.generate(self.root)

    def test_dotnet_or_mixed_godot_does_not_get_incompatible_hosted_ci(self):
        for primary, secondary in (("C#", []), ("GDScript", ["C#"])):
            data = copy.deepcopy(self.data)
            data["engine"]["language"] = primary
            data["engine"]["secondary_languages"] = secondary
            with self.subTest(primary=primary, secondary=secondary), self.assertRaises(ConfigError):
                ci.render(data)


if __name__ == "__main__":
    unittest.main()
