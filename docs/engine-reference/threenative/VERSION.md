# ThreeNative — Version Reference

| Field | Value |
|-------|-------|
| **Engine Version** | ThreeNative 0.3.43 |
| **Installed at pin time** | Not recorded here. `python tools/games_cli.py doctor --game --target web` reads the installed packages. A game's own probe belongs in its `production/engine-setup.md`. |
| **Release Date** | NOT SOURCEABLE — the engine changelog has no entry for each 0.3.x release |
| **Project Pinned** | 2026-12-24 |
| **Last Docs Verified** | 2026-12-24 |
| **LLM Knowledge Cutoff** | May 2025 |
| **Risk Level** | HIGH — a 0.x engine that postdates the cutoff; read the installed types before you use an API |

## Pinned packages

The packages are published as one cohort with different patch numbers. These were
the newest versions on npm on 2026-12-24. `package.json` pins them exactly and
`tools/games/threenative.py` rejects a range or a lockfile mismatch.

| Package | Version | Role |
|---|---|---|
| `@threenative/core` | 0.3.43 | Game loop, scenes, input, assets, look, audio, VFX. Must equal `engine.version`. |
| `@threenative/runtime-native` | 0.3.44 | The C++ engine compiled to Wasm (`web` and `web-threads`) |
| `@threenative/assets` | 0.3.45 | Build-time asset compiler |
| `@threenative/playtest` | 0.3.43 | Browser playtest runner |
| `create-threenative` | 0.2.48 | CLI and Vite plugin |
| `@threenative/physics` | 0.3.43 | Not installed. Add it, pinned, when a game needs physics. |

Repository tip `b64cfa4f` (2026-12-23) prepares the 0.3.44 cohort. It was not on
npm on 2026-12-24, so nothing here depends on it.

## Only ThreeNative

This project runs the C++/Wasm engine and nothing else.

- `threenative.config.ts` sets `engine: "threenative"` and `renderer.webglFallback: false`.
- `tools/threenative/require-native.mjs` removes the Three.js fallback that
  create-threenative generates, refuses `three` imports in `src/`, and fails a
  build that contains an upstream module outside a short reviewed list.
- A device without WebGPU gets a clear message. It never gets another renderer.

The `three` package is still installed because the ThreeNative packages depend on
it. The bundle keeps only small parts of it that ThreeNative itself is built from:
math types, request tracking, codec decoders, noise and a sky mesh.
`@types/three` is a development dependency because the core type declarations use
those types. It adds no code.

## Upgrade

1. Read the new package versions with `npm view <package> version`, then the
   [changelog](https://github.com/ThreeNativeHQ/threenative-engine/blob/main/CHANGELOG.md).
2. Pin the versions in `package.json`, run `npm install --ignore-scripts`, and set
   `engine.version` to the core version.
3. Run `make game-test`. If a binding changed, `requireNative` stops with
   "Unrecognized ThreeNative engine binding". Review the new code before you edit
   the plugin.
4. Run `make game-build TARGET=web`, `npm run playtest` and `make game-ci`.
5. Update this file, `breaking-changes.md` and the module notes.

`--ignore-scripts` is deliberate. The core postinstall patches upstream Three.js
renderer files, which this project never ships, and writes MCP configuration for
several editors, which is the owner's choice.

## Verified sources

- Repository and guides, read at `b64cfa4f`: https://github.com/ThreeNativeHQ/threenative-engine
  (`docs/guides/`, `docs/architecture/CHARTER.md`, `docs/architecture/NATIVE-ENGINE-DECISION.md`)
- Installed 0.3.43 types and `node_modules/@threenative/core/capabilities.json`.
  Where a guide and the installed types differ, the installed types win.
