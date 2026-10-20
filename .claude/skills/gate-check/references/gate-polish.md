> Gate definition, loaded only for Production → Polish.

# Gate: Production → Polish

## Delivery baseline — all tiers

- [ ] The approved core gameplay mechanics exist in the real configured project;
      the main gameplay path plays through start, challenge, resolution and replay.
- [ ] Required stories have current acceptance evidence and no completion based
      solely on generated test-file names or unplayed screenshots.
- [ ] Executed nonzero core tests and smoke pass for the current source, including
      affected logic/integration assertions. `evidence-check --target <primary>`
      passes for the current inspected native candidate.
- [ ] `production/qa/smoke-*.md` records PASS or PASS WITH WARNINGS, linking the
      current execution records and actual core-loop observations. Warnings may
      concern optional checks; required unknowns cannot hide in that verdict.
- [ ] Required screenshots, feel/input observations and target/device criteria
      refer to the candidate under review. Desktop/headless success alone cannot
      establish mobile usability or lifecycle behavior.
- [ ] No open S1 Critical bug or failed required acceptance criterion remains.

## Full process checklist

- [ ] All core mechanics are traced to their GDD/brief requirements.
- [ ] QA sign-off in `production/qa/` approves the required executed checks.
      APPROVED WITH CONDITIONS is allowed only for optional nonblocking items.
- [ ] A QA plan covering the final production scope exists (recommended).
- [ ] At least three documented playtest sessions cover new-player experience,
      mid-game systems and difficulty; critical findings are addressed.
- [ ] The fun hypothesis is validated or deliberately revised, with actual
      observations and no unresolved confusion loop.
- [ ] Performance evidence refers to current candidate and configured budgets;
      apply `performance.enforce` for extra budgets and always enforce explicit
      performance acceptance criteria.
- [ ] Implemented screens have required UX specs; the interaction library and
      accessibility evidence match the committed tier.
- [ ] Difficulty matches the approved difficulty document when one exists.

## Workflow process adjustments

- **full**: baseline, QA sign-off and three playtests required.
- **standard**: baseline and one documented playtest required; formal QA sign-off,
  full UX documentation and extra playtest breadth recommended.
- **minimal**: baseline and a compact actual playthrough record required; full
  QA plans, separate sign-off panels and additional playtest sessions optional.

No process setting changes a failed core test, required observation or invalid
candidate into a pass. Missing current required verification is NOT ASSESSED.
