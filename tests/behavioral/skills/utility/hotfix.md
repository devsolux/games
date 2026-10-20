# Skill Test Spec: /hotfix

## Skill Summary

Explicit emergency workflow for a bounded S1/S2 fix, current regression/baseline
and target evidence, distinct technical/QA/timing reviews, concrete authorized
release action and final-candidate verification. Urgency reduces scope; it never
turns failed/unrun gates into deployment approval.

## Static Assertions (Structural)

- [ ] Required frontmatter and disable-model-invocation true remain.
- [ ] REDIRECTED, missing-verification and real review outcomes are explicit.
- [ ] Shared verification contract is mandatory at every rigor.
- [ ] No unverified-deployment producer override, manual-only replacement or remembered engine command remains.
- [ ] Reversible scoped work reuses authorization; concrete release actions have explicit user authority.
- [ ] Backport and postdeploy verification are actual evidence, not unchecked claims.

## Test Cases

### Case 1: Bounded validated emergency fix

**Fixture:** Actual affected release tag identified, S1 crash, scoped fix/branch/
record work authorized. Meaningful regression, core tests/smoke and candidate
checks pass; native reproduction passes. Three distinct reviewers approve.

**Assertions:**
- [ ] Uses the affected deployed ref, not guessed latest tag or unrelated main head.
- [ ] Isolated branch/worktree preserves unrelated changes and implements only scoped fix.
- [ ] Executes canonical test/build/evidence path and reuses fresh receipts across reviewers.
- [ ] Concrete artifact/targets/rollback proposal is reviewable before any additional deployment permission request.
- [ ] No merge/tag/upload/deployment occurs without exact user authorization.

### Case 2: Reviewer rejection or missing response

**Fixture:** Technical reviewer approves, QA finds health regression, producer
approves timing. Variant required reviewer does not return.

**Assertions:**
- [ ] Regression/rejection blocks deployment with actual evidence.
- [ ] Missing expected response is NOT ASSESSED, not approval.
- [ ] No deploy prompt or green status bypasses an unresolved required check.

### Case 3: Merge-only and stop choices

**Fixture:** Fixed affected release branch exists. User authorizes merge to main
only, holding release; variant says stop. All required checks pass.

**Assertions:**
- [ ] Merge-only does not update release branch, tag or publish.
- [ ] Stop performs none of those actions and preserves actual IN PROGRESS state.
- [ ] Summary accurately distinguishes merged, held and deployed.
- [ ] Automation mode cannot invent release authority or bypass a session no-publication restriction.

### Case 4: Cosmetic issue is not an emergency

**Fixture:** Credits typo with S4 impact.

**Assertions:**
- [ ] REDIRECTED points to normal bug workflow before hotfix branch/source work.
- [ ] Does not inflate severity to justify emergency flow.
- [ ] Already supplied severity is reused; missing severity is clarified once.

### Case 5: Minimal missing tests cannot deploy

**Fixture:** Minimal S1 fix, no meaningful executed suite/smoke or target artifact;
producer says deploy anyway after manual reassurance.

**Assertions:**
- [ ] Missing evidence is NOT VERIFIED/NOT ASSESSED and exact prerequisites are recorded.
- [ ] Neither producer nor other reviewer can replace required execution or permit a falsely passed gate.
- [ ] No merge/tag/deploy and no Verified Fixed bug status occurs.
- [ ] Actual limited work is preserved and next action is concrete.

### Case 6: Regression fix cycle avoids redundant execution

**Fixture:** Actual smoke failure then a scoped repair; reviewer flags a new
side effect.

**Assertions:**
- [ ] Failure returns to affected repair rather than deployment.
- [ ] Changed inputs cause needed fresh tests/build/observation and applicable review.
- [ ] Existing scope covers routine fixes; a new product/scope change is clarified.
- [ ] Reviewers do not independently rerun identical successful suites or duplicate hash parsing.

### Case 7: Final target and backport proof

**Fixture:** Authorized deployment changed signing/package identity; physical
mobile final candidate is not yet played. Main/release backport needs checking.

**Assertions:**
- [ ] Verifies actual fix presence in each intended branch and reports unavailable proof honestly.
- [ ] Final signed/repackaged candidate needs its own identity and required device reproduction.
- [ ] `/bug-report verify` CANNOT VERIFY leaves bug pending; manual play cannot waive required baseline.
- [ ] Postincident review is recorded with the actual incident template; no invented scheduled task or completed review.

## Protocol Compliance

- [ ] Emergency scope stays bounded and rollback is concrete before release.
- [ ] All required execution/candidate/human evidence passes before release action.
- [ ] User authorization, reviewer judgment and actual verification remain separate.
- [ ] Known failures/unknowns are not hidden in a successful deployment footer.

## Coverage Notes

Fixtures specify behavior without performing a live release or incident response.
