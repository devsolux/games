# /test-setup — Phase 3: Create Directory Structure

> Part of `/test-setup`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## Phase 3: Create Directory Structure

**In this file:**

- `tests/README.md`
- `production/qa/evidence/.gitkeep`
- Engine-specific files

Under the approved setup changeset, create only missing files and preserve
existing tests. Verify any changed native assembly boundaries.

### `tests/README.md`

````markdown
# Test Infrastructure

**Engine**: [engine name + version]
**Test Framework**: [Bundled GDScript runner (`tests/support/run_tests.gd`) | GdUnit4 (owner-approved) | Unity Test Framework | UE Automation | Node test runner]
**CI**: `.github/workflows/game-ci.yml`
**Setup date**: [date]

## Directory Layout

```
tests/
  unit/           # Isolated unit tests (formulas, state machines, logic)
  integration/    # Cross-system and save/load tests
  smoke/          # Critical path test list for /smoke-check gate
```

[Unity/Unreal — replace the unit/integration lines: unit and integration tests
live under the engine's test root, `Assets/Tests/EditMode|PlayMode/[System]/`
or `Source/<Module>/Private/Tests/[System]/`; `tests/` keeps this README and
`smoke/`. Every `tests/unit/` path below means that test root.]

```
production/qa/
  evidence/       # Screenshot logs and manual test sign-off records
```

> **Manual evidence lives under `production/qa/evidence/`, not `tests/`** — that
> is where every consumer reads it.

## Running Tests

[Engine-specific command — see below]

## Test Naming

Names follow the engine's language (`.claude/rules/test-standards.md`):
- **Godot**: file `[system]_[feature]_test.gd`, function `test_[scenario]_[expected]`
  — `combat_damage_test.gd` → `test_base_attack_returns_expected_damage()`
- **ThreeNative**: file `[system].test.mjs`, `test("[scenario] [expected]")`
  — `combat.test.mjs` → `test("a base attack returns the expected damage")`
- **Unity**: class `[System]Tests` in `[System]Tests.cs`, method `[Scenario]_[Expected]`
  — `CombatTests.cs` → `BaseAttack_ReturnsExpectedDamage()`
- **Unreal**: class `F[System][Scenario]Test`, test name `<Project>.[System].[Scenario]`
  — `FCombatBaseAttackTest` → `<Project>.Combat.BaseAttack`
  [`<Project>` is the root the filter in `commands.test` uses — write it out:
  the project name, or the distinct root `/setup-engine` chose]

## Story Type → Test Evidence

| Story Type | Required Evidence | Location |
|---|---|---|
| Logic | Automated unit test — must pass | `tests/unit/[system]/` |
| Integration | Integration test OR playtest doc | `tests/integration/[system]/` (ThreeNative: `playtests/`) |
| Visual/Feel | Screenshot + lead sign-off | `production/qa/evidence/` |
| UI | Retained screenshot of each screen touched | `production/qa/evidence/` |
| Config/Data | Smoke check pass | `production/qa/smoke-*.md` |

## CI

Tests run automatically on every push to `main` and on every pull request.
A failed or empty test suite fails its CI job. Required-check/branch-protection
configuration must be verified separately; creating this workflow does not set it.
````

The README and this skill's completion summary name the same evidence path —
`production/qa/evidence/` is where `/smoke-check`, `/test-evidence-review`,
`/qa-plan` and the evidence table in `.claude/docs/coding-standards.md` read,
so a `tests/evidence/` would be a directory nothing reads.

### `production/qa/evidence/.gitkeep`

Create it empty. Git does not keep an empty directory, and this is where
`/story-done`, `/smoke-check` and `/test-evidence-review` look for screenshots and
sign-off records — the completion summary lists it, so it must exist.

### Engine-specific files

#### Godot 4 (`Engine: Godot`)

**Default: the bundled runner, no download.** The framework ships a small
dependency-free GDScript runner in this skill's `assets/godot/`. Install both
files unchanged into the game's `tests/support/` (an existing differing copy is
user work: show the diff and ask, never overwrite it):

```bash
mkdir -p tests/support
cp .claude/skills/test-setup/assets/godot/run_tests.gd .claude/skills/test-setup/assets/godot/test_case.gd tests/support/
```

Configure `project.yaml`:

```yaml
commands:
  test: "godot --headless --path . --script res://tests/support/run_tests.gd"
testing:
  report: "reports/junit.xml"
```

The runner discovers `*_test.gd` under `res://tests/unit` and
`res://tests/integration` in sorted order, runs each `test_*` method on a fresh
instance (optional `before_each()`/`after_each()`) and writes JUnit XML to
`reports/junit.xml`. Exit 0 means at least one test ran and none failed, 1 any
failure, 2 no tests found. A test fails on a failed assertion, on a script error
logged while it runs (captured with `OS.add_logger`, so a null call cannot
return a default and pass), or on leaked orphan nodes. A `*_test.gd` that cannot
load or does not extend the base is a failure, not a skip. Tests write
`extends "res://tests/support/test_case.gd"` and use `assert_true`,
`assert_false`, `assert_eq`, `assert_almost_eq`, `add_to_tree` (freed after the
test), `wait_frames` and `wait_physics_frames`. This behaviour is executed on
Godot 4.7.2 by `tests/framework/test_godot_runner.py`; `OS.add_logger` is NOT
SOURCEABLE in `docs/engine-reference/godot/` for other versions, so on another
pin that test must pass before the runner is trusted. Do not write a different
runner or edit the installed copy to make a failing test pass.

**Optional upgrade: gdUnit4, only after the owner approves the download.**
gdUnit4 is a third-party addon that must be downloaded. Present the exact pinned
release, source and license and ask the owner; without an explicit yes, keep the
bundled runner and download nothing. Switching replaces `commands.test` and
`testing.report` and ports each `*_test.gd` to `GdUnitTestSuite`; never run both
runners over the same files. The guidance below is source-checked and verified
on Godot 4.6 (4.6.1 / gdUnit4 6.1.3), not yet re-verified for 4.7.

Do not write a runner script for gdUnit4: it ships its own command-line runner,
`res://addons/gdUnit4/bin/GdUnitCmdTool.gd` (capital U). Pin the approved compatible
runner release, retain its license, and read that version's supported options.
For the source-checked GDScript example, configure `commands.test` with this
direct noninteractive invocation:

```bash
godot --headless --path . --script res://addons/gdUnit4/bin/GdUnitCmdTool.gd -a res://tests --ignoreHeadlessMode -rd res://reports
```

The gdUnit4 runner explicitly supports `--ignoreHeadlessMode` and `-rd`. Set
`testing.report` to the actual fresh JUnit XML glob it emits under `reports/`
(for example `reports/**/*.xml` after inspecting the output). gdUnit4's nonzero
orphan-node warning fails the gate: repair the leak instead of mapping its exit
code to success.

**Both runners:** `game-test` already performs one headless editor import before
the configured test command, rebuilding a fresh checkout's `.godot/` class cache.
Do not add a duplicate import to `commands.test`. If diagnosing the runner
directly outside that wrapper, import once first with
`godot --headless --path . --editor --import`.

Omit both `-d`/`--debug` and `--remote-debug` for unattended tests. Godot's local
interactive debugger is enabled by `-d`; its default empty debug URI creates no
debugger. An intentionally unreachable remote port emits engine errors and is
incompatible with the required error-log gate. Do not suppress those errors,
filter the log, or weaken `ENGINE_ERRORS` to make a successful run look clean.

Headless tests must cover deterministic logic/resource behavior. UI/InputEvent
behavior needs the separately provisioned visible/native path and retained
runtime evidence. A missing report, zero executed tests, a script error, or any
nonzero runner exit fails the gate.

Sources for the gdUnit4 invocation are [gdUnit4 6.1.3's CLI runner](https://github.com/godot-gdunit-labs/gdUnit4/blob/v6.1.3/addons/gdUnit4/src/core/runners/GdUnitTestCIRunner.gd),
[Godot 4.6's CLI reference](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html),
and [Godot 4.6.1's debugger initialization](https://github.com/godotengine/godot/blob/4.6.1-stable/core/debugger/engine_debugger.cpp).
For a 4.7 pin, `docs/engine-reference/godot/current-best-practices.md` records the
4.7 CLI options used here as unchanged from 4.6 and gdUnit4 compatibility with 4.7
as NOT SOURCEABLE: treat the pair as unverified until it is executed on 4.7.
These establish supported configuration, not an executed result for the user's
game. Whichever runner is installed, run it through `make game-test` and retain
the actual nonempty report/log evidence before marking the setup verified.

Create `tests/unit/.gdignore_placeholder` with content:
`# Unit tests go here — one subdirectory per system (e.g., tests/unit/combat/)`

Create `tests/integration/.gdignore_placeholder` with content:
`# Integration tests go here — one subdirectory per system`

Note in the README's **Running Tests**: `make game-test`, or directly
`godot --headless --path . --script res://tests/support/run_tests.gd` after one
import; report at `reports/junit.xml`; exit 0 pass, 1 failure, 2 no tests.

Only when the owner approved the gdUnit4 download, note instead: **Installing the approved GdUnit4 release**
```
1. Select the approved, engine-compatible pinned GdUnit4 release; do not install an unreviewed floating latest version
2. Enable the plugin: Project → Project Settings → Plugins → GdUnit4 ✓
3. Restart the editor
4. Verify version, license, res://addons/gdUnit4/bin/GdUnitCmdTool.gd (capital U), and a real executed bootstrap test
```

#### Unity (`Engine: Unity`)

Tests live under **`Assets/Tests/`** — Unity compiles only `Assets/` and
`Packages/`. A test under `tests/` is never compiled, and the run then reports
**0 tests, `Passed`, exit 0** (verified on 6000.3.23f1): a false pass.

First check the Test Framework package:
`grep -q 'com.unity.test-framework' Packages/manifest.json`. Without it
`-runTests` does not fail — it hangs. If absent, ask to add
`"com.unity.test-framework"` to `dependencies` at the version your editor
bundles. Unity 6 releases bundle different ones — 1.6.0 in 6000.3.23f1, 1.5.1 in
6000.1.0f1 — so read it rather than copy a number: on Windows it is the
`version` in `Data/Resources/PackageManager/BuiltInPackages/com.unity.test-framework/package.json`
under the folder that holds `Unity.exe`.

Create `Assets/Tests/EditMode/EditModeTests.asmdef` — unit tests, no Play Mode:
```json
{
  "name": "EditModeTests",
  "references": ["UnityEngine.TestRunner", "UnityEditor.TestRunner"],
  "includePlatforms": ["Editor"],
  "overrideReferences": true,
  "precompiledReferences": ["nunit.framework.dll"],
  "autoReferenced": false,
  "defineConstraints": ["UNITY_INCLUDE_TESTS"]
}
```

Create `Assets/Tests/PlayMode/PlayModeTests.asmdef` — integration tests in a
running scene: the same JSON with `"name": "PlayModeTests"` and
`"includePlatforms": []`.

> **A test assembly cannot see code in the default `Assembly-CSharp`.** An
> `.asmdef` can reference only other `.asmdef`s. If the game's scripts have no
> `.asmdef` of their own, ask before creating one (e.g. `Assets/Scripts/Game.asmdef`)
> and add `"Game"` to both test assemblies' `references`. Without it the first
> test that names a game class fails to compile. Moving scripts into an
> `.asmdef` changes what they can see, so before creating it:
>
> - **List the packages the scripts use.** `Assembly-CSharp` references every
>   package on its own; an `.asmdef` references only what it names. Read the
>   scripts' `using` lines and add the matching assemblies — commonly
>   `"Unity.InputSystem"`, `"Unity.TextMeshPro"`, `"UnityEngine.UI"`:
>   `{ "name": "Game", "references": ["Unity.InputSystem", "Unity.TextMeshPro"] }`.
>   Name only packages the project has installed.
> - **Give each `Editor/` folder under it its own `.asmdef`** with
>   `"includePlatforms": ["Editor"]` and `"references": ["Game"]`. Otherwise
>   editor scripts join the runtime assembly, and `using UnityEditor;` breaks the
>   player build.

Note in the README: **Running Unity tests** (use the editor executable —
`Unity` on `PATH` may be Unity's separate CLI, not the editor)
```
"<Unity editor>" -batchmode -runTests -projectPath . -testPlatform EditMode -testResults test-results/editmode.xml
"<Unity editor>" -batchmode -runTests -projectPath . -testPlatform PlayMode -testResults test-results/playmode.xml
```
Exit **0** when every test passes, **2** when any fails. Exit 1 or 3 is a FAIL
too: 1 is a compile error, which writes no results file, and 3 a failed run.
So is 4 (an unknown `-testPlatform`), and any other non-zero exit.
Delete `test-results/editmode.xml` before each run so an old file is never read
as a new result. Read the `<test-run>`
element of the results file: `testcasecount="0"` means nothing was compiled or
found — report it as not assessed, never as a pass. Do not add `-quit`;
`-runTests` exits by itself. Play Mode is the second line: a separate run with
its own results file, read the same way, and deleted before each run the same
way. An Edit Mode run never runs the tests in `Assets/Tests/PlayMode/`, so
`/smoke-check` runs both whenever that folder holds tests.

#### Unreal Engine (`Engine: Unreal` or `Engine: UE5`)

Tests live **inside the game module**: `Source/<Module>/Private/Tests/`, where
`<Module>` is the primary game module (for a C++ project, the `.uproject` name).
UnrealBuildTool compiles only module folders — a tests folder directly under
`Source/` is not a module, so a test there is silently never built and every
run reports `No automation tests matched`.

Create `Source/<Module>/Private/Tests/README.md`. `<Project>.` in it — and
`[ProjectName].` in the CI filter below — is the test root the filter in
`commands.test` uses: the project name, or the distinct root `/setup-engine`
chose when the project's name is also an engine area. Write that root:
```markdown
# Unreal Automation Tests
Tests use the UE Automation Testing Framework and compile with this module.
Wrap each test file in `#if WITH_DEV_AUTOMATION_TESTS` … `#endif`.
Flags: `EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter`
(there is no `GameFilter` flag).

Run via: Session Frontend → Automation → select "<Project>." tests
Or headlessly from the project root, after building the editor target — on a
fresh checkout the editor exits before any test runs:
"<UE root>/Engine/Binaries/DotNET/UnrealBuildTool/UnrealBuildTool.exe" <Project>Editor Win64 Development -Project="$(pwd -W 2>/dev/null || pwd)/<Project>.uproject"
"<UE root>/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" "$(pwd -W 2>/dev/null || pwd)/<Project>.uproject" -ExecCmds="Automation RunTests <Project>.; Quit" -unattended -nullrhi -stdout -FullStdOutLogOutput
The project path must be absolute: UE does not find a relative one (exit 1,
"Project file not found"). Those two lines are Windows'. On Linux build with
`Engine/Build/BatchFiles/Linux/Build.sh <Project>Editor Linux Development -Project="$(pwd -W 2>/dev/null || pwd)/<Project>.uproject"` and run
the tests with `Engine/Binaries/Linux/UnrealEditor` and the same arguments; on
macOS build with `Engine/Build/BatchFiles/Mac/Build.sh <Project>Editor Mac Development -Project="$(pwd -W 2>/dev/null || pwd)/<Project>.uproject"`
— Epic documents no command-line editor inside `UnrealEditor.app` for the test
run (see `docs/engine-reference/unreal/current-best-practices.md`, "Command Line").

Read the output, not the exit code: a failing test and a run that matched nothing both exit 255.
`Result={Fail}` is a failure; `No automation tests matched` means no test was
built or named `<Project>.…`.

Test class naming: F[System][Scenario]Test — one class per test; a second
test reusing a class name fails to link
Test name: "<Project>.[System].[Scenario]"
```

---

## Executed report contract

Configure `testing.report` to the actual fresh JUnit XML glob under `reports/`,
`test-results/`, or `build/test-results/` produced by the selected native runner, and `commands.test` to its reviewed bounded invocation.
Use `make game-test` for the shared freshness/nonempty/failure gate. Preserve
separate Unity EditMode and PlayMode results, and translate Unreal native results
only with a committed deterministic adapter when required. The old examples'
runner exit codes are version-specific observations, not a reason to accept
missing or zero-count reports. The actual installed runner/version is verified
at setup. No generated report or empty suite may stand in for executed tests.
