# Gamestudio roadmap — human + AI to professional games

Framework roadmap, not a game plan. It is written from an inspection of this
repository on 2026-10-20 (after the audit fixes in `CHANGELOG.md`, with
`make check` green: lint plus 150 framework tests). Every item names where it
lands and when it is done, so a human, Claude Code or ChatGPT/Codex can pick it
up. Work happens on `main` under CLAUDE.md "Git: main only".

## 1. Where the framework stands

**Strong foundations — keep them.**

- One strict configuration authority (`project.yaml`, `tools/games/config.py`).
- Honest evidence: executed JUnit counts, source digests, artifact inspection,
  `NOT ASSESSED` instead of a guessed pass (`.claude/docs/verification-evidence.md`).
- Deterministic lifecycle and CI with no AI in the loop (`tools/games_cli.py`, `ci.py`).
- A complete studio model: 49 agents, 75 skills, rigor tiers, approval modes.

**What stops it from producing a professional game today.**

| # | Gap | Evidence |
|---|---|---|
| G1 | Never run against a real engine; no example game exists | `docs/VALIDATION.md` lists real exports, hosted CI, native runs and devices as NOT VERIFIED; `tests/framework` stubs every engine call |
| G2 | The default (`minimal`) path ends when the last story closes — no route to a shipped build | `workflow-catalog.yaml` minimal path; `/team-release` requires stage Release; nothing at minimal runs `/gate-check` |
| G3 | The AI cannot see or play the game: launch, screenshot, playthrough, performance and visual checks are manual | `run-and-observe.md` is procedure only; no `game-run`/capture command; `performance.*` keys have no reader |
| G4 | Only Godot/GDScript and ThreeNative/TypeScript (web) are automated; Unity/Unreal have no scaffold, build adapter, JUnit converter or CI | `ci.py` refuses them; Unity's documented NUnit output fails the JUnit gate |
| G5 | Art and audio stop at specs and prompts; only 3D GLB has a (separately provisioned) pipeline | `art-director`/`sound-designer` must not create assets; `docs/ASSET_PIPELINE.md` |
| G6 | Workflow and enforcement exist only inside Claude Code; a second AI gets a 40-line `AGENTS.md` | skills use `!` bootstrap, `AskUserQuestion`, `Agent`; hooks are Claude PreToolUse only; no git hooks |
| G7 | Handoff state is not shared: the session checkpoint and the autonomous decision log are gitignored; stories have no owner/claim field | `.gitignore` (session-state, session-logs); `sprint-status.yaml` vs story status vocabularies differ |
| G8 | Framework self-checks are thin: behavioral specs are never executed, most hooks untested, framework CI manual-only | `catalog.yaml` `last_*` fields empty; only `yaml-helper.sh` has tests; `framework-ci.yml` is `workflow_dispatch` |
| G9 | Professional craft areas are advice only: game feel, real-player playtests, accessibility, save/versioning, localization, analytics, store page | journey review; e.g. `/playtest-report` routes to skills that do not apply at minimal |

## 2. Principles for the work

1. **Prove it with a real game before adding scope.** A feature is done when the
   pilot game used it, not when its document exists.
2. **One tool-neutral control surface.** Anything both AIs must do is a `make`
   target or `tools/games_cli.py` command; skills orchestrate it, they do not
   replace it.
3. **Humans own taste, scope and release; AIs own labour and evidence.** Every
   human decision is a committed record, never only a chat answer.
4. **Everything that matters is in git.** If a decision, status or evidence is
   needed by the next person or AI, it is tracked.
5. **Keep the honesty rules.** No new check may report success when it did not run.

## 3. Roles

| Role | Owns | Works through |
|---|---|---|
| **Human (game owner)** | Vision, scope, engine/targets, taste and feel sign-off, playtest sessions, art/audio approval, release and spending | `/start`, the review queue (4.4), playtests, `project.yaml` |
| **Claude Code (primary builder)** | Planning skills, implementation, tests, captures, evidence, commits and pushes | skills + agents + hooks; the same `make` targets |
| **ChatGPT / Codex (second builder or reviewer)** | Independent review of diffs, ADRs and designs; bounded implementation stories; copy and asset briefs | `AGENTS.md` runbook (4.1), `make` targets, committed state (4.3) |

Recommended default: Claude builds, ChatGPT reviews risky changes before they
are committed, the human approves anything in the review queue.

## 4. Plan

Effort: **S** ≈ a session, **M** ≈ a few sessions, **L** ≈ a week or more.

### Phase 1 — Prove it on a real game (closes G1) — do first

| ID | Work | Lands in | Done when | Effort |
|---|---|---|---|---|
| 1.1 | Build a tiny pilot game (one-screen 2D arcade, Godot 4.x/GDScript) through the minimal path on a machine with Godot installed; fix every framework break it exposes | separate repo from `make init`, framework fixes here | playable build on Linux and Windows, stories Complete with retained screenshots, every framework fix has a regression test | L |
| 1.2 | Run `make ci` and `make release` for the pilot on its build machines | pilot repo | locally built Linux/Windows candidates in a rehearsed release | M |
| 1.3 | ~~Run framework CI on every push to `main`, plus a weekly schedule~~ — superseded (owner decision 2026-12-24): CI, builds and releases run locally | `.githooks/`, `Makefile`, `tools/games/release.py` | `make ci security` blocks a bad push; `make release` uploads from the build machine | Done |
| 1.4 | ~~Pin and provision gdUnit4~~ — superseded (owner decision 2026-10-21): the framework bundles a dependency-free Godot runner installed by `/test-setup` (`0cd145f`); gdUnit4 is an optional, owner-approved upgrade | `test-setup` assets | pilot tests run headless locally and in CI from a fresh checkout with no download | Done |
| 1.5 | Keep the pilot as the living example: link it from README, refresh it on every framework release | README, `docs/VALIDATION.md` | VALIDATION lists real exports and hosted CI as VERIFIED with dates | S |

### Phase 2 — Close the shipping loop on the default path (closes G2)

| ID | Work | Lands in | Done when | Effort |
|---|---|---|---|---|
| 2.1 | Add a minimal "ship" track after the last story: playable build → playtest → polish pass → release-lite package (itch.io / Steam playtest ready) without the five gates | `workflow-catalog.yaml`, `/help`, `/release-checklist`, `/team-release` minimal mode | `/help` routes a minimal project from last story to a packaged, evidence-backed release candidate | M |
| 2.2 | Fix playtest feedback routing at minimal: findings become `/quick-design` changes and new stories | `/playtest-report`, `/quick-design` | a playtest finding produces a story with acceptance criteria in one step | S |
| 2.3 | Story loop: one command runs `/dev-story` then `/story-done` for the next Ready story, stopping at every required human decision | new loop mode in `/dev-story` | N stories need N decisions, not 2N commands | M |
| 2.4 | Ask each question once: engine/platform/timeline asked by `/start`/`/brainstorm` are reused by `/setup-engine` | those skills | no duplicate engine or platform prompt in a fresh run | S |
| 2.5 | Web export target for Godot/GDScript (jam and itch.io standard) | `GODOT_PLATFORMS`, `inspect_artifact`, `ci.py`, `/setup-engine` | `make game-build TARGET=web` builds and inspects `index.html` + `.wasm` + `.pck`; CI uploads it | M |
| 2.6 | Remove workflow doc drift (vertical-slice placement, polish playtest count, `/team-polish` roster, "nothing reads production/polish") | `skill-flow-diagrams.md`, `WORKFLOW-GUIDE.md`, catalog | one consistent description, checked against the skills | S |

### Phase 3 — Let the AI see and play the game (closes G3)

| ID | Work | Lands in | Done when | Effort |
|---|---|---|---|---|
| 3.1 | `make game-run` / `game-capture`: launch windowed (Xvfb on Linux CI), capture frames with Godot Movie Maker (`--write-movie`), store under `production/qa/evidence/<story>/` with a JSON record (source digest, frame hashes) | `game.py`, `games_cli.py`, `ci.py` | `evidence-check` rejects a screenshot taken from older source; CI uploads captures | M |
| 3.2 | Scripted playthrough harness: JSON input timeline replayed through `InputEventAction`, fixed seed and time, assertions on game state | Godot addon template + `/test-setup` | a pilot playthrough runs headless-with-renderer in CI and fails on a broken mechanic | L |
| 3.3 | Visual regression: golden frames with a perceptual-diff tolerance; new goldens need human approval | `tools/games/`, review queue | an unintended visual change fails CI; an approved one updates goldens | M |
| 3.4 | Performance capture: frame time and memory from Godot `Performance` monitors during the scripted run, compared with `performance.*` budgets | harness + `/perf-profile` | `/perf-profile` reports measured numbers, not NOT ASSESSED, for the pilot | M |
| 3.5 | Optional device loop: Android emulator install/launch/logcat via adb | `game.py`, docs | an APK launches on an emulator in CI with a retained log | M |

### Phase 4 — Claude and ChatGPT as one team (closes G6, G7)

| ID | Work | Lands in | Done when | Effort |
|---|---|---|---|---|
| 4.1 | Tool-neutral runbook: how to run any skill without Claude Code (resolve config with `yaml-helper.sh resolve_config`, read SKILL.md + references, ask in chat, play director roles inline, update story status and checkpoint); one-page router stage → playbook → inputs → outputs; fix `/help`'s fallback to defaults | `AGENTS.md`, new `docs/RUNBOOK.md` | a Codex session completes one story end to end using only the runbook and `make` targets | M |
| 4.2 | Enforcement outside Claude: real git hooks via `core.hooksPath` (pre-commit data/JSON checks reusing `validate-commit.sh`, commit-msg Conventional Commits, pre-push main-only); `make github-push` refuses uncommitted work instead of a timestamp commit | `.githooks/`, `Makefile`, `make install` | a bad commit is blocked for any tool or human; tests cover each hook | M |
| 4.3 | Shared committed state: `make status` writes `production/STATUS.md` (stage, stories, evidence, blockers); decision log moves to tracked `production/decisions/`; stories gain `Owner:` / `Claimed-by:` and one status vocabulary shared with sprints | `story-status.sh`, `yaml-helper.sh log_decision`, story template | a second AI or machine resumes work from git alone | M |
| 4.4 | Human review queue: one generated list of pending approvals (designs, ADRs, art, goldens, playtests, releases) with evidence links | `production/REVIEW.md`, `make review` | the owner approves from one file regardless of which AI produced the work | M |
| 4.5 | Cross-AI review protocol: before committing risky work (ADRs, save/format changes, CI, security), the other AI reviews the working-tree diff with a standard checklist and its verdict is recorded in the commit body | `AGENTS.md`, `/code-review` | every risky commit on `main` carries a recorded second review | S |

### Phase 5 — Professional craft pipelines (closes G4, G5, G9)

| ID | Work | Lands in | Done when | Effort |
|---|---|---|---|---|
| 5.1 | General asset provenance ledger for 2D art, audio, fonts (source, licence, author/tool, approval) checked offline like GLBs | `assets/LICENSES.yaml`, `assets.py`, `/asset-audit` | `make assets-check` fails on an asset without licence or approval | M |
| 5.2 | Import and budget checks: texture size/format, atlas, audio loudness and format | `tools/games/`, `/asset-audit` | the pilot's assets pass measured budgets | M |
| 5.3 | Game-feel loop: tuning knobs in data files, an in-game debug tuning panel template, a juice checklist, before/after captures for sign-off | Godot template, `/team-polish` | feel changes are reviewed from captures with a recorded owner verdict | M |
| 5.4 | Reusable Godot modules: save/load with schema versioning and migration tests, settings menu, input remapping, text scaling and colour-blind modes | templates + ADR + tests | the pilot ships them with passing tests | L |
| 5.5 | Localization extraction to string tables plus pseudo-locale capture | `/localize`, tools | the pilot runs in a pseudo-locale with no hard-coded strings | M |
| 5.6 | Store readiness pack: store copy, capsule/screenshot specs from real captures, trailer shot list, press kit; privacy-first opt-in analytics and crash reporting template | `/launch-checklist`, templates | a release candidate has a complete store pack reviewed by the owner | M |
| 5.7 | Unity and Unreal: either ship real adapters (scaffold, build adapter, NUnit/Automation → JUnit converter, CI) or label them "advice-only" in README until a pilot needs them | `tools/`, `ci.py`, README | no documented Unity/Unreal path fails the JUnit gate | L |

### Phase 6 — Framework health and cost (closes G8)

| ID | Work | Lands in | Done when | Effort |
|---|---|---|---|---|
| 6.1 | Fixture tests for the hooks (`validate-commit.sh`, `validate-push.sh`, `session-start.sh`, `detect-gaps.sh`, `statusline.sh`, `artifact-check.sh`, `story-status.sh`) on bash 3.2 and 5 | `tests/framework/test_hooks.py` | every hook behaviour fixed in the 2026-10-20 audit has a test | M |
| 6.2 | Make behavioral coverage real: run `/skill-test static all` locally on a schedule and commit results; move mechanical spec checks into `make lint` | `tests/behavioral/`, `games_cli.py` | `catalog.yaml` records dated runs; lint enforces the static part | M |
| 6.3 | Engine reference freshness: record verified dates and installed version; `make doctor` warns after 90 days or on a version mismatch | `docs/engine-reference/*/VERSION.md`, `doctor` | stale references are visible before they mislead an agent | S |
| 6.4 | Context diet: measure tokens per skill, keep the always-loaded set small, split `effects-map.md` by topic, add the router from 4.1 | `.claude/docs/`, `model-tiers.md` | a typical implementation turn loads measurably less framework text | M |
| 6.5 | Framework upgrade for existing games: `make framework-sync SOURCE=<template>` copies framework-owned files (`.claude/**`, `tools/**`, `docs/engine-reference/**`, `Makefile`) from a template checkout, never game-owned ones, shows the diff and commits it as one `chore`; it never lifts a permission restriction without the owner confirming in that game | `tools/games/distribution.py`, Makefile | the pilot receives framework fixes without hand copying | Done — `make framework-sync` (three-way, `.claude/framework-base.json`) |

## 5. Milestones

| Milestone | Contents | Outcome |
|---|---|---|
| **M1 — Real** | 1.1–1.5, 4.2, 6.1 | A real Godot game built, tested and packaged by the framework; enforcement works for every tool |
| **M2 — Shippable** | 2.1–2.6, 3.1, 4.3 | The default path reaches a release candidate; captures are automated evidence; state survives handoffs |
| **M3 — Seen and played** | 3.2–3.4, 4.1, 4.4, 4.5 | AI-driven playthroughs, visual and performance regressions; ChatGPT works from the runbook; one review queue |
| **M4 — Professional** | 5.1–5.6, 3.5, 6.2–6.4 | Craft pipelines, store readiness and a lean, self-verifying framework |
| **M5 — Multi-engine** | 5.7 | Unity/Unreal at the same evidence standard, or explicitly scoped out |

## 6. Decisions (owner accepted the recommendations, 2026-10-20)

1. **Pilot game and engine:** a one-screen 2D Godot 4.x/GDScript game targeting
   Linux, Windows and web. Concept and exact Godot version are chosen in the
   pilot's own `/start` and `/setup-engine`; Godot must be installed by the owner.
2. **Unity/Unreal scope:** advice-only until a pilot needs them (README says so);
   5.7 stays on the roadmap.
3. **ChatGPT's role:** reviewer of risky diffs first (4.5); co-implementing
   bounded stories comes after the runbook (4.1) exists.
4. **Asset sources:** CC0 or clearly licensed packs (for example Kenney) for the
   pilot, each approved by the owner and recorded in the provenance ledger (5.1);
   generative tools only with explicit per-use approval.
5. **First release channel:** itch.io (web and desktop builds, no store fee).
   Uploading or publishing still needs the owner's explicit authorization.

## 7. Quick wins

| Item | Status |
|---|---|
| 1.3 framework CI on push and weekly schedule | Done — `a68f2ae` |
| 4.2 (part) `commit-msg` git hook for Conventional Commits; `make github-push` refuses uncommitted work | Done — `907d105` |
| 6.3 engine-reference freshness warning in `make doctor` | Done — `9127f96`; today all three references are about 250 days old |
| 2.6 workflow doc drift | Done — vertical-slice placement, polish playtest count, `/team-polish` roster, `/help` config errors, playtest routing at minimal |
| Decision 1 (pilot) | Decided above; M1 starts once Godot is installed |

## 8. Pilot progress (M1, item 1.1)

`../games-pilot` (local only, by owner choice): one-screen 2D "rock dodger",
Godot 4.7.2, targets linux-x64 and windows-x64.

- Done: `/start`, `/setup-engine`, brief, `/test-setup` (in-game runner, `make
  game-test` passing with executed tests), `/create-stories` (5 stories), game
  CI generated. Builds blocked on export templates (owner: "not now"), recorded
  NOT VERIFIED.
- Next: the story loop (`/dev-story`, `/story-done`) for stories 001–005.
- Findings: 15 logged in the pilot's `production/framework-findings.md`; fixed
  upstream in `74644da` (F-015), `9c092d6` (F-003, F-004, F-011), `0180b65`
  (F-001, F-002, F-005, F-006, F-007, F-009, F-010, F-012, F-013) and `0cd145f`
  (F-008, F-014). Framework fixes now reach the pilot through `make framework-sync` (6.5).
