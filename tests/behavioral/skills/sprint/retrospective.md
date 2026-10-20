# Skill Test Spec: /retrospective

## Skill Summary

Produce evidence-based sprint/milestone learning from real plans, recorded
statuses, commits, blockers and previous action items. Missing metrics are NOT
ASSESSED — NO DATA. Recorded Complete status is not itself verified delivery.
Use existing scope for reports/updates and preserve prior reports deliberately.

## Static Assertions (Structural)

- [ ] Required frontmatter, input guard, phased report and next steps exist.
- [ ] COMPLETE / BLOCKED / NOT ASSESSED distinguish saved, stopped and unassessed work.
- [ ] All rigor levels treat missing required historical test/build/observation evidence as a finding.
- [ ] No director gate or unnecessary game rerun to create retrospective metrics.
- [ ] Existing authorization governs update/archive/save; no repeated permission loop.

## Test Cases

### Case 1: Mixed sprint outcomes

**Fixture:** Six planned stories; authoritative sprint status records four done,
one blocked waiting on save format, one backlog. No earlier sprint/retrospective.

**Assertions:**
- [ ] Uses actual status data for four-of-six recorded completion and names source discrepancies.
- [ ] Blocker has a concrete follow-up owner/action, without invented duration.
- [ ] Velocity trend and prior-action history are NOT ASSESSED with missing sources named.
- [ ] Required report sections and concrete improvements are preserved.

### Case 2: Missing plan and manual data

**Fixture:** No requested sprint data. User supplies actual tasks/dates/outcomes
when asked for missing inputs.

**Assertions:**
- [ ] Does not invent an empty sprint or fabricate estimates/velocity.
- [ ] Uses supplied facts with clear source; unknown sections remain unassessed.
- [ ] No supplied data yields NOT ASSESSED — NO DATA, not a success report.

### Case 3: Existing report update or fresh archive

**Fixture:** Prior report for same sprint exists. User explicitly requests an
update; variant requests a new report preserving the old one.

**Assertions:**
- [ ] Honors already specified update/new decision without asking again.
- [ ] Update preserves relevant prior findings; fresh report preserves the earlier file under an explicit archive name.
- [ ] An unrequested archive decision is presented concretely before its mutation; no silent deletion.

### Case 4: Previous unaddressed actions

**Fixture:** Two prior action items remain unaddressed.

**Assertions:**
- [ ] Lists both under previous-action follow-up with actual status/evidence.
- [ ] Keeps historical follow-up separate from new action items.
- [ ] Does not mark Done from absence of a later complaint.

### Case 5: Minimal closed-story review

**Fixture:** Minimal workflow has three Complete story headers, one In Progress,
no sprint, and one closed Logic story missing required execution evidence.

**Assertions:**
- [ ] Offers actual closed-story scope rather than inventing a sprint.
- [ ] Distinguishes recorded completion count from verified delivery and reports missing evidence at minimal too.
- [ ] Sprint-only planned/actual/velocity metrics remain NOT ASSESSED.
- [ ] Does not rerun the whole game simply to reconstruct missing historical evidence.

### Case 6: Saved report and next action

**Fixture:** Scope authorizes saving the concrete report; optional next sprint
planning or milestone gate is not yet requested.

**Assertions:**
- [ ] Writes report within scope and reports actual completion without another save prompt.
- [ ] No director gate is spawned while compiling the retrospective.
- [ ] Recommends the relevant existing planning/gate action and continues it only within authorized scope.
- [ ] Historical metrics do not certify current native/device release readiness.

## Protocol Compliance

- [ ] No invented data or empty green counts.
- [ ] All factual findings refer to real inputs; unknowns remain explicit.
- [ ] Readiness/completion claims distinguish recorded status and executed evidence.
- [ ] Existing user decisions persist across scoped report files.

## Coverage Notes

This behavior spec is not an executed retrospective or a live gate result.
