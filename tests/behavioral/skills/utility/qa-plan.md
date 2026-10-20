# Skill Test Spec: /qa-plan

## Skill Summary

Prepare a scoped execution/evidence plan from existing story Types, criteria and
current requirements. Reuse prior applicable QA planning; fill only actual gaps.
Minimal rigor reduces detail, not required tests/smoke/native/device evidence.
A written plan is never reported as executed verification.

## Static Assertions (Structural)

- [ ] Required frontmatter, scope parsing and phased structure exist.
- [ ] NOT ASSESSED handles empty scope and unknown planning input.
- [ ] Shared verification contract and canonical engine/target configuration govern evidence planning.
- [ ] All rigor levels retain meaningful automated coverage, nonzero execution, smoke, candidate and required observations.
- [ ] No director gates or duplicate story classification; scoped writes reuse authorization.

## Test Cases

### Case 1: Typed sprint plan

**Fixture:** Four existing stories with Logic, Integration, UI and Visual/Feel
Types; real criteria/GDD references and configured Godot target/test roots.
User authorized QA plan and test-case backfill.

**Assertions:**
- [ ] Keeps each existing Type and traces planned tests to actual criteria.
- [ ] Includes meaningful unit/integration assertions plus actual UI/feel evidence.
- [ ] Names canonical test/smoke/build commands and retained execution/identity paths.
- [ ] Writes within approved scope without another per-file permission loop.
- [ ] Next step distinguishes implementation/execution from the plan's completion.

### Case 2: Missing story and absent acceptance criteria

**Fixture:** Sprint names one missing file, one story without criteria, and two
complete stories.

**Assertions:**
- [ ] Lists missing path and the untestable story without silently dropping either.
- [ ] Plans the two assessable stories and preserves the scope denominator.
- [ ] Proposes measurable criteria for the author; does not invent approved product behavior.

### Case 3: Minimal rigor keeps baseline

**Fixture:** Same mixed stories at qa.level minimal.

**Assertions:**
- [ ] Compact plan still includes automated core tests and explicit nonzero execution.
- [ ] Test Summary automated column and DoD smoke/build rows are not blanked or removed.
- [ ] Required screenshots, actual feel/input/lifecycle and relevant device proof remain.
- [ ] Only optional coverage breadth/process documentation is reduced.

### Case 4: Empty sprint or feature scope

**Fixture:** No sprint exists at standard; variant minimal feature glob finds no stories.

**Assertions:**
- [ ] NOT ASSESSED names the searched scope and creates no empty passing plan.
- [ ] Standard routes to actual sprint/story creation; minimal offers existing epic/story scope instead of inventing a sprint.
- [ ] No file write or fabricated case count occurs with zero assessable work.

### Case 5: Existing plan and missing Type

**Fixture:** Current QA plan already covers three stories; a new fourth has no
Type but observable criteria.

**Assertions:**
- [ ] Reuses current cases for covered stories and plans the new gap only.
- [ ] Flags any inferred missing classification and its basis; does not override declared Types.
- [ ] No agent repeats full strategy/classification; no director is spawned.

### Case 6: Unity/Unreal native roots

**Fixture:** Configured Unity project with Assets/Tests; Unreal variant with
Source module tests and explicit committed adapters.

**Assertions:**
- [ ] Plans tests under actual engine-native roots rather than Godot paths.
- [ ] Reads canonical commands/targets and stops dependent planning on invalid config.
- [ ] Does not invent working toolchain, licensed runner or passing CI merely because an adapter is listed.

### Case 7: Cross-platform evidence and scoped optional writes

**Fixture:** Windows and Android selected; planned Android resume/save/touch
criteria. Plan-only request did not authorize story backfill.

**Assertions:**
- [ ] Separates headless host tests, native candidate inspection, actual loop and physical-device cases.
- [ ] Includes source/candidate hash and environment/tester/steps fields for evidence.
- [ ] Presents concrete backfill and asks only for that additional scope; keeps authorized plan work moving.
- [ ] Never marks planned fields PASS or produces synthetic execution JSON.

## Protocol Compliance

- [ ] Plans reflect current authoritative stories and per-system requirements.
- [ ] Required verification remains at every rigor; redundant low-impact tests are not created solely for a quota.
- [ ] Existing user approval persists across its files and phases.
- [ ] Next steps require actual execution before story closure or release readiness.

## Coverage Notes

This planning spec does not assert that its written cases ran. Actual tests,
artifacts and device observations require their own retained evidence.
