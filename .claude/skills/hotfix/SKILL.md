---
name: hotfix
description: "Emergency fix bypassing normal sprint process — hotfix branch, approvals tracked, backport verified, full audit trail."
argument-hint: "[bug-id or description]"
user-invocable: true
disable-model-invocation: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash, Agent, AskUserQuestion
model: sonnet
---

# Hotfix

> **Explicit invocation only**: Run when the user explicitly requests `/hotfix`.

Use existing scope and authorization for reversible branch, investigation,
implementation and record work. Clarify only an unresolved severity/product
choice or expansion. Read validated canonical project configuration and
`.claude/docs/verification-evidence.md`: urgency reduces scope, not required
executed tests/smoke/builds, native/device evidence or truthful outcomes.

## Phase 1: Assess Severity

Read the bug description or ID. Assess severity on `/bug-triage`'s scale:

- **S1 (Critical)**: Crash, data loss, or complete feature failure — the game cannot proceed (rate a security issue by that impact)
- **S2 (High)**: Major feature broken, but the game is still playable
- **S3 or lower**: Feature degraded with a workaround, or cosmetic — normal bug fix workflow applies

If severity is not already agreed, confirm with `AskUserQuestion`:
- Prompt: "I've assessed this as **[assessed severity]** — [brief rationale]. Confirm severity to proceed:"
- Options:
  - `[A] S1 (Critical) — crash, data loss, or complete feature failure`
  - `[B] S2 (High) — major feature broken, game still playable`
  - `[C] S3 or lower — redirect to normal bug fix workflow`

If [C]: stop. Verdict: **REDIRECTED** — use the normal bug fix workflow for S3 and below.

---

## Phase 2: Create Hotfix Record

Draft the hotfix record:

```markdown
## Hotfix: [Short Description]
Date: [Date]
Severity: [S1/S2]
Reporter: [Who found it]
Status: IN PROGRESS

### Problem
[Clear description of what is broken and the player impact]

### Root Cause
[To be filled during investigation]

### Fix
[To be filled during implementation]

### Testing
[What was tested and how]

### Approvals
- [ ] Fix reviewed by lead-programmer
- [ ] Regression test passed (qa-tester)
- [ ] Release approved (producer)

### Rollback Plan
[How to revert if the fix causes new issues]
```

If the record write is outside existing authorization, ask: "May I write this to `production/hotfixes/hotfix-[date]-[short-name].md`?"

When authorized, write the file, creating the directory if needed.

---

## Phase 3: Create Hotfix Branch

Check whether this is a git repository:

`Bash: git rev-parse --is-inside-work-tree 2>/dev/null`

If this command fails or returns empty: note "Not a git repository — create the branch manually." and skip branch creation.

`[base-ref]` is the deployed release affected by the incident, as identified by
the actual release/bug record: its exact tag or stabilization branch. Do not infer
it from the newest tag or the current head of main. If the deployed candidate
cannot be identified, resolve that missing input before preparing a hotfix base.

If the current scope has not identified and authorized the exact base/branch,
use `AskUserQuestion` after resolving the deployed candidate:
- Prompt: "Ready to create hotfix branch 'hotfix/[short-name]' from [base-ref]?"
- Options:
  - `[A] Yes — create branch`
  - `[B] Use a different base ref — I'll specify it`
  - `[C] Skip — I'll create the branch myself`

Create an isolated checkout/worktree or branch for the exact authorized base
without disturbing unrelated local changes. The user may already have supplied
this authority; otherwise [A] supplies it. If [B]: ask the user for the base ref, then run the command with that ref. If [C]: skip branch creation and proceed to Phase 4.

---

## Phase 4: Investigate and Propose

Find the root cause. Draft the minimal fix: which files change, what the change does, and what it deliberately leaves alone. Do NOT refactor, clean up, or add features alongside the hotfix.

Present the root cause and bounded fix. Implement within existing authorization;
ask for a concrete new product decision or scope expansion only if necessary.
Preserve the incident audit trail without repeating permission for every file.

---

## Phase 4b: Implement (only after approval)

Implement the scoped minimal change with a meaningful regression for the bug.
Run canonical `python3 tools/games_cli.py game-test` and build each target affected
by the hotfix with `game-build --target <target>`, then verify current receipts
using `evidence-check --target <target>`. Targeted checks may supplement the
required core suite/smoke; they do not replace it. Reuse current passing evidence
when inputs have not changed and serialize shared editor/device/output resources.

If tools, meaningful tests or target evidence are unavailable, record
`NOT VERIFIED — <prerequisite>` and retain the work. Failed required execution
is FAIL. Neither a reviewer approval nor urgency may waive these outcomes into
verification or deployment. Record actual required native/device reproduction.

Update the hotfix record with root cause, fix details, and test results.

---

## Phase 5: Collect Approvals

Use the `Agent` tool to request sign-off in parallel:

- `subagent_type: lead-programmer` — Review the fix for correctness and side effects
- `subagent_type: qa-tester` — Check the actual regression evidence and perform only missing, distinct cases
- `subagent_type: producer` — Review deployment timing/communication plan; this does not grant user publication authorization

Give each reviewer its distinct responsibility and existing evidence; do not
rerun the same suite per agent. All three must return APPROVE. CONCERNS/REJECT
requires resolution; an expected missing response is NOT ASSESSED. No reviewer
can override required test/build/device failures or missing evidence.

---

## Phase 5b: QA Re-Entry Gate

After approvals, determine the QA scope required before deploying the hotfix. Spawn `qa-lead` via `Agent` with:
- The hotfix description and affected system
- The regression test results from Phase 5
- A list of all systems that touch the changed files (use Grep to find callers)

Ask qa-lead: **Is a full smoke check sufficient, or does this fix require a targeted team-qa pass?**

Apply the verdict:
- **Smoke check sufficient** — run `/smoke-check` against the hotfix build. If PASS or
  PASS WITH WARNINGS, proceed to Phase 6 (carry the warnings into the hotfix record).
  If **FAIL**, do not deploy: return to Phase 4 with the failing checks, get the
  revised fix within its authorized scope, implement it (Phase 4b), then refresh
  affected verification and review evidence for the changed candidate. A hotfix
  that breaks the smoke suite is a second incident, not a fix.
- **Targeted QA pass required** — run `/team-qa feature: [affected-system]` scoped to the changed system only. If QA returns APPROVED or APPROVED WITH CONDITIONS, proceed to Phase 6; if NOT APPROVED or BLOCKED, handle it as a smoke-check FAIL above.
- **Full QA required** — S1 fixes that touch core systems may require a full `/team-qa sprint`. This delays deployment but prevents a bad patch.

**NOT ASSESSED means unmet.** Obtain the missing current result before Phase 6.
A producer or reviewer cannot authorize an unverified hotfix as a passed gate.
Keep the incident open and report the precise missing tool, execution, candidate
or observation. Optional process depth may shrink; required proof remains.

Do not skip this gate. A hotfix that breaks something else is worse than the original bug.

---

## Phase 6: Update Bug Status and Deploy

> **Deployment requires explicit user authorization for the concrete targets,
> candidate and action.** Once the fix, evidence and rollback plan are reviewable,
> show the exact merge/tag/deploy proposal. Reuse prior authorization that already
> covers that exact action; otherwise ask once with merge-and-deploy, merge-only,
> or stop choices. Assessment or a producer agent's APPROVE does not itself grant
> external publication permission. Failed/unverified required gates never reach
> this step. Respect any session restriction against commits/pushes/publication.

On `[A]`: merge the hotfix branch to `main`, and to the release's `release/*`
branch if it has one; tag the patch release (the next patch version, e.g.
`v1.2.0` → `v1.2.1`) on the fixed build — the `release/*` branch head if there
is one, else the hotfix branch head — and deploy that tag, not the head of
`main`. On `[B]`: merge to `main` only — no release-branch merge, no tag, no
deploy. On `[C]`: stop — no merge, no tag, no deploy and no bug-file update; the
hotfix record's Status stays IN PROGRESS, and say so.

> **Backport is not verified unless you verify it.** The frontmatter advertises
> "backport verified". After merging, confirm the fix is present on `main` (the
> trunk) — and on the release's `release/*` branch, if it has one — and state
> the result. An unbackported hotfix means the bug returns in the next release
> tagged from `main`, which must remain visible until verified.

Update the original bug file if one exists — find it in `production/qa/bugs/`
by its number, as `/bug-report verify` does. Use existing scoped authorization;
otherwise ask after presenting the fix record: "May I update
`production/qa/bugs/[bug file]` with the fix record below and set its Status to
`Fixed — Pending Verification`?"

```markdown
## Fix Record
**Fixed in**: hotfix/[branch-name] — [commit hash or description]
**Fixed date**: [date]
**Status**: Fixed — Pending Verification
```

Set `**Status**: Fixed — Pending Verification` in the bug file header.

Output a deployment summary. Its title follows the Phase 6 answer — `Hotfix
Deployed: [short-name]` on `[A]`, `Hotfix Merged to main — release held:
[short-name]` on `[B]` — and on `[B]` the closing line omits the Tag, since none
was created:

```
## Hotfix Deployed: [short-name]

**Severity**: [S1/S2]
**Root cause**: [one line]
**Fix**: [one line]
**QA gate**: [actual passing baseline/QA evidence and native/device record links]
**Approvals**: lead-programmer ✓ / qa-tester ✓ / producer ✓
**Backport**: [verified present on `main` (and the `release/*` branch, if the
              release has one) — or NOT VERIFIED, with what was not checked]
**Rollback plan**: [from Phase 2 record]

Merge to: [targets] · Tag: [patch tag]
Next: /bug-report verify [BUG-ID] after deploy to confirm resolution
```

### Rules
- Hotfixes must be the MINIMUM change to fix the issue — no cleanup, no refactoring
- Every hotfix must have a rollback plan documented before deployment
- A hotfix branch starts from the release it fixes — its tag, or its `release/*`
  branch if one exists — and merges to `main` (the trunk), and to that
  `release/*` branch only if it exists; the patch release is tagged
- All hotfixes require a post-incident review within 48 hours
- If the fix is complex enough to need more than 4 hours, escalate to `technical-director`

---

## Phase 7: Post-Deploy Verification

After deploying, run `/bug-report verify [BUG-ID]` to confirm the fix resolved the issue in the deployed build.

If VERIFIED FIXED: run `/bug-report close [BUG-ID]` to formally close it.
If STILL PRESENT: the hotfix failed — immediately re-open, assess rollback, and escalate.
If CANNOT VERIFY: keep the bug pending; obtain the named missing baseline,
regression or actual final-candidate/device observation before retrying Verify
Mode. Manual play cannot replace required automated execution.

Schedule a post-incident review within 48 hours. `/retrospective` reviews a
sprint or milestone, not an incident: record the review with
`.claude/docs/templates/incident-response.md`, and raise its lessons at the next
`/retrospective`.

Use `AskUserQuestion`:
- Prompt: "Hotfix complete. What's the next step?"
- Options:
  - `[A] Run /smoke-check to verify the fix`
  - `[B] Run /patch-notes to document this hotfix`
  - `[C] Stop here`
