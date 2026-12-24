# /dev-story — Phase 3: Route to the Right Programmer

> Part of `/dev-story`. Apply the context and approvals already resolved.

## Phase 3: Route to the Right Programmer

Choose **one implementation owner** from the story's Layer, Type and system:

| Story context | Primary agent |
|---|---|
| Foundation layer | `engine-programmer` |
| UI | `ui-programmer` |
| Visual/Feel or gameplay mechanics | `gameplay-programmer` |
| AI behavior or pathfinding | `ai-programmer` |
| Networking or replication | `network-programmer` |
| Config/Data only | No programmer agent; edit the scoped data directly |

The owner consumes the approved requirements and ADR guidance from Phase 2.
It owns implementation and tests together; do not commission two competing
implementations of the same story.

### Engine expertise for a distinct question

Read the canonical `specialists` block in `project.yaml`, including
`specialists.code`, `.shader`, `.ui` and `.additional`. Read
`engine.language` and optional `engine.secondary_languages`; a GDScript project
with C# code needs the configured C# expertise when the changed code is C#.
Do not guess the language from `engine.name`.

Resolve the relevant configured specialist; `null`, empty and missing are
unset, never agent names. If no specialist is configured, derive the generic
agent from the configured engine: Godot → `godot-specialist`, Unity →
`unity-specialist`, Unreal → `unreal-specialist`, ThreeNative →
`engine-programmer`. If the engine is unset, report
BLOCKED and route to `/setup-engine`; do not read a Markdown config mirror.

Spawn a specialist only for a named responsibility the primary cannot already
resolve from supplied guidance: for example an unverified version-specific
API, shader compilation issue, mobile export limitation, or engine integration
boundary. Pass that question, affected file paths, the pinned engine reference
and the primary's proposed interface. Default to read-only findings or a
disjoint file scope. If the primary is already that specialist, do not spawn it
again. Reuse a current sourced answer instead of asking another agent to repeat
the same reasoning.

**Engine risk:** resolve the authoritative source first — the governing ADR's
Engine Compatibility when one exists; otherwise this game's own assessment, the
`API knowledge risk` rows of `production/engine-setup.md` for the areas the story
touches (written by `/setup-engine` §6). Only when no game assessment exists is
the version-wide rating in `docs/engine-reference/<engine>/VERSION.md` the
source, and then it is a labeled fallback. Compare the story's Risk with it:

- Absent or NOT ASSESSED Risk, or a touched area the record does not cover:
  unknown counts as HIGH.
- The story's Risk is lower than its source now rates it (the record or ADR
  changed, or the story under-copied it): the higher rating wins.
- A Risk taken from the game assessment is not raised to the version-wide
  `VERSION.md` rating: a game-assessed MEDIUM stays MEDIUM. A story still
  carrying the version-wide fallback while a game assessment now exists is
  re-read from the record, and the change is named in the summary.

Record the risk used and its source in the routing decision. HIGH requires a
bounded engine compatibility review of the actual unresolved assumption before
implementation proceeds. It does not
authorize a second full implementation. Missing authoritative API information
is `NOT SOURCEABLE` and a blocker on the affected work, not permission to invent
an API.

Record the routing decision in the summary: primary owner; specialist question
and result, or `Specialist not spawned — existing guidance covers the change`.
Config/Data stories still run the baseline verification and observe any changed
player surface; skipping agent spawning never means skipping verification.
