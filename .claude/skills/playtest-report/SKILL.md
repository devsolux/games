---
name: playtest-report
description: "Structured playtest report template, or turn existing playtest notes into structured feedback."
argument-hint: "[new|analyze path-to-notes] [--review full|lean|solo]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Agent, AskUserQuestion, Bash(bash "*/.claude/skills/playtest-report/../../hooks/yaml-helper.sh" resolve_config *)
model: sonnet
---

!`bash "${CLAUDE_SKILL_DIR}/../../hooks/yaml-helper.sh" resolve_config --keys review_mode,automation,workflow`

Resolved above — use as-is; `--review` overrides `review_mode` for this run;
`workflow` selects the Phase 3 routes. If the
config block is missing or reports CONFIG ERROR, stop configuration-dependent
work and name the repair; see `.claude/docs/config-resolution.md`.

# Playtest Report



For `analyze`, missing/unreadable/empty source notes produce NOT ASSESSED with
that input named. Do not fabricate a playtest from the template. Partial notes
may be structured, but missing target, identity, tester, steps or measurements
remain NOT VERIFIED/NOT ASSESSED and never establish candidate readiness.

## Phase 1: Parse Arguments


See `.claude/docs/director-gates.md` for the full check pattern. Individual gate definitions live in `.claude/docs/director-gates/[gate-id].md` — the spawned agent reads its own gate file; do not read it in the parent session.


Follow existing session scope and authorization first, then
`.claude/docs/automation-modes.md` for unresolved choices. Do not repeat permission
prompts for decisions and files already authorized.

Determine the mode:

- `new` → generate a blank playtest report template. This mode ends after
  Phase 2A: a blank template has nothing to route, review or save.
- `analyze [path]` → read raw notes and fill in the template with structured findings
- No argument → ask via `AskUserQuestion`: `[A] New blank template` /
  `[B] Analyze notes — I'll give you the path`

---

## Phase 2A: New Template Mode

Generate this template and output it to the user:

```markdown
# Playtest Report

## Session Info
- **Date**: [Date]
- **Build**: [Version/Commit and current CLI source digest]
- **Execution record / artifact hash**: [build/evidence/ record; SHA-256 of tested candidate]
- **Environment**: [editor/project / packaged desktop / emulator / simulator / physical device]
- **Duration**: [Time played]
- **Tester**: [Name/ID]
- **Platform**: [selected target ID, OS/version and hardware/device]
- **Input Method**: [KB+M / Gamepad / Touch]
- **Session Type**: [First time / Returning / Targeted test]

## Evidence and Runtime Scope
- **Launch / installation steps**: [actual commands or manual steps]
- **Retained media / logs**: [actual files; open images before describing them]
- **Complete loop**: [PASS / FAIL / NOT VERIFIED — steps and result]
- **Input / orientation / safe areas**: [actual checks and results]
- **Interruptions / background / resume / saves**: [actual checks and results]
- **Physical-device status**: [verified on named device / NOT VERIFIED / N/A]

## Test Focus
[What specific features or flows were being tested]

## First Impressions (First 5 minutes)
- **Understood the goal?** [Yes/No/Partially]
- **Understood the controls?** [Yes/No/Partially]
- **Emotional response**: [Engaged/Confused/Bored/Frustrated/Excited]
- **Notes**: [Observations]

## Gameplay Flow
### What worked well
- [Observation 1]

### Pain points
- [Issue 1 -- Severity: High/Medium/Low]

### Confusion points
- [Where the player was confused and why]

### Moments of delight
- [What surprised or pleased the player]

## Bugs Encountered
| # | Description | Severity | Reproducible |
|---|-------------|----------|-------------|

## Feature-Specific Feedback
### [Feature 1]
- **Understood purpose?** [Yes/No]
- **Found engaging?** [Yes/No]
- **Suggestions**: [Tester suggestions]

## Quantitative Data (if available)
- **Deaths**: [Count and locations]
- **Time per area**: [Breakdown]
- **Items used**: [What and when]
- **Features discovered vs missed**: [List]

## Overall Assessment
- **Would play again?** [Yes/No/Maybe]
- **Difficulty**: [Too Easy / Just Right / Too Hard]
- **Pacing**: [Too Slow / Good / Too Fast]
- **Session length preference**: [Shorter / Good / Longer]

## Top 3 Priorities from this session
1. [Most important finding]
2. [Second priority]
3. [Third priority]
```

In `new` mode, stop here with: Verdict: **COMPLETE** — blank template output; nothing saved.

---

## Phase 2B: Analyze Mode

Read the raw notes and their source/build identity; cross-reference the current
requirements. Fill only fields supported by actual observations. Unknown or
unrun checks remain NOT VERIFIED with a reason. A note from another candidate
is not current acceptance evidence; a simulator run is not physical-device
proof. Follow `.claude/docs/verification-evidence.md`. Flag observed conflicts
with design intent without re-planning or inventing missing test outcomes.

An observation that describes a defect — a crash, a framerate drop, a softlock,
something that plainly breaks rather than plays badly — goes in the **Bugs
Encountered** table, not under Gameplay Flow → Pain points, and is routed as a
bug in Phase 3. Pain points are for how the game feels to play.

---

## Phase 3: Action Routing

Categorize all findings into four buckets:

- **Design changes needed** — fun issues, player confusion, broken mechanics, observations that conflict with the GDD's intended experience
- **Balance adjustments** — numbers feel wrong, difficulty too spiked or too flat
- **Bug reports** — clear implementation defects that are reproducible
- **Polish items** — not blocking progress, but friction or feel issues for later

Present the categorized list, then route by the resolved `workflow`:

- **Design changes:**
  - `standard` / `full`: "Run `/propagate-design-change [path]` on the affected design document to find downstream impacts before making changes."
  - `minimal` — there are no GDDs or ADRs to cascade, so `/propagate-design-change` does not apply: "Run `/quick-design [change]` to specify it against `design/game-brief.md` and the story it touches. If no existing story covers it, add one with `/create-stories`. A change to the brief's approved scope needs the owner's decision first."
- **Balance adjustments:** "Run `/balance-check [system]` to verify the full balance picture before tuning values."
- **Bugs:** "Use `/bug-report` to formally track these."
- **Polish items:** "No skill reads a separate polish backlog, so these stay listed in this report until each becomes a story: `/quick-design` for a small tweak, then `/create-stories` (`/create-stories [epic-slug]` at standard/full) so `/sprint-plan` — or, at `minimal`, the brief's build order — schedules it."

---

## Phase 3b: Creative Director Player Experience Review

**Review mode check** — apply before spawning CD-PLAYTEST:
- `solo` → skip. Note: "CD-PLAYTEST skipped — Solo mode." Proceed to Phase 4 (save the report).
- `lean` → skip (not a PHASE-GATE). Note: "CD-PLAYTEST skipped — Lean mode." Proceed to Phase 4 (save the report).
- `full` → spawn as normal.

After categorising findings, spawn `creative-director` via `Agent` using gate **CD-PLAYTEST** (`.claude/docs/director-gates/cd-playtest.md`).

Pass: the structured report content, game pillars and core fantasy (from
`design/gdd/game-concept.md`), the specific hypothesis being tested. **If
`game-concept.md` does not exist** — expected at `minimal`, where
`design/game-brief.md` replaces it — the brief has no pillars: pass its
one-sentence pitch and its "Who it's for / what they feel" line instead, and say
they stand in for pillars. If neither document exists, say so in the prompt:
*"No pillars available — assess against the hypothesis alone."* A director gate
handed silence about pillars will invent them.

Present the creative director's assessment before saving the report. If CONCERNS or REJECT, add a `## Creative Director Assessment` section to the report capturing the verdict and feedback. If APPROVE, note the approval in the report. If NOT ASSESSED (the director lacked an input — `.claude/docs/director-gates.md`), add the same section naming what was missing; it is not an approval.

---

## Phase 4: Save Report

If saving is outside existing authorization, ask: "May I write this playtest report to `production/qa/playtests/playtest-[date]-[tester].md`?"

If yes, write the file, creating the directory if needed.

---

## Phase 5: Next Steps

Report status: **COMPLETE** — notes structured, with every unrun/unknown check
retained. This describes the reporting task only; it is not a claim that the
current game, target, device or release passed.

- Act on the highest-priority finding category first.
- After addressing design changes: re-run `/design-review` on the updated GDD
  (at `minimal` there is no GDD — the quick spec and its story carry the change).
- After fixing bugs: re-run `/bug-triage` to update priorities.
