# /test-setup — Phase 4: One Authoritative Game Workflow

The sole game test/build owner is `.github/workflows/game-ci.yml`. Its generation
and execution are deterministic; Claude/LLM calls, prompts and auto-fixes never
run inside ordinary CI. The template's own framework workflow validates the
studio; it is separate from this generated game workflow.

## Inspect and migrate existing game CI first

Read every existing workflow before generating. If an earlier `tests.yml` or a
custom workflow runs game tests/builds, compare its triggers, jobs, native setup,
licenses, caches, artifacts and required checks with the canonical workflow.
Within an approved changeset, move/reuse its useful logic in the canonical
workflow or a reusable job called **once** by it. Preserve unrelated jobs.
Remove the old duplicate trigger only after verifying equivalent test coverage.
Never overwrite an unknown workflow or leave both running identical test suites.
The deterministic generator refuses a conflicting prior game workflow; report
that conflict and reconcile it, never delete the blocker just to get a zero exit.
For a simple old generated test workflow, prove the managed output retains its
coverage before retiring it. If custom game jobs cannot be expressed by the
managed generator, preserve one **user-owned canonical game-ci.yml** authored
by `/test-setup` and inspect it directly; do not erase those jobs or add a fake
generated marker. Move genuinely unrelated jobs to their own workflow only
within the reviewed migration scope. `game-ci --check` applies to managed output
only and intentionally refuses user-owned workflows.

## Generate from committed configuration

For the built-in **Godot/GDScript and ThreeNative/TypeScript hosted adapters**, use the existing entry
point after native profiles are configured:

```bash
python tools/games_cli.py validate --game --ci
python tools/games_cli.py game-ci
python tools/games_cli.py game-ci --check
```

`make game-ci` is the local equivalent for that managed adapter. Godot projects
using C# or native secondary languages require a separately verified toolchain;
do not accept them as GDScript-only because their primary-language field matches.
The generator reads `project.yaml` with
CI resolution; `project.local.yaml` cannot alter the committed target matrix,
engine, commands or build profile. Do not hand-maintain a second YAML template
with a different platform list.

For Unity, Unreal or Godot .NET/native projects, `/test-setup` authors the
**same canonical path** only after the project has a verified deterministic
editor/test/build adapter and safe runner/license provisioning. The built-in
generator intentionally rejects these engines; do not force it or stamp a
user-authored file as generated. Reuse the validated target set and shared
game-test/game-build entry points, inspect the authored workflow directly, and
record its manual CI verification instead of a managed `game-ci --check` claim.
Without that provisioning, report BLOCKED. No fake self-hosted PR fallback.

Expected order is **configuration/content validation → nonempty executed tests
→ selected target builds → artifact validation/checksums → candidate uploads**.
Game tests execute once before dependent builds, not once per export target.
Use the same `game-test --ci` and `game-build --target <target> --ci` entry points
as local verification. Only declared targets enter the matrix, and every
selected target is represented or blocks generation explicitly.

## Engine-specific boundaries

| Engine | Test ownership | Build ownership | Unavailable capability |
|--------|----------------|-----------------|------------------------|
| Godot / GDScript | Bundled `tests/support/run_tests.gd` (or owner-approved gdUnit4) and fresh JUnit output | Exact native export presets with version-matched binary/templates | BLOCKED until runner/templates/native SDKs are configured |
| ThreeNative / TypeScript | `npm test` (Node runner) and its JUnit output; the smoke command type-checks and starts the Wasm engine | `tools/threenative/build.mjs`, target `web` | Browser playtests need a GPU and a display, so they are a separate local observation, never a CI pass |
| Unity | Actual EditMode/PlayMode native assemblies and results | Committed deterministic argv build script calling verified editor/build methods | BLOCKED until compatible editor, modules, runner and safe licensing exist |
| Unreal | Compiled game-module Automation tests and parsed results | Committed deterministic argv adapter using verified UBT/UAT/project targets | BLOCKED until native editor/toolchain and trusted runner exist |

Do not translate a missing Unity/Unreal adapter into Godot commands. Godot and
ThreeNative are the built-in adapters, not a claim that a blank template already exports every OS.
Runner labels and toolchains must match generated configuration and actual
provisioning; verify current official documentation when setting them.

The built-in unsigned profile contract validates Windows/Linux x86_64,
macOS signing/notarization disabled, Android signing disabled with arm64 and
an actual package ID, and iOS project-only mode with its required team/bundle
settings. Other export shapes require an explicitly verified adapter.

Android export must use the actual supported SDK/Java settings and package ID;
PR output is an unsigned candidate. The built-in Godot Android adapter executes
on Linux using an isolated XDG editor-settings directory so it does not alter
user-wide settings; non-Linux local Android export is an explicit unsupported
adapter path, not a silent different build. iOS runs on macOS with Xcode: an
exported Xcode project alone is configuration output. The configured artifact is
`build/ios/<name>.xcodeproj`; the adapter follows project generation with a real
unsigned `xcodebuild`, whose output still is not a provisioned installable IPA.
Do not claim mobile runtime support from any headless job. macOS builds similarly need native launch and
separate signing/notarization before public distribution.

## Security and evidence gates

- Default `permissions: contents: read`. Avoid broad write tokens or check-publish
  permissions merely to show test results; uploads and logs are sufficient.
- Pin engine/tool versions and actions to the repository's approved immutable
  references; no floating installs of the latest test runner or export templates.
- No release signing/store credentials in PR builds. Do not route untrusted fork
  code to a privileged self-hosted machine. Missing safe runner/license setup
  remains a visible blocker, not a secret-dependent silent skip.
- Test success requires fresh reports and **nonzero tests executed**. Missing,
  stale, malformed or empty results are NOT ASSESSED/failing infrastructure;
  observed test failures are FAIL even when another check could not run.
- Validate expected nonempty native artifacts and required assets/dependencies,
  safe output paths, license notices and checksums. Retain target-labeled logs and
  source/engine identity. A directory or text stub cannot pass as a native binary.
- Missing artifact paths fail the job; upload failures do not silently disappear.
- Candidate artifacts have bounded retention and no keystores, credentials,
  editor caches or unrelated sources. Publication/signing are separately
  authorized protected workflows, outside `/test-setup`.

After generation, run actual available tests/builds, inspect the evidence and
report unavailable target jobs. A YAML file is configuration, not an executed
GitHub Actions run. Never report a green CI badge or platform success without
that run and its authoritative evidence.
