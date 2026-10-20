# /setup-engine — Section 12: Output Summary

Report a concise table separating configuration from evidence:

| Item | Result |
|------|--------|
| Engine / primary and secondary languages | Approved exact values |
| Selected targets / primary test target | From committed `project.yaml` |
| Native project | Existing / created / BLOCKED with required editor action |
| Build profiles | Per-target native preset or committed adapter, including missing ones |
| Host capability | capable / headless-only / blocked with probe evidence |
| Config/import checks | Command, exit and relevant mismatches |
| Game CI | Canonical game-ci.yml created/current, or BLOCKED with reason |
| API/reference risk | LOW / MEDIUM / HIGH / NOT ASSESSED with sources |
| Runtime/device/release checks | Actual evidence links or NOT VERIFIED |

Never print a generic "complete" banner over missing projects or target profiles.
Use **COMPLETE** for the configured, verified setup scope, **BLOCKED** for known
incompatibilities or missing required infrastructure, and **NOT ASSESSED** when
required checks could not run. Failures outrank unknowns; unknowns outrank a pass.
Each target remains separately labeled. No engine setup certifies a game release.

## Next step

Choose the first missing prerequisite, without re-asking approved decisions:

1. A missing editor/native project/export module: finish the named setup step.
2. Native project present but game CI absent: `/test-setup` now, before gameplay.
3. Supplied plan not yet imported: `/import-game-brief <path>`, not open ideation.
4. No supplied plan or canonical concept: `/brainstorm` (lean brief at minimal).
5. `minimal`: `/create-stories` consumes the canonical brief and writes stories
   plus the linked implementation-plan snapshot; approve unapproved scope, then
   `/dev-story` implements the first ready story.
6. `standard` / `full`: resume the next missing system/design/architecture/epic
   step from the existing workflow catalog, then `/create-stories`. Preserve
   completed artifacts and accepted decisions.

The game is implemented in its native project. Experiments remain explicitly
disposable; accepted vertical slices use the real build/export/test pipeline.
