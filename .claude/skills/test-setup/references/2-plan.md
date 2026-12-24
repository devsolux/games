# /test-setup — Phase 2: Present One Changeset

Show the engine-native files to create or reconcile:

- Godot test roots under `tests/unit/` and `tests/integration/`; ThreeNative under
  `tests/unit/` and `playtests/`; Unity under
  `Assets/Tests/EditMode/` and `PlayMode/`; Unreal inside the actual game module.
- `tests/README.md`, `tests/smoke/critical-paths.md`, and
  `production/qa/evidence/` for retained visual/manual evidence.
- Runner setup and `commands.test/smoke` plus the fresh `testing.report` glob.
  For Godot that is the bundled runner copied from `assets/godot/` into
  `tests/support/` (no download). gdUnit4 enters the changeset only as a
  separate download question the owner must approve explicitly. For ThreeNative
  the starter's `npm test` and smoke script already write the report.
- `.github/workflows/game-ci.yml`, generated through `make game-ci` for the
  managed Godot/GDScript and ThreeNative/TypeScript adapters (explicitly authored for other provisioned
  engines), with any
  deliberate migration of the previous game workflow. Name preserved custom
  jobs and any changed required-check names; do not alter branch protection
  without an explicit request.
- Actual per-target profile gaps from `/setup-engine`, not invented defaults.

Preserve existing tests and project changes. Include native assembly/module or
package changes explicitly because they affect compilation. If authorized setup
scope already covers this work, proceed with that authority. Otherwise ask
"May I write this test and game CI setup?" once after presenting the changeset.
A missing engine license, SDK or non-bundled runner is a named prerequisite,
not a request for credentials in chat. Do not create an always-pass seed to hide missing tests.
