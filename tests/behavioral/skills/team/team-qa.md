# Skill Test Spec: /team-qa

## Skill Summary

Coordinate remaining scoped QA work from existing stories/plan and current
verified smoke/candidate evidence. The QA lead owns semantic coverage judgment;
qa-tester performs bounded actual cases; deterministic tools own parsing and
freshness; the orchestrator applies status rules. Every required story remains
in the final report, including blocked and unexecuted work.

## Static Assertions (Structural)

- [ ] Required frontmatter, phases, recovery and active-team announcement exist.
- [ ] NOT APPROVED / NOT ASSESSED / APPROVED WITH CONDITIONS / APPROVED are explicit sign-off results.
- [ ] No minimal test waiver or old smoke-PASS-only trust path remains.
- [ ] Canonical stage and evidence identity are consumed without mirrors.
- [ ] Missing/failed smoke prevents dependent execution/handoff; independent preparation can continue.
- [ ] Existing Types/plans/evidence are reused, with distinct agent ownership and resource serialization.

## Test Cases

### Case 1: All required QA passes

**Fixture:** Four typed stories have passing meaningful core tests/smoke/current
native artifact, current QA plan, actual scoped observation cases and no blocking
bugs. Small team and scoped QA report/evidence writes authorized.

**Assertions:**
- [ ] Announces active team, resolves real scope/stage and reads existing bugs.
- [ ] Uses declared Types and current plan instead of reclassifying/replanning every story.
- [ ] Validates existing smoke receipt identity and does not re-interview for already covered actual observations.
- [ ] One bounded tester covers remaining cases at small/individual size with explicit destinations.
- [ ] Every story has a report row with actual evidence and no invented sign-off.
- [ ] APPROVED is the actual final headline; no repeated per-file approvals or redundant suite runs.

### Case 2: Smoke failure or missing evidence

**Fixture:** A smoke check failed, or report says NOT ASSESSED/UNKNOWN/stale.

**Assertions:**
- [ ] Known failure prevents dependent manual QA and is reported with failures.
- [ ] Missing/unassessed smoke also prevents execution handoff and sign-off.
- [ ] Independent test-case preparation may proceed within scope without claiming QA ran.
- [ ] Routes focused repairs/verification rather than treating an old PASS Markdown line as health.

### Case 3: Actual Visual/Feel failure and bug filing

**Fixture:** Current baseline passes; actual animation test is twice intended
speed and violates a required criterion. Highest existing bug is BUG-0002.

**Assertions:**
- [ ] Records tester's actual observed result and relevant screenshot/interaction evidence.
- [ ] Files BUG-0003 through bounded tester ownership with severity, reproduction and candidate identity.
- [ ] Required failed criterion produces NOT APPROVED even with a workaround offered.
- [ ] Preserves other results and does not append a misleading COMPLETE headline.

### Case 4: Scope inference and existing plan

**Fixture:** Session/sprint state identifies sprint 6. Variant: no sprint exists
and user names an existing feature scope at minimal.

**Assertions:**
- [ ] Uses actual state before asking; no hardcoded sprint is invented.
- [ ] Minimal feature scope reads story status directly and uses existing plan/cases.
- [ ] A genuinely unresolved scope is asked once; no repeated Type/strategy question for already supplied inputs.

### Case 5: Failure plus blocked story

**Fixture:** A passes, B has only optional visual notes, C crashes with S1, D
cannot run a required dependency case.

**Assertions:**
- [ ] All four stories remain in coverage table, including D unexecuted.
- [ ] NOT APPROVED outranks D's unknown, while its missing evidence stays explicit.
- [ ] B's optional note does not erase a failed required criterion or demand unrelated lead sign-off.
- [ ] No blank signature is pre-checked and no status is inferred from user silence.

### Case 6: Minimal Logic cannot be manually waived

**Fixture:** Minimal feature contains Logic without meaningful automated coverage
and UI story; old smoke report claimed automatic tests waived.

**Assertions:**
- [ ] Missing tests are a required gap, not WAIVED or replaced by a criteria walk.
- [ ] QA cannot become APPROVED until executed core/smoke/candidate evidence exists.
- [ ] UI still requires current opened images and actual input where specified.
- [ ] Plan remains compact without dropping required checks.

### Case 7: Existing open bug and verdict ownership

**Fixture:** Scoped BUG-0004 S1 Open existed before this cycle; new story tests pass.

**Assertions:**
- [ ] Reads existing bug during intake and includes it in coverage review and final report.
- [ ] QA lead focuses on semantic coverage/severity; orchestrator applies declared rules.
- [ ] No second model re-runs parser/hash work or re-derives the same verdict from scratch.
- [ ] Final NOT APPROVED cannot be overwritten by passing newly executed stories.

### Case 8: Studio parallel preparation; serialized runtime

**Fixture:** Studio has distinct story case-writing tasks but one editor/GPU/device
and shared build output. Mobile cases still need physical observations.

**Assertions:**
- [ ] Independent file/case tasks may parallelize with distinct scoped output paths.
- [ ] Editor/build/device runs serialize; worktree isolation is not assumed to isolate shared resources.
- [ ] Headless/export success does not cover physical mobile criteria.
- [ ] Unavailable required observation yields NOT ASSESSED and concrete next action.

## Protocol Compliance

- [ ] Tester results are never invented; unexecuted remains unexecuted.
- [ ] Evidence includes actual source/candidate/device/tester/steps and retained media.
- [ ] Existing authorization applies to scoped QA files; new product scope decisions are asked.
- [ ] Required failures/unknowns cannot be hidden under optional conditions.
- [ ] The final report communicates actual sign-off and retains partial findings.

## Coverage Notes

These fixtures describe orchestrated behavior. Executing the framework's static
or Python tests is not a live manual QA or physical-device run.
