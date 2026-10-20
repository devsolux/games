# /setup-engine — Section 12: Output Summary

Report a concise table separating configuration from evidence:

| Item | Result |
|------|--------|
| Engine / primary and secondary languages | Approved exact values |
| Selected targets / primary test target | From committed `project.yaml` |
| Native project | Existing / created / BLOCKED with required editor action |
| Build profiles | Per-target native preset or committed adapter, including missing ones |
| Host capability | capable / headless-only / blocked with probe evidence |
| Config/import checks | Command, exit and relevant mismatches |
| Game CI | Canonical game-ci.yml created/current, or BLOCKED with reason |
| Installed at pin time | Probe result and pin decision, as recorded in the setup record |
| API/reference risk | This game's overall LOW / MEDIUM / HIGH / NOT ASSESSED with sources (per-area rows in the setup record) |
| Setup record | `production/engine-setup.md` written / updated, or NOT WRITTEN with reason |
| Runtime/device/release checks | Actual evidence links or NOT VERIFIED |

Never print a generic "complete" banner over missing projects or target profiles.
Use **COMPLETE** for the configured, verified setup scope, **BLOCKED** for known
incompatibilities or missing required infrastructure, and **NOT ASSESSED** when
required checks could not run. Failures outrank unknowns; unknowns outrank a pass.
Each target remains separately labeled. No engine setup certifies a game release.

## Game setup record

The summary above is printed; the per-game facts later skills need are also
written to `production/engine-setup.md`, a game-owned, committed file named in
the setup changeset (its approval covers it). It is the only place this game's
installed-binary probe and its own API risk assessment live; framework-owned
`docs/engine-reference/<engine>/VERSION.md` is never edited with them.

```markdown
# Engine Setup Record

> Written by `/setup-engine` on <YYYY-MM-DD>. Game-owned; the framework
> reference `docs/engine-reference/<engine>/VERSION.md` holds only version-wide facts.

| Field | Value |
|-------|-------|
| **Engine / pinned version** | <engine.name> <engine.version> |
| **Installed at pin time** | `<probe command>` → `<output>` (`<executable>`, on PATH: yes/no), or NOT DETERMINED — <reason> |
| **Pin decision** | Match / Mismatch — <owner's choice> / Not found — <reason> |
| **Reference consulted** | `docs/engine-reference/<engine>/VERSION.md` — <Engine Version>, Last Docs Verified <date>, version-wide risk <level> |

## API knowledge risk

**Overall:** <LOW / MEDIUM / HIGH / NOT ASSESSED> — <one-line reason>

| Area | APIs / features this game uses | Risk | Reason | Sources |
|------|--------------------------------|------|--------|---------|
| <e.g. Input> | <e.g. InputMap actions, `Input.is_action_pressed`> | <level> | <what changed / was verified> | <reference path or URL> |
```

A re-run or upgrade (Section 11) replaces the probe and assessment with the
current run's results and keeps the superseded pin as one dated line under a
`## History` heading. A missing record means the game assessment was never
made; readers fall back explicitly (see `/create-stories` Step 6), not silently.

## Next step

Choose the first missing prerequisite, without re-asking approved decisions:

1. A missing editor/native project/export module: finish the named setup step.
2. Native project present but game CI absent: `/test-setup` now, before gameplay.
3. Supplied plan not yet imported: `/import-game-brief <path>`, not open ideation.
4. No supplied plan or canonical concept: `/brainstorm` (lean brief at minimal).
5. `minimal`: `/create-stories` consumes the canonical brief and writes stories
   plus the linked implementation-plan snapshot; approve unapproved scope, then
   `/dev-story` implements the first ready story.
6. `standard` / `full`: resume the next missing system/design/architecture/epic
   step from the existing workflow catalog, then `/create-stories`. Preserve
   completed artifacts and accepted decisions.

The game is implemented in its native project. Experiments remain explicitly
disposable; accepted vertical slices use the real build/export/test pipeline.
