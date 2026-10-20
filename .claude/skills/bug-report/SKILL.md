---
name: bug-report
description: "Structured bug report from a description, or analyze code for potential bugs. Reproduction steps, severity."
argument-hint: "[description] | analyze [path-to-file] | verify [BUG-ID] | close [BUG-ID]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Bash, Write, Edit, AskUserQuestion, Bash(bash "*/.claude/skills/bug-report/../../hooks/yaml-helper.sh" resolve_config *)
model: sonnet
---

!`bash "${CLAUDE_SKILL_DIR}/../../hooks/yaml-helper.sh" resolve_config --keys automation`

If the resolved block is missing or reports CONFIG ERROR, stop configuration-
dependent verification and name the repair; see `.claude/docs/config-resolution.md`.
Use existing session authorization for scoped reports/status writes, then
`.claude/docs/automation-modes.md` for unresolved choices. Filing a description
can preserve supplied facts without claiming game verification.

# Bug Report

## Phase 1: Parse Arguments

Determine the mode from the argument:

- No keyword → **Description Mode**: generate a structured bug report from the provided description
- `analyze [path]` → **Analyze Mode**: read the target file(s) and identify potential bugs
- `verify [BUG-ID]` → **Verify Mode**: confirm a reported fix actually resolved the bug
- `close [BUG-ID]` → **Close Mode**: mark a verified bug as closed with resolution record

If no argument is provided, ask the user for a bug description before proceeding.

---

## Phase 2A: Description Mode

1. **Parse the description** for key information: what broke, when, how to reproduce it, and what the expected behavior is.

2. **Search the codebase** for related files using Grep/Glob to add context (affected system, likely files).

3. **Draft the bug report**:

```markdown
# Bug Report

## Summary
**Title**: [Concise, descriptive title]
**ID**: BUG-[NNNN]
**Severity**: [S1-Critical / S2-High / S3-Medium / S4-Low]
**Priority**: [P1-Fix this sprint / P2-Fix soon / P3-Backlog / P4-Won't fix]
**Status**: Open
**Reported**: [Date]
**Reporter**: [the reporter's name as the user gives it, else `—`; never an email address or account ID taken from the session]

## Classification
- **Category**: [Gameplay / UI / Audio / Visual / Performance / Crash / Network]
- **System**: [Which game system is affected — when the bug spans systems, the one whose code must change; the others go under Related systems]
- **Frequency**: [Always / Often (>50%) / Sometimes (10-50%) / Rare (<10%)]
- **Regression**: [Yes/No/Unknown -- was this working before?]

## Environment
- **Build**: [Version, source digest and candidate artifact/hash when known]
- **Platform**: [target OS/device, actual editor/native/emulator/physical environment]
- **Scene/Level**: [Where in the game]
- **Game State**: [Relevant state -- inventory, quest progress, etc.]

## Reproduction Steps
**Preconditions**: [Required state before starting]

1. [Exact step 1]
2. [Exact step 2]
3. [Exact step 3]

**Expected Result**: [What should happen]
**Actual Result**: [What actually happens]

## Technical Context
- **Likely affected files**: [List of files based on codebase search]
- **Related systems**: [What other systems might be involved]
- **Possible root cause**: [If identifiable from the description]

## Evidence
- **Logs**: [Relevant log output if available]
- **Visual**: [Description of visual evidence]

## Related Issues
- [Links to related bugs or design documents]

## Notes
[Any additional context or observations]
```

The **Severity** and **Priority** labels use `/bug-triage`'s S and P numbers and
names, which it parses out of this file. `P4-Won't fix` is its `P4 — Won't fix /
Deferred` (an accepted risk), not a wishlist. If you change either ladder, change
`.claude/skills/bug-triage/SKILL.md` too.

---

## Phase 2B: Analyze Mode

1. **Read the target file(s)** specified in the argument.

2. **Identify potential bugs**: null references, off-by-one errors, race conditions, unhandled edge cases, resource leaks, incorrect state transitions.

3. **For each potential bug**, generate a bug report using the template above, with the likely trigger scenario and recommended fix filled in.

---

## Phase 2C: Verify Mode

Find the bug file by numeric ID using `production/qa/bugs/BUG-*.md`. Padding or
a descriptive suffix does not change its identity. No match is BLOCKED; multiple
matches are an ambiguity to resolve, not a reason to edit an arbitrary file.

Read the reproduction, expected result, affected system and actual candidate.
Follow `.claude/docs/verification-evidence.md` at every QA/rigor level:

1. Inspect the changed code to understand the proposed fix. Code inspection is
   not a rerun of reproduction steps and cannot establish that a bug disappeared.
2. Run `python3 tools/games_cli.py evidence-check --target <target>` on the exact
   configured candidate. Reuse fresh tests/smoke/build receipts. If absent or
   stale and executable in scope, run canonical `game-test` and `game-build
   --target <target>` then check again. Do not substitute remembered engine flags,
   hand-written PASS records or only a narrowed suite for the required baseline.
3. For a core logic/state/integration defect, require a meaningful regression
   that demonstrates the original failure and passes with the fix. Inspect the
   relevant assertion and recorded execution; file presence alone is insufficient.
   Pure visual/text changes may use existing core coverage plus actual observation.
4. Reproduce required visual/input/feel/lifecycle behavior on the exact candidate.
   Reuse valid recorded evidence or obtain actual tester/device/steps/result and
   retained media. Ask only for an observation that has not been supplied. A
   screenshot is not proof of motion, input or physical-device behavior.

Verdicts, with actual underlying failed/unknown checks preserved:

- **STILL PRESENT**: the bug's actual regression/reproduction still fails. Reopen
  as Open, retain the observed failure and route to its implementation owner.
- **CANNOT VERIFY**: required baseline, regression, candidate identity or actual
  observation is missing/stale/unrun, or another required baseline check fails.
  Name that prerequisite/failure. Manual confirmation does not replace unexecuted
  core tests, smoke or build evidence; keep the bug open or pending verification.
- **VERIFIED FIXED**: all required baseline and bug-specific criteria passed on
  current evidence. Retain source digest, candidate/hash, execution record/log
  paths, regression test and actual relevant tester/device/steps observations.

Write the actual result and `**Verified by**:` evidence links within existing
scope; otherwise present the concrete status change and ask once. Do not append
COMPLETE in a way that hides STILL PRESENT or CANNOT VERIFY. A verified status
is a claim about the named candidate, not all future builds.

---

## Phase 2D: Close Mode

Read the uniquely identified bug file. Status must be `Verified Fixed`, and its
verification evidence must still match the candidate being closed. Recheck
canonical receipts with `evidence-check --target <target>` and inspect the
bug-specific verification links. A status label alone, stale receipt or missing
required observation is CANNOT VERIFY; route to Verify Mode and do not close.

Present the closure record; apply already authorized closure or ask once when
that status mutation is outside scope. Append only after verification succeeds:

```markdown
## Closure Record
**Closed**: [date]
**Resolution**: Fixed — [actual change]
**Fix commit / PR**: [if known; do not create one]
**Candidate**: [source digest, target, artifact/hash]
**Verified by**: [actual execution records and relevant tester/device/steps]
**Regression coverage**: [meaningful test path, or why no new test was needed with existing baseline/observation links]
**Closed by**: [user or authorized workflow]
**Status**: Closed
```

Update the top-level `**Status**:` to Closed and read it back. Do not rename the
bug, change its severity ladder or mutate source during this documentation step.

After closing, check `production/qa/bug-triage-*.md` — if the bug appears in an open triage report, note: "Bug [ID] is referenced in the triage report. Run `/bug-triage` to refresh the open bug count."

---

## Phase 3: Save Report

Present the completed bug report(s) to the user.

**Allocate unique IDs** before saving: Glob `production/qa/bugs/BUG-*.md`, take the
highest number and add 1, zero-padded to four digits (`BUG-0001` when there are
none). Several reports in one run (analyze mode) take consecutive IDs from
there, one each — never the same ID twice.

If saving is outside existing authorization, ask: "May I write this to `production/qa/bugs/BUG-[NNNN].md`?" For several
reports, ask once and name every file: "May I write these to
`production/qa/bugs/BUG-[NNNN].md`, `production/qa/bugs/BUG-[NNNN+1].md`, …?"

When authorized, write the file, creating the directory if needed. Verdict: **COMPLETE** — bug report filed.

If no, stop here. Verdict: **BLOCKED** — user declined write.

---

## Phase 4: Next Steps

After saving, suggest based on mode:

**After filing (Description/Analyze mode):**
- Run `/bug-triage` to prioritize alongside existing open bugs
- If S1 or S2: run `/hotfix [BUG-ID]` for emergency fix workflow

**After fixing the bug (developer confirms fix is in):**
- Run `/bug-report verify [BUG-ID]` — confirm the fix actually works before closing
- Never mark a bug closed without verification — a fix that doesn't verify is still Open

**After verify returns CANNOT VERIFY:**
- Obtain the specifically missing tests/build or actual candidate observation,
  then rerun `/bug-report verify [BUG-ID]`; manual play alone cannot waive the baseline

**After verify returns VERIFIED FIXED:**
- Run `/bug-report close [BUG-ID]` — write the closure record and update status
- Run `/bug-triage` to refresh the open bug count and remove it from the active list
