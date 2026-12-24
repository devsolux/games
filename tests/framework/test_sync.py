"""Regression tests for make framework-sync: three-way updates of a game's framework files."""

from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from games import distribution, framework_sync  # noqa: E402
from games.framework_sync import BASE_FILE  # noqa: E402
from support import framework_fixture, temporary_directory  # noqa: E402

SKILL = "---\nname: demo\ndescription: d\nallowed-tools: Read\n---\nBody\n"


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                           "-c", "core.hooksPath=/dev/null", *args], check=True, capture_output=True, text=True).stdout.strip()


class FrameworkSyncTests(unittest.TestCase):
    def setUp(self):
        self.temporary = temporary_directory(prefix="games-sync-")
        self.addCleanup(self.temporary.cleanup)
        base = Path(self.temporary.name)
        self.template, self.game = base / "template", base / "game"
        framework_fixture(self.template)
        for name, text in {"tools/x.py": "# v1\n", "tools/old.py": "# retired\n", "CLAUDE.md": "# Framework v1\n",
                           ".claude/skills/demo/SKILL.md": SKILL}.items():
            self.write(self.template, name, text)
        with contextlib.redirect_stdout(io.StringIO()):
            distribution.initialize(self.template, str(self.game))

    def write(self, root: Path, name: str, text: str) -> None:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def read(self, name: str) -> str:
        return (self.game / name).read_text()

    def run_sync(self, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            actions = framework_sync.sync(self.game, self.template, **kwargs)
        return actions, out.getvalue()

    def change_template(self):
        self.write(self.template, "tools/x.py", "# v2\n")
        self.write(self.template, "tools/new.py", "# added\n")
        (self.template / "tools/old.py").unlink()
        self.write(self.template, "CLAUDE.md", "# Framework v2\n")
        self.write(self.template, "project.yaml", 'schema_version: 1\nframework:\n  version: "1.0.0"\n# template change\n')
        self.write(self.template, ".claude/skills/demo/SKILL.md", SKILL.replace("allowed-tools: Read", "allowed-tools: Read, Bash"))
        self.write(self.game, "CLAUDE.md", "# Framework v1\n\n## Technology stack: Godot 4.7.2\n")

    def test_init_records_what_the_game_received(self):
        record = json.loads(self.read(BASE_FILE))
        self.assertEqual(record["schema_version"], 1)
        self.assertTrue(record["files"]["tools/x.py"].startswith("sha256:"))
        self.assertNotIn("project.yaml", record["files"])

    def test_sync_retires_the_unmodified_legacy_version_and_records_the_source_version(self):
        old_version = "1.0.0\n"
        self.write(self.game, "VERSION", old_version)
        base = json.loads(self.read(BASE_FILE))
        base["files"]["VERSION"] = framework_sync._sha256(old_version.encode())
        self.write(self.game, BASE_FILE, json.dumps(base))
        self.write(self.template, "project.yaml", 'schema_version: 1\nframework:\n  version: "2.0.0"\n')
        original = self.read("project.yaml")
        actions, _ = self.run_sync(apply=True)
        self.assertIn("VERSION", actions["delete"])
        self.assertFalse((self.game / "VERSION").exists())
        self.assertEqual(self.read("project.yaml"), original)
        self.assertEqual(json.loads(self.read(BASE_FILE))["framework_version"], "2.0.0")

    def test_dry_run_classifies_and_writes_nothing(self):
        self.change_template()
        before = {p: p.read_bytes() for p in self.game.rglob("*") if p.is_file()}
        actions, out = self.run_sync()
        self.assertEqual(actions["update"], [".claude/skills/demo/SKILL.md", "tools/x.py"])
        self.assertEqual(actions["add"], ["tools/new.py"])
        self.assertEqual(actions["delete"], ["tools/old.py"])
        self.assertEqual(actions["keep"], [("CLAUDE.md", "changed here since the base")])
        self.assertEqual(actions["permissions"], [".claude/skills/demo/SKILL.md"])
        self.assertIn("DRY RUN", out)
        self.assertEqual(before, {p: p.read_bytes() for p in self.game.rglob("*") if p.is_file()})

    def test_apply_updates_only_unchanged_files_and_never_project_yaml(self):
        self.change_template()
        project = self.read("project.yaml")
        self.run_sync(apply=True)
        self.assertEqual(self.read("tools/x.py"), "# v2\n")
        self.assertEqual(self.read("tools/new.py"), "# added\n")
        self.assertFalse((self.game / "tools/old.py").exists())
        self.assertIn("Technology stack", self.read("CLAUDE.md"))  # the game's change is kept
        self.assertEqual(self.read("project.yaml"), project)
        # The base now records the new files; the diverged file keeps its old base.
        record = json.loads(self.read(BASE_FILE))["files"]
        self.assertTrue(framework_sync._matches(record["tools/x.py"], b"# v2\n"))
        self.assertTrue(framework_sync._matches(record["CLAUDE.md"], b"# Framework v1\n"))
        self.assertNotIn("tools/old.py", record)
        actions, _ = self.run_sync()
        self.assertEqual((actions["update"], actions["add"], actions["delete"]), ([], [], []))

    def test_a_change_made_only_in_the_game_is_not_a_conflict(self):
        # /setup-engine edits CLAUDE.md; the framework did not change it since the base.
        self.write(self.game, "CLAUDE.md", "# Framework v1\n\n## Technology stack: Godot 4.7.2\n")
        actions, out = self.run_sync(apply=True)
        self.assertEqual(actions["keep"], [])
        self.assertEqual(actions["local"], ["CLAUDE.md"])
        self.assertIn("Technology stack", self.read("CLAUDE.md"))
        # Still tracked against its base, so a later framework change is a conflict.
        self.write(self.template, "CLAUDE.md", "# Framework v2\n")
        actions, _ = self.run_sync()
        self.assertEqual(actions["keep"], [("CLAUDE.md", "changed here since the base")])

    def test_take_replaces_a_kept_file_but_never_uncommitted_work(self):
        self.change_template()
        git(self.game, "init", "-q")
        git(self.game, "add", "-A")
        git(self.game, "commit", "-qm", "fixture")
        self.write(self.game, "CLAUDE.md", "# uncommitted edit\n")
        actions, _ = self.run_sync(take=["CLAUDE.md"], apply=True)
        self.assertIn(("CLAUDE.md", "has uncommitted changes here"), actions["keep"])
        self.assertEqual(self.read("CLAUDE.md"), "# uncommitted edit\n")
        git(self.game, "commit", "-qam", "keep edit")
        self.run_sync(take=["CLAUDE.md"], apply=True)
        self.assertEqual(self.read("CLAUDE.md"), "# Framework v2\n")

    def test_the_starter_game_is_never_pushed_into_an_existing_game(self):
        self.write(self.template, "package.json", "{}\n")
        self.write(self.template, "src/game.ts", "// starter\n")
        self.write(self.template, "tools/threenative/build.mjs", "// adapter\n")
        actions, _ = self.run_sync(apply=True)
        self.assertEqual(actions["add"], ["tools/threenative/build.mjs"])
        self.assertFalse((self.game / "package.json").exists())
        self.assertFalse((self.game / "src/game.ts").exists())

    def test_a_second_sync_before_committing_the_first_still_updates(self):
        git(self.game, "init", "-q")
        git(self.game, "add", "-A")
        git(self.game, "commit", "-qm", "fixture")
        self.write(self.template, "tools/x.py", "# v2\n")
        self.run_sync(apply=True)  # leaves tools/x.py changed but uncommitted
        self.write(self.template, "tools/x.py", "# v3\n")
        actions, _ = self.run_sync(apply=True)
        self.assertIn("tools/x.py", actions["update"])
        self.assertEqual(self.read("tools/x.py"), "# v3\n")

    def test_older_game_uses_the_template_commit_it_was_created_from(self):
        git(self.template, "init", "-q")
        git(self.template, "add", "-A")
        git(self.template, "commit", "-qm", "base")
        created_from = git(self.template, "rev-parse", "HEAD")
        (self.game / BASE_FILE).unlink()
        self.change_template()
        with self.assertRaisesRegex(ValueError, "--base-ref"):
            self.run_sync()
        actions, out = self.run_sync(base_ref=created_from)
        self.assertIn("tools/x.py", actions["update"])
        self.assertIn(("CLAUDE.md", "changed here since the base"), actions["keep"])
        self.assertIn(f"template git ref {created_from}", out)

    def test_refuses_to_sync_a_checkout_into_itself(self):
        with self.assertRaisesRegex(ValueError, "same"):
            framework_sync.sync(self.template, self.template)


if __name__ == "__main__":
    unittest.main()
