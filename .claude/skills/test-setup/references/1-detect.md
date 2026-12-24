# /test-setup — Phase 1: Detect Engine and Existing State

Read `project.yaml` using the shared resolver; CI target truth comes from the
committed file, not personal overrides. If `engine.name` is absent/empty, stop
with "Engine not configured. Run `/setup-engine` first." Do not use a Markdown
settings fallback. Read the selected exact version, `platform.targets`,
`platform.primary_test_target`, `build.targets`, `commands.test/smoke` and
`testing.report`.

Detect the actual native project before proposing files. Follow
`.claude/docs/code-root-resolution.md`:

- Godot: `project.godot`, `tests/unit/`, `tests/integration/` and the installed
  runner: the bundled `tests/support/run_tests.gd` + `test_case.gd` (compare
  with this skill's `assets/godot/` copies), or an owner-approved
  `addons/gdUnit4/bin/GdUnitCmdTool.gd` (capital U). Neither present means
  the bundled runner is to be installed; it needs no download.
- ThreeNative: `package.json`, `threenative.config.ts`, `tests/unit/*.test.mjs`
  (Node's built-in runner) and `playtests/*.playtest.json` (browser scenarios).
- Unity: `ProjectSettings/ProjectVersion.txt`, Packages manifest, and
  `Assets/Tests/EditMode/` / `Assets/Tests/PlayMode/` assemblies.
- Unreal: the actual `.uproject`, primary module and
  `Source/<Module>/Private/Tests/`. Never guess a module from a template name.

Inspect **all** existing workflow files for test/build ownership; existence of
an unrelated framework CI workflow is not game CI. Read the canonical
`.github/workflows/game-ci.yml` if present. Identify old `tests.yml` or other
workflows that execute the same tests, their useful jobs, runner needs, required
checks and non-game jobs before migration.

Report found/missing native project, runner, test roots, smoke checks, report
schema, build profiles and canonical CI. If infrastructure is present, run the
configuration/drift checks and reuse fresh evidence where applicable; do not
reinitialize it. An early no-change result still names unexecuted game checks.
`force` fills actual gaps only. Missing native project or an unsupported selected
target is BLOCKED; inaccessible discovery is NOT ASSESSED.
