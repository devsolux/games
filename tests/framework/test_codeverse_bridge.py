"""Pin and distribution-origin validation without importing an external model stack."""
from contextlib import ExitStack, redirect_stderr
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import codeverse_bridge
from support import temporary_directory


class BridgeTests(unittest.TestCase):
    def setUp(self):
        self.temp = temporary_directory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root/".git").mkdir()
        (self.root/"harness/codeverse3d").mkdir(parents=True)
        self.origin = self.root/"harness/codeverse3d/__init__.py"
        self.origin.write_text("# test origin, not the actual provider")
        self.entry = SimpleNamespace(group="console_scripts", name="3dcode",
                                     module="codeverse3d.cli", value="codeverse3d.cli:main")
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(mock.patch.object(codeverse_bridge.sys, "version_info", (3, 13, 0)))
        self.distribution = self.stack.enter_context(mock.patch.object(
            codeverse_bridge.importlib.metadata, "distribution",
            return_value=SimpleNamespace(version="fixture", entry_points=[self.entry])))
        self.spec = self.stack.enter_context(mock.patch.object(
            codeverse_bridge.importlib.util, "find_spec",
            return_value=SimpleNamespace(origin=str(self.origin))))
        # rev-parse HEAD, status, ignored untracked files, index flags.
        self.command = self.stack.enter_context(mock.patch.object(
            codeverse_bridge.subprocess, "run",
            side_effect=[SimpleNamespace(stdout="a"*40), SimpleNamespace(stdout=""),
                         SimpleNamespace(stdout=""), SimpleNamespace(stdout="H harness/cli.py\0")]))

    def test_clean_exact_pin_and_editable_distribution_are_required(self):
        result = codeverse_bridge.inspect_provider(str(self.root), "a"*40)
        self.assertEqual(result["revision"], "a"*40)
        self.assertEqual(result["entrypoint"], "codeverse3d.cli:main")

    def test_different_git_revision_is_blocked(self):
        with self.assertRaisesRegex(ValueError, "revision mismatch"):
            codeverse_bridge.inspect_provider(str(self.root), "b"*40)

    def test_dirty_harness_is_blocked(self):
        self.command.side_effect = [SimpleNamespace(stdout="a"*40), SimpleNamespace(stdout=" M harness/cli.py")]
        with self.assertRaisesRegex(ValueError, "modified"):
            codeverse_bridge.inspect_provider(str(self.root), "a"*40)

    def test_installed_package_outside_pinned_checkout_is_blocked(self):
        self.spec.return_value.origin = str(self.root/"another-package/__init__.py")
        with self.assertRaisesRegex(ValueError, "pinned harness"):
            codeverse_bridge.inspect_provider(str(self.root), "a"*40)

    def test_wrong_console_module_or_ambiguous_entry_is_blocked(self):
        self.entry.module = "other.module"
        with self.assertRaisesRegex(ValueError, "console module"):
            codeverse_bridge.inspect_provider(str(self.root), "a"*40)

    def test_unsupported_provider_python_is_blocked(self):
        with mock.patch.object(codeverse_bridge.sys, "version_info", (3, 12, 0)), \
             self.assertRaisesRegex(ValueError, "Python 3.13"):
            codeverse_bridge.inspect_provider(str(self.root), "a"*40)

    def test_missing_git_checkout_is_blocked(self):
        (self.root/".git").rmdir()
        with self.assertRaisesRegex(ValueError, "Git checkout"):
            codeverse_bridge.inspect_provider(str(self.root), "a"*40)

    def test_console_result_follows_sys_exit_semantics(self):
        argv = ["codeverse_bridge.py", "--checkout", str(self.root), "--revision", "a"*40, "--", "make", "fixture"]
        for result, expected in ((None, 0), (0, 0), (3, 3), ("provider reported failure", 1)):
            self.entry.load = lambda value=result: (lambda: value)
            with self.subTest(result=result), \
                 mock.patch.object(codeverse_bridge, "inspect_provider", return_value={}), \
                 mock.patch.object(codeverse_bridge.sys, "argv", argv), \
                 redirect_stderr(io.StringIO()) as stderr:
                self.assertEqual(codeverse_bridge.main(), expected)
                if isinstance(result, str):
                    self.assertIn(result, stderr.getvalue())


@unittest.skipUnless(shutil.which("git"), "git is required for the scratch-repository fixture")
class BridgeGitIndexTests(unittest.TestCase):
    """Real git in a local scratch repository; no commit is created.

    HEAD and status are stubbed (the index-only fixture has no commit), so the
    ignored-file and index-flag queries run against actual git behaviour.
    """

    def setUp(self):
        self.temp = temporary_directory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(mock.patch.dict(os.environ))
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE"):
            os.environ.pop(key, None)
        self.git("init", "-q")
        (self.root/"harness/codeverse3d").mkdir(parents=True)
        origin = self.root/"harness/codeverse3d/__init__.py"
        origin.write_text("# test origin, not the actual provider\n")
        (self.root/"harness/cli.py").write_text("# fixture\n")
        (self.root/".gitignore").write_text("harness/local/\n*.pth\n*.log\n")
        self.git("add", "-A")
        entry = SimpleNamespace(group="console_scripts", name="3dcode",
                                module="codeverse3d.cli", value="codeverse3d.cli:main")
        self.stack.enter_context(mock.patch.object(codeverse_bridge.sys, "version_info", (3, 13, 0)))
        self.stack.enter_context(mock.patch.object(
            codeverse_bridge.importlib.metadata, "distribution",
            return_value=SimpleNamespace(version="fixture", entry_points=[entry])))
        self.stack.enter_context(mock.patch.object(
            codeverse_bridge.importlib.util, "find_spec", return_value=SimpleNamespace(origin=str(origin))))
        real_run = subprocess.run

        def run(argv, **options):
            if "rev-parse" in argv:
                return SimpleNamespace(stdout="a"*40)
            if "status" in argv:
                return SimpleNamespace(stdout="")
            return real_run(argv, **options)
        self.stack.enter_context(mock.patch.object(codeverse_bridge.subprocess, "run", side_effect=run))

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def inspect(self):
        return codeverse_bridge.inspect_provider(str(self.root), "a"*40)

    def test_clean_index_and_ignored_non_code_files_pass(self):
        (self.root/"harness/provider-run.log").write_text("ignored log, not importable code\n")
        self.assertEqual(self.inspect()["revision"], "a"*40)

    def test_gitignored_python_or_pth_under_harness_is_blocked(self):
        for name in ("harness/local/sitecustomize.py", "harness/codeverse3d/editable.pth"):
            path = self.root/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("import os  # planted\n")
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "gitignored"):
                self.inspect()
            path.unlink()

    def test_assume_unchanged_or_skip_worktree_entries_are_blocked(self):
        for flag in ("assume-unchanged", "skip-worktree"):
            self.git("update-index", f"--{flag}", "harness/cli.py")
            with self.subTest(flag=flag), self.assertRaisesRegex(ValueError, "assume-unchanged/skip-worktree"):
                self.inspect()
            self.git("update-index", f"--no-{flag}", "harness/cli.py")


if __name__ == "__main__":
    unittest.main()
