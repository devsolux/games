# Configuration Resolution

`project.yaml` is the sole committed configuration for engine, targets, commands,
project identity and process modes. `project.local.yaml` contains only validated
personal overrides. `tools/games/config.py` owns parsing, schema, defaults and
precedence; `.claude/hooks/yaml-helper.sh` exposes that implementation to hooks
and existing skills.

## Skill bootstrap

Keep the existing narrowly scoped permission grant. In the skill body:

````markdown
!`bash "${CLAUDE_SKILL_DIR}/../../hooks/yaml-helper.sh" resolve_config --keys automation,workflow`
````

In that skill's frontmatter, use its actual directory name:

```yaml
allowed-tools: Read, Bash(bash "*/.claude/skills/<skill-name>/../../hooks/yaml-helper.sh" resolve_config *)
```

`CLAUDE_SKILL_DIR` anchors the helper to the skill even when Claude Code starts
in a subdirectory. Do not replace the command with `source ... && ...`, variable
default expansion, or a frontmatter `context:` script. The body command is the
existing bootstrap interface.

Use the resolved values and their provenance as-is. Pass a system name after
`--keys ...` when a skill needs a per-system workflow override.

## Precedence

| Order | Source | Scope |
|---|---|---|
| 1 | `project.local.yaml` | Only the personal keys below |
| 2 | `project.yaml` | Every committed explicit setting |
| 3 | `modes.rigor` expansion | Six process knobs in the following table |
| 4 | Documented default | Automation, rigor, performance enforcement and always-ask categories |

An explicit review flag, where a skill supports one, overrides its resolved
review mode for that invocation. A per-system workflow override replaces the
project workflow for that system only.

| Rigor | Workflow | Document density | QA level | Story granularity | Review mode | Team size |
|---|---|---|---|---|---|---|
| `minimal` | `minimal` | `terse` | `minimal` | `coarse` | `solo` | `individual` |
| `standard` | `standard` | `balanced` | `standard` | `balanced` | `lean` | `individual` |
| `full` | `full` | `thorough` | `full` | `fine` | `full` | `studio` |

The six expanded keys are `modes.workflow`, `docs.density`, `qa.level`,
`modes.story_granularity`, `modes.review_mode`, and `team.size`. Do not seed them
in the template or write them just because a user chooses rigor. An explicit
sub-knob remains useful when a user intentionally wants a different value.
Derived values are computed at read time and never written back to YAML.

Defaults are `modes.rigor: minimal`, `modes.automation: collaborative`,
`performance.enforce: warn`, and always-ask categories `scope_changes`,
`file_deletions`, `schema_changes`. These are stored once in `config.py`.
An absent key resolves to its default at read time, so an absent
`modes.automation` is a valid configured state, not an unsaved decision; `/start`
writes it only when the user chose a mode.
`testing.strict.*` stays unset when absent; each skill applies its documented
story-type policy. Critical smoke/build/core-correctness and runtime acceptance
for delivery cannot be waived by an optional process mode.

## Personal overrides

The exact whitelist is `LOCAL_KEYS` in `tools/games/config.py`:

- `modes.review_mode`, `modes.automation`, `modes.automation_always_ask`.
- `team.size`.
- `testing.strict.logic`, `.integration`, `.visual`, `.ui`, `.config`.
- `performance.enforce`.
- `features.session_state`, `features.token_budget_warn_at`.
- `assets.codeverse.python`, `assets.codeverse.checkout` — local executable and
  external checkout paths only, never the approved source pin or rights policy.

Only present leaves override the base; siblings remain unchanged. Empty lists
are explicit values, including an intentionally empty always-ask list. Optional
`schema_version` and `framework` metadata in the local file are validated but
never replace committed metadata. An out-of-scope local key is an error,
including an empty engine/platform/build block. It is never silently applied or
ignored in a developer session. Local config requires a committed base file.

**CI reads only `project.yaml`.** `load_project(root, ci=True)` never reads or
parses the local file, including an invalid one. Bash callers can select the
same boundary with `GAMES_CONFIG_CI=1`. Engine, platform, build and command facts
cannot be overridden locally.

## Strict schema and failure behavior

Run `make install` once to install the pinned Python dependency. The helper
selects `GAMES_PYTHON`, the checkout's virtual environment, then a Python 3.10+
interpreter with PyYAML. The shared loader safely parses YAML and rejects:

- Duplicate keys, aliases, merge keys, arbitrary constructors, malformed YAML,
  non-string mapping keys and multiple YAML documents.
- Unknown settings, unsupported `schema_version`, scalar/map/list mismatches,
  invalid enums and null placeholders. Leave unconfigured values absent.
- Unknown or duplicate target IDs, unselected build profiles, incorrect engine
  profile strategy and unsafe output paths.
- Boolean strings where a boolean is required. Use `true` and `false` for
  booleans; `features.session_state` deliberately uses the strings `on`/`off`.

UTF-8 BOM, Unicode, CRLF, quoted values and valid YAML indentation are supported.
ISO dates stay strings. Lists are parsed once, with correct quoted commas and
escaped quotes. Configuration is data; neither parsing nor validation executes
commands.

`validate_project`, `load_project`, explicit validation commands and builds fail
with a nonzero exit on invalid configuration. The **skill bootstrap** remains
renderable: it exits zero and prints `CONFIG ERROR` with the reason and an
instruction to stop configuration-dependent writes/builds. It never substitutes
permissive defaults for a broken file. A missing runtime also produces an error
block. If skill shell execution is disabled, read and validate the actual files
before relying on settings; do not manufacture a resolved config block.

## Programmatic API

| Function in `tools/games/config.py` | Contract |
|---|---|
| `load_config(path)` | Parse one nonempty YAML mapping; raise `ConfigError` on parse/input failure |
| `validate_project(data, require_game=False)` | Validate schema and cross-field constraints |
| `load_project(root, ci=False, require_game=False)` | Return explicit validated config with allowed local leaves merged |
| `get_path(data, path, default=None)` | Read a dotted mapping path |
| `resolve_setting(root, path, ci=False)` | Return `(value, provenance)`, applying rigor/defaults |
| `inspect_settings(root, ci=False)` | Return one typed settings view with effective, project and local values plus provenance and local-scope flags |
| `resolve_command(data, name, host=None)` | Select the scalar/host-specific run, test or smoke command |
| `resolve_code_root(root, ci=False)` | Resolve the committed engine's code root or exact directory evidence |

`require_game=True` requires an exact engine version, a selected primary target
and profiles for all selected targets. `make game-validate` additionally checks
actual engine project files and export/profile mappings. Toolchain and runtime
success require their own executed checks.

The Bash public functions delegate to this module. `get_yaml_key`, array reads
and child-key reads validate project/local files before returning values. They
may also parse other YAML mappings when explicitly given a different filename.
`resolve_config --keys ...` batches resolution in one Python process.
`inspect_config` emits the settings view as JSON, preserving booleans and empty
lists. `config_python` exposes the selected interpreter to shell consumers
without coupling them to private helper variables.

## Verification

`tests/framework/test_config.py` exercises rigor and override precedence,
whitelist parity, CI isolation, malformed/unsafe YAML, shape validation,
quoting/Unicode/CRLF, host commands, targets/artifact paths, code roots and Bash
bootstrap failure behavior. Run it through `make test` or:

```bash
python -m unittest discover -s tests/framework -p test_config.py -v
```

The Markdown Skill Testing Framework remains the behavior-review layer for
skills and agents. Its cases complement these executable tests.
