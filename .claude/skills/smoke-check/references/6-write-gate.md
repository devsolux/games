# /smoke-check — Phase 6: Write and Gate

## Phase 6: Write and Gate

Present the concrete report. Reuse approved scope; otherwise ask “May I write
this smoke check report to `production/qa/smoke-[date].md`?”. Write the report
with actual execution and observation references, including partial results.

- **FAIL:** the game is not QA-ready. List failed checks and route implementation
  fixes to the appropriate owner. Do not auto-fix in this verification skill.
- **NOT ASSESSED:** the gate is incomplete. List required tools, records or native
  observations and the exact action that makes each available. Keep hand-off
  blocked on required unknowns.
- **PASS WITH WARNINGS / PASS:** the required smoke baseline passed. Hand off
  to `/team-qa` for its separate deeper review; list optional improvements.

These outcomes are the same at all `qa.level` values. `testing.strict.config`
controls additional advisory checks, never whether a failed/unrun mandatory
baseline permits hand-off. The record cannot authorize a release or claim a
platform beyond the checks actually performed.
