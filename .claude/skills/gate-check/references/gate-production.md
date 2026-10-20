> Gate definition, loaded only for Pre-Production → Production.

# Gate: Pre-Production → Production

## Delivery baseline — all tiers

- [ ] The approved slice's requirements map to existing authoritative story IDs;
      the selected stories have passed `/story-done` on current evidence.
- [ ] Real reusable source, scenes and tests exist in the configured engine-native
      project, with a complete start → challenge → resolution → replay loop.
      A scope document, throwaway folder or mocked shell does not satisfy this.
- [ ] Executed smoke and a nonzero core suite pass; meaningful assertions cover
      the slice's core rules and integration paths. `evidence-check --target
      <primary>` passes with the current native candidate and retained logs.
- [ ] An actual playthrough of that candidate is recorded with source digest,
      artifact/hash, tester, environment, steps, observations and result.
- [ ] Screens touched by the slice have retained and inspected screenshots;
      input/feel/lifecycle criteria have actual interaction evidence. Physical
      device criteria require a real device; headless or desktop evidence does
      not make Android/iOS ready.
- [ ] `production/vertical-slices/<slug>/REPORT.md` records the implemented story
      IDs, production source paths, current evidence, findings, target readiness
      and PROCEED/PIVOT/KILL/NOT ASSESSED. At minimal, a compact report using the
      same evidence fields is sufficient; the actual loop and observations remain.
- [ ] There are no failed required core-loop criteria or unresolved critical
      fun/input blockers. The intended experience is supported by play observations,
      not inferred from code or a director's confidence.

A required played behavior that fails is FAIL. If nobody played it, evidence is
stale, or the required candidate/device is unavailable, the item is NOT ASSESSED.
Skipping the slice does not become an acceptable optional CONCERN. A PROCEED
label without supporting current evidence is not a passed slice. Source remains
in the real project after validation; retain reusable work when changing scope.

## Full process checklist

- [ ] First sprint plan references real story paths in `production/epics/`.
- [ ] Foundation/Core epics and stories reference the required GDD requirements
      and accepted ADRs; existing stories are reused, not regenerated.
- [ ] All MVP-tier GDDs are complete at their effective per-system tiers.
- [ ] Master architecture and at least three Foundation ADRs exist; governing
      Foundation/Core ADRs are Accepted, have explicit dependencies and engine
      compatibility, and no unresolved blocking open question remains.
- [ ] `docs/architecture/control-manifest.md` reflects Accepted ADRs.
- [ ] Art bible has all nine sections and the recorded AD-ART-BIBLE verdict,
      or the explicit configured review-mode skip. A skip is an omitted panel,
      not an inferred art approval.
- [ ] Entity inventory is recommended in `design/assets/entity-inventory.md`.
- [ ] Key-screen UX specs, applicable HUD spec and interaction patterns exist,
      cover the GDD UI requirements and committed accessibility tier, and each
      spec whose `/ux-review` is required carries
      `> **Status**: Approved (ux-review YYYY-MM-DD)` in its header — written
      by `/ux-design` or `/team-ui` after an APPROVED verdict the user
      accepted. Any other Status (Draft, In Design, In Review, or a recorded
      override of NEEDS REVISION / NOT ASSESSED) is not a review outcome.
- [ ] At least one documented playtest covers the whole loop and whether the
      intended player fantasy is communicated without developer guidance.
- [ ] Cross-document links, engine versions and dependencies are coherent.

## Workflow process adjustments

- **full**: baseline and full checklist required, except explicitly recommended
  entity inventory. Further independent playtest sessions improve confidence.
- **standard**: baseline, epics/stories and sprint plan required; complete art,
  UX and control-manifest process artifacts are recommended. Apply the gate's
  per-system GDD/ADR requirements where those documents govern the selected work.
- **minimal**: baseline plus a filled `design/game-brief.md` with build order and
  authoritative stories under `production/epics/` required. Sprint plans, full
  architecture/GDD/art/UX documents are optional. The brief supplies intended
  experience and acceptance criteria; the compact slice report supplies evidence.

The baseline is unchanged by QA level, team size or review mode. Narrow the
approved scope explicitly when necessary; a missing selected target test is
still unverified until the scoped requirement is changed or evidence is obtained.
