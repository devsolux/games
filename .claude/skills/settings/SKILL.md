---
name: settings
description: "View validated effective project settings with provenance, or change project-wide config and whitelisted personal overrides."
argument-hint: "[key | key=value | --local key=value]"
user-invocable: true
allowed-tools: Read, Glob, Grep, Write, Edit, Bash, AskUserQuestion
model: sonnet
---

# /settings — view or change project config

`project.yaml` holds approved project facts. `project.local.yaml` holds permitted
personal overrides. The strict parser, schema, defaults and override whitelist
live in `tools/games/config.py`; this skill consumes that deterministic result.

Reuse existing authorization for the requested setting/change scope. For a new
material configuration decision, show the concrete change and ask once:
“May I write this change to [file]?” Apply `.claude/docs/automation-modes.md` and
host permissions. An automation setting never grants permission to edit a file,
change credentials, publish, or advance a release gate by itself.

## Phase 0: Parse the Request

| Form | Action |
|---|---|
| `/settings` | View all effective settings |
| `/settings <key>` | View a dotted setting or block |
| `/settings <key>=<value>` | Change committed configuration |
| `/settings --local <key>=<value>` | Change a whitelisted personal override |

Split the assignment on its **first** `=` so command arguments containing `=`
remain intact. Reject an empty key/value or an unrecognized argument form before
any write. `[]` is a valid explicit empty list where the schema permits one;
an empty operand or null placeholder is not an instruction to invent a default.

## Phase 1: Read Validated Configuration

Load the helper in the same Bash invocation as each call, from the project root:

```bash
(cd "${CLAUDE_SKILL_DIR}/../../.." && source .claude/hooks/yaml-helper.sh && inspect_config)
```

`inspect_config` emits typed JSON rows with `path`, `value`, `source`,
`project_value`, `local_value`, and `locally_overridable`. It includes rigor and
all six derived process knobs even when no file explicitly stores them. Lists,
booleans, empty lists and host-specific command maps retain their actual types.
Do not re-parse YAML or reconstruct precedence with prose.

Every **nonzero** validation/helper result is an error. If configuration is
missing, malformed, unsupported, or contains a locked local override, show the
specific error and its file/key. For a view, stop without inventing effective
values. For an explicitly requested repair, prepare a corrected candidate that
passes validation before proposing the write. Missing Python/PyYAML means
`NOT ASSESSED — configuration runtime unavailable`; direct the user to
`make install` and do not pretend the default mode was resolved.

### Reserved settings

Read `.claude/docs/effects-map.md` headings followed by `> ### RESERVED` to
identify settings stored for future use. Split headings naming two keys joined
by “and”. Do not classify an ordinary prose mention of “reserved” as a banner.
Mark such values in **all** views and write previews:

> RESERVED — stored and validated, but no active consumer implements this behavior.

A known reserved setting may be stored when requested; unknown schema keys are
rejected. Do not invent an enforcement mechanism to justify a setting.

## Phase 2: View

Views are read-only. For view-all, render `inspect_config` rows grouped by dotted
path, retaining their source. For a single key, select that row. For a block,
show its matching descendant rows. When a supported key has no value, say
“unset”; consult its effects-map section for behavior, not a guessed default.
An unknown key is unsupported, not a successful query of a future feature.

| Source | Display |
|---|---|
| `project.local.yaml` | Personal override; show the committed value it shadows |
| `project.yaml` | Committed explicit value |
| `rigor:<level>` | Derived from that rigor level |
| `default` | Documented default |
| `unset` | No configured value |

“Locked” means a project-wide setting cannot be overridden **locally**. It may
still be changed in `project.yaml` through an approved decision. A derived value
can be overridden explicitly without changing its siblings. Mark reserved keys
before displaying them and keep the legend visible in view-all as well.

CI reads only committed config. A local QA/review preference cannot change CI's
engine, target matrix, build profile, commands or mandatory delivery gates.

## Phase 3: Prepare a Change

1. Read the current file and the effects-map section for the key. Preserve all
   unrelated settings, comments and the other developer's changes.
2. For `--local`, call `is_locally_overridable <key>` before preparing a write.
   A locked key is rejected with the explanation that the decision belongs in
   committed config. Never write a local engine/platform/build value and then
   report that it was ignored.
3. Validate the supplied type/value using the shared schema, not an enum-only
   assumption. `validate_enum_value <key> <value>` is an early check; **any
   nonzero exit rejects the candidate**. The full candidate check below is
   authoritative, including nested profiles and cross-field constraints.
4. Prepare the exact updated YAML in `.scratch/settings-preview/project.yaml`
   or `.scratch/settings-preview/project.local.yaml`. Retain the destination
   basename so `validate_yaml_enum <candidate-path>` applies the correct schema.
   For a local change, the committed base must already exist and validate.
5. Run `validate_yaml_enum <candidate-path>`. Reject duplicates, nulls, invalid
   shapes, unsupported schema, unknown keys and invalid target relationships.
   Do not weaken validation, rewrite unrelated preferences or create duplicate
   top-level blocks to make the proposed setting fit.
6. Show the destination, old value, proposed typed value and its effect. Show
   any local override that would still shadow a committed write. Mark reserved
   settings. When a build profile or target set changes, state that new target
   readiness still requires `make game-validate` and executed build/device checks.
7. Use existing authorization when it covers this change. Otherwise ask for
   approval of this concrete change once. A dismissed prompt supplies no new
   authorization. Leave the destination unchanged if approval is required and
   absent.

An intentional repair may remove the invalid field the user asked to fix. A
request for one setting does not authorize silently repairing unrelated errors.
If another invalid field blocks candidate validation, explain the dependency and
obtain the missing scope decision before writing that additional change.

## Phase 4: Write and Verify

Use `Edit` for an existing file or `Write` for an authorized new local file.
Apply the previewed changeset, preserving unrelated content and preventing
ambiguous matches by including the parent block in an edit anchor. If the file
changed after preview, re-read it and rebuild the candidate rather than replacing
someone else's edits with the stale preview.

Validate the written file immediately, then call `inspect_config` again. Report
success only when the written value and effective provenance match the approved
change. A failed read-back is an error to resolve within the approved scope;
do not claim success because an Edit tool returned successfully.

For a rigor change, show what **all six** process knobs resolve to afterward,
including explicit overrides that continue to win. Do not persist the expansion.
For target/profile changes, run `make game-validate` when a full game config is
available and report unconfigured profiles as blockers; a schema-valid target
list does not demonstrate export, native launch or release readiness.

## Phase 5: Summary and Handoff

Report the changed key, destination, effective value, provenance and validation
result. Views summarize the requested settings without offering an unnecessary
write. Route engine/target scaffolding to `/setup-engine`, tests/CI to
`/test-setup`, and an ordinary preference change back to the user's current task.
Do not spawn a planner or add configuration mirrors.

## Usage

```text
/settings
/settings modes.rigor
/settings modes.rigor=standard
/settings --local modes.review_mode=solo
/settings --local modes.automation=guided
```

The dependency is pinned PyYAML installed by `make install`; no `yq` is required.
The authoritative constants are `LOCAL_KEYS`, `ENUMS`, `RIGOR`, `DEFAULTS` in
`tools/games/config.py`. Bash callers use `is_locally_overridable`,
`validate_enum_value`, `resolve_setting`, and `inspect_config` rather than copying
these lists into another parser or skill.
