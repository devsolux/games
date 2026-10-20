# Skill Test Spec: /test-setup

## Skill Summary

Configures native test roots and executed report checks, then uses the single deterministic game-ci generator. Preserves existing tests and useful jobs; bootstrap and target limits remain observable.

## Static Assertions (Structural)

- [ ] Frontmatter defines name, description, argument-hint, user-invocable and allowed-tools.
- [ ] At least two phase/step headings and a concrete existing-workflow handoff exist.
- [ ] Unavailable required checks are NOT ASSESSED and named; failures outrank unknowns, which outrank success.
- [ ] Authorized work reuses the session scope; otherwise a concrete changeset is shown before a single write approval.
- [ ] No generated document, config value, workflow or empty test suite is described as executed game verification.

## Director Gate Checks

None. This utility does not introduce director agents or duplicate an existing planner. Downstream skills retain their own relevant gates.

## Test Cases

### Case 1: Godot bootstrap with the bundled runner

**Fixture:** Native Godot/GDScript project and real native profile; no test addon installed and no download approved.

**Expected behavior:** Install the bundled runner from `assets/godot/` into `tests/support/` without any download, configure `commands.test` and `testing.report`, add a meaningful bootstrap test, generate game-ci and run available checks.

**Assertions:**

- [ ] `tests/support/run_tests.gd` and `test_case.gd` match the skill's `assets/godot/` copies; existing differing copies are shown, not overwritten.
- [ ] `commands.test` is `godot --headless --path . --script res://tests/support/run_tests.gd` and `testing.report` is `reports/junit.xml`.
- [ ] Nothing is downloaded and gdUnit4 is not required; no other runner, assert(true) seed or fabricated report.
- [ ] Required tests run once upstream of target builds.
- [ ] The deterministic wrapper owns the import; commands.test does not duplicate it.
- [ ] The invocation omits local-debug and fake remote-port flags; logs are not filtered to hide ERROR lines.
- [ ] Exit 1 (failure, script error, orphan leak) and exit 2 (no tests) stay failing until repaired.
- [ ] COMPLETE names verified infrastructure, never untested game readiness.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 2: Optional gdUnit4 upgrade

**Fixture:** Godot project on the bundled runner; the user asks about gdUnit4. Variant A: the owner approves a named pinned release. Variant B: no approval or a decline.

**Expected behavior:** Present the exact release, source and license and ask before any download. A: install the pinned addon, switch `commands.test`/`testing.report` to its own runner and port the suites. B: keep the bundled runner and download nothing.

**Assertions:**

- [ ] No download happens before an explicit owner approval.
- [ ] A: capital-U `addons/gdUnit4/bin/GdUnitCmdTool.gd` is used; the guidance is labeled verified on 4.6, not re-verified for 4.7; both runners never run the same files.
- [ ] A: gdUnit4's nonzero exits, including leaked-node warnings, stay failing until repaired.
- [ ] B: the decline does not block setup; the bundled runner remains the configured path.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 3: Unity assemblies and two test modes

**Fixture:** Actual Unity project with installed Test Framework and EditMode/PlayMode suites.

**Expected behavior:** Use Assets/Tests assemblies and distinct native reports, adapting game runtime assembly references only within authorized scope.

**Assertions:**

- [ ] No tests outside compiled native roots.
- [ ] Editor-only code stays out of runtime assemblies.
- [ ] Both applicable suites are executed/checked.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 4: Unreal compile and results

**Fixture:** Native module exists with Automation tests and a supported trusted runner/adapter.

**Expected behavior:** Build editor target first, execute actual project-filter tests, parse/translate native results deterministically.

**Assertions:**

- [ ] No fictional module or GameFilter flag.
- [ ] No tests matched is NOT ASSESSED, not passed.
- [ ] Untrusted PRs do not execute on privileged self-hosted runners.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 5: Old tests workflow

**Fixture:** tests.yml contains useful test/custom jobs and no canonical game-ci exists.

**Expected behavior:** Inspect and migrate the useful behavior in a concrete changeset, then retire duplicate trigger only after equivalence is checked.

**Assertions:**

- [ ] No destructive blind overwrite.
- [ ] Exactly one game CI owner; no duplicate suite execution.
- [ ] Unknown custom jobs are preserved or conflict is reported.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 6: Existing valid infrastructure

**Fixture:** All native roots/config/canonical workflow exist; no force argument.

**Expected behavior:** Validate/reuse and report no changes where appropriate; do not initialize twice.

**Assertions:**

- [ ] force only reconciles missing infrastructure.
- [ ] Existing tests are preserved.
- [ ] Unexecuted target jobs are not called verified.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 7: Zero, stale or malformed reports

**Fixture:** Runner exits zero but report has zero tests, an old timestamp/source identity, or invalid XML.

**Expected behavior:** Fail the verification gate or report NOT ASSESSED with the specific defect.

**Assertions:**

- [ ] Zero exit alone is insufficient.
- [ ] Old results cannot satisfy a fresh run.
- [ ] Observed failing tests outrank another unassessed check.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 8: Missing engine or native runner

**Fixture:** No engine name or no required native project/runner/license.

**Expected behavior:** Route to setup-engine or name the exact missing setup component; no unrelated generic CI substitute.

**Assertions:**

- [ ] No guessed engine.
- [ ] No fake report or silent job skip.
- [ ] Verdict does not claim COMPLETE for unavailable required checks.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 9: Selected mobile targets

**Fixture:** Android and iOS are declared; native SDK/settings or Apple host are unavailable.

**Expected behavior:** Keep targets visible and blocked until real infrastructure exists; label any unsigned/project candidate accurately.

**Assertions:**

- [ ] No signing/store credentials in PR.
- [ ] No physical-device claims from headless jobs.
- [ ] Only selected targets enter CI.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

## Protocol Compliance

- [ ] Existing scope and approvals are reused; unresolved material authority remains with the game owner.
- [ ] Changed behavior is checked against source inputs and downstream contracts.
- [ ] Failed or unperformed checks remain visible and never become successful readiness claims.
- [ ] Existing user work and native engine boundaries are preserved.

## Coverage Notes

These are behavioral regression specifications for `/skill-test spec`, not a record that model-invoked runs or native engine/device tests were executed. Deterministic framework tests cover machine-checkable contracts separately. A live session is required to assess question behavior and tool use end to end.
