---
name: setup-engine
description: "Configure one engine, verify selected platform feasibility, scaffold the native project and arrange deterministic game CI."
argument-hint: "[engine] [exact-version] | refresh | upgrade [old-version] [new-version]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash, WebSearch, WebFetch, Agent, AskUserQuestion, Bash(bash "*/.claude/skills/setup-engine/../../hooks/yaml-helper.sh" resolve_config *)
model: sonnet
---

# Engine Setup

!`bash "${CLAUDE_SKILL_DIR}/../../hooks/yaml-helper.sh" resolve_config --keys workflow,automation`

`/setup-engine` owns engine/version/target feasibility and the native project
setup. The game owner approves the selected engine and target set. Reuse explicit
choices and existing session authorization; do not ask again for the same
engine, language, requirements or multi-file setup scope. If approval is missing,
show a concrete setup changeset and ask "May I write these engine settings and
project files?" once. An unresolved material choice still needs the owner's
answer regardless of automation mode.

`project.yaml` owns engine, routing, platform intent and build profiles. Native
engine files own compilable/exportable truth. `.claude/docs/technical-preferences.md`
is an on-demand policy document only, never a second settings store. All
49 existing agents remain available; no new agent or planner is introduced.

**Tier:** minimal consumes `design/game-brief.md`, standard/full consume
`design/gdd/game-concept.md`. A missing design is normal on the engine-first
path. When a source brief is supplied but not imported, read its requirements
for feasibility and carry them to `/import-game-brief`; do not repeat ideation
or create a second canonical document here. No rendered config block means use
`.claude/docs/config-resolution.md`, not an invented engine/target.

## 1. Parse the Request

- Engine plus exact version: verify the supplied choice; skip selection questions.
- Engine only: reuse an existing compatible approved pin, otherwise Section 3.
- No arguments: Section 2 collects only missing decision inputs.
- `refresh`: Section 10 updates sourced references without changing the pin.
- `upgrade`: Section 11 audits and updates the approved version change.

## 2. Resolve Engine and Platform Requirements

Read `references/2-guided-mode.md` and follow it. This feasibility step runs on
**every entry path**, including a fully specified engine/version; only the
questions already answered are skipped.

## 3. Verify the Exact Version and Host

Read `references/3-version.md`. Probe the actual executing host, not an assumed
local desktop. Keep selected version separate from detected version. An unknown
or mismatched binary never establishes platform readiness. The probe goes in the
game's setup record, `production/engine-setup.md`, not the framework-owned
engine reference.

## 4. Update the Engine Context

Read `references/4-claude-md-stack.md`. On Godot also read
`references/godot-language-config.md` once, using only the chosen-language
sections. Update the engine import and summary under the approved changeset.

## 5. Collect Project Preferences

Read `references/5-project-preferences.md`. Preserve actual input/performance
constraints and engine-specific conventions. Resolve policy choices only when
they affect this game; do not add speculative dependencies.

## 5.5. Write Canonical Configuration

Read `references/5.5-project-yaml.md`. Write `project.yaml` only; per-target build
profiles replace the removed scalar `commands.build`. Preserve rigor-derived
knobs and existing game settings.

## 6. Assess API Knowledge Risk

Read `references/6-knowledge-gap.md`. Unavailable evidence is NOT ASSESSED, never
an invented LOW rating. Persist this game's per-area assessment in
`production/engine-setup.md`; `/create-stories` reads it for story Risk.

## 7. Update Sourced Engine References

Read `references/7-reference-docs.md`. Preserve curated content, attach sources
and dates only for facts actually checked, and keep version pins consistent.

## 7.5. Scaffold and Verify the Actual Engine Project

Read `references/7.5-scaffold.md`. Preserve existing native projects; verify real
export profiles and build modules for each selected target. Immediately arrange
`/test-setup` for the canonical `.github/workflows/game-ci.yml`, before gameplay
implementation. Missing toolchains or native profiles stay explicit blockers.

## 8. Read Back and Check Readiness

Read `references/8-verify.md`. Validation observes actual committed/native
configuration and toolchains; it does not claim device or release readiness.

## 9. Check Existing Specialist Instructions

For the selected engine, confirm existing specialist agents read its VERSION.md,
verify uncertain APIs and respect approved architecture. Add missing version
awareness within authorized scope, after showing the change when required.
Do not rewrite all 49 agents or spawn one to repeat a decision already made.

## 10. Refresh

Read the approved engine/version from `project.yaml` and its reference file.
Fetch official version-specific docs for relevant changes. Update only sourced
findings and verification dates actually checked. Do not silently upgrade the
engine, export templates, platform matrix or dependency versions.

## 11. Upgrade

Read `references/11-upgrade.md`. An engine change invalidates previous build and
runtime evidence until repeated against the new version. Re-check native
profiles, test runner compatibility and generated game CI after the upgrade.

## 12. Output Summary

Read `references/12-output-summary.md`. Separate configured files, executed
checks, host capability, per-target blockers and the next existing skill, and
write the game-owned setup record `production/engine-setup.md`.

## Guardrails

- Verify exact engine versions and version-specific platform support using
  official sources; do not guess from training knowledge.
- Never downgrade existing settings or overwrite projects to make validation pass.
- `platform.targets` describes approved intent; `build.targets` plus native
  profiles and executed evidence establish what can actually be built.
- `project.local.yaml` cannot alter engine, build or target truth used by CI.
- A plan, project file or generated workflow is not a passed build or device test.
- No signing credentials, deployment or publication during setup.
- GDScript-only projects keep `engine.language: GDScript`; native extensions do
  not imply a second primary language. Mixed projects explicitly record
  `engine.secondary_languages` and their existing specialist routing.
