# Code Root Resolution

Use this procedure whenever a skill reads, scans, counts or writes game source.
`tools/games/config.py` implements it; hooks call `resolve_code_root()` through
`.claude/hooks/yaml-helper.sh`.

| Committed `engine.name` | Code root | Engine convention |
|---|---|---|
| `Godot` | `src/` | Game code under the project resource root |
| `ThreeNative` | `src/` | TypeScript bundled by Vite from `src/main.ts` and `src/game.ts` |
| `Unity` | `Assets/` | Scripts under `Assets/`, packages under `Packages/` |
| `Unreal` | `Source/` | Native game code under `Source/<Module>/`; assets under `Content/` |

## Resolution order

1. Read validated `engine.name` from `project.yaml`. Engine facts cannot be
   overridden in `project.local.yaml`.
2. If no engine has been selected, inspect the actual directory listing. Exactly
   one of `src`, `Assets`, or `Source` provides a detected root. Compare names
   exactly: Godot's lowercase `assets` is not Unity's `Assets`, including on a
   case-insensitive filesystem.
3. Otherwise the root is unresolved. Invalid configuration is an error, not a
   reason to guess a source directory.

`src/` is the Godot and ThreeNative convention. A configured Unity or Unreal game keeps its
engine-specific paths; the framework does not relocate it to `src/`.

## Unresolved behavior

For a scan, report `NOT ASSESSED — code root unresolved` and name the check that
could not run. Never turn an unexecuted scan into zero findings.

For a write, stop and establish the engine/project structure first. Place Unity
source under `Assets/Scripts/<System>/` and Unreal source under
`Source/<Module>/<System>/`, following that game's existing conventions.
Resolving an agent role does not independently authorize guessing the code root.
