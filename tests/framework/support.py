"""Small engine-shaped fixtures; these are not native engine verification."""

from pathlib import Path
import shlex
import shutil
import sys
import tempfile

import yaml


# The full path: on Windows a bare "bash" starts the WSL stub in System32, not Git Bash.
BASH = shutil.which("bash")


def temporary_directory(prefix: str = "games-test-"):
    """Keep concurrent test fixtures out of source archives and input digests."""
    directory = Path(__file__).resolve().parents[2] / ".scratch/framework-tests"
    directory.mkdir(parents=True, exist_ok=True)
    return tempfile.TemporaryDirectory(prefix=prefix, dir=directory)


def python_command(script: str) -> str:
    # Git Bash accepts forward-slash Windows paths without shell reinterpretation.
    return shlex.join([Path(sys.executable).as_posix(), "-c", script])


def game_fixture(root: Path, targets=("linux-x64",)) -> dict:
    root.mkdir(parents=True, exist_ok=True)
    data = {
        "schema_version": 1,
        "framework": {"version": "1.0.0"},
        "engine": {"name": "Godot", "version": "4.6.1", "language": "GDScript"},
        "platform": {"targets": list(targets), "primary_test_target": targets[0]},
        "commands": {
            "test": python_command('from pathlib import Path; p=Path("reports/results.xml"); p.parent.mkdir(exist_ok=True); p.write_text(\'<testsuite tests="1"><testcase name="core"/></testsuite>\')'),
            "smoke": python_command("print('test fixture smoke executed')"),
        },
        "testing": {"report": "reports/*.xml"},
        "build": {"targets": {}},
    }
    platforms = {"linux-x64": "Linux", "windows-x64": "Windows Desktop", "macos": "macOS", "android": "Android", "ios": "iOS"}
    files = {"linux-x64": "game.x86_64", "windows-x64": "game.exe", "macos": "game.zip", "android": "game.apk", "ios": "game.xcodeproj"}
    presets = []
    for index, target in enumerate(targets):
        data["build"]["targets"][target] = {"preset": f"Test {target}", "artifact": f"build/{target}/{files[target]}"}
        presets.append(f'[preset.{index}]\nname="Test {target}"\nplatform="{platforms[target]}"\n\n[preset.{index}.options]\n')
        presets.append('binary_format/architecture="x86_64"\nbinary_format/embed_pck=false\ncodesign/enable=false\ncodesign/codesign=0\nnotarization/notarization=0\npackage/signed=false\npackage/unique_name="org.test.game"\narchitectures/arm64-v8a=true\napplication/export_project_only=true\napplication/app_store_team_id="ABCDEFGHIJ"\napplication/bundle_identifier="org.test.game"\n')
    (root / "project.yaml").write_text(yaml.safe_dump(data, sort_keys=False))
    (root / "project.godot").write_text('config_version=5\n\n[application]\nconfig/name="Framework fixture"\nrun/main_scene="res://src/main.tscn"\n')
    (root / "export_presets.cfg").write_text("\n".join(presets))
    (root / "src").mkdir()
    (root / "src/main.tscn").write_text('[gd_scene format=3]\n[node name="Main" type="Node"]\n')
    (root / "LICENSE").write_text("Fixture license, not a real game artifact.\n")
    return data


def framework_fixture(root: Path) -> None:
    for name, text in {
        "Makefile": "help:\n\t@echo fixture\n", "project.yaml": 'schema_version: 1\nframework:\n  version: "1.0.0"\n',
        "LICENSE": "MIT fixture\n", "tools/games_cli.py": "# Fixture source\n", ".claude/settings.json": '{}\n',
        "addons/gdUnit4/bin/GdUnitCmdTool.gd": "# Preserve the test runner, not a compiled binary\n",
    }.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
