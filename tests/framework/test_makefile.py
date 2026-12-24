"""Makefile behaviour that a wrong variable or missing argument once broke."""

from pathlib import Path
import re
import shutil
import subprocess
import sys
import unittest

from support import temporary_directory

REPO = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which("make") and sys.platform != "win32", "needs GNU Make on a POSIX host")
class MakefileTests(unittest.TestCase):
    def setUp(self):
        temporary = temporary_directory(prefix="games-make-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        shutil.copy(REPO / "Makefile", self.root / "Makefile")

    def make(self, *args):
        return subprocess.run(["make", *args], cwd=self.root, capture_output=True, text=True)

    def test_every_target_is_phony(self):
        text = (REPO / "Makefile").read_text(encoding="utf-8")
        targets = set(re.findall(r"^([a-z][a-z-]*):(?!=)", text, re.M))
        phony = set(" ".join(re.findall(r"^\.PHONY:((?:.*\\\n)*.*)$", text, re.M)).replace("\\", " ").split())
        self.assertEqual(targets, phony)

    def test_a_missing_argument_names_itself_and_shows_an_example(self):
        for target, name in (("init", "DEST"), ("framework-sync", "SOURCE"), ("game-build", "TARGET"), ("game-package", "TARGET"),
                             ("game-doctor", "TARGET"), ("evidence-check", "TARGET"), ("asset-generate", "REQUEST"),
                             ("asset-collect", "REQUEST"), ("asset-verify", "CANDIDATE"), ("asset-stage", "CANDIDATE")):
            with self.subTest(target=target):
                result = self.make(target)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"error: set {name}, e.g. make {target} {name}=", result.stdout)

    def test_an_environment_created_by_an_earlier_target_is_used(self):
        with (self.root / "Makefile").open("a", encoding="utf-8") as stream:
            stream.write("\nfixture-env:\n\t@mkdir -p .venv/bin && touch .venv/bin/python\nfixture-show:\n\t@echo '$(RUNTIME)'\n")
        self.assertEqual(self.make("fixture-env", "fixture-show").stdout.strip(), ".venv/bin/python")

    def test_a_commit_message_with_quotes_is_not_shell_code(self):
        def git(*args):
            return subprocess.run(["git", "-c", "user.name=F", "-c", "user.email=f@example.invalid", *args],
                                  cwd=self.root, check=True, capture_output=True, text=True).stdout
        git("init", "-q", "-b", "main")
        git("config", "user.name", "F")
        git("config", "user.email", "f@example.invalid")
        git("remote", "add", "origin", str(self.root / "missing.git"))
        message = 'fix: keep "quotes" and `touch pwned`'
        self.assertNotEqual(self.make("github-push", f"GITHUB_COMMIT_MSG={message}").returncode, 0)  # No remote to push to.
        self.assertEqual(git("log", "-1", "--format=%s").strip(), message)
        self.assertFalse((self.root / "pwned").exists())


if __name__ == "__main__":
    unittest.main()
