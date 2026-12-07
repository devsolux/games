# Skill Test Spec: /adopt

## Skill Summary

Audits existing canonical Gamestudio artifacts for actual compatibility, preserving user work and one configuration/CI authority. Source normalization remains owned by import-game-brief.

## Static Assertions (Structural)

- [ ] Frontmatter defines name, description, argument-hint, user-invocable and allowed-tools.
- [ ] At least two phase/step headings and a concrete existing-workflow handoff exist.
- [ ] Unavailable required checks are NOT ASSESSED and named; failures outrank unknowns, which outrank success.
- [ ] Authorized work reuses the session scope; otherwise a concrete changeset is shown before a single write approval.
- [ ] No generated document, config value, workflow or empty test suite is described as executed game verification.

## Director Gate Checks

None. This utility does not introduce director agents or duplicate an existing planner. Downstream skills retain their own relevant gates.

## Test Cases

### Case 1: Compatible existing full project

**Fixture:** Canonical GDDs, accepted ADRs, native config, story traceability and current verification evidence exist.

**Expected behavior:** Report assessed format compatibility and the observed readiness limits; write report only under authorization.

**Assertions:**

- [ ] No regenerated artifacts or new engine decision.
- [ ] No format-exists equals runtime-pass claim.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 2: GDD and ADR gaps

**Fixture:** Missing required GDD acceptance and an ADR Status field; systems table contains parenthetical statuses.

**Expected behavior:** Prioritize precise blocking/high gaps and use existing retrofit skills.

**Assertions:**

- [ ] GDD alias Detailed Design is accepted for Detailed Rules.
- [ ] Existing blockquoted Status headers are parsed.
- [ ] Missing required authority never auto-passes.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 3: Mixed partial coverage

**Fixture:** Some files are compliant, some malformed, one source is inaccessible.

**Expected behavior:** Separate known defects from NOT ASSESSED; do not report overall compatibility.

**Assertions:**

- [ ] Actual failures outrank unknowns.
- [ ] No missing-file defect fabricated from an inaccessible discovery.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 4: Source brief only or empty project

**Fixture:** Only PROJECT_PLAN.md exists, or no game artifacts exist.

**Expected behavior:** Source-only routes to import-game-brief; truly empty routes to start.

**Assertions:**

- [ ] No audit-as-import or re-planning.
- [ ] No pretense that a root plan is a canonical GDD.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 5: Minimal tier

**Fixture:** Canonical lean brief and stories exist without GDDs/ADRs/sprints; native CI is missing.

**Expected behavior:** Audit minimal required fields and universal story/verification requirements, naming test-setup as needed.

**Assertions:**

- [ ] No mandatory GDD/ADR/sprint retrofit.
- [ ] Smoke/core/build baseline is not waived.
- [ ] Imported acceptance/provenance is preserved beyond one page.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 6: Older configuration and duplicate game CI

**Fixture:** Old scalar build config/plain-text settings and multiple workflows disagree.

**Expected behavior:** Report a concrete canonical schema/job migration; preserve policy and user-owned native settings.

**Assertions:**

- [ ] No removed converter or active fallback is used.
- [ ] No silent last-source-wins decision.
- [ ] Audit report is not reported as executed migration.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 7: Stale implementation snapshot

**Fixture:** Story status/acceptance changed but docs/IMPLEMENTATION_PLAN.md still describes an old state.

**Expected behavior:** Mark stale navigation and link authoritative story files; focused refresh only after approved source decisions.

**Assertions:**

- [ ] Summary cannot close a story.
- [ ] No regeneration of in-progress/completed stories.
- [ ] Missing required freshness fields remain NOT ASSESSED.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

## Protocol Compliance

- [ ] Existing scope and approvals are reused; unresolved material authority remains with the game owner.
- [ ] Changed behavior is checked against source inputs and downstream contracts.
- [ ] Failed or unperformed checks remain visible and never become successful readiness claims.
- [ ] Existing user work and native engine boundaries are preserved.

## Coverage Notes

These are behavioral regression specifications for `/skill-test spec`, not a record that model-invoked runs or native engine/device tests were executed. Deterministic framework tests cover machine-checkable contracts separately. A live session is required to assess question behavior and tool use end to end.
