"""Verify the shipped plugin, shared skill and catalog contracts offline."""

import hashlib
import json
from pathlib import Path, PurePosixPath
import sys
import unittest
import zipfile

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from games import distribution, plugin
from games.config import ConfigError, load_project
from support import framework_fixture, temporary_directory


class PluginTests(unittest.TestCase):
    def setUp(self):
        temporary = temporary_directory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        framework_fixture(self.root)
        self.config = self.root / "project.yaml"
        template = load_project(ROOT, ci=True)
        template["framework"]["version"] = "9.2.1-rc.3"
        self.config.write_text(yaml.safe_dump(template, sort_keys=False), encoding="utf-8")
        self.skill = self.root / ".claude" / plugin.SKILL
        self.skill.parent.mkdir(parents=True)
        self.source = (ROOT / ".claude" / plugin.SKILL).read_bytes()
        self.skill.write_bytes(self.source)

    def test_archive_uses_yaml_identity_and_ships_only_the_declared_components(self):
        release = "9.2.1-rc.3"
        outputs = distribution.build(self.root)
        path = self.root / f"dist/games-plugin-{release}.zip"
        self.assertIn(path, outputs)
        with zipfile.ZipFile(path) as archive:
            prefix = f"{path.stem}/"
            files = {name.removeprefix(prefix): archive.read(name) for name in archive.namelist()
                     if name.startswith(prefix)}
            self.assertEqual(len(files), len(archive.namelist()))
            self.assertTrue(all(not PurePosixPath(name).is_absolute() and ".." not in PurePosixPath(name).parts
                                for name in files))
        self.assertEqual(set(files), {
            "plugin.json", ".plugin/plugin.json", ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
            ".agents/plugins/marketplace.json", ".antigravity-plugin/plugin.json", ".cursor-plugin/plugin.json",
            ".cursor-plugin/marketplace.json", ".vscode/settings.json", ".windsurf/rules/games.md",
            ".windsurf/workflows/estimate.md", "LICENSE", "README.md", plugin.SKILL,
        })
        self.assertEqual(files[plugin.SKILL], self.source)
        self.assertEqual(files["LICENSE"], (self.root / "LICENSE").read_bytes())
        self.assertEqual(files["plugin.json"], files[".plugin/plugin.json"])
        manifests = {name: json.loads(raw) for name, raw in files.items() if name.endswith(".json")}
        portable = manifests["plugin.json"]
        common = {
            "name": "games", "version": release, "description": "Read-only game task estimation",
            "author": {"name": "Devsolux"}, "homepage": "https://github.com/devsolux/games",
            "repository": "https://github.com/devsolux/games", "license": "MIT",
        }
        self.assertEqual(set(portable), {*common, "$schema", "extensions"})
        self.assertEqual(portable["$schema"], plugin.PORTABLE_SCHEMA)
        self.assertEqual(portable["extensions"]["com.openai"]["interface"]["displayName"], "Gamestudio")
        self.assertTrue(files["README.md"].startswith(b"# Gamestudio\n"))
        for manifest, extra in {
            ".claude-plugin/plugin.json": {"displayName": "Gamestudio"},
            ".antigravity-plugin/plugin.json": {"$schema": plugin.ANTIGRAVITY_SCHEMA, "displayName": "Gamestudio"},
            ".cursor-plugin/plugin.json": {"skills": "./skills/"},
        }.items():
            with self.subTest(manifest=manifest):
                self.assertEqual(manifests[manifest], {**common, **extra})
        for host in (".claude-plugin", ".cursor-plugin", ".agents/plugins"):
            catalog = manifests[f"{host}/marketplace.json"]
            self.assertEqual(catalog["name"], "games")
            entry, = catalog["plugins"]
            self.assertEqual(entry["name"], "games")
            if host == ".agents/plugins":
                self.assertEqual(catalog["interface"]["displayName"], "Gamestudio")
                self.assertEqual(entry["source"], {"source": "local", "path": "./"})
                self.assertEqual(entry["policy"], {"installation": "AVAILABLE", "authentication": "ON_INSTALL"})
            else:
                self.assertEqual(entry["source"], "./")
                self.assertEqual(entry["description"], common["description"])
        self.assertEqual(manifests[".vscode/settings.json"], {"chat.agentSkillsLocations": {"skills": True}})
        for name, maximum in ((".windsurf/rules/games.md", 20), (".windsurf/workflows/estimate.md", 15)):
            self.assertIn(plugin.SKILL.encode(), files[name])
            self.assertLessEqual(len(files[name].splitlines()), maximum)
        self.assertIn(b"trigger: model_decision", files[".windsurf/rules/games.md"])
        first = path.read_bytes()
        self.assertIn(f"{hashlib.sha256(first).hexdigest()}  {path.name}", outputs[-1].read_text())
        distribution.build(self.root)
        self.assertEqual(path.read_bytes(), first)

    def test_packaging_rejects_host_dependencies_or_added_payload(self):
        for original, replacement in (
            (b"user-invocable: true", b"disable-model-invocation: true"),
            (b"Read, Glob, Grep", b"Read, Glob, Grep, Bash"),
            (b"# Estimate", b"!`echo unsafe`\n\n# Estimate"),
        ):
            with self.subTest(replacement=replacement):
                self.assertIn(original, self.source)
                self.skill.write_bytes(self.source.replace(original, replacement, 1))
                with self.assertRaisesRegex(ValueError, "portable skill contract"):
                    plugin.contents(self.root, load_project(self.root, ci=True))
        self.skill.write_bytes(self.source)
        self.skill.with_name("unexpected.sh").write_text("#!/bin/sh\n")
        with self.assertRaisesRegex(ValueError, "portable skill payload"):
            plugin.contents(self.root, load_project(self.root, ci=True))

    def test_incomplete_or_local_identity_is_rejected(self):
        local = self.root / "project.local.yaml"
        local.write_text("framework:\n  plugin:\n    name: impersonated\n")
        with self.assertRaisesRegex(ConfigError, "not locally overridable"):
            load_project(self.root)
        self.assertEqual(load_project(self.root, ci=True)["framework"]["plugin"]["name"], "games")
        incomplete = self.config.read_text(encoding="utf-8").replace("    author: Devsolux\n", "")
        self.config.write_text(incomplete, encoding="utf-8")
        with self.assertRaisesRegex(ConfigError, "missing author"):
            distribution.build(self.root)

    def test_readme_installation_order(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        installation = readme.split("\n## Installation\n", 1)[1].split("\n## ", 1)[0]
        self.assertEqual([line.removeprefix("### ") for line in installation.splitlines() if line.startswith("### ")],
                         ["Claude Code", "Codex CLI", "Antigravity CLI", "DeepSeek Harness Desktop", "Other hosts"])
