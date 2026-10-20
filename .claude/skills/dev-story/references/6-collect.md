# /dev-story — Phase 6: Collect and Summarise

> Part of `/dev-story`. Evidence authority:
> `.claude/docs/verification-evidence.md`.

## Phase 6: Collect and Summarise

### Verify the actual implementation

1. Check the primary agent's terminal state and every promised output path.
   A turn limit, unfinished edit or missing artifact is INCOMPLETE, even when
   the agent's prose sounds finished. Resume the same owner when possible.
2. Run `python3 tools/games_cli.py validate --game` and
   `python3 tools/games_cli.py doctor --game --target <primary_test_target>`.
   Resolve the target from `platform.primary_test_target`, never from the host
   OS or a hardcoded desktop default. Missing configuration/toolchain is
   `NOT VERIFIED` with the named prerequisite.
3. Run `python3 tools/games_cli.py evidence-check --target <primary_test_target>`.
   When current evidence already covers these exact inputs, reuse it. Otherwise
   execute `python3 tools/games_cli.py game-test` and
   `python3 tools/games_cli.py game-build --target <primary_test_target>` as needed,
   then check evidence again. These commands own smoke/test/build execution and
   retained logs. Do not invent another engine command in this skill.
4. Confirm more than zero tests executed and that required assertions passed.
   Report exact commands, exit codes, counts and generated evidence paths.
   A missing runner, unavailable engine, timeout, zero-test result or stale
   report cannot establish success. Preserve its actual failure/unknown status.
5. **Run it and look.** For every player-observable change, launch the current
   native candidate into the changed scene/state using the configured run
   procedure. Follow `.claude/docs/run-and-observe.md`, retain each changed
   surface under `production/qa/evidence/<story-slug>/`, and open the image
   before describing it. Record source/artifact identity. On Unity reuse an
   existing capture component; create `Assets/Scripts/ScreenshotOnArg.cs` only
   when needed and covered by the approved changeset, otherwise ask
   “May I write `Assets/Scripts/ScreenshotOnArg.cs`?”. Never add a second
   bootstrap if one already handles capture.
6. For mobile/input/lifecycle work, observe the target described by the
   criterion. A desktop screenshot cannot verify Android touch or iOS resume.
   Missing required physical-device proof keeps that criterion NOT VERIFIED.
7. Record the test/build evidence and runtime observation paths in the story's
   evidence section or its referenced evidence document. The checkpoint alone
   is insufficient: a later story overwrites it.

If an actual test/build/criterion fails, report **INCOMPLETE** and the defect.
If a required check cannot run or be assessed, report **BLOCKED** with
`Verification: NOT VERIFIED — <reason>`. Do not print Implementation Complete
and do not advance the story's status in either case.

### Summary

```markdown
## Implementation [Complete / Incomplete / Blocked]: [Story Title]

**Files changed:** [paths and purpose]
**Primary owner:** [agent]
**Specialist review:** [question + finding, or why no additional agent was needed]
**Test/smoke result:** [PASS / FAIL / NOT VERIFIED; counts; command; evidence path]
**Primary-target build:** [target; result; artifact path/hash; evidence path]
**Run result:** [OBSERVED — findings + retained path | NOT VERIFIED — reason | N/A — why nothing is observable]

| Criterion | Evidence | Result |
|---|---|---|
| [AC-1] | [executed test/observation path] | PASS / FAIL / NOT VERIFIED |

**Deviations:** [none, or source/requirement/scope discrepancy]
**Other target statuses:** [only targets exercised; remaining targets unverified]
**Blockers:** [none, or exact prerequisites]
**Next step:** [/code-review then /story-done when complete; otherwise resume or clear blocker]
```

`/story-done` verifies and consumes these current records. It reruns a command
only when its required evidence is missing or stale. It never treats a source
file, test function name or prior Complete status as proof of execution.
