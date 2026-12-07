# Gamestudio Behavioral Testing — Claude Instructions

This folder is the quality assurance layer for the Gamestudio skill/agent
framework. It is self-contained and separate from any game project.

## Key files

| File | Purpose |
|------|---------|
| `catalog.yaml` | Master registry for all 75 skills and 49 agents. Contains category, spec path, and last-test tracking fields. Always read this first when running any test command. |
| `quality-rubric.md` | Category-specific pass/fail metrics. Read the matching `###` section for the skill's category when running `/skill-test category`. |
| `skills/[category]/[name].md` | Behavioral spec for a skill — 5 or more test cases + protocol compliance assertions. |
| `agents/[tier]/[name].md` | Behavioral spec for an agent — 5 or more test cases + protocol compliance assertions. |
| `templates/skill-test-spec.md` | Template for writing new skill spec files. |
| `templates/agent-test-spec.md` | Template for writing new agent spec files. |
| `results/` | Written by `/skill-test spec` when results are saved. Gitignored (`tests/behavioral/results/` in the root `.gitignore`), so saved results stay out of commits. |

## Path conventions

- Skill specs: `tests/behavioral/skills/[category]/[name].md`
- Agent specs: `tests/behavioral/agents/[tier]/[name].md`
- Catalog: `tests/behavioral/catalog.yaml`
- Rubric: `tests/behavioral/quality-rubric.md`

The `spec:` field in `catalog.yaml` is the authoritative path for each skill/agent spec.
Always read it rather than guessing the path.

## Skill categories

```
gate        → gate-check
review      → design-review, architecture-review, review-all-gdds
authoring   → design-system, quick-design, architecture-decision, art-bible,
              create-architecture, ux-design, ux-review
readiness   → story-readiness, story-done
pipeline    → create-epics, create-stories, dev-story, create-control-manifest,
              propagate-design-change, map-systems, vertical-slice
analysis    → consistency-check, balance-check, content-audit, code-review,
              tech-debt, scope-check, estimate, perf-profile, asset-audit,
              security-audit, test-evidence-review, test-flakiness
team        → team-combat, team-narrative, team-audio, team-level, team-ui,
              team-qa, team-release, team-polish, team-live-ops
sprint      → sprint-plan, sprint-status, milestone-review, retrospective,
              changelog, patch-notes
utility     → import-game-brief and all remaining skills
```

## Agent tiers

```
directors      → creative-director, technical-director, producer, art-director
leads          → lead-programmer, narrative-director, audio-director, game-designer,
                 systems-designer, level-designer, qa-lead
specialists    → gameplay-programmer, engine-programmer, network-programmer,
                 ai-programmer, tools-programmer, ui-programmer, ux-designer,
                 technical-artist, sound-designer, performance-analyst, prototyper,
                 writer, world-builder
engine/godot   → godot-specialist, godot-gdscript-specialist, godot-csharp-specialist,
                 godot-shader-specialist, godot-gdextension-specialist
engine/unity   → unity-specialist, unity-ui-specialist, unity-shader-specialist,
                 unity-dots-specialist, unity-addressables-specialist
engine/unreal  → unreal-specialist, ue-gas-specialist, ue-replication-specialist,
                 ue-umg-specialist, ue-blueprint-specialist
operations     → devops-engineer, release-manager, live-ops-designer,
                 community-manager, analytics-engineer, economy-designer,
                 localization-lead
qa             → qa-tester, security-engineer, accessibility-specialist
```

A tier is the directory a spec lives in. The rubric category is the agent's
`category:` in `catalog.yaml` and can differ: `security-engineer` and
`accessibility-specialist` sit in `qa/` but are rated as `specialist`.

## Workflow for testing a skill or agent

Apply `.claude/docs/automation-modes.md` and
`.claude/docs/coordination-rules.md` as shared authorization authority for every
spec. A "May I write" or section-by-section example requires a prompt only
when that decision or write set is not already approved. Explicit implementation
or delegated scope covers coherent edits to existing/new files and their
required checks. It never overrides a read-only request, role/tool boundary or
the separate authorization for signing and publication; commits and pushes
follow the project `CLAUDE.md` "Git: main only". See the shared
checks in `quality-rubric.md`; do not reinstate the removed per-file approval
loop merely to satisfy an older example's literal wording.

1. Read `catalog.yaml` to get the `spec:` path and `category:` — from the
   `skills:` entry for a skill, the `agents:` entry for an agent
2. Read the skill at `.claude/skills/[name]/SKILL.md` and every file in its
   `references/` folder, or the agent at `.claude/agents/[name].md`
3. Read the project `CLAUDE.md` and the files it imports with `@`: every
   subagent receives them, so a rule stated there (for example a redirect in
   `coordination-rules.md`) counts as the skill's or agent's own
4. Read the spec at the `spec:` path
5. Evaluate the spec's Static Assertions, each case's assertions, and its
   Protocol Compliance list
6. Offer to write results to `results/` and update `catalog.yaml`

## Workflow for improving a skill

Use `/skill-improve [name]`. It handles the full loop:
test → diagnose → propose fix → rewrite → retest → keep or revert.

## Spec validity note

Specs in this folder assert the **correct** behavior, not whatever a skill or agent
does today. A failing assertion means the skill or agent is wrong until shown
otherwise: fix it and re-run, and never weaken an assertion just so it passes.
Specs can be wrong too — when one asserts behavior that is itself incorrect,
correct the spec toward the right behavior, not toward what the skill currently does.

## Keep the behavioral framework

This is maintained framework QA infrastructure. `/skill-test` and
`/skill-improve` read these specs and catalog paths; deterministic tests complement
it and do not replace its model/workflow assertions. New skills require a spec
entry, existing agents retain their own specs, and unexecuted behavioral runs
must not be marked as passing in catalog tracking fields.
