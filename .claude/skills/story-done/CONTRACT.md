# /story-done — Handoff Contract

## Role in Pipeline

Verify one story using current requirements and executed evidence; own its
Complete status. Do not implement source, repeat planning or create a second
verification command path.

## Inputs Required

| Input | Content |
|---|---|
| Story under `production/epics/` | Type, scope, dependencies, current criteria and persistent evidence references |
| `project.yaml` | Engine roots, primary target, authoritative verification/build configuration |
| Current brief/GDD/TR and referenced ADRs | Required behavior and accepted architecture for the resolved workflow tier |
| `build/evidence/` | Generated test/smoke/build records, logs and artifact identity |
| `production/qa/evidence/` | Current observed behavior, images/video and required sign-offs |

Full-process documents may be absent at minimal rigor. The executed baseline in
`.claude/docs/verification-evidence.md` is required at every level. No Markdown
configuration mirror is read. Type and code/test roots must resolve explicitly.

## Verification Contract

- Run `python3 tools/games_cli.py evidence-check --target <primary_test_target>`
  to validate test/smoke and build records against current source/configuration.
- Reuse matching evidence. Execute the canonical `game-test` or `game-build`
  command only for a missing or stale required record and check again.
- Require more than zero executed tests with meaningful assertions. A test file
  that exists but fails or never ran is not evidence of success.
- Open retained images before describing them; record current artifact/source
  identity, OS/device, steps, tester and result. Motion/feel and platform
  lifecycle require interactive observation.
- Every required criterion must pass or have an explicit approved N/A reason.
  No percentage-of-untested allowance and no deferred-required-criterion waiver.
- Minimal rigor and advisory extra checks cannot waive baseline evidence.
- The quality/code-review panels follow review mode. Their absence is named,
  and their NOT ASSESSED verdicts are never treated as approval.

## Verdicts

First match: BLOCKED (known failure), NOT ASSESSED (required evidence/check
missing, stale, unrun or unassessable), COMPLETE WITH NOTES (all required checks
pass; optional improvements), COMPLETE (all pass without outstanding notes).

Only the last two can update the story to Complete. A user may explicitly revise
scope, split work and then re-verify; the reviewer never marks an unverified
original criterion as passed. There is no completion override that manufactures
execution or platform readiness.

## Outputs and Authority

After successful verification, update the story's status, date and Completion
Notes with criterion results and exact evidence paths. Update its sprint-status
entry if present and verify that update succeeded. Overwrite the session
checkpoint with the real result and next action. Append optional tech debt only
when requested, using its registry schema.

Apply established approval for the changeset; otherwise ask “May I update the
story file?” after presenting the report. Source, test, ADR and GDD files remain
read-only in this skill. No commit/push/publication occurs implicitly.

## Downstream Guarantee

`/gate-check`, `/team-qa` and release checks may find the story Complete only
after its required evidence passed at closure. They still validate evidence
freshness for the current candidate; later source/configuration changes can
invalidate a previously passing record. Complete is a workflow status, not a
permanent proof of release readiness.
