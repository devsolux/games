"""Executed regressions for the bundled dependency-free Godot test runner.

Each test builds a temporary Godot project holding the two files `/test-setup`
installs into `tests/support/`, runs the real engine headless and reads the
JUnit XML it actually wrote. Without a `godot` executable on PATH the class is
skipped by name: a skip is not evidence that the runner works.
"""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from games import game
from games.config import ConfigError
from support import temporary_directory

ASSETS = ROOT / ".claude/skills/test-setup/assets/godot"
GODOT = shutil.which("godot")
RUNNER = "res://tests/support/run_tests.gd"
REPORT = "reports/junit.xml"
TIMEOUT_SECONDS = 120
BASE = 'extends "res://tests/support/test_case.gd"\n\n'

# Three passing tests across both discovery roots; failure fixtures add to them.
PASSING = {
    "tests/unit/math/math_sum_test.gd": BASE + (
        "func test_sum_returns_total() -> void:\n\tassert_eq(2 + 3, 5)\n\n\n"
        "func test_tree_node_is_released_after_test() -> void:\n"
        "\tvar node := add_to_tree(Node.new())\n\tawait wait_frames(1)\n\tassert_true(node.is_inside_tree())\n"),
    "tests/integration/flow/flow_ratio_test.gd": BASE + (
        "func test_ratio_is_within_tolerance() -> void:\n\tassert_almost_eq(1.0 / 3.0, 0.3333, 0.001)\n"),
}
FAILED_ASSERTION = {"tests/unit/math/math_wrong_test.gd": BASE + (
    "func test_wrong_sum_is_reported() -> void:\n\tassert_eq(2 + 2, 5)\n")}
# Line 5 calls a method on null; Godot logs the error and returns a default.
RUNTIME_ERROR = {"tests/unit/math/math_null_test.gd": BASE + (
    "func test_null_call_is_reported() -> void:\n\tvar node: Node = null\n\tnode.get_name()\n\tassert_true(true)\n\n\n"
    "func test_sibling_still_passes() -> void:\n\tassert_true(true)\n")}
ORPHAN_LEAK = {"tests/unit/math/math_leak_test.gd": BASE + (
    "func test_unfreed_node_is_reported() -> void:\n\tvar node := Node.new()\n\tassert_eq(node.get_child_count(), 0)\n")}
WRONG_BASE = {"tests/unit/math/math_plain_test.gd": "extends RefCounted\n\n\nfunc test_never_runs() -> void:\n\tpass\n"}


@unittest.skipUnless(GODOT, "NOT ASSESSED: no `godot` executable on PATH, so the bundled Godot runner was not executed")
class BundledGodotRunnerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = temporary_directory("godot-runner-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)

    def run_runner(self, files: dict[str, str]) -> tuple[subprocess.CompletedProcess, Path]:
        project = self.root / "project"
        for directory in ("tests/support", "tests/unit", "tests/integration"):
            (project / directory).mkdir(parents=True, exist_ok=True)
        (project / "project.godot").write_text('config_version=5\n\n[application]\nconfig/name="Runner fixture"\n')
        for name in ("run_tests.gd", "test_case.gd"):
            shutil.copyfile(ASSETS / name, project / "tests/support" / name)
        for relative, text in files.items():
            path = project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        # Godot's per-user data goes to the fixture, never the developer's profile.
        home = self.root / "home"
        env = {**os.environ, "HOME": str(home), "XDG_DATA_HOME": str(home / "data"), "XDG_CONFIG_HOME": str(home / "config"),
               "XDG_CACHE_HOME": str(home / "cache"), "APPDATA": str(home), "LOCALAPPDATA": str(home)}
        result = subprocess.run([GODOT, "--headless", "--path", str(project), "--script", RUNNER], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=TIMEOUT_SECONDS, check=False, env=env)
        return result, project / REPORT

    def cases(self, report: Path) -> dict[str, list[str]]:
        """Each executed testcase name mapped to its failure messages."""
        return {case.get("name"): [failure.get("message", "") for failure in case.findall("failure")]
                for case in ET.parse(report).iter("testcase")}

    def assert_only_failure(self, files: dict[str, str], test_name: str, expected: str) -> dict[str, list[str]]:
        result, report = self.run_runner({**PASSING, **files})
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 1, output)
        cases = self.cases(report)
        failing = {name: messages for name, messages in cases.items() if messages}
        self.assertEqual(list(failing), [test_name], output)
        self.assertIn(expected, failing[test_name][0])
        with self.assertRaisesRegex(ConfigError, "1 failure/error records"):
            game.junit_counts([report])
        return cases

    def test_all_passing_tests_exit_zero_with_counted_junit(self):
        result, report = self.run_runner(PASSING)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, output)
        cases = self.cases(report)
        self.assertEqual(sorted(cases), ["test_ratio_is_within_tolerance", "test_sum_returns_total", "test_tree_node_is_released_after_test"])
        self.assertEqual([name for name, messages in cases.items() if messages], [])
        counts = game.junit_counts([report])
        self.assertEqual((counts["tests_executed"], counts["failures"]), (3, 0))
        # game-test also fails a Godot log that reports script errors despite exit 0.
        self.assertIsNone(game.ENGINE_ERRORS.search(output), output)

    def test_failed_assertion_exits_one_with_failure_record(self):
        self.assert_only_failure(FAILED_ASSERTION, "test_wrong_sum_is_reported", "expected 5, got 4")

    def test_runtime_script_error_fails_the_test_that_raised_it(self):
        cases = self.assert_only_failure(RUNTIME_ERROR, "test_null_call_is_reported", "math_null_test.gd:5")
        self.assertEqual(cases["test_sibling_still_passes"], [])

    def test_orphan_node_leak_fails_the_test(self):
        self.assert_only_failure(ORPHAN_LEAK, "test_unfreed_node_is_reported", "left 1 orphan node(s)")

    def test_file_not_extending_the_base_is_a_failure_not_a_skip(self):
        self.assert_only_failure(WRONG_BASE, "load", "does not extend")

    def test_no_tests_exits_two_and_the_gate_rejects_the_report(self):
        result, report = self.run_runner({"tests/unit/math/math_helper.gd": BASE + "func helper() -> int:\n\treturn 1\n"})
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(self.cases(report), {})
        with self.assertRaisesRegex(ConfigError, "Zero tests executed"):
            game.junit_counts([report])


if __name__ == "__main__":
    unittest.main()
