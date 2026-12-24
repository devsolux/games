"""Local release and push gates. GitHub is a labeled fake; nothing is published."""

import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import games_cli  # noqa: E402
from games import release  # noqa: E402
from support import BASH, framework_fixture, temporary_directory  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
CHANGELOG = "# Log\n\n## Unreleased\n\n- next\n\n## v1.0.0 — 2026-01-01\n\n### Added\n\n- this\n\n## v0.9.0 — 2025-01-01\n\n- old\n"


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temporary = temporary_directory(prefix="games-release-")
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / "template"
        framework_fixture(self.root)
        (self.root / "CHANGELOG.md").write_text(CHANGELOG, encoding="utf-8")
        (self.root / ".gitignore").write_text("dist/\nbuild/\n.scratch/\n", encoding="utf-8")
        self.remote = self.base / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(self.remote)], check=True)
        self.git("init", "-q", "-b", "main")
        self.git("remote", "add", "origin", "https://github.com/fixture/studio.git")
        # Real Git transport against a local repository instead of GitHub.
        self.git("config", f"url.{self.remote.as_uri()}.insteadOf", "https://github.com/fixture/studio.git")
        self.git("config", "core.hooksPath", "/dev/null")
        self.commit("feat: start")
        self.git("push", "-q", "origin", "main")
        self.uploads: dict[str, bytes] = {}
        self.calls: list[tuple] = []

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=F", "-c", "user.email=f@example.invalid", *args], cwd=self.root,
                              check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def run_release(self, publish=False, corrupt=False):
        real = release._run

        def fake(root, *argv):
            if argv[0] != "gh":
                return real(root, *argv)
            self.calls.append(argv)
            if argv[2] == "create":
                self.uploads = {Path(p).name: Path(p).read_bytes() for p in argv if Path(p).is_file() and Path(p).name != "notes.md"}
                return "https://github.com/fixture/studio/releases/tag/v1.0.0"
            folder = Path(argv[argv.index("--dir") + 1])
            folder.mkdir()
            for name, data in self.uploads.items():
                (folder / name).write_bytes(b"damaged" if corrupt else data)
            return ""
        with patch.object(release, "_run", fake), patch.object(release.shutil, "which", return_value="gh"), \
                contextlib.redirect_stdout(io.StringIO()) as out:
            release.release(self.root, publish=publish)
        return out.getvalue()

    def test_a_rehearsal_builds_everything_and_publishes_nothing(self):
        out = self.run_release()
        self.assertIn("REHEARSAL", out)
        self.assertIn("games-1.0.0.zip", out)
        self.assertIn("### Added\n\n- this\n", out)
        self.assertNotIn("- next", out)
        self.assertEqual(self.calls, [])

    def test_publishing_uploads_the_commit_and_verifies_the_download(self):
        out = self.run_release(publish=True)
        self.assertIn("PUBLISHED", out)
        create = self.calls[0]
        self.assertEqual(create[create.index("--target") + 1], self.git("rev-parse", "HEAD"))
        self.assertEqual(create[create.index("--repo") + 1], "fixture/studio")
        self.assertEqual(set(self.uploads), {"games-1.0.0.zip", "games-1.0.0.tar.gz", "SHA256SUMS"})
        with self.assertRaisesRegex(ValueError, "does not match"):
            self.run_release(publish=True, corrupt=True)

    def test_unsafe_states_never_reach_github(self):
        def refused(pattern):
            with self.assertRaisesRegex(ValueError, pattern):
                self.run_release(publish=True)
        (self.root / "new.txt").write_text("x")
        refused("Commit your changes")
        self.commit("feat: more")
        refused("github-push")
        self.git("push", "-q", "origin", "main")
        self.git("tag", "v1.0.0")
        refused("already exists")
        self.git("push", "-q", "origin", "v1.0.0")
        self.git("tag", "-d", "v1.0.0")
        refused("already exists")
        self.git("checkout", "-qb", "side")
        refused("from main")
        self.assertEqual(self.calls, [])

    def test_a_release_needs_exactly_one_nonempty_changelog_section(self):
        for text in ("# Log\n\n## Unreleased\n\n- next\n", "## v1.0.0 — x\n\n## v0.9.0 — x\n\n- old\n", "## v1.0.0-rc.1 — x\n\n- rc\n",
                     "## v1.0.0\n\n- a\n\n## v1.0.0\n\n- b\n", "## v11.0.0 — x\n\n- other\n"):
            (self.root / "CHANGELOG.md").write_text(text, encoding="utf-8")
            with self.subTest(text=text), self.assertRaises(ValueError):
                release.describe(self.root)

    def test_a_game_releases_its_own_version_and_never_to_the_template(self):
        data = yaml.safe_load((self.root / "project.yaml").read_text())
        data["project"] = {"name": "Star Miner"}
        data["platform"] = {"targets": ["linux-x64"], "primary_test_target": "linux-x64"}
        data["framework"]["plugin"] = {"name": "games", "display_name": "Studio", "description": "x", "author": "x",
                                       "repository": "https://github.com/fixture/studio", "license": "MIT"}
        base = self.root / ".claude/framework-base.json"
        base.write_text(json.dumps({"schema_version": 1, "files": {}}))
        (self.root / "docs/patch-notes").mkdir(parents=True)
        (self.root / "docs/patch-notes/0.2.0.md").write_text("- game\n", encoding="utf-8")

        def write():
            (self.root / "project.yaml").write_text(yaml.safe_dump(data, sort_keys=False))
        write()
        with self.assertRaisesRegex(ValueError, "project.version"):
            release.describe(self.root)
        data["project"]["version"] = "0.2.0"
        write()
        plan = release.describe(self.root)
        self.assertEqual((plan["tag"], plan["title"], plan["notes"], plan["targets"]), ("v0.2.0", "Star Miner v0.2.0", "- game\n", ["linux-x64"]))
        self.commit("feat: game")
        self.git("push", "-q", "origin", "main")
        with self.assertRaisesRegex(ValueError, "upstream template"):
            self.run_release(publish=True)


class LocalOnlyTests(unittest.TestCase):
    def test_the_repository_ships_no_hosted_workflow(self):
        self.assertFalse((REPO / ".github").exists())

    @unittest.skipUnless((REPO / ".git").exists(), "needs the repository index")
    def test_a_new_game_can_make_its_first_commit(self):
        # The pre-commit hook checks whitespace in everything a first commit adds.
        empty = subprocess.run(["git", "hash-object", "-t", "tree", "--stdin"], cwd=REPO, input="", check=True, capture_output=True, text=True).stdout.strip()
        result = subprocess.run(["git", "diff", "--check", empty], cwd=REPO, capture_output=True, text=True)
        self.assertEqual(result.stdout, "")

    def test_lint_refuses_a_hosted_workflow(self):
        with temporary_directory(prefix="games-hosted-") as folder:
            root = Path(folder)
            games_cli.refuse_hosted_workflows(root)
            (root / ".github/workflows").mkdir(parents=True)
            (root / ".github/workflows/x.yml").write_text("on: push\n")
            with self.assertRaisesRegex(ValueError, "Remove .github/workflows .x.yml"):
                games_cli.refuse_hosted_workflows(root)

    @unittest.skipUnless(BASH and sys.platform != "win32", "runs hooks with an empty PATH")
    def test_hooks_block_when_their_tools_are_missing(self):
        for name in ("pre-commit", "pre-push"):
            with self.subTest(name=name):
                result = subprocess.run([BASH, str(REPO / ".githooks" / name)], env={"PATH": "/nonexistent"}, input="",
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 1)
                self.assertIn("BLOCKED", result.stderr)


if __name__ == "__main__":
    unittest.main()
