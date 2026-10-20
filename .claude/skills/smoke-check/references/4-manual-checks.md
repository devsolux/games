# /smoke-check — Phase 4: Run Manual Smoke Checks

## Phase 4: Run Manual Smoke Checks

Use the project QA plan/smoke checklist first, otherwise the current story
criteria and the list below. State the source in the report. Reuse current
artifact-bound observations when available; ask only for missing checks.

For each selected target, identify its artifact hash and native environment,
then verify:

1. Clean launch reaches the expected entry screen without crash or hang.
2. New game/session starts and ordinary player input works.
3. The changed critical mechanic completes its expected success/failure flow.
4. Previously verified adjacent behavior still works.
5. Save/load, when implemented, preserves the expected state.
6. Required performance measurements meet the configured target budget.

Use `AskUserQuestion` for missing human observations: `PASS — observed`,
`FAIL — describe failure`, `NOT TESTED`. Record tester, date, exact steps and
retained media/logs; an unselected failure checklist is not sufficient evidence
that somebody ran the checks. If the build was not launched, mark its dependent
checks NOT VERIFIED and name that reason. Do not prompt for imagined results.

Desktop checks use the supported keyboard/mouse/controller input and window/
resolution requirements. Android/iOS checks add actual touch, approved
orientation and safe areas, back/system navigation, background/foreground,
interruptions, persistence and measured thermal/performance behavior. Record
emulator/simulator and physical-device proof separately. Only actual target
observations satisfy platform-specific criteria.

Follow `.claude/docs/run-and-observe.md`: open images before describing them;
a still cannot verify timing, audio or lifecycle. A loop checked from a debug
scene is not a clean-launch/end-to-end check. No store/signing action is implied.
