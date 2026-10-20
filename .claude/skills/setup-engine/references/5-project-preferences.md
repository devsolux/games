# /setup-engine — Section 5: Project Preferences

Collect settings for `project.yaml`; Section 5.5 writes them once. Read current
values and the canonical design first. Never create a second engine/platform
settings mirror in `.claude/docs/technical-preferences.md`.

## Input and performance

Reuse approved requirements. Write `platform.input_methods`,
`platform.primary_input`, `platform.gamepad_support`, `platform.touch_support`
and `platform.notes` only for established values; approved OS target IDs belong
in `platform.targets`. A desktop/mobile target alone does not decide the game's
primary controls or promise controller support. Touch, orientation, safe area,
input rebinding and lifecycle acceptance remain linked to canonical requirements.

Collect `performance.*` budgets only if the game owner supplied/approved them.
Do not silently declare every game 60fps or choose unsupported device minima.
Named gaps remain unresolved until relevant implementation or release gates.

## Naming and specialist routing

Use existing engine conventions. For Godot read A2/A3 in
`godot-language-config.md`; for Unity use C# conventions and installed project's
style; for Unreal retain required type prefixes and PascalCase member patterns.
The enum fields in `naming.*` summarize conventions; language-specific details
remain in existing engine references/coding standards, not a duplicate config.

A mixed Godot project records the primary language as `GDScript` and
`engine.secondary_languages: ["C#"]` when approved. Include the existing C#
specialist in `specialists.additional`; file type and actual risk determine
which specialist is needed. Language-boundary architecture belongs in an ADR
when the current tier/project requires it.

## Tests, dependencies and policy

Keep the existing engine test integration: for Godot the framework's bundled
runner (`tests/support/run_tests.gd` + `test_case.gd`, no download) by default,
or gdUnit4 only after the owner approved its download; Unity Test Framework; or
Unreal Automation. `/test-setup` configures the runner and executed-result gate;
`testing.report` names the actual fresh JUnit XML result glob it validates.
No tests executed is NOT ASSESSED, never a pass.

`.claude/docs/technical-preferences.md` is read on demand only for Forbidden
Patterns, Allowed Libraries/Addons and architectural decision links. Preserve
those policies; update them only for actively approved dependencies or decisions.
No speculative packages, renderer layers, agents or services are added at setup.
Present the collected settings with the Section 5.5 changeset instead of asking
for an identical second write.
