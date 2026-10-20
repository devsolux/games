# /story-done — Phase 6: Present the Completion Report

> Part of `/story-done`. No status is changed in this phase.

## Phase 6: Present the Completion Report

```markdown
## Story Done: [Story Name]
**Story:** [path]
**Date:** [UTC]
**Verdict:** [BLOCKED / NOT ASSESSED / COMPLETE WITH NOTES / COMPLETE]

### Acceptance Criteria: [X/Y verified]
| Criterion | Evidence | Result |
|---|---|---|
| [AC text] | [current execution record or runtime observation] | PASS / FAIL / NOT VERIFIED / N/A — reason |

### Execution Evidence
- Tests/smoke: [command, exit code, executed count, record/log paths]
- Primary-target build: [target, result, record, artifact/hash]
- Freshness check: [evidence-check result]
- Runtime: [Run result and retained observation paths]

### Deviations and Review
- Design / ADR / manifest: [findings with references]
- Scope: [authorized scope or surfaced difference]
- Code review / QA coverage: [actual verdict or named skip]
- Advisory observations: [nonblocking improvements only]

### Next Action
[Close after authorized successful verification, or exact defect/prerequisite]
```

**First matching verdict wins:**

1. **BLOCKED**: an acceptance criterion, required test/build, mandatory evidence
   quality check, design/ADR constraint or required reviewer gate is known to
   fail. Name the failure and its evidence.
2. **NOT ASSESSED**: a required criterion or check could not be evaluated —
   unavailable tool/device, absent/stale/unreadable execution record, zero
   executed tests, an untested or deferred required playtest, missing sign-off,
   unclassifiable Type, or unresolved NOT ASSESSED review input. Name what would
   make the check possible. A known failure still takes precedence.
3. **COMPLETE WITH NOTES**: every required criterion, baseline execution check,
   observation and required review passed; only nonblocking improvements remain.
4. **COMPLETE**: every required check passed and no outstanding observations.

BLOCKED and NOT ASSESSED do not advance to a Complete status. The user may
explicitly revise scope or split unfinished work; record that requirement change
and re-run the relevant checks. Approval cannot make an unexecuted test pass.
Do not disguise untested criteria as advisory notes or infer a pass from a
reviewer's confidence.
