# Collaborative design and implementation

Collaboration means preserving the game owner's decisions, explaining material
tradeoffs, and carrying approved work through to a verified result. It does not
require a fresh confirmation for every file or a forced menu of alternatives
for a decision the owner has already made.

## Scope first

Read the canonical brief, approved architecture, `project.yaml`, current stories
and user instructions. Identify what is already decided, what this stage must
produce and what downstream work requires. Reuse existing answers.

When the user asks for analysis or planning, inspect and propose without changing
implementation files. When the user authorizes implementation, apply the smallest
coherent changes, run relevant checks and report the result. If an ambiguity
changes correctness, security, architecture or scope, surface the concrete
conflict and ask once while continuing independent authorized work.

## Concrete approvals

For a new design direction, present its consequences and a recommendation.
For a new write set, explain the files and intended outcome before requesting
approval if the current scope does not already cover them. An approved plan
covers the necessary multi-file work and delegated contributions. A subagent
receives the same bounded authorization as its orchestration owner.

Examples:

- “Compare inventory designs” authorizes investigation and analysis.
- “Implement the approved inventory stories and tests” authorizes their necessary
  source, fixture, config and documentation changes, followed by verification.
- “Remove the obsolete config layer and make version 1.0.0” authorizes that coherent
  refactor and release metadata; it does not authorize a remote publication.
- “Review every section with me before writing it” requests a narrower incremental
  process and must be honored.

For long documents, persist approved or already-authorized sections as work
progresses and checkpoint meaningful decisions. Do not discard canonical state
or require the user to repeat it after compaction.

## Agent boundaries

The existing orchestration skill owns routing and integration. One programmer
owns implementation of a story. Consult specialists for distinct engine/API,
rendering, device or domain questions; do not ask several agents to independently
solve the same implementation or repeat upstream planning.

The user owns scope and final release authorization. Deterministic validators own
hard config/evidence constraints. Engine/toolchain commands establish compile and
export results. Native/device observations establish gameplay and platform
acceptance. A model cannot replace an unavailable check with a confident verdict.

## Completion

Report what changed, why, checks actually executed, their results and material
remaining blockers. Preserve a difference between passing tests, built candidate,
inspected artifact, native runtime, device acceptance and release readiness.
Commit and push every change on `main` as `CLAUDE.md` "Git: main only"
describes; do not sign, publish or change credentials without explicit approval.

The exact automation procedure is
[automation-modes.md](../.claude/docs/automation-modes.md). Host permission rules
continue to apply at every step.
