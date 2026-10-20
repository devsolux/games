# /dev-story — Handoff Contract

## Role in Pipeline

Implement one approved story in the canonical engine project. Consume the
existing brief/GDD/ADR decisions, assign one implementation owner and produce
current executed evidence. `/story-done` owns final completion.

## Inputs Required

| Input | Required content | Authority |
|---|---|---|
| Story under `production/epics/` | Status, Type, acceptance criteria, evidence paths, dependencies, scope | Approved story |
| `project.yaml` | Engine/languages, naming, constraints, targets, commands and build configuration | Canonical configuration; resolver applies allowed local overrides |
| Brief/GDD and TR registry | Current requirement text; TR registry required at full, optional at standard, absent at minimal | Design requirement owner |
| Referenced ADR | Accepted status, current version, decision and implementation guidance | Accepted architecture |
| Control manifest, when present | Current layer rules and version | Compiled architecture constraints |
| Game setup record `production/engine-setup.md`, when present | Installed-engine probe and this game's per-area API risk | Game engine risk; the version-wide reference rating is only the labeled fallback when it is absent |
| Pinned engine reference | Engine version and sourced compatibility risks | Engine/API guidance |

A missing, Proposed, Deprecated or Superseded referenced ADR blocks at every
tier. Unreferenced ADRs and missing full-process documents do not block minimal
work. Declare omitted inputs rather than silently skipping them. Phase 2 checks
ADR freshness before passing its summary inline to the programmer.

## Outputs Produced

| Output | Guarantee |
|---|---|
| Source/assets under the engine-native project roots | Implements approved criteria and boundaries, follows accepted architecture |
| Meaningful tests under the engine test root | Changed deterministic behavior and boundaries covered at every QA level |
| `build/evidence/` CLI records/logs | Actual smoke/test/build command, result, source identity, counts and artifact hashes |
| `production/qa/evidence/<story>/` | Retained observations with target, source/artifact identity, steps and results |
| Story evidence section or referenced record | Persistent links to execution and observation evidence |
| `production/session-state/active.md` | CHECKPOINT overwritten with task, result, evidence paths and next action |

The primary target is `platform.primary_test_target`. The CLI owns commands and
evidence validation; skills never forge result records or create a second
engine command path. More than zero tests must execute. Missing/stale evidence
cannot become Implementation Complete.

## Routing and Scope

The primary agent owns implementation and tests. A configured engine specialist
is added only for an explicit unresolved compatibility question or a disjoint
scope. Respect mixed-language configuration and reuse current sourced guidance.
HIGH or unknown engine risk requires an explicit bounded compatibility review;
it does not require duplicate implementation agents.

Config/Data edits need no programmer agent. They still execute the existing
smoke/core suite and build and observe affected surfaces. Do not add redundant
unit tests for low-impact edits already covered.

Existing approval for an in-scope changeset covers delegated writes and status/
evidence updates under `.claude/docs/automation-modes.md`. Ask “May I write to
[path]?” only for a write not already covered. Report scope changes before
acting. Never modify a governing ADR or GDD implicitly.

## Completion Guarantees

- All required acceptance criteria have executed test or observed runtime
  evidence. Screenshots cover visible state only; motion/audio/feel require
  recorded interaction. A deferred criterion leaves the story open.
- `python3 tools/games_cli.py evidence-check --target <primary_test_target>`
  succeeds for current inputs before the Implementation Complete headline.
- Existing valid evidence is reused. Missing/stale records trigger the canonical
  `game-test` or `game-build` command, not a redundant planner or test adapter.
- If the owner stopped early or a check fails, report INCOMPLETE. If a required
  input/tool/device is unavailable, report BLOCKED with NOT VERIFIED evidence.
- `/dev-story` sets its own story to In Progress only. It never marks any story
  Complete; an allegedly completed dependency goes through `/story-done`.
- No tests, build gate or required runtime evidence are waived by minimal rigor
  or advisory settings. No platform is claimed from another target's run.

## Downstream Handoff

`/story-done` reads the story, current requirements, evidence record paths and
retained observations. It validates CLI evidence identity and every criterion,
then owns the status update. At standard/full, `/code-review` precedes it when
required by review mode. Missing toolchains or physical devices remain named
blockers; they never disappear into a Complete status.
