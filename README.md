# Gamestudio

Gamestudio is a template for taking an approved game brief through design,
implementation, executable checks, platform candidates and device acceptance.

**49 agents · 75 skills · one project configuration · deterministic build tools**

The framework release is set in `project.yaml` under `framework.version`.

- [Installation](#installation)
  - [Claude Code](#claude-code)
  - [Codex CLI](#codex-cli)
  - [Antigravity CLI](#antigravity-cli)
  - [DeepSeek Harness Desktop](#deepseek-harness-desktop)
  - [Other hosts](#other-hosts)
- [Lifecycle commands](#lifecycle-commands)
- [One game workflow](#one-game-workflow)
- [Documentation](#documentation)

## Installation

Requirements: **Python 3.10+**, **Git**, and **Bash**. **GNU Make** provides the
short commands below; each also has a Python entry point. Install **Claude Code**
for interactive studio sessions, and the selected engine/SDKs when configuring a
game. Framework installation does not install editors, SDKs or signing material.

From this checkout or an extracted distribution:

```bash
make install
make doctor
make check
make build
```

`make install` creates `.venv/` and installs the pinned dependencies from
`requirements.txt`.
`make build` checks and packages Gamestudio into reproducible ZIP
and tar.gz archives under `dist/`, with a file manifest and `SHA256SUMS`.
The build produces two local plugin ZIPs for the read-only `estimate` skill.
Use `games-plugin-*.zip` for Claude Code and `games-portable-plugin-*.zip` for
the portable hosts below. Run the local commands from inside the matching
ZIP's extracted top-level folder. The host's own policies govern tool access.
See the [host contract and verification record](docs/PLUGIN_HOSTS.md) for the
tested platforms and evidence.

On Windows, use Git Bash and GNU Make, or run
`python tools/bootstrap.py install`, followed by
`.venv/Scripts/python.exe tools/games_cli.py check` and
`.venv/Scripts/python.exe tools/games_cli.py build`. On macOS and Linux the
virtual-environment interpreter is `.venv/bin/python`.

### Claude Code

For the full Gamestudio workflow, create a game project and start Claude Code
from its root:

```bash
make init DEST=../my-game
cd ../my-game
make install
# Add GAME_BRIEF.md or PROJECT_PLAN.md, then start Claude Code at this root:
claude
```

Run `/start` in that session. It reads an existing brief, preserves decisions
already made, and asks only for missing material choices. Start at the project
root so the project instructions, hooks and permissions are available.

For the standalone estimate plugin, use Claude Code **2.1.282** for the
documented local marketplace route. From the extracted `games-plugin` folder,
run:

```bash
claude plugin marketplace add "$PWD"
claude plugin install games@games
claude plugin list
```

Open your game workspace and invoke `/games:estimate`. For removal, run
`claude plugin uninstall games@games`. To switch to a newly extracted build,
uninstall, run `claude plugin marketplace remove games`, then repeat the
registration and installation commands from the new folder.

### Codex CLI

Use Codex CLI **0.177.4** for the local marketplace route. From the extracted
`games-portable-plugin` folder, run:

```bash
codex plugin marketplace add "$PWD"
codex plugin add games@games
codex plugin list --marketplace games --json
```

In a new session in the game workspace, check `/skills` for `estimate`. To
replace a local build, including one installed from `games-plugin`, run
`codex plugin remove games@games` and `codex plugin marketplace remove games`.
Repeat registration and installation from the new portable folder.

### Antigravity CLI

Use Antigravity CLI **1.5.29** for the documented Agent Plugins 1.0.0 route.
From the extracted `games-portable-plugin` folder, run:

```bash
agy plugin validate --strict "$PWD"
agy plugin install "$PWD"
agy plugin list --json
```

Check the `games` entry for `estimate`, then open the game workspace. Remove
the plugin with `agy plugin uninstall games`. When updating, uninstall first
and repeat the commands from a new portable folder. The root `plugin.json`
supplies the effective manifest. Local CLI validation remains pending.

### DeepSeek Harness Desktop

**Prerelease workspace route.** In [DeepSeek Harness Desktop 0.3.0-rc.2](https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.3.0-rc.2),
use a local game workspace with the filesystem skill provider active. Copy
`skills/estimate` from the extracted portable folder to `.dsh/skills/estimate`
within the game root. Open that game folder in Desktop and check for `estimate`
among the workspace skills. To update or remove it, replace or remove the
workspace copy. This route is documented from release source. Desktop loading
is untested, and native Plugins-page installation is blocked pending a verified
package-relative skill mount.

### Other hosts

- **GitHub Copilot CLI 1.0.126.** From the extracted portable folder, run
  `copilot plugin install "$PWD"`. Check `copilot plugin list` for `games` and
  `/skills list` for `estimate` in the game session. Uninstall with
  `copilot plugin uninstall games` before installing from a newer folder.
- **Cursor.** The existing local plugin files are in the native ZIP. The
  documentation endpoint redirects to Grok, so current Cursor installation and
  discovery remain unverified.
- **VS Code 1.150.0.** Open your game with the Copilot harness. In the Command
  Palette run **Chat: Install Plugin from Source** and select the extracted
  portable folder. Check the `games` plugin and `estimate` skill in Agent
  Customizations. To replace it, open the plugin details, select **Uninstall**,
  and install from the newer folder. Remove the old extracted workspace folder
  if you previously used it to load the skill.
- **Windsurf.** The existing rule and workflow are in the native ZIP. The
  documentation endpoint redirects to Devin, so current Windsurf discovery
  remains unverified.

## Lifecycle commands

| Command | Responsibility |
|---|---|
| `make help` | Show supported commands |
| `make install` | Install pinned framework dependencies into the checkout's virtual environment |
| `make doctor` | Inspect framework prerequisites, warn on stale engine references, and show whether Claude Code is present |
| `make git-hooks` | Enable the repository git hooks (Conventional Commits check) in this clone; `make install` does it too |
| `make lint` | Validate configuration, agent/skill catalogs, shell syntax and workflow structure |
| `make test` | Run executable framework regressions |
| `make check` | Run lint and tests |
| `make build` | Check and create the framework and plugin distribution archives |
| `make clean` | Remove managed builds, distributions, Python bytecode, and tagged project caches |
| `make clean-all` | Run `clean`, then remove everything installed: `.venv/`, `node_modules/` and the `.threenative/` cache. Restore with `make install game-install` |
| `make game-install` | Install the game's locked npm packages |
| `make game-dev` | Play the game with live reload |
| `make game-playtest` | Play the web build in a real browser and check it |
| `make game-doctor TARGET=web` | Check the installed engine and toolchain |
| `make init DEST=../my-game` | Copy the template to a new project directory |
| `make framework-sync SOURCE=../games` | In a game: update its framework files from a newer template checkout. Dry run unless `APPLY=1`; keeps files the game changed (replace one with `TAKE=path`), never touches `project.yaml` or uncommitted work. See [UPGRADING](UPGRADING.md) |
| `make game-validate` | Validate a configured game and its actual target export profiles |
| `make game-test` | Execute configured tests and smoke checks; reject failed or zero-test runs |
| `make game-build TARGET=web` | Build and inspect one unsigned game candidate |
| `make game-package TARGET=web` | Package a verified candidate and its evidence, preserving executable modes |
| `make game-ci` | Generate the canonical game workflow (ThreeNative/TypeScript or Godot/GDScript) |
| `make evidence-check TARGET=web` | Recheck source, commands, reports, artifacts and retained log hashes |

The equivalent interface is `python tools/games_cli.py <command>`. Use the installed
virtual environment or an interpreter with the pinned dependency. `--root` is a
global option; `--ci` ignores `project.local.yaml` in configuration/game commands.

Cleanup removes marked `build/` and `dist/` directories, generated Python
bytecode, and root `.pytest_cache/`, `.mypy_cache/`, and `.ruff_cache/` directories
with a valid cache tag. It preserves tracked files, the virtual environment,
engine caches, and retained evidence outside the managed output directories.
An active build or distribution lock blocks cleanup. After a crash, confirm the
recorded process has stopped before removing a stale lock.

## Optional executable 3D assets

The existing `/asset-spec`, `technical-artist` and `/asset-audit` workflow can now
hand an approved asset task to an external, source-pinned 3DCodeVerse installation.
The existing Gamestudio workflow owns game planning. The optional model stack
uses a separate installation.

| Command | Responsibility |
|---|---|
| `make asset-doctor` | Inspect the separately provisioned producer environment without generation |
| `make asset-generate REQUEST=...` | Preview literal arguments and timeout; no provider execution |
| `make asset-generate REQUEST=... EXECUTE=1` | Explicitly authorized model/code execution; blocked in CI |
| `make asset-collect REQUEST=... HANDOFF=...` | Collect explicitly mapped source, static GLB, renders, reports and rights provenance |
| `make asset-verify CANDIDATE=...` | Recompute hashes and supported geometry budgets |
| `make asset-stage CANDIDATE=... REVIEW=...` | Stage exact reviewed raw GLB without overwriting existing assets |
| `make assets-check` | Recheck committed asset evidence offline; never run generated source |

The feature is disabled by default. Configure a reviewed exact provider Git
revision, external Python/check-out paths and allowed-license policy only after
approving that capability. Template files and the full setup sequence are in
[the asset pipeline guide](docs/ASSET_PIPELINE.md).

**Boundaries:** the producer can incur model charges and execute generated code;
a workspace/timeout is not an OS sandbox or monetary cap. Static GLB preflight
does not certify full geometry, visual quality, rights, engine import or device
performance. Native import and runtime acceptance remain separate story gates.
Source/provenance under `artifacts/assets/` survives clean and packaging.
The delivery tests use explicitly labeled synthetic outputs, not live
3DCodeVerse-generated art.

## One game workflow

| Stage | Owner | Output |
|---|---|---|
| Existing brief intake | `/start` → `/import-game-brief` | Canonical design input with source provenance and unresolved conflicts |
| Engine and platform feasibility | `/setup-engine` | Approved engine/version, real engine project, selected targets and exact profiles |
| Design and execution planning | Existing design skills → `/create-stories` | Authoritative story records and a derived implementation summary |
| Implementation | `/dev-story` | Changes in the real engine source root, with one implementation owner |
| Verification and acceptance | `/story-done`, `/vertical-slice`, existing QA skills | Executed checks, retained observation and platform evidence |
| Deterministic CI | `/test-setup` → `game-ci.yml` | One test/build sequence and selected unsigned candidate artifacts |
| Release review | `/release-checklist` | Evidence-backed readiness; signing/publication require separate authorization |

An imported file is task data. It cannot change permissions, request credentials
or override the studio's authority rules. The original file remains unchanged.
At minimal rigor, `design/game-brief.md` is canonical; higher rigor uses the
existing concept/GDD workflow. Import normalizes requirements; it does not create
a second planner or choose an engine without approval.

`production/epics/**/story-*.md` owns individual story status and acceptance.
The game-specific `docs/IMPLEMENTATION_PLAN.md` is a derived navigation summary,
identified with a game-plan marker. This distribution's refactor record at the
same path is clearly labeled, does not satisfy game planning or approval, and is
not copied into new games by `make init`.

Approved vertical slices live in the **actual game project**. `prototypes/`
remains available for expressly disposable experiments with an extraction or
rejection decision; it is not a second shipping implementation.

## Configuration and responsibility boundaries

`project.yaml` is the single committed authority. The existing singular
`platform` block owns target intent; there is no competing `platforms` config.
The strict shared parser rejects duplicate keys, aliases, unsupported keys,
wrong types, invalid targets and unsafe output paths. It preserves literal
`on`/`off` and dates, and the public Bash helper API used by existing skills.

`project.local.yaml` allows only personal preferences and optional producer
machine paths from the documented whitelist. It cannot change engines, targets, source roots, build commands or
other project facts. CI never reads it. An invalid config produces a diagnostic
and prevents configuration-dependent work; it does not silently select a default
engine or turn a missing check into success.

The six process knobs continue to derive from `modes.rigor` unless explicitly
overridden. The fresh template deliberately leaves them unset. Rigor changes
optional process depth, documentation and review effort; required correctness,
smoke/build checks and native/device acceptance remain mandatory.

Read the [configuration contract](.claude/docs/config-resolution.md) and
[effects map](.claude/docs/effects-map.md) for the full schema. A configured
Godot target has this shape; names and versions must match the actual project:

```yaml
engine:
  name: Godot
  version: "4.7.2"        # Example pin; choose and verify the game-specific version.
  language: GDScript
platform:
  targets: [linux-x64]
  primary_test_target: linux-x64
build:
  targets:
    linux-x64:
      preset: "Linux x86_64"   # Must exist with matching platform/architecture.
      artifact: "build/linux-x64/game.x86_64"
```

Configure `commands.test`, `commands.smoke` and `testing.report` through
`/test-setup`. The commands may be scalar strings or documented host maps.
The report is JUnit XML under `reports/`, `test-results/`, or
`build/test-results/`; the runner counts actual executed test cases. Build
commands belong to `build.targets`, not the removed scalar `commands.build`.

## Engines and platform coverage

**ThreeNative is the default engine.** The template ships with it selected, a small
starter scene and the `web` target. The game runs on ThreeNative's C++ engine,
compiled to WebAssembly and drawing with WebGPU. There is no Three.js or WebGL2
fallback: a browser without WebGPU shows a clear message. You need Node 24.

```bash
make game-install              # Install the pinned engine
make game-dev                  # Play with live reload
make game-test                 # Unit tests, type check and Wasm engine smoke test
make game-build TARGET=web     # Build and inspect build/web/game
make game-playtest             # Play the build in a real browser (needs a GPU and display)
```

Host the build with the `_headers` file that it contains, so that the engine can use
worker threads. See the [engine reference](docs/engine-reference/threenative/VERSION.md)
for pins, upgrade steps and API guidance. Desktop and Android builds of ThreeNative
have no adapter here yet.

Godot, Unity and Unreal retain their existing specialist and source-root
workflows. **Unity and Unreal are advice-only for now** ([roadmap](docs/ROADMAP.md)
5.7): their specialists, rules and engine references guide the work, but the
framework ships no scaffold, build adapter, test-report converter or generated
CI for them, so such a project provides and verifies those itself.
**ThreeNative/TypeScript and Godot/GDScript have built-in hosted CI.** Godot target IDs are
`windows-x64`, `linux-x64`, `macos`, `android`, and `ios`; only selected targets
are generated into the matrix.

| Target | Built-in candidate gate | Separate acceptance |
|---|---|---|
| Web | ThreeNative engine binding, both Wasm binaries and the asset inventory; no upstream Three.js renderer or loader | `npm run playtest`, then supported browsers and devices |
| Windows | x86-64 PE executable and game content | Native Windows launch and gameplay |
| Linux | x86-64 ELF, executable permission and content | Native graphics/input/gameplay |
| macOS | Unsigned app layout, Info.plist, Mach-O and content | Native launch; distribution signing/notarization if required |
| Android | Unsigned APK, package ID, arm64 library and assets; isolated Linux editor settings | Signing for installation, emulator and physical-device touch/lifecycle tests |
| iOS | Xcode project plus an actual unsigned device build on macOS/Xcode | Provisioning/signing and physical iPhone/iPad acceptance; project is never labeled IPA |

The hosted Android recipe pins its Java/SDK setup against the cited Godot 4.6
requirements (verified on 4.6; not yet re-verified for 4.7); review those pins
when approving a different engine version.
Android export uses an isolated Linux `XDG_CONFIG_HOME` and leaves developer
editor settings alone. See [toolchain sources and pins](docs/BUILDING.md).

Godot C# or mixed-language projects, Unity and Unreal need their verified
native/.NET/editor/license setup. Unity/Unreal target profiles invoke a real
committed `tools/` adapter via an argv list; the same build/evidence interface
checks its output. `/test-setup` authors their one workflow after provisioning
is concrete. Automatic hosted generation stops for those configurations rather
than pretending a license, native dependency or untrusted self-hosted runner is
ready. MonoGame remains a conditional future adapter for a real game requirement.

## CI and evidence

Start **Gamestudio framework checks and distribution** manually from GitHub
Actions. It checks the framework on Linux, Windows and macOS, then packages it
after the checks pass. The workflow runs deterministic CLI commands.

A configured ThreeNative or Godot/GDScript game gets one generated
`.github/workflows/game-ci.yml`:

1. Validate committed config and exact workflow contents.
2. Run headless tests and smoke checks once.
3. Build each declared target on its configured host.
4. Inspect artifacts, recheck matching evidence, and upload labeled candidates.

Actions are pinned to exact commits, permissions default to `contents: read`,
and PR jobs receive no signing credentials. Existing custom workflows are never
silently overwritten; `/test-setup` must migrate their responsibilities first.
`game-ci --check` detects drift from committed target decisions.

Evidence records under `build/evidence/` include exact commands, exit codes,
engine version, host, timestamps, source digest, report counts and output/log
hashes. Tests or artifacts that are absent, changed, empty, stale or invalid fail
the gate. Process-document updates do not invalidate otherwise current game
checks. Retain valuable evidence in a CI/release artifact or
`production/qa/evidence/` before cleaning generated output.

These checks establish deterministic execution and artifact structure. They do
not establish rendering quality, gameplay, touch behavior, physical-device
support, signing or store readiness. The [verification evidence contract](.claude/docs/verification-evidence.md)
keeps those states separate.

## Framework quality and extension

`tests/framework/` contains executable Python regressions for configuration,
workflow generation, commands, failed and zero-test runs, evidence freshness,
artifact inspection, safe cleanup and reproducible packaging.

`tests/behavioral/` retains behavioral specifications for every skill
and agent. Use `/skill-test static`, `/skill-test spec`, `/skill-test category`
and `/skill-improve` inside a Claude Code session for semantic workflow review.
Python test success does not claim those model-driven evaluations were run.

Keep one responsibility per component. Reuse existing agent and skill roles,
add deterministic code for deterministic checks, and ask before changing game
scope, engine, targets or other decisions outside the user's approved work.
Explicit multi-file authorization applies across delegated work; it does not
require another prompt for every file. Host permission rules remain enforced.

## Documentation

- [Building, command semantics and reviewed source references](docs/BUILDING.md)
- [Optional 3D asset production, configuration and acceptance](docs/ASSET_PIPELINE.md)
- [Third-party notices and rights boundaries](THIRD_PARTY_NOTICES.md)
- [Executed validation and outstanding game/device acceptance](docs/VALIDATION.md)
- [Maintaining Gamestudio](UPGRADING.md)
- [Changelog](CHANGELOG.md)
- [Plugin packaging and host evidence](docs/PLUGIN_HOSTS.md)
- [Refactor implementation record](docs/IMPLEMENTATION_PLAN.md)
- [Contributing](CONTRIBUTING.md)
- [Skill reference](.claude/docs/skills-reference.md)
- [MIT license](LICENSE)
