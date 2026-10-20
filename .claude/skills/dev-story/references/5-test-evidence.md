# /dev-story — Phase 5: Test Evidence Requirements

> Part of `/dev-story`. Follow `.claude/docs/verification-evidence.md`.

## Phase 5: Test Evidence Requirements

This phase applies at every `qa.level`, including `minimal`.
`testing.strict.<type>: false` affects additional process checks only.

| Story type | Evidence produced with the implementation |
|---|---|
| Logic | Executed deterministic tests for the affected criteria and boundaries |
| Integration | Executed integration checks plus documented interactive behavior where needed |
| Visual/Feel | Retained screenshot, interactive evidence for motion/audio/feel, and lead sign-off |
| UI | Retained screenshot of each changed screen; input/behavior tests where applicable |
| Config/Data | Executed smoke and existing core suite; observe changed player surfaces |

Every story retains current CLI test/smoke and primary-target build evidence in
`build/evidence/`. Use engine-native test roots and the story's exact evidence
paths. A test file, a screenshot filename, or an output saying “build succeeded”
without the actual result record does not satisfy a gate.

Map every acceptance criterion to the check that settles it. Do not force a unit
test for a subjective visual criterion or add redundant tests for a constant
edit already covered. Do not substitute manual assurance for deterministic core
tests. A deferred required criterion leaves the story open.

Phase 6 reports each check's actual command, result, evidence path and any
missing prerequisite. No test waiver line is emitted. If a check did not run,
the summary says `NOT VERIFIED — <reason>` and cannot say Implementation Complete.
