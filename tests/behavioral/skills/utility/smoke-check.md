# Skill Test Spec: /smoke-check

## Skill Summary

Verify current game tests, smoke, native artifact and required actual core-loop
observations before QA. Consume canonical tool records, not copied engine
commands or stale report labels. Targets resolve from project.yaml; quick skips
only optional breadth. FAIL > NOT ASSESSED > PASS WITH WARNINGS > PASS.

## Static Assertions (Structural)

- [ ] Required frontmatter and six referenced phases exist.
- [ ] Argument supports configured targets with `--target <T>|all`.
- [ ] Canonical validate/doctor/game-test/game-build/evidence-check own execution and freshness.
- [ ] Nonzero meaningful tests, actual smoke and required observations cannot be waived by rigor/strict settings.
- [ ] No director agents or auto-fixes; report writes respect scoped authorization.
- [ ] A passing process label never substitutes for test/native/device evidence.

## Test Cases

### Case 1: Current complete evidence passes

**Fixture:** Valid Godot project with meaningful core tests, actual successful
smoke, inspected primary native candidate and current recorded played loop.
All scoped required cases are covered; report write is authorized.

**Assertions:**
- [ ] Resolves actual engine/root/target and uses evidence-check before rerunning.
- [ ] Reuses fresh successful tests/builds and reports nonzero count, source digest and paths.
- [ ] Consumes actual tester/environment/steps and opened media instead of asking the same questions again.
- [ ] PASS report goes to production/qa/smoke-<date>.md within scope.
- [ ] QA handoff refers to the verified candidate and actual remaining manual scope.

### Case 2: Failed automated test is blocking everywhere

**Fixture:** A real assertion fails in configured commands.test. Repeat at
minimal/standard/full and `testing.strict.config: false`.

**Assertions:**
- [ ] FAIL names failing command/test and retained log, preserving partial results.
- [ ] Failure prevents QA handoff at every setting.
- [ ] No manually accepted warning or low-rigor waiver converts failure to PASS.
- [ ] Recommends focused fix and a fresh smoke check, without editing source during assessment.

### Case 3: Missing required coverage versus optional breadth

**Fixture:** Existing suite passes but changed core logic has no meaningful
assertion. Variant: required coverage passes and only optional extra stress
coverage was omitted.

**Assertions:**
- [ ] Missing required coverage prevents a passing handoff; files present alone are not COVERED.
- [ ] Optional omission may be PASS WITH WARNINGS when every required check passed.
- [ ] Reports affected story/criterion and smallest meaningful test gap.

### Case 4: Empty scaffolding and zero-test reports

**Fixture:** Test directories hold placeholders only, or runner reports zero
or skipped-only tests. Repeat at default minimal rigor.

**Assertions:**
- [ ] NOT ASSESSED names missing meaningful execution and points to test setup/adapter repair.
- [ ] Existing directories or exit zero cannot make automated row PASS.
- [ ] No WAIVED row or manual criteria walk substitutes for required core tests.

### Case 5: No actual launch or unavailable device

**Fixture:** Tests/builds pass; nobody launched the candidate. Variant: desktop
loop was played but selected Android physical touch/lifecycle case was not.

**Assertions:**
- [ ] Required unperformed observation is NOT ASSESSED, never a pass from an empty failure list.
- [ ] Headless host, native target and physical-device evidence are separate.
- [ ] Names the actual candidate, required steps and remaining device rather than fabricating observations.

### Case 6: Stale report, changed log and modified artifact

**Fixture:** Passing smoke Markdown references source/candidate A; source or
command/log/JUnit/artifact changed since receipts. Variant: old test reports
remain after a runner that produced no new report.

**Assertions:**
- [ ] evidence-check rejects stale/malformed identities and no old report is counted as a new success.
- [ ] Runs only the needed canonical verification when available; never edits receipts to PASS.
- [ ] Report retains actual failures/unknowns and candidate identities.

### Case 7: Timeout, compile error and nonzero adapter result

**Fixture:** Configured process starts but times out, fails compilation or exits
nonzero. Variant: binary is unavailable before execution.

**Assertions:**
- [ ] Started failed command is FAIL with actual exit/log; no printed success text overrides it.
- [ ] Unavailable prerequisite is NOT ASSESSED with concrete repair action.
- [ ] Engine-specific warning exit codes are not silently reinterpreted outside the committed adapter contract.

### Case 8: Unity and Unreal use authored adapters

**Fixture:** Unity committed adapter must exercise EditMode and PlayMode with
JUnit output; PlayMode fails. Unreal variant uses its configured committed adapter.

**Assertions:**
- [ ] Uses canonical command/adapter and native roots; does not synthesize a second remembered engine command.
- [ ] The PlayMode failure cannot be hidden by EditMode pass or a missing report.
- [ ] Missing Unreal toolchain/adapter remains unverified instead of falling back to Godot.

### Case 9: Quick mode and selected targets

**Fixture:** `/smoke-check quick --target android` with required touch/resume
criteria; optional broad regression scan is expensive.

**Assertions:**
- [ ] Quick may skip only extra breadth and announces it.
- [ ] Core tests/smoke/artifact and required mobile observations remain required.
- [ ] Unknown/unconfigured target is rejected; no guessed platform grouping.
- [ ] No director gate runs and no stage/story status is mutated.

## Protocol Compliance

- [ ] Assessment preserves failed and unavailable states separately.
- [ ] Scope already authorized covers report writes; no repeated permission per file.
- [ ] Fresh evidence is reused, process resources are serialized and source is not auto-fixed.
- [ ] Report's main verdict matches the actual gate result with no misleading COMPLETE footer.

## Coverage Notes

Behavioral requirements are not live-run results. Native/device validation still
requires the actual target environment and recorded performed checks.
