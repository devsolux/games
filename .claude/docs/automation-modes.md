# Automation modes and approved scope

This is the shared procedure for questions, file writes and delegated work.
Skills should consume resolved configuration and refer here instead of creating
independent approval rules.

## Authority order

1. Host/system permission boundaries and tool capability limits.
2. Explicit user decisions and the scope already authorized in the session.
3. Canonical game requirements, architecture, configuration and story contracts.
4. Automation-mode defaults for decisions not already covered.

An instruction such as “implement this approved plan” authorizes its necessary
coherent multi-file implementation, checks and fixes. It is not a request to ask
again for every Write/Edit call. That scope also applies to delegated writers.
A reference file's sample Plan-mode prompt does not withdraw a later user's
explicit implementation request.

Mode defaults never grant access the host denied and never authorize an external
release action the user has not approved. Game scope, engine and target decisions
already made stay authoritative until explicitly reopened or new evidence reveals
a material conflict. Identify that conflict before changing the decision.

## Resolve once

Use the resolved `modes.automation` value (`project.local.yaml` whitelist →
`project.yaml` → `collaborative`). `resolve_config` reports the actual value and
source. `CONFIG ERROR` blocks configuration-dependent decisions until repaired.

## Three modes

| Mode | Behavior for uncovered decisions |
|---|---|
| `collaborative` | Present a concrete draft/summary and ask before a new scope or write set is authorized |
| `guided` | Ask about material scope/architecture/engine/target choices; explain and carry out routine in-scope implementation decisions |
| `autonomous` | Choose and log routine decisions within authorized scope; ask for configured always-ask categories that have not already been approved |

All three modes reuse existing authorization. Creating a necessary new file,
updating another section or routing to the next known implementation stage does
not itself require another approval. If the user requests section-by-section
review or read-only planning, honor that narrower instruction.

Major decisions materially affect correctness, security, scope, architecture,
engine/platform choice, public interfaces or difficult-to-reverse work. Routine
naming consistent with the repository, formatting, a derived summary, execution
of already-defined checks and local fixes within scope are implementation details.

## Always-ask categories

The default configured list is `scope_changes`, `file_deletions`, `schema_changes`.
Additional recognized categories are `architecture_decisions`, `version_bumps`
and `external_calls`. Read the resolved list; a recognized category is not active
unless configured. `is_always_ask_category` tests membership.

These categories require explicit authorization for the concrete action; they
**do not require asking twice** when that action is already included in the
user's request. “Remove the obsolete compatibility layer” covers the identified
obsolete files; it does not cover unrelated game assets. “Make this release
1.0.0” covers its coherent version/schema/docs work; it does not authorize a push,
signing operation or published release.

`/setup-engine`, `/gate-check`, `/hotfix` and `/day-one-patch` preserve explicit
material decision gates. They still reuse an existing approved engine, scope or
release-risk decision. A readiness verdict is not release authorization.

## Questions and missing answers

Ask only for information that materially affects the next decision. First do
all independent authorized work and present a reviewable proposal. A skipped or
empty answer to a required decision leaves that decision unresolved; explain the
specific blocker. An unanswered optional question does not revoke prior scope
or stop independent work. Never fabricate user approval.

Subagents return unresolved decisions to the orchestration owner, which asks once.
Do not have several agents independently request or choose the same architecture.

## Decision log

Autonomous mode records meaningful choices with the existing helper:

```bash
log_decision "<skill>" "<decision-point>" "<options>" "<chosen>" "<reason>" "<category>"
```

The append-only record is `production/session-logs/decision-log.md`; each entry
contains timestamp, skill, decision, options, chosen approach, reason and category.
Log choices that would otherwise need user consideration. Do not create a
separate log entry for every mechanical write implementing the same choice.

Adding factual registry entries is routine implementation; changing the registry
schema is a schema decision. Follow existing scope before interpreting categories.

## Procedure at a decision point

1. Check host permission and capability boundaries.
2. Determine whether the user already authorized this concrete decision/action.
3. If authorized, proceed and retain relevant evidence; no duplicate prompt.
4. Otherwise classify it and apply the resolved mode/always-ask rule.
5. If a required decision remains unanswered, name it and continue other authorized
   work. CI never asks questions: an unresolved prerequisite fails explicitly.
