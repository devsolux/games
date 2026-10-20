# Release Checklist: [Game Version]

**Date:** [UTC]
**Candidate source:** [revision and CLI source digest]
**Release type:** [private unsigned candidate / signed internal/device / public store]
**Selected targets:** [platform.targets]
**Distribution intent:** [approved destination, or unknown]
**Verdict:** [NOT READY / NOT ASSESSED / READY]

## Target Evidence

| Target | Selected | Tests / smoke | Build / export | Artifact inspected | Native launch / loop | Input / lifecycle | Physical device | Evidence / blocker |
|---|---|---|---|---|---|---|---|---|
| windows-x64 | [yes/no] | [status] | [status] | [status] | [status] | [status] | N/A | [paths/reason] |
| linux-x64 | [yes/no] | [status] | [status] | [status] | [status] | [status] | N/A | [paths/reason] |
| macos | [yes/no] | [status] | [status] | [status] | [status] | [status] | N/A | [paths/reason] |
| android | [yes/no] | [status] | [status] | [status] | [status] | [status] | [status] | [paths/reason] |
| ios | [yes/no] | [status] | [status] | [status] | [status] | [status] | [status] | [paths/reason] |

Statuses: PASS / FAIL / NOT VERIFIED / N/A — reason. Unselected targets are N/A.
No build, artifact or device state follows automatically from another column.

## Execution and Artifact Identity

| Target / check | Command / record | Exit / executed tests | Artifact path / type / architecture | Size / SHA-256 | Freshness result |
|---|---|---|---|---|---|
| [target] | [actual paths and command] | [result] | [actual candidate] | [actual values] | [evidence-check] |

**CI execution:** [authorized run URL and retained logs/artifacts, or NOT VERIFIED]
**Workflow structure:** [game-ci --check result, separate from executed CI]
**Artifact content check:** [expected executable/content/assets actually inspected]
**Candidate native observation:** [OS/device, tester, date, steps, retained media]

## Quality and Provenance

| Required check | Result | Evidence / reason |
|---|---|---|
| Required acceptance criteria and regression suite | [status] | [current results] |
| Open bugs by required severity | [status] | [IDs; no records is not zero defects] |
| Source issue scan | [status] | [N files scanned; TODO/FIXME/HACK findings] |
| Target performance / memory / load budgets | [status] | [actual measurements on named hardware] |
| Clean install, entry path, complete loop and saves | [status] | [current candidate observation] |
| Game asset licensing / engine obligations / credits | [status] | [provenance and review] |

## Signing and Distribution

[Include only requirements for the intended distribution route. Private device
checks do not request store publication. cert_tier none explicitly omits its
track; unset remains unknown. Mobile store rows apply only to a planned store
release. Distinguish unsigned candidates, signed packages and accepted stores.]

| Target / route | Signing state | Distribution readiness | Evidence / prerequisite |
|---|---|---|---|
| [target] | [unsigned / verified signed / NOT VERIFIED / N/A] | [status] | [safe references; no credentials] |

## Decision and Remaining Work

Known required failure → NOT READY. Otherwise required unknown → NOT ASSESSED.
READY requires every in-scope item verified; no blank item is implicitly passed.

**Blocking failures:** [named checks and fixes]
**Missing prerequisites:** [target, host/SDK/license/device/access and next action]
**Advisory risks:** [optional or explicitly accepted nonblocking issues]
**Required reviewers:** [actual approvals; leave unreviewed items unapproved]
**Release authorization:** [separate owner decision; readiness is not permission]
