---
name: vertical-slice
description: "Validate a complete playable loop in the production engine project, with executed tests/build and observed target evidence."
argument-hint: "[--review full|lean|solo]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash, Agent, AskUserQuestion, Bash(bash "*/.claude/skills/vertical-slice/../../hooks/yaml-helper.sh" resolve_config *)
model: sonnet
---

!`bash "${CLAUDE_SKILL_DIR}/../../hooks/yaml-helper.sh" resolve_config --keys review_mode,automation,workflow`

Resolved above — use as-is; `--review` overrides `review_mode`. If the config
block is missing or reports CONFIG ERROR, stop configuration-dependent work and
name the repair; see `.claude/docs/config-resolution.md`. Apply existing changeset approval
and `.claude/docs/automation-modes.md`.

# Vertical Slice

Validate one complete **start → challenge → resolution** loop in the actual game
that will be shipped. The slice's accepted implementation stays in the canonical
engine project and is extended in production. `/prototype` remains the owner of
throwaway concept experiments; it is a different workflow.

This skill coordinates validation of existing approved stories. It does not
re-plan the game, create a second engine project or assign another implementation
team. Requirements remain in the brief/GDD/stories, implementation uses
`/dev-story`, and closure uses `/story-done`.

## Phase 1: Load Context and Existing Work

Read:

- `project.yaml`: selected engine/languages, `platform.targets`,
  `platform.primary_test_target`, input needs and build configuration.
- `design/game-brief.md` and the relevant existing GDDs; use the brief directly
  at minimal rigor rather than requiring full-process documents.
- The relevant story paths , if present, as a
  navigation summary of approved milestones, not a second requirements owner.
- Referenced accepted ADRs and applicable control-manifest rules when present.
- The existing slice report, `PIVOT-NOTE.md` and session checkpoint when resuming.
- `.claude/docs/verification-evidence.md` and code-root resolution.

An unresolved engine or project root blocks implementation. Missing toolchains
block only the target checks needing them; show those gaps explicitly. Reuse
completed work and current evidence; do not rebuild the same loop elsewhere.

## Phase 2: Define the Validation Question

Use the already-approved core loop and scope to state a falsifiable question:

> Can a player complete [start → challenge → resolution] without developer
> guidance, experience [intended feeling], and can the team produce this content
> at the quality and pace required by the approved plan?

Choose a short representative session, commonly 3–5 minutes when appropriate to
this game. Include every system needed for one complete loop, its success/failure
state and restart. Cut content before introducing fake implementations. Missing
logic manually operated by a developer may test an idea in `/prototype`; it is
not evidence that this production loop works.

Confirm only unresolved scope decisions. Existing approval for the core loop,
engine and target set persists. New target, engine or scope changes go to the
owner before implementation.

## Phase 3: Map the Existing Build Plan

List the stories that implement each loop stage, dependencies, required tests,
primary-target build/launch and observation protocol. Use `/create-stories` only
for a missing decomposition of approved requirements; do not rewrite completed
stories or repeat the planning phase.

Record the validation question, story IDs, primary target, expected quality,
actual time spent and current phase in `production/session-state/active.md`.
Reuse the approved changeset. If not covered, ask “May I record the slice scope
and evidence in `production/vertical-slices/<slice-slug>/`?”. This directory
contains reports only; game source stays in its engine-native roots.

## Phase 4: Implement and Verify the Canonical Game

1. Work through the approved slice stories with `/dev-story` and its one primary
   implementation owner. Engine specialists answer distinct unresolved questions
   only; this skill does not spawn a parallel reimplementation.
2. Write source, scenes, assets and tests into the selected engine project. Apply
   production naming, architecture and error handling. Never place slice source
   under `prototypes/` or mark it throwaway.
3. Keep the initial game workflow from `/test-setup` aligned with commands and
   export profiles. Run its deterministic test/build commands locally; verify
   workflow generation with `python3 tools/games_cli.py game-ci --check`.
4. Consume current `build/evidence/` records with
   `python3 tools/games_cli.py evidence-check --target <primary_test_target>`.
   Missing/stale evidence routes to `game-test` and `game-build` as needed.
   More than zero tests must execute. No QA level waives these gates.
5. Launch the actual primary-target candidate and complete the loop, retaining
   evidence under `production/qa/evidence/<slice-slug>/`. Use
   `.claude/docs/run-and-observe.md`. A title screen, editor import, test stub or
   unobserved headless run does not prove the complete loop.
6. For a story's platform-specific behavior, test that platform. Track selected
   targets independently; unsupported/unprovisioned targets remain NOT VERIFIED.
7. Close only verified stories via `/story-done`. Record failures and resume the
   existing owner. Do not restart completed implementation from scratch.

Track actual progress and time. If the agreed timebox is exceeded or a core
assumption fails, surface the cause and discuss a scope adjustment. Do not add
features to rescue an oversized slice without approval.

## Phase 5: Playtest Debrief

At least one real documented session must complete the loop without developer
shortcuts. Prefer someone unfamiliar with the implementation when available;
record self-testing honestly when that is the only available observation.

Consume an existing current playtest report if it covers this session. Otherwise
ask only for missing observations:

1. Did the tester complete the loop without guidance? Record where they stopped.
2. How long until the first meaningful action and until resolution?
3. What specific interaction delivered or missed the intended experience?
4. What confused the tester, broke, or prevented progress?
5. What did implementation reveal about effort, architecture or content cost?

Record OS/device, input method, candidate hash, tester, steps, actual results and
retained media. Never infer a playthrough from source inspection or a screenshot.
For networked gameplay, distinguish a local loop from real peers or representative
latency; local play cannot establish the network experience.

## Phase 6: Record Result

Write `production/vertical-slices/<slice-slug>/REPORT.md` using
`.claude/docs/templates/vertical-slice-report.md`; update its row in
`production/vertical-slices/index.md`. Reuse existing write authorization;
otherwise present the report and ask “May I write this report and its index row?”.

Record story IDs and production source paths, actual velocity, current test/build
record paths, artifact identity, native playthrough, target status table and
blockers. Requirements stay in their original documents; the report references
them rather than becoming another plan.

Verdicts, in precedence order:

- **KILL / PIVOT**: observed failure of the approved validation question. Explain
  the concrete failure; the owner chooses whether to revise or abandon the idea.
- **NOT ASSESSED**: any required test/build/native-playthrough evidence is absent,
  stale or unrun, including a slice nobody has played. Name what would establish
  it. A lack of access is not evidence that the design failed.
- **PROCEED**: primary-target tests/build/artifact/complete-loop playthrough all
  pass and the validation question is supported by the observations.

A failed test or missing runtime evidence cannot be overridden into PROCEED.
PROCEED applies to the identified slice and verified target; it never implies
all selected targets, mobile devices or release signing are verified.

## Phase 7: Creative Director Review

Apply `.claude/docs/director-gates.md`:

- `solo` / `lean`: skip CD-PLAYTEST and name the review-mode reason.
- `full`: after a real playthrough, pass the report path, validation question
  and canonical creative intent to `creative-director` for CD-PLAYTEST.
- No playthrough: skip with “CD-PLAYTEST skipped — the slice has not been played”.

This review judges creative intent, not test execution or build truth.
APPROVE supports the recommendation; CONCERNS are recorded and resolved with the
owner; REJECT prevents PROCEED and routes to a PIVOT/KILL decision. NOT ASSESSED
names the missing input and is never treated as approval; supply it or retain
NOT ASSESSED for the required full review. Update the existing report within its
approved scope.

## Phase 8: Handoff

- **PROCEED:** keep the tested production implementation. Continue with the next
  approved story/milestone; `/gate-check production` owns formal stage advance.
  Use the measured velocity to refine remaining estimates without recreating
  completed epics. Continue target-specific builds/device acceptance separately.
- **PIVOT:** record what worked, what failed and the next validation question in
  `production/vertical-slices/<slice-slug>/PIVOT-NOTE.md`. Route design changes to
  the existing design/ADR workflow, then modify the same production project and
  revalidate. Preserve unaffected working systems.
- **KILL:** record the owner's decision and evidence in the report/index. Archive
  only within separately authorized cleanup scope; no source deletion is implied.
- **NOT ASSESSED:** keep incomplete stories open and record exact prerequisites
  and the resume action in the checkpoint. Do not advertise production or platform
  readiness on an unverified slice.

No commits, signing, store submission or publication follow automatically.
