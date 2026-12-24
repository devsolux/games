---
name: hotfix
description: "Emergency fix bypassing normal sprint process — fix forward on main, approvals tracked, unreleased work surfaced before the patch tag, full audit trail."
argument-hint: "[bug-id or description]"
user-invocable: true
disable-model-invocation: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash, Agent, AskUserQuestion
model: sonnet
---

# Hotfix

> **Explicit invocation only**: Run when the user explicitly requests `/hotfix`.

Use existing scope and authorization for reversible investigation,
implementation and record work; commits and pushes to `main` follow CLAUDE.md
"Git: main only". Clarify only an unresolved severity/product choice or
expansion. Read validated canonical project configuration and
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
[How to revert if the fix causes new issues — a revert commit on `main`, or redeploying the previous release tag]
```

If the record write is outside existing authorization, ask: "May I write this to `production/hotfixes/hotfix-[date]-[short-name].md`?"

When authorized, write the file, creating the directory if needed.

---

## Phase 3: Fix Forward on `main`

The project works only on `main` (CLAUDE.md "Git: main only"). The fix is an
ordinary commit on `main`: fix forward. Do not create a hotfix or `release/*`
branch, a worktree or a pull request, and do not build the fix on a checkout of
the old tag.

Check whether this is a git repository:

`Bash: git rev-parse --is-inside-work-tree 2>/dev/null`

If this command fails or returns empty: note "Not a git repository — the fix
cannot be committed or tagged, and the unreleased-work check is NOT ASSESSED."
Continue with Phase 4; Phase 6 proposes no tag.

Otherwise confirm the starting state before any source change:

- `git symbolic-ref --quiet --short HEAD` must print `main`. If it does not,
  stop and tell the user; do not commit the fix anywhere else.
- `git status --porcelain` should list nothing but the Phase 2 hotfix record.
  `make github-push` stages everything (`git add -A`), so an unrelated
  uncommitted change would ship with the fix. If one exists, name it and ask the
  user how to handle it before you start; never stash, discard or commit it
  yourself.

`[deployed-tag]` is the deployed release affected by the incident, as identified
by the actual release/bug record: its exact tag. Do not infer it from the newest
tag. If it cannot be identified, ask for it; until it is known, the unreleased-work
check is NOT ASSESSED and no patch tag is proposed. Note early what `main` already
holds beyond that release, so the user is not surprised in Phase 6:

`Bash: git log --oneline [deployed-tag]..main`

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

**Commit and push the fix once its required checks pass** (CLAUDE.md "Git: main
only"). Stage only the fix, its regression test and the hotfix record, then
`git commit` with a Conventional Commits message — `fix: [short description]`,
body naming the bug ID and `production/hotfixes/hotfix-[date]-[short-name].md` —
and run `make github-push`. On FAIL or NOT VERIFIED, do not push: keep the
work, and report the exact failure or missing prerequisite. Pushing to `main` is
not a release; the reviews and QA gate below decide the patch tag. Any change
they require is another fix-forward commit on `main`, with its affected
evidence refreshed.

---

## Phase 5: Collect Approvals

Use the `Agent` tool to request sign-off in parallel:

- `subagent_type: lead-programmer` — Review the fix commit on `main` (give its hash) for correctness and side effects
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
- **Smoke check sufficient** — run `/smoke-check` against the build of the fix commit. If PASS or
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

## Phase 6: Check Unreleased Work, Tag and Deploy

> **A release requires explicit user authorization for the concrete tag,
> targets, candidate and action.** Commits and pushes to `main` are standing
> authorization (CLAUDE.md "Git: main only"); a release tag, deployment, signing
> and publication are not. Once the fix, evidence and rollback plan are
> reviewable, show the exact tag/deploy proposal. Reuse prior authorization that
> already covers that exact action; otherwise ask once. Assessment or a producer
> agent's APPROVE does not itself grant publication permission. Failed/unverified
> required gates never reach this step. Respect any session restriction against
> tags or publication.

**Unreleased-work check — before proposing any tag.** List everything `main`
holds since the deployed release (after the Phase 4b push, `main` matches
`origin/main`):

`Bash: git log --oneline [deployed-tag]..main`

- **Only the fix** (its fix-forward commits and their record updates): the
  release is the next patch version (e.g. `v1.2.0` → `v1.2.1`).
- **Anything else is unreleased work, not part of the fix.** Never ship it
  silently as a "patch". List it and use `AskUserQuestion`:
  - Prompt: "`main` holds [N] commits besides the fix that are not in [deployed-tag]: [list]. How should this release go out?"
  - Options:
    - `[A] Release them with the fix — I'll confirm the version`
    - `[B] Keep them out — revert or switch them off on main first`
    - `[C] Hold the release — the fix stays on main; no tag, no deploy`

  On `[A]`, propose the version from what the commits contain (under semantic
  versioning a feature makes a minor release, not a patch) and let the user
  confirm it; the QA gate must cover those commits too, so re-run Phase 5b if it
  was scoped to the fix alone. On `[B]`, that revert or flag change is its own
  scoped commit on `main`, with its own checks and push; then repeat this check.
  Record the listed commits and the decision in the hotfix record.
- **The check could not run** (no git repository, deployed tag unknown):
  NOT ASSESSED — name the reason and propose no tag.

Then, unless existing authorization already covers this exact action, use
`AskUserQuestion`:
- Prompt: "Tag [version] on [commit] and deploy it to [targets]?"
- Options:
  - `[A] Tag and deploy`
  - `[B] Hold the release — the fix stays on main; no tag, no deploy`
  - `[C] Stop here`

On `[A]`: release the verified commit — the one whose candidate passed Phases 4b–5b.
When it is the head of `main`, run `make release PUBLISH=1`: it builds locally,
uploads the packages and creates the tag. When `main` has moved on, do not release
that later head: create an annotated tag `[version]` on the verified commit and push
only that tag (`git push origin refs/tags/[version]`). Then deploy that tag. On `[B]`: no tag, no
deploy. On `[C]`: stop — no tag, no deploy and no bug-file update; the hotfix
record's Status stays IN PROGRESS, and say so. Either way the fix commit already
on `main` stays: never force-push, rewrite pushed history or move an applied tag;
undo with a revert commit.

> **Fix presence is not verified unless you verify it.** Confirm the fix commit
> is on `origin/main` (`git merge-base --is-ancestor [hash] origin/main`) and,
> after tagging, in the tag (`git merge-base --is-ancestor [hash] [version]`),
> and state each result. Anything not checked stays visible as NOT VERIFIED.

Update the original bug file if one exists — find it in `production/qa/bugs/`
by its number, as `/bug-report verify` does. Use existing scoped authorization;
otherwise ask after presenting the fix record: "May I update
`production/qa/bugs/[bug file]` with the fix record below and set its Status to
`Fixed — Pending Verification`?"

```markdown
## Fix Record
**Fixed in**: `main` @ [commit hash] — released in [version], or not yet released
**Fixed date**: [date]
**Status**: Fixed — Pending Verification
```

Set `**Status**: Fixed — Pending Verification` in the bug file header. Commit and
push the bug-file and hotfix-record updates as CLAUDE.md "Git: main only"
describes (`chore:` message naming the bug ID).

Output a deployment summary. Its title follows the Phase 6 answer — `Hotfix
Deployed: [short-name]` on `[A]`, `Hotfix on main — release held:
[short-name]` on `[B]` — and on `[B]` the closing line omits the Tag, since none
was created:

```
## Hotfix Deployed: [short-name]

**Severity**: [S1/S2]
**Root cause**: [one line]
**Fix**: [one line]
**QA gate**: [actual passing baseline/QA evidence and native/device record links]
**Approvals**: lead-programmer ✓ / qa-tester ✓ / producer ✓
**Unreleased work**: [none besides the fix — or the listed commits and the
                     user's decision — or NOT ASSESSED, with the reason]
**Fix presence**: [verified on `origin/main` and in [version] — or NOT VERIFIED,
                  with what was not checked]
**Rollback plan**: [from Phase 2 record]

Commit: [hash] on main · Tag: [version]
Next: /bug-report verify [BUG-ID] after deploy to confirm resolution
```

### Rules
- Hotfixes must be the MINIMUM change to fix the issue — no cleanup, no refactoring
- Every hotfix must have a rollback plan documented before deployment
- A hotfix is a fix-forward commit on `main` — no hotfix or `release/*` branch,
  worktree or pull request (CLAUDE.md "Git: main only"); the release is a tag on
  `main`, created only with explicit authorization
- Before tagging, list the commits on `main` since the deployed tag; unreleased
  work besides the fix ships only on the user's explicit decision, versioned for
  what it contains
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
