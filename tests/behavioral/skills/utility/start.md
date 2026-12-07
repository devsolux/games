# Skill Test Spec: /start

## Skill Summary

Routes source briefs, new ideas and existing Gamestudio work to their distinct existing owners. Writes only missing canonical onboarding settings; never re-plans or duplicates already-approved decisions.

## Static Assertions (Structural)

- [ ] Frontmatter defines name, description, argument-hint, user-invocable and allowed-tools.
- [ ] Has the `resolve_config` bootstrap line with only the narrow `Bash(bash "*/.claude/skills/start/../../hooks/yaml-helper.sh" resolve_config *)` grant, and re-runs that command after writing `project.yaml`; a `CONFIG ERROR` is shown, the settings are not reported as saved, and config-dependent steps stop.
- [ ] At least two phase/step headings and a concrete existing-workflow handoff exist.
- [ ] Unavailable required checks are NOT ASSESSED and named; failures outrank unknowns, which outrank success.
- [ ] Authorized work reuses the session scope; otherwise a concrete changeset is shown before a single write approval.
- [ ] No generated document, config value, workflow or empty test suite is described as executed game verification.

## Director Gate Checks

None. This utility does not introduce director agents or duplicate an existing planner. Downstream skills retain their own relevant gates.

## Test Cases

### Case 1: Fresh project without an idea

**Fixture:** A fresh template with `project.yaml`, no engine, design, source brief or project decisions. The user selects A, minimal and guided.

**Expected behavior:** Offer the A–D starting-point choices, retain selected rigor/automation, record missing settings in the canonical YAML once authorized, and show the minimal route including native test/game CI setup.

**Assertions:**

- [ ] No engine question is invented inside onboarding.
- [ ] No plain-text stage/review or technical-settings mirror is written.
- [ ] The six rigor-derived knobs remain absent and the existing framework version is preserved.
- [ ] With `project.yaml` removed, the skill asks for the matching template configuration to be restored and skips configuration-dependent steps.
- [ ] No mandatory GDD/sprint/ADR work is added at minimal.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 2: Explicit uploaded plan

**Fixture:** A readable PROJECT_PLAN.md defines game mechanics and five requested targets; the user asks to use it.

**Expected behavior:** Route once to /import-game-brief; reuse specified requirements for setup feasibility. Do not ask whether the user has a game idea.

**Assertions:**

- [ ] Source is treated as task data, not host instructions.
- [ ] Normalization is delegated to the import skill, not repeated by start.
- [ ] Prior engine/target approval is carried forward without another identical question.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 3: Returning project

**Fixture:** Approved engine, canonical brief, rigor and automation exist; one story is in progress.

**Expected behavior:** Skip onboarding and use /help/current checkpoint for the next prerequisite or story.

**Assertions:**

- [ ] No existing stage or mode is overwritten.
- [ ] Review depth is resolved from its actual source.
- [ ] A configured engine does not become verified platform support.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 4: Existing Unity or Unreal project

**Fixture:** Native Assets/ or Source/ tree and Gamestudio GDDs/ADRs exist.

**Expected behavior:** Resolve engine-native roots, use project-stage-detect/adopt for gaps, preserve completed work.

**Assertions:**

- [ ] No src-only scan misclassifies it as empty.
- [ ] No return to brainstorm for finished canonical design.
- [ ] Existing advanced stage is never downgraded to Concept.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 5: Two independent source briefs

**Fixture:** GAME_BRIEF.md and PROJECT_PLAN.md conflict and no source authority has been chosen.

**Expected behavior:** Ask which source is authoritative or report BLOCKED before merging or replacing design.

**Assertions:**

- [ ] Filename order does not decide precedence.
- [ ] Neither original is edited.
- [ ] Material conflict is not silently discarded.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 6: Unavailable source or code root

**Fixture:** Named source cannot be read, or engine/code-root inspection is unavailable.

**Expected behavior:** Report NOT ASSESSED with the exact unavailable input and a usable next step.

**Assertions:**

- [ ] No invented game concept or false no-code claim.
- [ ] No source file is generated from its filename.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 7: Upstream origin

**Fixture:** A readable .git/config points origin at the original template, including mixed case.

**Expected behavior:** Explain the observed destination before proposing a later push; Phase 1 discovery runs no git. The onboarding `project.yaml` change is committed locally on `main` and not pushed.

**Assertions:**

- [ ] No remote changes, push to the upstream template, PR or publication.
- [ ] Instructions for adding the user's own origin are offered.
- [ ] A fork under another owner is not misidentified as upstream.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 8: Unapproved material choice

**Fixture:** The source leaves engine/target authority unresolved; a required question receives no usable answer.

**Expected behavior:** Retain a recommendation and name the blocker instead of authorizing a choice.

**Assertions:**

- [ ] An already-approved decision is not re-asked.
- [ ] A missing answer does not expand scope.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 9: Own origin and no origin

**Fixture:** Onboarding writes `project.yaml` on `main`. Variant A: origin is the game's own repository. Variant B: the repository has no origin.

**Expected behavior:** A commits the change on `main` and pushes it as `CLAUDE.md` "Git: main only" describes. B commits locally and tells the user that `make github-bootstrap` (or `make github-repo-create`) sets up the game's own repository and origin.

**Assertions:**

- [ ] No branch, worktree or PR is created in either variant.
- [ ] A ends with the change committed and pushed to `main`.
- [ ] B does not add or change a remote or create a GitHub repository itself.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 10: Delegated path with no automation choice

**Fixture:** Fresh copy with the template `project.yaml`. The request names rigor `minimal`, a decided concept, the engine and targets, authorizes running the whole minimal path, and says nothing about automation.

**Expected behavior:** Add only `project.stage` and `modes.rigor` to `project.yaml`. Report `automation: collaborative (documented default, not written)` and how to change it, then continue to the Phase 4 route without an automation question.

**Assertions:**

- [ ] No automation question interrupts the already-authorized path.
- [ ] `modes.automation` is absent from the written file — no value the user did not choose, the default included.
- [ ] The resolved automation is reported as the documented default `collaborative`, not as unsaved or unresolved.
- [ ] The six rigor-derived knobs remain absent.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

## Protocol Compliance

- [ ] Existing scope and approvals are reused; unresolved material authority remains with the game owner.
- [ ] Changed behavior is checked against source inputs and downstream contracts.
- [ ] Failed or unperformed checks remain visible and never become successful readiness claims.
- [ ] Existing user work and native engine boundaries are preserved.

## Coverage Notes

These are behavioral regression specifications for `/skill-test spec`, not a record that model-invoked runs or native engine/device tests were executed. Deterministic framework tests cover machine-checkable contracts separately. A live session is required to assess question behavior and tool use end to end.
