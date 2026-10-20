"""Regression tests for the repository git hooks (.githooks/), which run for every tool."""

from __future__ import annotations

from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile
import unittest
import zipfile

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
from games import distribution  # noqa: E402
from support import framework_fixture, temporary_directory  # noqa: E402

COMMIT_MSG = REPO / ".githooks/commit-msg"


@unittest.skipUnless(shutil.which("bash"), "git hooks are shell scripts")
class CommitMessageHookTests(unittest.TestCase):
    def setUp(self):
        self.temporary = temporary_directory(prefix="games-hooks-")
        self.addCleanup(self.temporary.cleanup)
        self.message = Path(self.temporary.name) / "COMMIT_EDITMSG"

    def run_hook(self, text: str) -> subprocess.CompletedProcess:
        self.message.write_text(text, encoding="utf-8")
        return subprocess.run(["bash", str(COMMIT_MSG), str(self.message)], capture_output=True, text=True)

    def test_conventional_subjects_are_accepted(self):
        for text in ("feat: add jump buffering\n", "fix(save): keep the last slot\n\nBody.\n",
                     "refactor!: rename input actions\n", "docs: x\r\n",
                     "# Please enter the commit message\n\nchore: initial commit\n",
                     "Merge branch 'main' of github.com:x/y\n", "fixup! feat: add jump buffering\n",
                     'Revert "feat: add jump buffering"\n'):
            with self.subTest(text=text):
                result = self.run_hook(text)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_other_subjects_are_rejected_with_the_rule(self):
        # The timestamp make github-push used to commit with is one of them.
        for text in ("20261020-221500\n", "Initial commit\n", "update stuff\n", "feat:no space\n",
                     "Feat: capitalised type\n", "feature: unknown type\n", "fix(): empty scope\n", "\n# only comments\n"):
            with self.subTest(text=text):
                result = self.run_hook(text)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Conventional Commits", result.stderr)


class GitHookPackagingTests(unittest.TestCase):
    def setUp(self):
        self.temporary = temporary_directory(prefix="games-hooks-dist-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.root = self.base / "template"
        framework_fixture(self.root)
        hook = self.root / ".githooks/commit-msg"
        hook.parent.mkdir()
        hook.write_text("#!/bin/sh\nexit 0\n")

    def test_hooks_stay_executable_in_archives_and_new_projects(self):
        # Git silently ignores a hook without its executable bit.
        zip_path, tar_path, _ = distribution.build(self.root)
        with zipfile.ZipFile(zip_path) as archive:
            info = archive.getinfo("games-1.0.0/.githooks/commit-msg")
            self.assertEqual((info.external_attr >> 16) & 0o777, 0o755)
        with tarfile.open(tar_path) as archive:
            self.assertEqual(archive.getmember("games-1.0.0/.githooks/commit-msg").mode, 0o755)
        target = self.base / "new game"
        distribution.initialize(self.root, str(target))
        if sys.platform != "win32":
            self.assertTrue((target / ".githooks/commit-msg").stat().st_mode & stat.S_IXUSR)


if __name__ == "__main__":
    unittest.main()
