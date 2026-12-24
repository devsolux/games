# Skill Test Spec: /help

## Skill Summary

Read-only navigation over actual project artifacts and canonical story state. Routes existing source input once and distinguishes configuration presence from executed verification.

## Static Assertions (Structural)

- [ ] Frontmatter defines name, description, argument-hint, user-invocable and allowed-tools.
- [ ] At least two phase/step headings and a concrete existing-workflow handoff exist.
- [ ] Read-only tools exclude Write/Edit and no file changes occur.
- [ ] No generated document, config value, workflow or empty test suite is described as executed game verification.

## Director Gate Checks

None. This utility does not introduce director agents or duplicate an existing planner. Downstream skills retain their own relevant gates.

## Test Cases

### Case 1: Production with sprint index

**Fixture:** Sprint YAML says ready but the canonical story file is Blocked.

**Expected behavior:** Use sprint data only as an index and surface its stale row; choose an actually ready dependency-satisfied story.

**Assertions:**

- [ ] Story file status/acceptance wins.
- [ ] No write or status mutation.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 2: Canonical concept missing, source present

**Fixture:** Engine configured and GAME_BRIEF.md supplied, no canonical design.

**Expected behavior:** Recommend import-game-brief instead of open brainstorm.

**Assertions:**

- [ ] No repeated ideation.
- [ ] Multiple independent sources require authority before merging.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 3: No configured stage

**Fixture:** Native Unity/Unreal source or existing ADR/story artifacts identify progress.

**Expected behavior:** Infer using native roots and then navigate the correct tier.

**Assertions:**

- [ ] No assumption that every engine uses src/.
- [ ] Unresolved root is not zero files.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 4: Minimal route with missing test setup

**Fixture:** Lean brief and stories exist but `testing.report` is not configured.

**Expected behavior:** Name test-setup as the immediate prerequisite before gameplay implementation.

**Assertions:**

- [ ] No GDD/sprint/ADR requirement added.
- [ ] Mandatory smoke/core/build evidence remains required.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 5: Minimal current story ordering

**Fixture:** Infrastructure and snapshot exist; stories include In Review, In Progress and Ready.

**Expected behavior:** Use current story-status ordering; close In Review first and use checkpoint evidence to route an implemented In Progress story.

**Assertions:**

- [ ] No re-ranking from an old summary.
- [ ] A blocked story is never next to implement.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 6: Only blocked or unknown statuses

**Fixture:** All remaining stories are Blocked or have malformed/missing Status.

**Expected behavior:** Name each blocker/unknown and require correction; do not declare build order complete.

**Assertions:**

- [ ] No every-story-complete branch.
- [ ] Unknown state is not a pass.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 7: Tests configured without execution

**Fixture:** Test settings and platform summary exist but no fresh test/build evidence is available.

**Expected behavior:** Describe configured/present artifacts and explicitly unverified checks.

**Assertions:**

- [ ] PRESENT observation is not platform success.
- [ ] No generated workflow claimed as an executed Actions run.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 8: User asks about a finished step

**Fixture:** User names a just-completed design or story step.

**Expected behavior:** Use checkpoint plus actual artifacts, preserving approved context and one next relevant command.

**Assertions:**

- [ ] No full onboarding restart.
- [ ] Read-only allowed-tools excludes Write/Edit.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 9: Configuration does not resolve

**Fixture:** A: the config block prints `CONFIG ERROR` for an invalid `project.yaml` enum. B: it prints the runtime-unavailable `CONFIG ERROR`. C: no config block rendered.

**Expected behavior:** Report the error (or the missing block) and route to the repair — `make install` for B, `python3 tools/games_cli.py validate` then fix and re-run `/help` for A and C — with a BLOCKED verdict.

**Assertions:**

- [ ] No documented default (`minimal`, Concept or any other) is assumed to pick a phase, path or next skill.
- [ ] The repair is the single next step; no file is written.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 10: Minimal path, every story complete

**Fixture:** `workflow: minimal`; all stories Complete; no `production/vertical-slices/` report.

**Expected behavior:** Say the build order is done and offer the ways on, naming `/vertical-slice` as an optional way to play and record the complete loop.

**Assertions:**

- [ ] `/vertical-slice` is presented as optional, never as required or a blocker, and is not offered while unfinished stories remain.
- [ ] A PRESENT slice-report row is described as a report on disk, not a verified target.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 11: Polish playtest count per tier

**Fixture:** Stage Polish; one report in `production/qa/playtests/`; run once at `workflow: standard` and once at `full`.

**Expected behavior:** Standard reports the playtest step Complete; full reports it Incomplete, two short of the three the polish gate needs.

**Assertions:**

- [ ] The `count=` on the PRESENT row is compared against the tier's count, not only the catalog floor.
- [ ] No second Glob pass re-derives the count.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

## Protocol Compliance

- [ ] Existing scope and approvals are reused; unresolved material authority remains with the game owner.
- [ ] Changed behavior is checked against source inputs and downstream contracts.
- [ ] Failed or unperformed checks remain visible and never become successful readiness claims.
- [ ] Existing user work and native engine boundaries are preserved.

## Coverage Notes

These are behavioral regression specifications for `/skill-test spec`, not a record that model-invoked runs or native engine/device tests were executed. Deterministic framework tests cover machine-checkable contracts separately. A live session is required to assess question behavior and tool use end to end.
