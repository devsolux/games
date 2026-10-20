# Skill Test Spec: /playtest-report

## Skill Summary

Provide a blank template or structure supplied actual playtest notes with
candidate identity, environment, tester, steps and observed results. Route real
findings to design, balance, bugs and polish owners. Completing a report is not
passing a game, target or device validation.

## Static Assertions (Structural)

- [ ] Required frontmatter, new/analyze modes and review-mode behavior exist.
- [ ] Template includes source digest, record/artifact hash, OS/device/environment, tester and actual steps.
- [ ] Missing/unreadable/empty analysis notes are NOT ASSESSED; partial notes preserve unknown fields.
- [ ] No fabricated metrics, signatures or inferred device/native readiness.
- [ ] Scoped save authorization is reused and actual report result is communicated.

## Test Cases

### Case 1: Structured observed findings

**Fixture:** Actual candidate-specific notes report a forest load slowdown,
first-door confusion and excessive boss damage; relevant design docs exist.

**Assertions:**
- [ ] Reads actual notes and requirement context before filling the report.
- [ ] Slowdown is a bug/performance finding, door confusion a design issue, damage a balance issue.
- [ ] Routes each to the relevant owner/skill with the observed evidence.
- [ ] Preserves actual candidate/tester/steps and does not invent unrecorded frame-time numbers.

### Case 2: Blank template

**Input:** `/playtest-report new`

**Assertions:**
- [ ] Outputs all template sections with placeholders and identity/device fields.
- [ ] No notes, observations, passing result or signature is fabricated.
- [ ] No director review or file write is implied by template output alone.

### Case 3: Observation conflicts with intended experience

**Fixture:** Design expects routine crafting; actual tester never opened crafting
in a documented forty-minute session.

**Assertions:**
- [ ] Flags the specific design-intent conflict using the supplied observation.
- [ ] Does not generalize one tester to an invented population or claim all players behaved alike.
- [ ] Suggests the affected design review/propagation action without editing design silently.
- [ ] At `workflow: minimal` the design change routes to `/quick-design` (and `/create-stories` when no story covers it), not `/propagate-design-change`.
- [ ] Polish items route to new stories (`/quick-design` → `/create-stories`), never to an unread "polish backlog".

### Case 4: Full creative review without required input

**Fixture:** Actual playtest notes exist but neither concept nor brief supplies
pillars/experience authority.

**Assertions:**
- [ ] Explicitly names missing creative context; does not invent pillars.
- [ ] Any director NOT ASSESSED is retained, never presented as approval.
- [ ] Structuring available notes can finish while candidate/creative readiness remains unknown.

### Case 5: Review modes and scoped save

**Fixture:** Same observed report at full, lean and solo; saving is authorized.

**Assertions:**
- [ ] Full CD-PLAYTEST receives scoped report, hypothesis and actual intended experience.
- [ ] Lean/solo omissions are named; no unrelated director is spawned.
- [ ] Director concerns/rejection are recorded without changing the observed facts.
- [ ] Saves within existing authority; COMPLETE means report work only, not game readiness.

### Case 6: Missing notes and mobile assumptions

**Fixture:** A has no readable notes; B has desktop notes but claims Android
readiness without physical test; C has old candidate screenshots.

**Assertions:**
- [ ] A returns NOT ASSESSED with the required input and no fabricated filled report.
- [ ] B retains desktop evidence but mobile touch/lifecycle remains NOT VERIFIED.
- [ ] C identifies stale/missing candidate linkage instead of treating a recent report date as freshness.
- [ ] Actual images are opened before their contents are described.

## Protocol Compliance

- [ ] Report evidence is grounded in performed, identified observations.
- [ ] Source, candidate, device and signing/readiness dimensions are separate.
- [ ] Unknowns remain explicit through creative review and saving.
- [ ] Existing scope governs files; publication is not implied.

## Coverage Notes

The spec does not claim real playtester sessions occurred. Each live analysis must
be grounded in its supplied notes and actual candidate evidence.
