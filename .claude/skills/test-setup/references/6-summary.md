# /test-setup — Phase 6: Summary and Handoff

Report files created/updated, existing tests preserved, any game workflow
migration and the canonical `.github/workflows/game-ci.yml`. Name engine-native
test roots, configured runner and JUnit report path. Include each executed
command with exit status and observed test count, generated workflow drift
check, and target builds actually attempted.

Separate setup from verification:

| Area | Report |
|------|--------|
| Native test infrastructure | configured / missing component |
| Game CI | generated/current / conflict or unavailable adapter |
| Tests and smoke | actual outcome + test count + evidence, or NOT ASSESSED |
| Selected target artifacts | verified evidence or BLOCKED/NOT VERIFIED per target |
| Runtime/device/signing | existing evidence or unperformed checks |

**COMPLETE** applies only to the explicitly verified setup scope. A known
failure/conflict is **BLOCKED**; unavailable required checks are **NOT ASSESSED**.
Do not mark a game or target release-ready from scaffolding. Preserve every
selected target in the report, including those that could not run.

Next: `/create-stories` after an approved canonical design exists, or the first
missing `/setup-engine`/runner/native profile step. At minimal there is no sprint
or mandatory extra documentation process, but the verification baseline remains
required. Stories reference `.claude/docs/verification-evidence.md` and the
canonical game workflow; `/story-done` consumes executed evidence, not file
existence. `force` never weakens those gates.
