# Building, testing and verifying 1.0.0

The repository provides two related command surfaces: framework maintenance and
configured game delivery. Both use `tools/games_cli.py`; Make is a small convenience
wrapper. CI calls the same deterministic Python commands and does not run Claude.

## Framework installation and release archives

Use Python 3.10 or newer, Git, Bash, and optionally GNU Make. The tested local
environment and remaining external checks are recorded in `VALIDATION.md`.

```bash
make install
make doctor
make check
make build
```

Installation creates `.venv/` and installs `PyYAML==6.0.3` from `requirements.txt`.
It does not alter system Python or install a game engine. Subsequent Make targets
select that virtual environment automatically. Windows users can run the commands
in Git Bash with GNU Make, or call these entry points directly:

```bash
python tools/bootstrap.py install
.venv/Scripts/python.exe tools/games_cli.py check
.venv/Scripts/python.exe tools/games_cli.py build
```

On macOS/Linux, use `.venv/bin/python`. The minimum Python version is included in
the framework's hosted CI matrix alongside Linux, Windows and macOS checks.
Declaring a matrix does not claim those hosted jobs have already executed.

`make build` runs `check` and produces:

- `dist/games-1.0.0.zip`
- `dist/games-1.0.0.tar.gz`
- `dist/SHA256SUMS`

Both archives contain the same source files and an internal `MANIFEST.json` with
per-file SHA-256 hashes. Ordering, timestamps, archive ownership and source modes
are normalized. Identical working-tree inputs produce identical archives in the
same runtime; engine exports are not promised to be byte-for-byte reproducible.
Archives include uncommitted source changes, so review the worktree before a
release. Private local configuration, credentials, engine caches, session state
and generated output are excluded. The original MIT license remains included.

`make init DEST=../my-game` installs the template into a **new** directory without
Git history. Existing destinations are refused. A new game should have its own
repository and engine configuration. `make clean` removes only `build/` and
`dist/` marked as tool-owned; it preserves source and `.venv/`, refuses symlinks,
and refuses output locked by an active operation. Inspect a stale lock before
removing it manually. Parallel game operations need separate checkouts because
they share import caches and output paths.

## Configuring an actual game

Place the supplied game requirements in `GAME_BRIEF.md` or `PROJECT_PLAN.md`, then
run `/start` in Claude Code. `/import-game-brief` normalizes them with provenance;
the existing design, architecture and story skills own subsequent planning.
The framework refactor's `docs/IMPLEMENTATION_PLAN.md` is not a game brief or a
game approval. A game's derived implementation plan carries an explicit document
kind marker and links back to the authoritative stories.

`/setup-engine` records the approved engine/version, language and selected
targets in `project.yaml`, creates or inspects the real engine project, and
checks platform feasibility. `/test-setup` establishes an actual test runner,
JUnit report path, smoke command and canonical game CI workflow. The engine's
own source/export files remain the build authority.

For example, after approving Godot 4.7.2/GDScript and Linux, the delivery portion
of a configured project could contain:

```yaml
schema_version: 1
framework:
  version: "1.0.0"
engine:
  name: Godot
  version: "4.7.2"
  language: GDScript
platform:
  targets: [linux-x64]
  primary_test_target: linux-x64
commands:
  test: bash tools/run-tests.sh
  smoke: bash tools/run-smoke.sh
testing:
  report: reports/**/*.xml
build:
  targets:
    linux-x64:
      preset: "Linux Release"
      artifact: build/linux-x64/game.x86_64
```

This example describes the contract; it does not install the named scripts or
pretend their tests exist. `/test-setup` must create and execute the actual
engine-appropriate commands. Commands can also be host maps with `linux`,
`windows`, `macos`, and `default` keys. They run in Bash with error and pipeline
failure propagation, from the project root. Godot must have a real
`project.godot`, an existing `res://` main scene, and a committed preset whose
name matches `build.targets.linux-x64.preset` and selects x86_64. Preset names
are project-defined: `Linux Release` above is only this example's name, not a
required one. Commit `export_presets.cfg` and keep signing credentials outside it. The full schema lives in
`.claude/docs/effects-map.md`.

The resolver rejects unknown/duplicate keys, invalid shapes, legacy mirrors,
unselected build profiles and unsafe paths. Personal settings may override only
the explicit local whitelist. CI reads committed settings and does not open
`project.local.yaml`, even when that local file is malformed. The selected
engine, targets, build profiles and test commands cannot be changed locally.

## Game command sequence

```bash
make game-validate
.venv/bin/python tools/games_cli.py doctor --game --target linux-x64
make game-test
make game-build TARGET=linux-x64
make evidence-check TARGET=linux-x64
make game-package TARGET=linux-x64
```

Use `.venv/Scripts/python.exe` for the explicit doctor command on Windows.
The game engine must be installed at the configured path or discoverable on
`PATH`; `GODOT` can specify its executable. Every execution verifies the binary's
reported version against the committed exact version. An unavailable or
mismatched toolchain is blocked, with no invented success record.

`game-test` removes only the previously declared report output, imports a fresh
Godot checkout, executes tests and smoke, and parses the actual XML test cases.
No reports, zero executed tests, an all-skipped run, failures, runner errors,
nonzero exit codes, and timeouts fail the gate. A log containing a Godot
script/export error also fails even when the engine exits with code zero.

`game-build` clears only its owned target output before invoking the exact
preset or adapter. A successful command that produces nothing cannot reuse an
old artifact. It inspects executable formats and architecture, bundles, resource
packs and expected output content, then hashes the full target inventory.

`game-package` rechecks the current tests and candidate before creating
`build/packages/game-<target>-unsigned.tar.gz` and its checksum. The package
retains the candidate, test reports and the exact evidence/log files needed to
recheck it against the matching source. Tar preserves executable modes across
artifact upload/download; upload-artifact's outer archive alone does not.
Extract into a clean checkout of the matching source and run `evidence-check`
there. Retained receipts are integrity/provenance records, not cryptographic
attestations by a trusted build service.

## Target and toolchain boundaries

| Target | Deterministic candidate checks | Further acceptance required |
|---|---|---|
| `windows-x64` | x86-64 PE executable; Godot PCK content; unsigned preset | Native launch, input, assets, gameplay and release packaging |
| `linux-x64` | x86-64 ELF executable and executable mode; Godot PCK content | Native launch with required graphics/audio stack and target distribution |
| `macos` | Real app/ZIP, Info.plist, Mach-O executable and Godot resource pack; signing/notarization disabled | Native launch, quarantine/signing behavior, supported hardware, separate release signing/notarization |
| `android` | Unsigned APK with manifest, arm64 libraries and assets; SDK/Java present | Appropriate emulator and physical-device gameplay, touch/lifecycle/performance, release signing/store requirements |
| `ios` | Exported Xcode project plus successful unsigned Release-iphoneos app build on macOS/Xcode | Signed physical-device run, touch/lifecycle/performance, provisioning and store acceptance |

The built-in hosted generator supports **Godot/GDScript only**, with an exact
stable `4.x.y` version and no secondary language. Godot C# and mixed-language
projects require separately provisioned and verified .NET/native workflows.
Unity and Unreal retain the existing studio workflows and strict configuration
contract, but each target needs a real committed `tools/` build adapter, exact
editor version and trusted licensing/toolchain setup. Their hosted workflows
must be authored and verified through `/test-setup`; generation refuses to
substitute the Godot adapter or an untrusted self-hosted pull-request runner.

Generic adapters receive `GAMES_TARGET`, `GAMES_ARTIFACT` (an absolute destination)
and `GAMES_UNSIGNED=1`. Their argv is committed under
`build.targets.<target>.command`; they must invoke the real editor/build system,
propagate errors and produce all resources under `build/<target>/`. An absent
adapter, a missing module/license, or an unavailable platform is incomplete setup.

The Godot Android adapter currently runs on **Linux**. It writes project-owned
isolated editor settings under `build/toolchain/` and sets `XDG_CONFIG_HOME`,
leaving the developer's global settings and export-template data directory alone.
It requires `ANDROID_HOME` (or `ANDROID_SDK_ROOT`) and `JAVA_HOME`. The generated
workflow provisions Java 17, Android platform 35/build-tools 35.0.1, NDK
28.1.13356709 and CMake 3.10.2.4988404 from the reviewed Godot 4.6 instructions
(verified on 4.6; not yet re-verified for 4.7). Review these requirements against
any different approved engine release before treating its Android setup as verified.

The Godot iOS preset must export the project only, specify a real bundle/team
identifier, and declare its `.xcodeproj` artifact. The adapter calls Xcode with
code signing disabled, preserves the actual built `.app` separately from build
caches, and inspects it. An Xcode project directory by itself does not pass.

## Evidence and workflow ownership

Machine evidence is written under `build/evidence/`: engine version, actual
host/architecture, source digest, commands, exit codes, times, logs, report
counts, output inventory and hashes. `evidence-check` reparses reports,
reinspects artifacts and rejects modified, missing or stale evidence.

The input digest includes source, engine project/export files, committed
configuration, build/test scripts, dependencies and workflows. It excludes
generated caches, private overrides and process documents such as story status
or QA narratives. Executable scripts in those process directories remain inputs;
put custom build/test adapters under `tools/` for clear ownership. Updating a
story's status therefore does not invalidate the
test that justified it. Changing executable inputs does. LF normalization is
committed in `.gitattributes` for consistent text inputs across hosts.

Headless tests record the **actual headless host**, not an inferred native
platform pass from `primary_test_target`. Machine evidence does not replace
human playtests, screenshots, native launch observation, signed device testing
or release approval. See `.claude/docs/verification-evidence.md` for the separate
verification stages.

`.github/workflows/framework-ci.yml` checks and packages Gamestudio on manual
dispatch. A configured game has exactly one `.github/workflows/game-ci.yml`,
owned by `/test-setup`.
For the built-in Godot adapter:

```bash
make game-ci
.venv/bin/python tools/games_cli.py game-ci --check
```

The generated workflow validates committed config, runs tests, then builds only
selected targets after the test job passes. Build jobs retrieve those test
receipts, verify the combined source/artifact evidence, and upload mode-preserving
candidate packages. Existing custom game CI or an old `tests.yml` requires a
reviewed migration; the generator refuses to discard it. Workflows use pinned
action commit SHAs, read-only contents permissions, no persisted checkout
credentials, no Claude invocation, and no signing/publishing steps.

Hosted images and installed SDKs can evolve despite action/engine pins. Successful
CI proves the checks it actually ran on that source and runner; it does not
establish reproducible toolchain images or readiness on every user's device.

## Primary references reviewed for the adapter

The Godot links below are the 4.6 / 4.6.1 sources the adapter was reviewed
against (verified on 4.6; not yet re-verified for 4.7).

- [Godot: exporting projects and command-line presets](https://docs.godotengine.org/en/4.6/tutorials/export/exporting_projects.html)
- [Godot: Android export prerequisites](https://docs.godotengine.org/en/4.6/tutorials/export/exporting_for_android.html)
- [Godot: iOS export requirements](https://docs.godotengine.org/en/4.6/tutorials/export/exporting_for_ios.html)
- [Godot: editor data and configuration paths](https://docs.godotengine.org/en/4.6/tutorials/io/data_paths.html)
- [Godot 4.6.1 Android exporter source](https://github.com/godotengine/godot/blob/4.6.1-stable/platform/android/export/export_plugin.cpp)
- [Godot 4.6.1 Apple exporter source](https://github.com/godotengine/godot/blob/4.6.1-stable/editor/export/editor_export_platform_apple_embedded.cpp)
- [setup-godot action inputs and platform support](https://github.com/chickensoft-games/setup-godot)
- [GitHub artifact upload: permission loss and tar workaround](https://github.com/actions/upload-artifact#permission-loss)
- [GitHub hosted runner reference](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)

## Optional asset commands

`make install` installs the framework only. Producer provisioning is deliberately
separate; `docs/ASSET_PIPELINE.md` defines the reviewed source pin, request,
handoff, review schemas and real acceptance requirements.

`asset-generate` previews unless `EXECUTE=1`; CI forbids live generation.
`asset-collect`, `asset-verify`, `asset-stage` and `assets-check` use deterministic
Gamestudio tools. The Python interface is `python tools/games_cli.py <command>`;
run it with the framework environment. Requests use `--request`, handoffs
`--handoff`, candidates `--candidate`, reviews `--review`, and live execution
requires `--execute`.

Retained asset evidence under `artifacts/assets/` is committed source input,
not disposable build output. Its reviewed generation log and provider reports
are included in source archives and initialization. Game validation, framework
lint and packaging recheck staged evidence without the external producer.
Candidate workspaces under `build/` remain disposable; stage reviewed data
before cleaning. No generated source is executed during offline intake/audit.

The Gamestudio producer bridge uses a separate operator-provided Python, verifies
the installed documented console entry's source pin and invokes argv without a
shell. All engine and asset subprocesses reuse `tools/games/process.py` for
timeouts, descendant cleanup, exit codes and execution logs.
