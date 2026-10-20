# /smoke-check — Phase 3: Check Test Coverage

## Phase 3: Check Test Coverage

At `quick`, name the skipped additional coverage scan. Otherwise derive the
story list from the current QA plan, sprint, or brief implementation milestone.
Zero stories is NOT ASSESSED for coverage, not a clean empty report.

Read each story's Type, required criteria and exact evidence paths. Resolve the
engine-native unit/integration roots. Match meaningful executed tests and
current runtime records to the behavior they verify.

| Status | Meaning |
|---|---|
| COVERED | Current executed tests verify the required behavior |
| MANUAL | Current recorded observation verifies a criterion requiring interaction |
| MISSING | Required tests or runtime evidence are absent |
| NOT ASSESSED | Story/type/evidence is unreadable, unclassifiable or stale |
| N/A | An additional check does not apply, with an approved scope reason |

A test file name alone is not COVERED. Missing required core tests prevent the
hand-off pass; optional edge-case improvements can be advisory. Config/Data
needs the existing smoke/core suite and an observation if it affects a surface;
a new redundant test file is not required solely for that edit.
