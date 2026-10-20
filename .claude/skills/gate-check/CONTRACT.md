# /gate-check — Handoff contract

## Role

Assess the requested phase transition against its selected process checklist and
current delivery evidence. Return FAIL / NOT ASSESSED / CONCERNS / PASS in that
precedence. Write only the authorized report and canonical stage change.

## Inputs

| Input | Purpose |
|-------|---------|
| Validated `project.yaml` | Canonical stage, engine, targets, commands and build definitions |
| Resolved process settings | Workflow/review/QA tier and additive per-system overrides |
| One target `references/gate-*.md` | Required baseline and process artifacts; never load all gates |
| `.claude/docs/verification-evidence.md` | Mandatory execution/freshness/native/device contract |
| `build/evidence/` and artifact paths | Runner-owned evidence, validated with `evidence-check` |
| Current stories, slice/smoke/playtest reports | Acceptance criteria and actual observed behavior |
| Optional `docs/consistency-failures.md` | Focused known-risk context, never an automatic blocker |

Target argument is `systems-design`, `technical-setup`, `pre-production`,
`production`, `polish` or `release`. If omitted, resolve the next transition
from canonical stage and confirm only if the session has not already authorized
that transition. Missing configuration requires setup/repair, not a partial file
invented by this skill.

## Phase scope

| Transition | Evidence that distinguishes this gate |
|------------|----------------------------------------|
| Concept → Systems Design | Concept or minimal brief with the relevant design review |
| Systems Design → Technical Setup | MVP GDDs and cross-review at the required process tier; explicit N/A at minimal |
| Technical Setup → Pre-Production | Real configured scene, executed tests/smoke, primary native candidate and CI setup; required architecture by tier |
| Pre-Production → Production | Reusable slice in real engine roots, existing story IDs, recorded played loop and current evidence in `production/vertical-slices/<slug>/REPORT.md` |
| Production → Polish | Required mechanics, current smoke/core tests/candidate, played main path, no S1; QA breadth by tier |
| Polish → Release | Every selected target's current tests/build/artifact/native/device evidence and release checklist; extra process audits by tier |

## Execution and ownership

- Use deterministic artifact/GDD/ADR helpers for observations, then inspect only
  content whose adequacy matters to the verdict. NO_CHECK means unassessed.
- Use `python3 tools/games_cli.py evidence-check --target <T>` to validate records.
  Execute missing/stale canonical game-test/game-build runs only when in scope.
  Reuse fresh evidence; do not reimplement hashing or rerun per director.
- Headless tests have an actual recorded host, not a native/device result on all
  targets. Review actual candidate-specific human evidence separately.
- Solo omits directors, not required checks. At other review modes, workflow
  selects producer alone at minimal, producer/technical director at standard,
  and four directors at full. Give each a distinct unresolved role judgment.
- Pass a missing expected input as `none`; a later-phase input is `not expected
  before <phase>`; a tier-omitted input is `not required at workflow: <tier>`.
  Report intentionally omitted perspectives and any expected missing response.

## Results and writes

| Output | Rule |
|--------|------|
| `production/gate-checks/gate-<phase>-<date>.md` | Actual counts, evidence links, target statuses, blockers/unknowns, optional concerns, panel result and focused consistency review |
| `project.yaml` → `project.stage` | Only authorized PASS or explicit acceptance of all optional CONCERNS; validate and read back |
| Accepted Risks section | Exactly the optional concerns the user accepted, with date |

Reuse existing session authorization. Ask once after producing a concrete report
only when report/stage mutation is outside that authorization. A request to
assess alone does not imply a stage write. Failure or missing required evidence
never authorizes advancement, even if the user wants to keep working.

## Hard constraints

- No test/build/artifact/native/device waiver from workflow, QA, review mode,
  automation, team size or `testing.strict.<type>: false`.
- Nonzero meaningful test execution, actual smoke and a real candidate are
  required at every game gate from pre-production onward. Existence is not execution.
- Required unknowns outrank optional CONCERNS. Failed required checks outrank both.
- No synthetic PASS receipts, copied human observations, unplayed sign-off,
  undocumented N/A or zero-scope PASS.
- No source, test, story, ADR or GDD repair to manufacture a passing assessment.
- A validated slice remains production source; no mandatory rewrite afterward.
- One canonical stage/config source; no fallback mirror reads or writes.
- No commits, signing, uploads, launch or publication implied by assessment.

## Downstream

Continue the existing plan. Pre-production may decompose the approved slice into
stories if absent, then `/vertical-slice` uses `/dev-story` and `/story-done`.
Production continues remaining stories; polish targets measured performance and
play findings; release uses the explicit distribution workflow. A gate report
never substitutes for the evidence its downstream consumer must validate.
