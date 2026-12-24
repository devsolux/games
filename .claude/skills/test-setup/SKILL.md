---
name: test-setup
description: "Configure native engine tests and the one deterministic game test/build workflow before gameplay implementation."
argument-hint: "[force]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, AskUserQuestion, Bash(bash "*/.claude/skills/test-setup/../../hooks/yaml-helper.sh" resolve_config *)
model: sonnet
---

!`bash "${CLAUDE_SKILL_DIR}/../../hooks/yaml-helper.sh" resolve_config --keys automation,workflow,qa.level`

**Automation mode**: Resolve `modes.automation` (`project.local.yaml` →
`project.yaml` → default `collaborative`). Every `AskUserQuestion` call and
every file write follows `.claude/docs/automation-modes.md`
(collaborative asks always · guided major-only · autonomous logs and proceeds;
`automation_always_ask` categories always prompt).

# Test Setup

This skill owns test infrastructure and canonical game CI. Run it as soon as the
native project is scaffolded, **before gameplay implementation at every rigor**.
It consumes approved `project.yaml` settings and actual native profiles; it does
not choose targets, plan the game, or run AI inside CI.

**Output:** engine-native test roots and runner/report configuration, required
smoke checks, evidence locations, and `.github/workflows/game-ci.yml`: generated through `tools/games_cli.py` for
Godot/GDScript and ThreeNative/TypeScript, or authored after verified native provisioning for other engines. Framework CI remains separate from game CI.

---

## Phase 1: Detect Engine and Existing State

**Read `references/1-detect.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Phase 2: Present Plan

**Read `references/2-plan.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Phase 3: Create Directory Structure

**Read `references/3-directories.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Phase 4: Create CI/CD Workflow

**Read `references/4-ci.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Phase 5: Create Smoke Test Seed

**Read `references/5-smoke-seed.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Phase 6: Post-Setup Summary

**Read `references/6-summary.md` now and follow it** — this phase's steps are in that file, not here. Read it again if the conversation was compacted or resumed during this phase.

## Authorization and Result Contract

- Preserve existing native test files and useful CI jobs. `force` means reconcile
  missing infrastructure, never overwrite tests or bypass a failure.
- Existing authorized setup scope covers the reviewed changeset; otherwise
  present it and ask "May I write this test and game CI setup?" once. Apply
  `.claude/docs/automation-modes.md`; do not re-ask per generated file.
- Missing engine/native project routes to `/setup-engine`, never a guessed engine.
- Godot tests default to the bundled dependency-free runner in `assets/godot/`,
  installed into the game's `tests/support/` with no download. gdUnit4 is an
  optional upgrade: downloading it is an external effect that needs the owner's
  explicit approval, and a decline keeps the bundled runner.
- ThreeNative tests use Node's built-in runner, which the starter already
  configures. Do not add another test framework without an owner decision.
- Licensing and protected runner access must be provisioned through approved
  project administration, not secrets exposed to untrusted PR code.
- **COMPLETE** means the stated infrastructure scope is present and its required
  checks actually ran. **BLOCKED** means a known misconfiguration/failure;
  **NOT ASSESSED** means a required check/toolchain was unavailable. Name every
  skipped check; unknown ranks above COMPLETE and below known failures.
- Generated CI, test files or a zero test count never establish game readiness.
