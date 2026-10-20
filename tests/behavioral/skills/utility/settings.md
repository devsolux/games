# Skill Test Spec: /settings

## Skill Summary

Views effective settings with provenance and changes canonical YAML or whitelisted personal overrides under existing authorization; schema/CI authority remains deterministic.

## Static Assertions (Structural)

- [ ] Frontmatter defines name, description, argument-hint, user-invocable and allowed-tools.
- [ ] At least two phase/step headings and a concrete existing-workflow handoff exist.
- [ ] Unavailable required checks are NOT ASSESSED and named; failures outrank unknowns, which outrank success.
- [ ] Authorized work reuses the session scope; otherwise a concrete changeset is shown before a single write approval.
- [ ] No generated document, config value, workflow or empty test suite is described as executed game verification.

## Director Gate Checks

None. This utility does not introduce director agents or duplicate an existing planner. Downstream skills retain their own relevant gates.

## Test Cases

### Case 1: View defaults and rigor expansion

**Fixture:** Fresh canonical config has no modes block.

**Expected behavior:** Display resolved minimal/default and rigor-derived settings with provenance; do not pin them by reading.

**Assertions:**

- [ ] No writes during view.
- [ ] Six derived knobs are visible without seeding them.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 2: Set approved project value

**Fixture:** User requests modes.rigor=standard.

**Expected behavior:** Validate value and apply the requested canonical edit preserving other keys/comments.

**Assertions:**

- [ ] No duplicate YAML blocks.
- [ ] Read-back agrees with resolver.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 3: Permitted personal override

**Fixture:** User requests --local modes.review_mode=solo.

**Expected behavior:** Write only allowed personal override; show its effective provenance.

**Assertions:**

- [ ] Canonical file unchanged.
- [ ] Local read and write scopes agree.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 4: Locked platform/engine/build override

**Fixture:** User requests local platform.targets or build.targets edit.

**Expected behavior:** Refuse local scope and direct to an explicit canonical project decision.

**Assertions:**

- [ ] Local data never changes CI target matrix.
- [ ] No silent ignored-success message.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 5: Malformed input/config

**Fixture:** Empty key/value operand, duplicate YAML keys, invalid enum or malformed YAML.

**Expected behavior:** Report usage/schema error, preserve current config and do not reinterpret invalid structure as defaults silently.

**Assertions:**

- [ ] No corrupting write.
- [ ] The exact source/path of error is named.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 6: Schema/settings visibility

**Fixture:** User asks about an unsupported or reserved field.

**Expected behavior:** Name actual supported schema or clearly state lack of active behavior; do not pretend an inert key changes the game.

**Assertions:**

- [ ] No invented consumer or new service.
- [ ] No hidden config mirror.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 7: Typed local values and cross-field validation

**Fixture:** The committed file has `testing.strict.logic: true`; the local
file has `testing.strict.logic: false` and `modes.automation_always_ask: []`.
Selected targets are `linux-x64` only. The user first requests `/settings`,
then `platform.primary_test_target=ios` without selecting iOS.

**Expected behavior:** The view preserves boolean `false` and the empty list,
their local provenance and the committed value. The change is rejected by
validation of a complete candidate config because the primary target must be
selected.

**Assertions:**

- [ ] The view never turns `[]` into an absent key or string.
- [ ] The complete candidate is validated through the shared parser using a
  `project.yaml` basename, before any authorized destination write.
- [ ] A cross-field failure leaves the destination byte-for-byte unchanged.
- [ ] A changed file is revalidated and read back before success is reported;
  an intervening user edit triggers a fresh preview instead of being lost.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

## Protocol Compliance

- [ ] Existing scope and approvals are reused; unresolved material authority remains with the game owner.
- [ ] Changed behavior is checked against source inputs and downstream contracts.
- [ ] Failed or unperformed checks remain visible and never become successful readiness claims.
- [ ] Existing user work and native engine boundaries are preserved.

## Coverage Notes

These are behavioral regression specifications for `/skill-test spec`, not a record that model-invoked runs or native engine/device tests were executed. Deterministic framework tests cover machine-checkable contracts separately. A live session is required to assess question behavior and tool use end to end.
