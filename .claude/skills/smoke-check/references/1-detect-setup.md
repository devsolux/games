# /smoke-check — Phase 1: Detect Test Setup

## Phase 1: Detect Test Setup

1. Resolve the configured target set and primary test target from `project.yaml`.
   Run `python3 tools/games_cli.py validate --game` and
   `python3 tools/games_cli.py doctor --game --target <target>` for the requested
   target. Report exact configuration/toolchain blockers.
2. Resolve the engine's code/test roots. Count actual runner-discovered game
   tests, not directories, placeholder files or Markdown smoke checklists.
   No game tests → NOT ASSESSED at every QA level; route to `/test-setup`.
3. Read `commands.test`, `commands.smoke`, `testing.report` and
   `build.targets.<target>` from canonical configuration. Do not substitute
   undocumented engine commands or read a Markdown config mirror.
4. Read the last `make ci` evidence under `build/evidence/` and check that it matches
   the current source with `python3 tools/games_cli.py evidence-check --tests`. Stale
   or missing evidence is an explicit release/milestone gap.
5. Find the current QA plan/sprint or minimal brief milestone. Load the project's
   smoke checklist when present and state the source used. No QA plan is expected
   at minimal rigor; the current stories still define the critical path.

Report engine/version, target, actual test discovery, command/report paths,
workflow state and observation prerequisites. Missing setup is NOT ASSESSED,
never silent success. Continue independent checks where possible and retain a
partial report instead of stopping without a verdict.
