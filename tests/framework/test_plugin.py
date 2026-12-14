"""Verify the shipped plugin, shared skill and catalog contracts offline."""

import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import unittest
import zipfile

from jsonschema import Draft202012Validator, ValidationError
from referencing import Registry
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from games import distribution, plugin
from games.config import ConfigError, load_project
from support import framework_fixture, temporary_directory

SCHEMA = Path(__file__).with_name("fixtures") / "agent-plugins-1.0.0.schema.json"
SCHEMA_SHA256 = "0a4aad95ce337878ad38802ebf0daa3fde76abe3f65400c86bcbb1ec0b3ab883"


def strict_json(raw):
    def unique_object(pairs):
        value = dict(pairs)
        if len(value) != len(pairs):
            raise ValueError("Duplicate JSON key")
        return value

    def invalid_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=invalid_constant)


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

    def unpack(self, path):
        destination = self.root / "relocated archives"
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            self.assertEqual(len(names), len({name.casefold() for name in names}))
            self.assertEqual(archive.testzip(), None)
            for entry in archive.infolist():
                name = PurePosixPath(entry.filename)
                self.assertEqual(name.parts[0], path.stem)
                self.assertFalse(name.is_absolute())
                self.assertNotIn("..", name.parts)
                self.assertNotIn("\\", entry.filename)
                self.assertNotIn(":", entry.filename)
                self.assertEqual(entry.external_attr >> 16, stat.S_IFREG | 0o644)
            archive.extractall(destination)
        return destination / path.stem

    def schema_validator(self):
        raw = SCHEMA.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), SCHEMA_SHA256)
        schema = strict_json(raw)
        self.assertEqual(schema["$id"], plugin.PORTABLE_SCHEMA)
        Draft202012Validator.check_schema(schema)
        return Draft202012Validator(schema, registry=Registry())

    def test_archives_use_yaml_identity_and_ship_only_the_declared_components(self):
        release = "9.2.1-rc.3"
        outputs = distribution.build(self.root)
        native_zip = self.root / f"dist/games-plugin-{release}.zip"
        portable_zip = self.root / f"dist/games-portable-plugin-{release}.zip"
        self.assertIn(native_zip, outputs)
        self.assertIn(portable_zip, outputs)
        native, portable = (self.unpack(path) for path in (native_zip, portable_zip))

        shared_files = {"LICENSE", "README.md", plugin.SKILL}
        self.assertEqual({path.relative_to(native).as_posix() for path in native.rglob("*") if path.is_file()}, {
            *shared_files, ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
            ".cursor-plugin/plugin.json", ".cursor-plugin/marketplace.json",
            ".windsurf/rules/games.md", ".windsurf/workflows/estimate.md",
        })
        self.assertEqual({path.relative_to(portable).as_posix() for path in portable.rglob("*") if path.is_file()}, {
            *shared_files, "plugin.json", ".agents/plugins/marketplace.json",
        })
        self.assertEqual((native / plugin.SKILL).read_bytes(), self.source)
        _, native_header, native_body = self.source.split(b"---", 2)
        _, header, body = (portable / plugin.SKILL).read_bytes().split(b"---", 2)
        self.assertEqual(body, native_body)
        self.assertEqual(yaml.safe_load(header), {
            "name": "estimate", "description": yaml.safe_load(native_header)["description"],
        })
        for root, host in ((native, b"Claude Code"), (portable, b"Codex CLI")):
            self.assertEqual((root / "LICENSE").read_bytes(), (self.root / "LICENSE").read_bytes())
            readme = (root / "README.md").read_bytes()
            self.assertTrue(readme.startswith(b"# Gamestudio\n"))
            self.assertIn(host, readme)
            self.assertIn(b"https://github.com/devsolux/games#installation", readme)

        manifest_path = portable / "plugin.json"
        manifest = strict_json(manifest_path.read_bytes())
        self.schema_validator().validate(manifest)
        common = {
            "name": "games", "version": release, "description": "Read-only game task estimation",
            "author": {"name": "Devsolux"}, "homepage": "https://github.com/devsolux/games",
            "repository": "https://github.com/devsolux/games", "license": "MIT",
        }
        self.assertEqual(manifest, {**common, "$schema": plugin.PORTABLE_SCHEMA, "extensions": {
            "com.openai": {"interface": {
                "displayName": "Gamestudio", "shortDescription": common["description"],
                "longDescription": "Estimate effort, dependencies and risk for a task in your Gamestudio project.",
                "developerName": "Devsolux", "category": "Productivity", "websiteURL": common["homepage"],
            }},
        }})
        for manifest_name, extra in {
            ".claude-plugin/plugin.json": {"displayName": "Gamestudio"},
            ".cursor-plugin/plugin.json": {"skills": "./skills/"},
        }.items():
            with self.subTest(manifest=manifest_name):
                self.assertEqual(strict_json((native / manifest_name).read_bytes()), {**common, **extra})
        for host in (".claude-plugin", ".cursor-plugin"):
            catalog = strict_json((native / host / "marketplace.json").read_bytes())
            expected = {"name": "games", "owner": common["author"], "plugins": [{
                "name": "games", "source": "./", "description": common["description"],
            }]}
            if host == ".claude-plugin":
                expected["description"] = common["description"]
            self.assertEqual(catalog, expected)
            source = (native / catalog["plugins"][0]["source"]).resolve()
            self.assertEqual(source, native.resolve())
            self.assertTrue((source / host / "plugin.json").is_file())
        catalog = strict_json((portable / ".agents/plugins/marketplace.json").read_bytes())
        self.assertEqual(catalog, {"name": "games", "interface": {"displayName": "Gamestudio"}, "plugins": [{
            "name": "games", "source": {"source": "local", "path": "./"},
            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}, "category": "Productivity",
        }]})
        self.assertEqual((portable / catalog["plugins"][0]["source"]["path"] / "plugin.json").resolve(),
                         manifest_path.resolve())
        for name, maximum in ((".windsurf/rules/games.md", 20), (".windsurf/workflows/estimate.md", 15)):
            pointer = (native / name).read_bytes()
            self.assertIn(plugin.SKILL.encode(), pointer)
            self.assertLessEqual(len(pointer.splitlines()), maximum)
        self.assertIn(b"trigger: model_decision", (native / ".windsurf/rules/games.md").read_bytes())
        first = {path: path.read_bytes() for path in (native_zip, portable_zip)}
        for path, data in first.items():
            self.assertIn(f"{hashlib.sha256(data).hexdigest()}  {path.name}", outputs[-1].read_text())
        distribution.build(self.root)
        for path, data in first.items():
            self.assertEqual(path.read_bytes(), data)

    def test_portable_schema_rejects_missing_or_incompatible_metadata(self):
        manifest = strict_json(plugin.contents(self.root, load_project(self.root, ci=True))
                               ["games-portable-plugin"]["plugin.json"])
        validator = self.schema_validator()
        invalid_cases = {
            "missing schema": {key: value for key, value in manifest.items() if key != "$schema"},
            "different schema": {**manifest, "$schema": plugin.PORTABLE_SCHEMA.replace("1.0.0", "1.1.0")},
            "invalid identity": {**manifest, "name": "Invalid--Name"},
            "wrong author type": {**manifest, "author": "Devsolux"},
            "native component override": {**manifest, "skills": "./skills"},
            "wrong extension type": {**manifest, "extensions": {"com.openai": True}},
        }
        for reason, invalid in invalid_cases.items():
            with self.subTest(reason=reason), self.assertRaises(ValidationError):
                validator.validate(invalid)

    def test_json_reader_rejects_duplicate_keys_and_invalid_constants(self):
        for raw in (b'{"extensions":{"com.openai":{},"com.openai":{}}}', b'{"version":NaN}'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                strict_json(raw)

    def test_packaging_rejects_host_dependencies_or_added_payload(self):
        for original, replacement in (
            (b"user-invocable: true", b"disable-model-invocation: true"),
            (b"Read, Glob, Grep", b"Read, Glob, Grep, Bash"),
            (b"model: sonnet", b"model: false"),
            (b"name: estimate", b"name: renamed"),
            (self.source.splitlines()[2], b"description: ''"),
            (b"# Estimate", b"!`echo unsafe`\n\n# Estimate"),
            (b"# Estimate", b"# Estimate\n${CLAUDE_SKILL_DIR}"),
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
