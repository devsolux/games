# Contributing

This repository is a game-development studio template. Keep the 49-agent
architecture, existing workflow ownership and engine-specific source roots.
Changes should fill a demonstrated responsibility without adding another
planner, service, engine abstraction or dependency by default.

## Working rules

Read `AGENTS.md`, `CLAUDE.md`, relevant `.claude/docs/` contracts and existing
implementation/specifications. Preserve user changes. Explicit approved scope
applies to its necessary multi-file edits; host permissions still govern tool
execution. Commit and push every change on `main` as `CLAUDE.md` "Git: main
only" describes; do not sign or publish without explicit authorization.

`project.yaml` is the committed authority. The shared config implementation owns
parsing and deterministic resolution; skills consume its result. Engine files
own compilation/export behavior, and native/device evidence owns platform claims.
Never hide a missing check behind a passing default or weaken a test to pass.

## Required checks

```bash
make install
make check
make build
```

Add executable tests for meaningful behavior and failure boundaries. When a new
gate is added, include a failing fixture that demonstrates rejection. Document
which checks ran, and distinguish fixture tests from real engine/device runs.

For skill changes, preserve the required frontmatter and on-demand reference
structure, update the behavioral specification and catalog, and run the relevant
`/skill-test` review in a Claude Code session when available. Deterministic lint
checks structure; it does not claim semantic reasoning was exercised.

For game build changes, inspect exact engine/version APIs and run the applicable
real exports in provisioned environments. Keep one authoritative game workflow;
preserve security boundaries and never pass signing secrets into PR builds.

## Style and compatibility

Use English for code and repository documentation. Keep Python compatible with
3.10+, rely on the declared PyYAML dependency, and preserve the public Bash helper
entry points used by skill preprocessing. Hooks must work with Bash on Linux,
macOS and Windows Git Bash, including Bash 3.2 syntax where applicable.

Optional hook diagnostics may report unavailable tooling without breaking an
unrelated task. Required build/config/evidence checks must return nonzero when
they cannot establish their result. `NOT ASSESSED` is a required state for
semantic gates, distinct from both a confirmed failure and a pass.

Use Conventional Commit descriptions if the user authorizes a commit. A review
summary should state the concrete problem, changed behavior, checks actually
executed and any unverified platform/toolchain boundaries.
