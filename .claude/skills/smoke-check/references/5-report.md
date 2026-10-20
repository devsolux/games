# /smoke-check — Phase 5: Generate Report

## Phase 5: Generate Report

```markdown
## Smoke Check Report
**Date:** [UTC]
**Scope:** [sprint/milestone/quick]
**Engine/version:** [configured and observed]
**Source digest:** [CLI evidence]
**Checklist source:** [path or explicit fallback]
**Workflow:** [structural check; actual CI run link separately]

### Execution
| Check | Target | Result | Count / artifact | Record / log |
|---|---|---|---|---|
| Smoke + core tests | headless on [actual host] | PASS / FAIL / NOT VERIFIED | [executed count] | [paths] |
| Build + artifact | [target] | PASS / FAIL / NOT VERIFIED | [path/hash] | [paths] |

### Coverage
[Per-story criteria/evidence table, or named quick-mode additional-scan skip]

### Native Critical Paths
| Target | Artifact/hash | Check | Result | Observation |
|---|---|---|---|---|
| [target] | [identity] | [launch/loop/input/lifecycle] | PASS / FAIL / NOT VERIFIED / N/A — reason | [tester, steps, media] |

### Verdict: [FAIL / NOT ASSESSED / PASS WITH WARNINGS / PASS]
**Known failures:** [concrete defects]
**Missing evidence:** [exact prerequisite/check]
**Advisory observations:** [nonblocking extras]
**Next action:** [fix, collect missing evidence, or QA hand-off]
```

First matching rule wins:

- FAIL: a required assertion, command/build/artifact check or observed critical
  path failed, including timeout and a known test failure.
- NOT ASSESSED: any required evidence is missing, stale, unrun or unassessable;
  this includes zero executed tests, missing target toolchains and an unlaunched
  candidate. Name every such gap. Known failures retain precedence.
- PASS WITH WARNINGS: every required check passed; optional improvements remain.
- PASS: every required check passed and no outstanding observations remain.

No WAIVED state exists for baseline checks. No manual confirmation upgrades an
unrun automated suite without current results. Output all selected targets;
unselected ones are N/A, never implicitly passed.
