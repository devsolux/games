# Coding Standards

- All game code must include doc comments on public APIs
- Architecture decisions are recorded as ADRs in `docs/architecture/`. **How many is
  set by `modes.workflow`** — all ADRs at `full`, *critical* ADRs only at `standard`,
  and none required at `minimal`, where the decision log and `design/game-brief.md`
  carry the rationale instead. See `.claude/docs/workflow-modes.md`.
- Gameplay values must be data-driven (external config), never hardcoded
- All public methods must be unit-testable (dependency injection over singletons)
- Commits must reference the relevant design document or task ID
- **Commit messages**: Use Conventional Commits format — `feat:`, `fix:`, `chore:`, `docs:`, `test:`, `refactor:`. Reference the story or task ID in the body (e.g., `Story: EPIC-001-S02`).
- **Verification-driven development**: Write tests first when adding gameplay systems.
  For UI changes, verify with screenshots. Compare expected output to actual output
  before marking work complete. Every implementation should have a way to prove it works.
- **A parse check is not a run.** Every story that changes something
  player-observable is launched and observed before it closes, and the
  observation is a retained screenshot in `production/qa/evidence/`. Procedure
  per engine: `.claude/docs/run-and-observe.md`. The minimum tests, build health
  and runtime evidence in `.claude/docs/verification-evidence.md` apply at every
  `qa.level`.

# Design Document Standards

- All design docs use Markdown
- Each mechanic has a dedicated document in `design/gdd/`
- **How many of the 8 sections are required depends on `modes.workflow`** —
  all 8 at `full`, 5 (+ Formulas when the system defines numeric rules — rates,
  curves, thresholds, costs; the system's `Category` is a hint, not the test) at
  `standard`, and no
  GDD at all at `minimal`, where `design/game-brief.md` is the design record.
  See `.claude/docs/workflow-modes.md`. The 8 sections:
  1. **Overview** -- one-paragraph summary
  2. **Player Fantasy** -- intended feeling and experience
  3. **Detailed Rules** -- unambiguous mechanics
  4. **Formulas** -- all math defined with variables
  5. **Edge Cases** -- unusual situations handled
  6. **Dependencies** -- other systems listed
  7. **Tuning Knobs** -- configurable values identified
  8. **Acceptance Criteria** -- testable success conditions
- Balance values must link to their source formula or rationale

# Testing Standards

## Test Evidence by Story Type

All stories must have appropriate test evidence before they can be marked Done:

| Story Type | Required Evidence | Location | Default Gate Level |
|---|---|---|---|
| **Logic** (formulas, AI, state machines) | Executed deterministic unit tests — must pass | Engine unit-test root + `build/evidence/` | BLOCKING |
| **Integration** (multi-system) | Executed integration tests; recorded playthrough for behavior tests cannot establish | Engine integration-test root + `build/evidence/` | BLOCKING |
| **Visual/Feel** (animation, VFX, feel) | Retained screenshot + lead sign-off | `production/qa/evidence/` | BLOCKING |
| **UI** (menus, HUD, screens) | Retained screenshot of each screen touched | `production/qa/evidence/` | BLOCKING |
| **Config/Data** (balance tuning) | Executed smoke and existing core suite; observe affected surfaces | `build/evidence/` + `production/qa/evidence/` | BLOCKING |

The baseline in this table is required at every rigor and QA level.
`testing.strict.logic`, `.integration`, `.visual`, `.ui` and `.config` control
additional checks only: `false` makes those extras advisory. It never waives
executed core tests, smoke/build health, required acceptance criteria or runtime
observation. Use engine-native test roots from
`.claude/docs/code-root-resolution.md`; `tests/` is not a universal game root.

> **Why Visual and UI block.** "Retained" is load-bearing — the screenshot must
> still be on disk in `production/qa/evidence/` when the story is closed. One
> that was captured and discarded is an assertion, not evidence. These two rows
> block because for a game the way it looks *is* the product: an advisory visual
> gate gets deferred in favour of whatever does block, and the result is a
> well-tested game that looks wrong.

The evidence contract defines freshness, executed test counts, artifact hashes
and separate platform statuses. A test file's presence is not a passing run.
`/dev-story` produces the evidence; `/story-done` verifies and reuses it when
current, and executes the configured command when it is missing or stale.

## Automated Test Rules

- **Naming**: per engine — `.claude/rules/test-standards.md`
- **Determinism**: Control randomness with explicit fixed seeds and inject time;
  do not depend on wall-clock timing or uncontrolled random state
- **Isolation**: Each test sets up and tears down its own state; tests must not depend on execution order
- **No hardcoded data**: Test fixtures use constant files or factory functions, not inline magic numbers
  (exception: boundary value tests where the exact number IS the point)
- **Independence**: Unit tests do not call external APIs, databases, or file I/O — use dependency injection

## Checks Requiring Observation

- Visual fidelity (shader output, VFX appearance, animation curves)
- "Feel" qualities (input responsiveness, perceived weight, timing)
- Platform-specific rendering (test on target hardware, not headlessly)
- Full player experience (automation can exercise a loop; human playtesting
  establishes usability and feel)

## CI/CD Rules

- Configured game CI runs its automated tests on pushes to main and pull requests.
  The Gamestudio framework workflow runs on manual dispatch.
- No merge if tests fail — tests are a blocking gate in CI
- Never disable or skip failing tests to make CI pass — fix the underlying issue
- `/test-setup` owns one authoritative game CI workflow. It invokes the same
  `tools/games_cli.py game-test` and `game-build --target <target>` commands used
  locally, with `--ci` to exclude local overrides.
- Build only approved `platform.targets` with their configured export profiles.
  Retain logs and artifacts; separately verify native launch and device behavior.
- PR jobs produce unsigned candidates. Signing and distribution require separate
  authorized, protected release steps; neither runs an AI agent in CI.
