"""Offline integration tests with a real subprocess and explicitly synthetic outputs."""
from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import shutil
import sys
import subprocess
import zipfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import bootstrap
from games import assets, distribution, game
from games.common import sha256
from games.config import ConfigError, load_project, validate_local
from support import temporary_directory
from asset_support import request_fixture, fake_provider_script, handoff, write_yaml


class AssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = temporary_directory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data, self.request_path, self.request = request_fixture(self.root)
        self.provider = self.root / "fixture-provider.py"
        fake_provider_script(self.provider)
        self.info = {"provider": "3dcodeverse", "revision": "a"*40,
                     "version": "fixture-only", "python": "3.13",
                     "entrypoint": "synthetic_fixture:main"}
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(mock.patch.dict(os.environ, {"CI": "", "GITHUB_ACTIONS": ""}))

    def execute(self, *, exit_code=0, delay=0):
        fake_provider_script(self.provider, exit_code=exit_code, delay=delay)
        with mock.patch.object(assets, "_probe", return_value=self.info), \
             mock.patch.object(assets, "_provider_command", return_value=[sys.executable, str(self.provider)]):
            receipt = assets.generate(self.root, self.request_path, execute=True)
        runs = list((self.root/"build/asset-runs").iterdir())
        return runs[-1], receipt

    def candidate(self):
        run, receipt = self.execute()
        handoff_path, mapping = handoff(self.root, run)
        result = assets.collect(self.root, self.request_path, handoff_path)
        return result, run, handoff_path, mapping

    def review(self, candidate, **changes):
        path = "design/assets/reviews/ASSET-001.yaml"
        record = {"schema_version": 1, "candidate_sha256": sha256(candidate/"evidence.json"),
                  "decision": "approved", "reviewer": "Synthetic test reviewer, not production approval",
                  "reviewed_at": datetime.now(timezone.utc).isoformat(),
                  "notes": "Synthetic fixture checks approval binding, not actual visual quality or rights."}
        record.update(changes)
        write_yaml(self.root/path, record)
        return path

    def test_default_is_preview_without_provider_or_output_execution(self):
        with mock.patch.object(assets, "_probe", side_effect=AssertionError("must not probe")):
            result = assets.generate(self.root, self.request_path)
        self.assertFalse(result["execute"])
        self.assertFalse((self.root/"build").exists())
        self.assertIn("make", result["command"])
        self.assertEqual(result["command"][-4:], ["--track", "static_object", "--language", "blender"])

    def test_disabled_generation_fails_without_invoking_provider(self):
        self.data["assets"]["enabled"] = False
        write_yaml(self.root/"project.yaml", self.data)
        with mock.patch.object(assets, "_probe", side_effect=AssertionError("not called")), \
             self.assertRaisesRegex(ValueError, "disabled"):
            assets.generate(self.root, self.request_path, execute=True)

    def test_live_generation_is_blocked_in_ci_even_with_execute(self):
        with mock.patch.dict(os.environ, {"CI": "true"}), \
             mock.patch.object(assets, "_probe", side_effect=AssertionError("not called")), \
             self.assertRaisesRegex(ValueError, "forbidden in CI"):
            assets.generate(self.root, self.request_path, execute=True)

    def test_prompt_is_one_literal_argv_item_not_a_shell_command(self):
        self.request["prompt"] = "A cube; $(touch should-not-exist)\nUse approved geometry."
        write_yaml(self.root/self.request_path, self.request)
        result = assets.generate(self.root, self.request_path)
        self.assertIn(self.request["prompt"], result["command"])
        self.assertFalse((self.root/"should-not-exist").exists())

    def test_full_handoff_staging_cleanup_and_offline_revalidation(self):
        candidate, run, _, _ = self.candidate()
        evidence = assets.verify_bundle(self.root, candidate)
        self.assertEqual(evidence["measurements"]["triangles"], 1)
        source = candidate / evidence["sources"][0]
        self.assertIn("raise RuntimeError", source.read_text())
        target = assets.stage(self.root, candidate.relative_to(self.root).as_posix(), self.review(candidate))
        self.assertEqual(target.read_bytes(), (candidate/"model.glb").read_bytes())
        bootstrap.clean(self.root)
        self.assertFalse((self.root/"build").exists())
        with mock.patch.object(assets, "_probe", side_effect=AssertionError("offline gate")):
            self.assertEqual(assets.check_staged(self.root),
                             {"status": "STAGED_EVIDENCE_VERIFIED", "assets": 1})
            game.validate_game(self.root, ci=True)

    def test_staged_evidence_survives_source_archive_roundtrip(self):
        candidate, _, _, _ = self.candidate()
        assets.stage(self.root, candidate.relative_to(self.root).as_posix(), self.review(candidate))
        for name, text in {"Makefile": "help:\\n",
                           "tools/games_cli.py": "# Fixture", ".claude/settings.json": "{}"}.items():
            path = self.root/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        (self.root/"reports").mkdir()
        (self.root/"reports/transient.xml").write_text("exclude me")
        # Exercise Git-backed enumeration as well as filesystem fallback.
        (self.root/".gitignore").write_text("*.log\\n!/artifacts/assets/*/candidate/generation.log\\n")
        with temporary_directory() as folder:
            for git_backed in (False, True):
                if git_backed:
                    subprocess.run(["git", "init", "-q", str(self.root)], check=True)
                with self.subTest(git_backed=git_backed):
                    archive = distribution.build(self.root)[0]
                    destination = Path(folder)/str(git_backed)
                    with zipfile.ZipFile(archive) as bundle:
                        self.assertIn("games-1.0.0/artifacts/assets/ASSET-001/candidate/generation.log", bundle.namelist())
                        self.assertIn("games-1.0.0/artifacts/assets/ASSET-001/candidate/reports/provider-record.json", bundle.namelist())
                        self.assertFalse(any("transient.xml" in name for name in bundle.namelist()))
                        bundle.extractall(destination)
                    extracted = destination/"games-1.0.0"
                    self.assertEqual(assets.check_staged(extracted)["assets"], 1)
                    game.validate_game(extracted, ci=True)

    def test_successful_execution_alone_does_not_accept_an_asset(self):
        run, receipt = self.execute()
        self.assertEqual(receipt["status"], "RUN_EXECUTED")
        self.assertFalse((self.root/"artifacts/assets").exists())
        self.assertFalse((self.root/"assets/art/generated").exists())
        self.assertTrue((run/"generation.log").is_file())

    def test_failed_subprocess_is_recorded_and_cannot_be_collected(self):
        with self.assertRaisesRegex(ValueError, "EXECUTION_FAILED"):
            self.execute(exit_code=7)
        run = next((self.root/"build/asset-runs").iterdir())
        receipt = json.loads((run/"generation.json").read_text())
        self.assertEqual(receipt["execution"]["exit_code"], 7)
        mapping, _ = handoff(self.root, run)
        with self.assertRaisesRegex(ValueError, "unsuccessful|stale"):
            assets.collect(self.root, self.request_path, mapping)

    def test_timeout_fails_retains_evidence_and_releases_lock(self):
        self.data["assets"]["timeout_seconds"] = 1
        write_yaml(self.root/"project.yaml", self.data)
        with self.assertRaises(ValueError):
            self.execute(delay=3)
        run = next((self.root/"build/asset-runs").iterdir())
        receipt = json.loads((run/"generation.json").read_text())
        self.assertNotEqual(receipt["execution"]["exit_code"], 0)
        self.assertFalse((self.root/"build/.games.lock").exists())

    def test_changed_canonical_spec_invalidates_existing_candidates(self):
        candidate, _, _, _ = self.candidate()
        (self.root/self.request["spec"]["path"]).write_text("Changed decisions")
        with self.assertRaisesRegex(ValueError, "canonical input"):
            assets.verify_bundle(self.root, candidate)

    def test_changed_canonical_request_invalidates_candidate(self):
        candidate, _, _, _ = self.candidate()
        self.request["prompt"] += " Changed."
        write_yaml(self.root/self.request_path, self.request)
        with self.assertRaisesRegex(ValueError, "request has changed"):
            assets.verify_bundle(self.root, candidate)

    def test_changed_policy_pin_invalidates_candidate(self):
        candidate, _, _, _ = self.candidate()
        self.data["assets"]["codeverse"]["revision"] = "b"*40
        write_yaml(self.root/"project.yaml", self.data)
        with self.assertRaisesRegex(ValueError, "policy"):
            assets.verify_bundle(self.root, candidate)

    def test_machine_paths_do_not_invalidate_asset_policy(self):
        before = assets.policy_digest(self.data)
        self.data["assets"]["codeverse"]["python"] = "/other/python"
        self.data["assets"]["codeverse"]["checkout"] = "/other/checkout"
        self.assertEqual(before, assets.policy_digest(self.data))

    def test_unknown_license_and_missing_provenance_are_blocked(self):
        run, _ = self.execute()
        path, mapping = handoff(self.root, run)
        for rights in ({"license_id": "NOT-APPROVED", "provenance": mapping["rights"]["provenance"]},
                       {"license_id": "CC0-1.0", "provenance": "design/assets/missing.md"}):
            mapping["rights"] = rights
            write_yaml(self.root/path, mapping)
            with self.subTest(rights=rights), self.assertRaises(ValueError):
                assets.collect(self.root, self.request_path, path)

    def test_duplicate_render_bytes_are_rejected(self):
        run, _ = self.execute()
        path, mapping = handoff(self.root, run)
        (run/"workspace/output/side.png").write_bytes((run/"workspace/output/front.png").read_bytes())
        with self.assertRaisesRegex(ValueError, "same image bytes"):
            assets.collect(self.root, self.request_path, path)

    def test_invalid_render_headers_are_rejected(self):
        run, _ = self.execute()
        path, _ = handoff(self.root, run)
        (run/"workspace/output/front.png").write_text("This is not a render")
        with self.assertRaises(ValueError):
            assets.collect(self.root, self.request_path, path)

    def test_source_code_cannot_be_replaced_with_a_readme(self):
        run, _ = self.execute()
        path, mapping = handoff(self.root, run)
        (run/"workspace/output/readme.md").write_text("No executable source")
        mapping["sources"] = ["workspace/output/readme.md"]
        write_yaml(self.root/path, mapping)
        with self.assertRaisesRegex(ValueError, "executable generation source"):
            assets.collect(self.root, self.request_path, path)

    def test_hidden_private_source_and_path_traversal_are_blocked(self):
        run, _ = self.execute()
        path, mapping = handoff(self.root, run)
        for name in ("workspace/output/.env", "../fixture-provider.py", "workspace/../../project.yaml"):
            mapping["sources"] = [name]
            write_yaml(self.root/path, mapping)
            with self.subTest(name=name), self.assertRaises(ValueError):
                assets.collect(self.root, self.request_path, path)

    def test_symlink_asset_payload_is_rejected(self):
        run, _ = self.execute()
        path, _ = handoff(self.root, run)
        model = run/"workspace/output/model.glb"
        original = model.read_bytes()
        model.unlink()
        outside = self.root/"outside.glb"
        outside.write_bytes(original)
        try:
            model.symlink_to(outside)
        except OSError:
            # Windows environments without symlink privileges still exercise the
            # deterministic path policy through a mocked symlink observation.
            model.write_bytes(original)
            original_check = Path.is_symlink
            with mock.patch.object(Path, "is_symlink", lambda p: p == model or original_check(p)), \
                 self.assertRaises(ValueError):
                assets.collect(self.root, self.request_path, path)
        else:
            with self.assertRaises(ValueError):
                assets.collect(self.root, self.request_path, path)

    def test_malformed_execution_metadata_is_rejected_as_data(self):
        run, _ = self.execute()
        path, _ = handoff(self.root, run)
        receipt_path = run/"generation.json"
        original = json.loads(receipt_path.read_text())
        for change in (None, [], {"exit_code": False}):
            record = deepcopy(original)
            record["execution"] = change
            receipt_path.write_text(json.dumps(record))
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "Malformed"):
                assets.collect(self.root, self.request_path, path)

    def test_non_object_provider_record_is_rejected(self):
        run, _ = self.execute()
        path, _ = handoff(self.root, run)
        (run/"workspace/output/record.json").write_text("[]")
        with self.assertRaisesRegex(ValueError, "JSON object"):
            assets.collect(self.root, self.request_path, path)

    def test_tampered_or_extra_bundle_files_are_rejected(self):
        candidate, _, _, _ = self.candidate()
        evidence = assets.verify_bundle(self.root, candidate)
        for relative in ("generation.log", evidence["sources"][0], "injected.py"):
            path = candidate/relative
            original = path.read_bytes() if path.exists() else None
            path.write_text("tampered")
            with self.subTest(relative=relative), self.assertRaisesRegex(ValueError, "inventory"):
                assets.verify_bundle(self.root, candidate)
            if original is None:
                path.unlink()
            else:
                path.write_bytes(original)

    def test_altered_measurements_are_recomputed_even_with_unchanged_payload(self):
        candidate, _, _, _ = self.candidate()
        path = candidate/"evidence.json"
        data = json.loads(path.read_text())
        data["measurements"]["triangles"] = 0
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "measurements"):
            assets.verify_bundle(self.root, candidate)

    def test_float_noise_in_stored_measurements_passes_but_real_change_fails(self):
        # Interpreters may differ in the last bit; that is not a geometry change.
        candidate, _, _, _ = self.candidate()
        path = candidate/"evidence.json"
        original = json.loads(path.read_text())
        value = original["measurements"]["bounds_max_m"][0]
        noisy = deepcopy(original)
        noisy["measurements"]["bounds_max_m"][0] = math.nextafter(value, math.inf)
        path.write_text(json.dumps(noisy))
        self.assertEqual(assets.verify_bundle(self.root, candidate)["measurements"]["triangles"], 1)
        for change in (("bounds_max_m", value + 1e-6), ("bounds_max_m", str(value)), ("triangles", 1.0)):
            record = deepcopy(original)
            key, replacement = change
            if key == "triangles":
                record["measurements"][key] = replacement
            else:
                record["measurements"][key][0] = replacement
            path.write_text(json.dumps(record))
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "measurements"):
                assets.verify_bundle(self.root, candidate)

    def test_handoff_run_must_be_a_direct_generation_workspace(self):
        # Generated code can write below its workspace; a planted copy of the
        # receipt there must not stand in for the Gamestudio-written run record.
        run, _ = self.execute()
        forged = run/"workspace/forged"
        (forged/"workspace").mkdir(parents=True)
        for name in ("generation.json", "generation.log"):
            shutil.copyfile(run/name, forged/name)
        shutil.copytree(run/"workspace/output", forged/"workspace/output")
        path, _ = handoff(self.root, forged)
        with self.assertRaisesRegex(ValueError, "direct"):
            assets.collect(self.root, self.request_path, path)
        self.assertFalse((self.root/"build/asset-candidates").exists())

    def test_interrupted_staging_removes_only_its_partial_output(self):
        candidate, _, _, _ = self.candidate()
        review = self.review(candidate)
        target = self.root/self.request["destination"]
        neighbour = target.parent/"existing_user_asset.glb"
        neighbour.parent.mkdir(parents=True)
        neighbour.write_text("Existing user-owned asset")
        for error in (KeyboardInterrupt(), RuntimeError("simulated crash")):
            with self.subTest(error=type(error).__name__):
                with mock.patch.object(assets, "check_staged", side_effect=error), \
                     self.assertRaises(type(error)):
                    assets.stage(self.root, candidate.relative_to(self.root).as_posix(), review)
                self.assertFalse((self.root/"artifacts/assets/ASSET-001").exists())
                self.assertFalse(target.exists())
                self.assertEqual(neighbour.read_text(), "Existing user-owned asset")
                self.assertFalse((self.root/"build/.games.lock").exists())
        # Nothing is wedged: a later uninterrupted stage succeeds.
        assets.stage(self.root, candidate.relative_to(self.root).as_posix(), review)
        self.assertEqual(assets.check_staged(self.root)["assets"], 1)

    def test_os_junk_files_are_ignored_but_other_extra_files_fail(self):
        candidate, _, _, _ = self.candidate()
        assets.stage(self.root, candidate.relative_to(self.root).as_posix(), self.review(candidate))
        staged = self.root/"artifacts/assets/ASSET-001"
        # Godot imports everything under res:// unless the folder is ignored.
        self.assertEqual((self.root/"artifacts/.gdignore").read_bytes(), b"")
        self.assertTrue((self.root/"build/asset-candidates/.gdignore").is_file())
        for path in (self.root/"artifacts/assets/.DS_Store", staged/"Thumbs.db",
                     staged/"candidate/desktop.ini", staged/"candidate/renders/.ds_store",
                     staged/"candidate/source/THUMBS.DB", candidate/"Desktop.INI"):
            path.write_bytes(b"\0Finder/Explorer metadata")
        self.assertEqual(assets.check_staged(self.root)["assets"], 1)
        assets.verify_bundle(self.root, candidate)
        for extra, message in (("candidate/renders/00-front.png.import", "inventory"),
                               ("candidate/notes.txt", "inventory"), ("notes.txt", "unexpected")):
            path = staged/extra
            path.write_text("not OS metadata")
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, message):
                assets.check_staged(self.root)
            path.unlink()

    def test_private_names_and_suffixes_are_matched_case_insensitively(self):
        run, _ = self.execute()
        path, mapping = handoff(self.root, run)
        for name in ("Credentials.json", "SECRETS.JSON", "Project.Local.YAML",
                     "secret.PEM", "id.KEY", "server.P12"):
            (run/"workspace/output"/name).write_text("{}")
            mapping["measurements"] = ["workspace/output/"+name]
            write_yaml(self.root/path, mapping)
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "[Pp]rivate"):
                assets.collect(self.root, self.request_path, path)

    def test_execution_receipt_does_not_retain_machine_paths(self):
        run, receipt = self.execute()
        self.assertEqual(receipt["execution"]["command"], [Path(sys.executable).name, "fixture-provider.py"])
        text = (run/"generation.json").read_text()
        self.assertNotIn(str(self.root), text)
        self.assertNotIn(str(Path(sys.executable).parent), text)

    def test_public_command_keeps_argument_structure_without_paths(self):
        home = "C:/operator" if sys.platform == "win32" else "/home/operator"
        argv = [f"{home}/provider-venv/bin/python", str(assets.TOOLS/"codeverse_bridge.py"),
                "--checkout", f"{home}/src/3dcodeverse", "--revision", "a"*40,
                "--", "make", "/literal prompt text, not a path", "--track", "static_object"]
        self.assertEqual(assets._public_command(self.root, argv),
                         ["python", "codeverse_bridge.py", "--checkout", "3dcodeverse",
                          "--revision", "a"*40, "--", "make", "/literal prompt text, not a path",
                          "--track", "static_object"])
        self.assertEqual(assets._public_command(assets.TOOLS.parent, argv)[1], "tools/codeverse_bridge.py")

    def test_review_timestamps_use_one_portable_iso_subset(self):
        # Python 3.11+ fromisoformat accepts forms 3.10 rejects; acceptance of a
        # committed review must not depend on the CI interpreter.
        path = "design/assets/reviews/ASSET-001.yaml"
        base = {"schema_version": 1, "candidate_sha256": "0"*64, "decision": "approved",
                "reviewer": "Synthetic reviewer", "notes": "Synthetic timestamp parsing fixture."}
        accepted = ("2026-10-17T12:00:00Z", "2026-10-17T12:00:00+0530", "2026-10-17T12:00:00.5-07:00",
                    "2026-10-17 12:00+00:00", datetime.now(timezone.utc).isoformat())
        rejected = ("2026-10-17T12:00:00", "20261017T120000Z", "2026-W42-1T12:00Z",
                    "2026-13-01T00:00:00Z", "2026-10-17T12:00:00+05", "yesterday")
        for value in accepted + rejected:
            write_yaml(self.root/path, {**base, "reviewed_at": value})
            with self.subTest(value=value):
                if value in accepted:
                    self.assertEqual(assets._review(self.root, path, "0"*64)["reviewed_at"], value)
                else:
                    with self.assertRaisesRegex(ValueError, "ISO-8601"):
                        assets._review(self.root, path, "0"*64)

    def test_review_must_approve_exact_evidence_with_timezone(self):
        candidate, _, _, _ = self.candidate()
        changes = [
            {"candidate_sha256": "0"*64}, {"decision": "pending"},
            {"reviewed_at": "2026-10-17T12:00:00"}, {"reviewer": ""},
        ]
        for change in changes:
            with self.subTest(change=change), self.assertRaises(ValueError):
                assets.stage(self.root, candidate.relative_to(self.root).as_posix(), self.review(candidate, **change))
        self.assertFalse((self.root/self.request["destination"]).exists())

    def test_staging_never_overwrites_an_existing_game_asset(self):
        candidate, _, _, _ = self.candidate()
        target = self.root/self.request["destination"]
        target.parent.mkdir(parents=True)
        target.write_text("Existing user-owned asset")
        with self.assertRaisesRegex(ValueError, "overwrite"):
            assets.stage(self.root, candidate.relative_to(self.root).as_posix(), self.review(candidate))
        self.assertEqual(target.read_text(), "Existing user-owned asset")

    def test_changed_staged_asset_blocks_game_validation(self):
        candidate, _, _, _ = self.candidate()
        target = assets.stage(self.root, candidate.relative_to(self.root).as_posix(), self.review(candidate))
        game.validate_game(self.root, ci=True)
        target.write_text("changed")
        with self.assertRaisesRegex(ValueError, "Staged engine asset"):
            game.validate_game(self.root, ci=True)

    def test_staged_review_tampering_fails(self):
        candidate, _, _, _ = self.candidate()
        assets.stage(self.root, candidate.relative_to(self.root).as_posix(), self.review(candidate))
        path = self.root/"artifacts/assets/ASSET-001/review.yaml"
        path.write_text(path.read_text().replace("approved", "pending"))
        with self.assertRaises(ValueError):
            assets.check_staged(self.root)

    def test_absent_optional_assets_are_not_reported_as_tested(self):
        self.assertEqual(assets.check_staged(self.root), {"status": "NOT_CONFIGURED", "assets": 0})

    def test_local_provider_paths_allowed_but_policy_cannot_be_overridden(self):
        validate_local({"assets": {"codeverse": {"python": "/opt/python", "checkout": "/opt/provider"}}})
        for setting in ({"enabled": True}, {"allowed_licenses": ["CC0-1.0"]},
                        {"codeverse": {"revision": "b"*40}}, {"timeout_seconds": 3600}):
            with self.subTest(setting=setting), self.assertRaises(ConfigError):
                validate_local({"assets": setting})

    def test_invalid_request_fields_and_budgets_are_rejected(self):
        variants = [{"id": "not-an-asset"}, {"track": "unknown"}, {"track": "scene"}, {"language": "threejs"}, {"prompt": "--help"},
                    {"budgets": {**self.request["budgets"], "max_triangles": True}},
                    {"budgets": {**self.request["budgets"], "max_extent_m": [10**400, 1, 1]}},
                    {"destination": "../outside.glb"}, {"unknown": "ignored?"}]
        for changes in variants:
            value = deepcopy(self.request)
            value.update(changes)
            write_yaml(self.root/self.request_path, value)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                assets.load_request(self.root, self.request_path)

    def test_articulated_intake_is_explicitly_unsupported(self):
        self.request.update({"track": "articulated_object", "language": "urdf_blender"})
        write_yaml(self.root/self.request_path, self.request)
        with self.assertRaisesRegex(ValueError, "articulated"):
            assets.collect(self.root, self.request_path, "absent.yaml")

    def test_provider_checkout_cannot_live_inside_game_source(self):
        self.data["assets"]["codeverse"]["checkout"] = str(self.root/"provider")
        with self.assertRaisesRegex(ValueError, "outside"):
            assets._provider_command(self.root, self.data, ["make", "fixture"])

    def test_provider_host_check_is_separate_from_game_targets(self):
        with mock.patch.object(assets.platform, "system", return_value="Windows"), \
             self.assertRaisesRegex(ValueError, "Linux x86-64"):
            assets._probe(self.root, self.data)


if __name__ == "__main__":
    unittest.main()
