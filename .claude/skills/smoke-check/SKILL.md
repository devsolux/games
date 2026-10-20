---
name: smoke-check
description: "Run the mandatory game health gate using current executed tests/build and retained critical-path observation."
argument-hint: "[sprint|quick] [--target configured-target|all]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash, Write, AskUserQuestion, Bash(bash "*/.claude/skills/smoke-check/../../hooks/yaml-helper.sh" resolve_config *)
model: sonnet
---

!`bash "${CLAUDE_SKILL_DIR}/../../hooks/yaml-helper.sh" resolve_config --keys automation,workflow,qa.level,testing.strict`

If the config block is missing or reports CONFIG ERROR, stop configuration-dependent
work and name the repair; see `.claude/docs/config-resolution.md`.

# Smoke Check

Verify the current game before QA hand-off. The minimum test, build and runtime
checks are defined in `.claude/docs/verification-evidence.md` and are mandatory
at every `qa.level`. Minimal rigor reduces process overhead; it cannot turn a
failed or unrun check into a passing hand-off.

Use `.claude/docs/automation-modes.md` and existing approval for the work.
This skill verifies and reports; it never auto-fixes source or test files.

**Output:** `production/qa/smoke-[date].md`, linked to actual execution records
and the candidate's retained critical-path observations.

## Parse Arguments

- `sprint` (default): inspect stories in the current sprint or, at minimal rigor,
  the brief's active implementation milestone.
- `quick`: skip additional coverage review only; name the skip. The executed
  baseline, target build and critical player path still apply.
- `--target <target>`: a target selected in `platform.targets`.
- `--target all`: check each selected target separately. Never mark a target
  verified from another platform's results.
- No target: `platform.primary_test_target`.

Unconfigured or unselected targets are NOT ASSESSED and route to `/setup-engine`
for an explicit coverage decision; do not choose a convenient substitute.

## Phase 1: Detect Test Setup

Read and follow `references/1-detect-setup.md`.

## Phase 2: Run Automated Tests

Read and follow `references/2-run-tests.md`.

## Phase 3: Check Test Coverage

Read and follow `references/3-coverage.md`.

## Phase 4: Run Manual Smoke Checks

Read and follow `references/4-manual-checks.md`.

## Phase 5: Generate Report

Read and follow `references/5-report.md`.

## Phase 6: Write and Gate

Read and follow `references/6-write-gate.md`.

## Constraints and Next Steps

FAIL blocks hand-off; NOT ASSESSED also prevents a pass, with the missing
prerequisite named. `testing.strict.config: false` affects optional extra checks
only. A manual “tests passed” does not replace current logs and machine results.
PASS WITH WARNINGS is possible only after every required check passed.

Reuse current execution records and playtest observations. Do not ask the user
to repeat a check already evidenced against the current artifact. If the report
write is not already authorized, ask “May I write this smoke check report?”.
After a pass, `/team-qa` owns deeper QA; after a failure or unknown, route to the
specific fix or missing tool/host/device and recheck affected evidence.
