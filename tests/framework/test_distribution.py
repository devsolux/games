"""Reproducibility, safe installation and non-destructive cleanup checks."""

import hashlib
import json
from pathlib import Path
import sys
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from games import distribution
from games.common import generated_dir, output_lock, safe_path
from bootstrap import clean
from support import framework_fixture, temporary_directory


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.temporary = temporary_directory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.root = self.base / "studio"
        self.root.mkdir()
        framework_fixture(self.root)

    def test_archive_bytes_and_checksums_are_reproducible(self):
        outputs = distribution.build(self.root)
        first = [path.read_bytes() for path in outputs]
        self.assertEqual(first, [path.read_bytes() for path in distribution.build(self.root)])
        self.assertIn(hashlib.sha256(first[0]).hexdigest(), first[2].decode())

    def test_archive_manifest_covers_files_and_preserves_addon_runner(self):
        (self.root / "VERSION").write_text("0.0.0\n")
        archive_path = distribution.build(self.root)[0]
        with zipfile.ZipFile(archive_path) as archive:
            prefix = "games-1.0.0/"
            manifest = json.loads(archive.read(prefix + "MANIFEST.json"))
            self.assertEqual(manifest["version"], "1.0.0")
            self.assertNotIn("VERSION", manifest["files"])
            self.assertIn("addons/gdUnit4/bin/GdUnitCmdTool.gd", manifest["files"])
            for name, digest in manifest["files"].items():
                self.assertEqual(hashlib.sha256(archive.read(prefix + name)).hexdigest(), digest)

    def test_missing_framework_version_fails_even_with_a_legacy_file(self):
        (self.root / "project.yaml").write_text("schema_version: 1\n")
        (self.root / "VERSION").write_text("1.0.0\n")
        with self.assertRaisesRegex(ValueError, "framework.version: required"):
            distribution.build(self.root)

    def test_local_config_credentials_and_generated_output_never_ship(self):
        for name in ("project.local.yaml", ".env", "secrets.json", "signing.jks", ".venv/private", "build/candidate", ".claude/settings.local.json"):
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("private or generated")
        files = distribution.contents(self.root)
        self.assertFalse(any("private or generated" in data.decode() for data in files.values()))

    def test_init_copies_new_template_without_git_and_refuses_existing_destination(self):
        target = self.base / "my game"
        (self.root / "docs").mkdir(exist_ok=True)
        (self.root / "docs/ROADMAP.md").write_text("# Framework roadmap\n")
        (self.root / "docs/IMPLEMENTATION_PLAN.md").write_text("# Games implementation record\n")
        distribution.initialize(self.root, str(target))
        self.assertEqual(distribution.version(target), "1.0.0")
        self.assertFalse((target / "VERSION").exists())
        self.assertFalse((target / ".git").exists())
        # The framework's own roadmap stays with the template.
        self.assertFalse((target / "docs/ROADMAP.md").exists())
        self.assertFalse((target / "docs/IMPLEMENTATION_PLAN.md").exists())
        (target / "user-work").write_text("retain")
        with self.assertRaisesRegex(ValueError, "already exists"):
            distribution.initialize(self.root, str(target))
        self.assertEqual((target / "user-work").read_text(), "retain")

    def test_init_refuses_missing_or_inside_checkout_destination(self):
        for target in ("", str(self.root / "nested")):
            with self.subTest(target=target), self.assertRaises(ValueError):
                distribution.initialize(self.root, target)

    def test_clean_preserves_unmanaged_build_and_virtual_environment(self):
        unmanaged = self.root / "build"
        unmanaged.mkdir()
        (unmanaged / "precious.txt").write_text("user output")
        with self.assertRaisesRegex(ValueError, "unowned"):
            clean(self.root)
        self.assertTrue((unmanaged / "precious.txt").is_file())
        with self.assertRaisesRegex(ValueError, "ownership"):
            generated_dir(self.root, "build")

    def test_clean_deletes_only_marked_output(self):
        for name in ("build", "dist"):
            output = generated_dir(self.root, name)
            (output / "generated.txt").write_text("output")
        (self.root / ".venv").mkdir()
        clean(self.root)
        self.assertFalse((self.root / "build").exists())
        self.assertFalse((self.root / "dist").exists())
        self.assertTrue((self.root / ".venv").exists())
        self.assertTrue((self.root / "LICENSE").is_file())

    def test_active_game_lock_blocks_competing_work_and_cleanup(self):
        with output_lock(self.root):
            with self.assertRaisesRegex(ValueError, "Another game operation"):
                with output_lock(self.root):
                    self.fail("Acquired an already-held output lock")
            with self.assertRaisesRegex(ValueError, "locked"):
                clean(self.root)
        self.assertFalse((self.root / "build/.games.lock").exists())

    def test_distribution_refuses_symlink_output_and_concurrent_replacement(self):
        with output_lock(self.root, "dist"):
            with self.assertRaisesRegex(ValueError, "Another distribution operation"):
                distribution.build(self.root)
        precious = self.base / "precious.zip"
        precious.write_bytes(b"existing user file")
        try:
            (self.root / "dist/games-1.0.0.zip").symlink_to(precious)
        except OSError:
            self.skipTest("Host account cannot create symlinks")
        with self.assertRaisesRegex(ValueError, "Symlink"):
            distribution.build(self.root)
        self.assertEqual(precious.read_bytes(), b"existing user file")

    def test_output_paths_reject_traversal_and_platform_path_injection(self):
        for path in ("../outside", "/absolute", "build/../outside", "C:/outside", "build\\outside", "build//x", "build/./x"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                safe_path(self.root, path)

    def test_symlink_output_never_traverses_or_cleans_user_directory(self):
        target = self.base / "outside"
        target.mkdir()
        (target / "precious").write_text("retain")
        try:
            (self.root / "build").symlink_to(target, target_is_directory=True)
        except OSError:
            self.skipTest("Host account cannot create symlinks")
        with self.assertRaises(ValueError):
            generated_dir(self.root, "build")
        with self.assertRaises(ValueError):
            clean(self.root)
        self.assertTrue((target / "precious").is_file())


if __name__ == "__main__":
    unittest.main()
