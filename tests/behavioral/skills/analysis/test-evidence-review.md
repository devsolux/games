# Skill Test Spec: /test-evidence-review

## Skill Summary

Read-only quality/freshness review of story tests and actual observation evidence,
with an optional saved report. Canonical evidence-check owns record freshness;
reviewer owns semantic coverage. ADEQUATE / INCOMPLETE / MISSING / NOT ASSESSED
remain the final result, with no misleading success footer.

## Static Assertions (Structural)

- [ ] Required frontmatter, phases, scoped output and verdict vocabulary exist.
- [ ] Uses Bash only for read-only evidence checking; never repairs tests or writes execution records.
- [ ] Nonzero meaningful executed coverage and actual observations are mandatory at minimal rigor.
- [ ] Assertion semantics matter; no arbitrary three-assertions quota or keyword-only proof.
- [ ] Reports missing/unknown separately and validates media by source/candidate identity.

## Test Cases

### Case 1: Meaningful narrow tests are adequate

**Fixture:** Godot Logic story has two core criteria, a boundary test and a
negative-path test, each with one precise assertion; fresh real receipts pass.

**Assertions:**
- [ ] Reviews expected behavior and boundary cases, not assertion count alone.
- [ ] One sufficient assertion per case is acceptable; no redundant tests are demanded.
- [ ] Runs evidence-check once for the current target/candidate, reuses it across stories and reports ADEQUATE.
- [ ] Does not rerun game suite or append COMPLETE after the actual evidence verdict.

### Case 2: Vacuous tests and assertion helpers

**Fixture:** A required criterion is claimed covered by a no-op test; another test
uses a helper with a real assertion. Repeat with strict.logic false/minimal QA.

**Assertions:**
- [ ] No-op coverage is INCOMPLETE/BLOCKING for the required behavior at all settings.
- [ ] Reads the helper before calling a test empty; exception/snapshot/framework assertions count when meaningful.
- [ ] Naming issues remain optional unless they hide an actual required gap.
- [ ] Reports fixes without modifying tests.

### Case 3: Empty scope

**Fixture:** `sprint` finds no sprint at minimal; feature variant finds no stories.

**Assertions:**
- [ ] NOT ASSESSED names searched path and no empty clean Summary is produced.
- [ ] Minimal routes to an existing epic/story scope rather than mandatory sprint creation.
- [ ] Does not claim zero blocking issues as evidence that a scope was reviewed.

### Case 4: Unknown Type and known missing tests

**Fixture:** One untyped story and one Logic story with no test file/coverage.

**Assertions:**
- [ ] Untyped story is NOT ASSESSED with required clarification.
- [ ] Known absent required test is MISSING/BLOCKING, including minimal rigor.
- [ ] Overall preserves known failure over unknown while displaying both.
- [ ] No WAIVED result or permissive Config/Data default.

### Case 5: Visual/Feel sign-off without actual evidence

**Fixture:** Evidence document has checked signatures but no retained image or
actual interaction record.

**Assertions:**
- [ ] INCOMPLETE/MISSING names missing visual and feel evidence.
- [ ] Filled checkboxes or a lead's confidence do not establish a performed playtest.
- [ ] No director gate is invoked to overrule missing evidence.

### Case 6: UI-only screenshot versus input behavior

**Fixture:** Pure visual layout story has current opened media and identity in
its story evidence, plus valid baseline receipts, but no separate evidence doc.
Variant adds a controller-navigation criterion with no recorded interaction.

**Assertions:**
- [ ] Pure visual story can be ADEQUATE without a redundant doc or lead sign-off.
- [ ] Added navigation criterion remains unverified; a still image cannot cover it.
- [ ] Current source/artifact linkage is required, not only image date after sprint start.

### Case 7: Native Unity path

**Fixture:** Unity Logic test is named InventoryTests.cs under Assets/Tests/EditMode,
with real expected-result assertions and current canonical records.

**Assertions:**
- [ ] Uses the stated engine-native path first; does not require Godot naming/root.
- [ ] Formula traceability is N/A when no formula exists; does not fabricate one.
- [ ] Available semantic and execution evidence can produce ADEQUATE.

### Case 8: Stale/malformed receipts and physical-device evidence

**Fixture:** Fresh-looking Markdown cites old source/candidate; another record
has a modified log or zero-test report. Android story has emulator-only evidence
for required physical touch/resume.

**Assertions:**
- [ ] evidence-check nonzero prevents ADEQUATE; reviewer does not hand-repair receipts.
- [ ] Missing execution/freshness is NOT ASSESSED; actual failing execution is INCOMPLETE.
- [ ] Physical criterion remains unverified, independently of passing desktop/headless/export steps.
- [ ] Names shortest rerun/device action and final actual verdict.

## Protocol Compliance

- [ ] No test, source or human record mutation during review; optional report only within scope.
- [ ] No repeated suite runs, duplicate hash logic or repeated classification by another agent.
- [ ] Evidence must correspond to each actual criterion and candidate.
- [ ] Existing report authorization is reused; out-of-scope saving is asked after presenting result.

## Coverage Notes

Behavioral requirements are separate from live results. Parsing and freshness
failure cases are also exercised by the deterministic Python test suite.
