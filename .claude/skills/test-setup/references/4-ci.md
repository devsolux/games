# /test-setup — Phase 4: Local CI

All tests, builds and releases run on the developer's machine. There is no hosted
workflow, and `make lint` rejects a file in `.github/workflows/`. Claude/LLM calls,
prompts and auto-fixes never run inside these commands.

| Command | Runs |
|---|---|
| `make ci` | Framework checks, then `validate --game`, `game-test`, `game-build` and `evidence-check` for the primary target, all with `--ci` |
| `make security` | Secret scan of the full history and high/critical vulnerabilities |
| `make game-build TARGET=<target>` | Any other selected target |
| `make release` | All of the above, then every target's package; `PUBLISH=1` uploads it |

The `pre-push` hook runs `make ci security` before every push. `make ci` starts the
game gates as soon as `testing.report` is configured, so set `commands.test`,
`commands.smoke` and `testing.report` here. Install the tools with `make ci-tools`.

`--ci` ignores `project.local.yaml`, so a personal setting cannot change the targets,
engine, commands or build profile. Tests run once before the build. A missing engine,
SDK or tool is BLOCKED; it is never a pass.

**Existing hosted workflow:** move each useful job to a local command, prove that the
command covers it, then remove the workflow in the same approved changeset.

**A target this machine cannot build** (for example Godot Android outside Linux) stays
BLOCKED here. Run the same `make game-build TARGET=<target>` in a container or on a
machine that can. Do not drop the target and do not add a hosted runner.

## Engine-specific boundaries

| Engine | Test ownership | Build ownership | Unavailable capability |
|--------|----------------|-----------------|------------------------|
| Godot / GDScript | Bundled `tests/support/run_tests.gd` (or owner-approved gdUnit4) and fresh JUnit output | Exact native export presets with version-matched binary/templates | BLOCKED until runner/templates/native SDKs are configured |
| ThreeNative / TypeScript | `npm test` (Node runner) and its JUnit output; the smoke command type-checks and starts the Wasm engine | `tools/threenative/build.mjs`, target `web` | Browser playtests need a GPU and a display, so they are a separate local observation, never a CI pass |
| Unity | Actual EditMode/PlayMode native assemblies and results | Committed deterministic argv build script calling verified editor/build methods | BLOCKED until compatible editor, modules, runner and safe licensing exist |
| Unreal | Compiled game-module Automation tests and parsed results | Committed deterministic argv adapter using verified UBT/UAT/project targets | BLOCKED until native editor/toolchain and trusted runner exist |

Do not translate a missing Unity/Unreal adapter into Godot commands. Godot and
ThreeNative are the built-in adapters, not a claim that a blank template already exports every OS.

The built-in unsigned profile contract validates Windows/Linux x86_64,
macOS signing/notarization disabled, Android signing disabled with arm64 and
an actual package ID, and iOS project-only mode with its required team/bundle
settings. Other export shapes require an explicitly verified adapter.

Android export must use the actual supported SDK/Java settings and package ID;
The output is an unsigned candidate. The built-in Godot Android adapter executes
on Linux using an isolated XDG editor-settings directory so it does not alter
user-wide settings; non-Linux local Android export is an explicit unsupported
adapter path, not a silent different build. iOS runs on macOS with Xcode: an
exported Xcode project alone is configuration output. The configured artifact is
`build/ios/<name>.xcodeproj`; the adapter follows project generation with a real
unsigned `xcodebuild`, whose output still is not a provisioned installable IPA.
Do not claim mobile runtime support from any headless job. macOS builds similarly need native launch and
separate signing/notarization before public distribution.

## Security and evidence gates

- Pin engine and tool versions; no floating installs of a test runner or templates.
- Keep signing and store credentials out of the repository, logs and packages.
- Test success requires fresh reports and **nonzero tests executed**. Missing,
  stale, malformed or empty results are NOT ASSESSED/failing infrastructure;
  observed test failures are FAIL even when another check could not run.
- Validate expected nonempty native artifacts and required assets/dependencies,
  safe output paths, license notices and checksums. Retain target-labeled logs and
  source/engine identity. A directory or text stub cannot pass as a native binary.
- A missing artifact fails the build. Candidate packages contain no keystores,
  credentials, editor caches or unrelated sources. Publication and signing are
  separately authorized, outside `/test-setup`.

After setup, run `make ci`, inspect the evidence and report each target that could not
be built. Configuration is not an executed run.
