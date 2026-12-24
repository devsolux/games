# /test-setup — Phase 5: Smoke and Bootstrap Tests

Create missing `tests/smoke/critical-paths.md` from the **approved game brief and
current native project**, preserving an existing list. Do not invent a main
menu, save system, audio, performance target or game mechanic absent from scope.

Each check records a setup action, expected observable outcome, selected target
and evidence destination. Include native startup/shutdown and the core mechanic's
state transition/reset where implemented. Add pause/resume, touch, orientation,
safe areas, focus/audio and background/foreground only where the approved target
and gameplay contract require them. Unimplemented behavior is clearly pending,
not a passed check.

An initial native-project test should assert real bootstrap invariants such as
loading the configured game resources/settings or a defined deterministic rule.
Use the installed engine test framework and actual compile root. For Godot that
is the bundled runner by default: `tests/unit/bootstrap/project_bootstrap_test.gd`
with `extends "res://tests/support/test_case.gd"` (gdUnit4 suites only when the
owner approved that download). For ThreeNative keep `tests/unit/engine.test.mjs`,
which proves that only the Wasm engine is bound. Do not write another runner, an `assert(true)`
placeholder, or a test that fabricates a report merely to satisfy the count gate. Future gameplay stories add tests for
the behavior they implement; this skill does not implement the game.

Run available bootstrap tests with `make game-test`, confirming a fresh parsed
report and nonzero executed test count. Run the approved bounded smoke command
against the current game state. A missing main scene, runner, display or native
SDK is a named NOT ASSESSED/BLOCKED result, never successful gameplay evidence.
Retain logs and source identity per `.claude/docs/verification-evidence.md`.
