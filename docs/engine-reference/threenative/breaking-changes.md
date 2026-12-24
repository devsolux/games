# ThreeNative — Breaking Changes

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

The pin is the project's first, so nothing has been migrated yet. The upstream
changelog groups recent work under "Unreleased" and does not say which 0.3.x
release first contains a change. Check the installed types.

Source: [CHANGELOG.md](https://github.com/ThreeNativeHQ/threenative-engine/blob/main/CHANGELOG.md) at `b64cfa4f`.

## HIGH — changes how the project runs

| Change | What to do |
|---|---|
| The owned C++ engine is the default for web and desktop | Keep `engine: "threenative"` explicit. `engine: "threejs"` selects the other engine and is not allowed here. |
| A game needs `threenative.config.ts` and the `threenative()` Vite plugin | Without them the CLI stops with `TN_CONFIG_MISSING`. |
| Upstream falls back to Three.js when Wasm or WebGPU fails | Removed by `tools/threenative/require-native.mjs`. Review it with each CLI upgrade. |

## MEDIUM — API changes

| Change | What to do |
|---|---|
| Game state accepts any object type (`TState extends object`) | An interface without an index signature now compiles. |
| `IRendererLike` requires `shadowMap` | Add it to hand-written renderer stubs in tests. |
| `@threenative/procedural-vegetation` is now `@threenative/procedural-environment` | Install the new name. |
| `@threenative/procedural-animals` is retired | Use a GLB from the asset pipeline. |

## Next cohort (0.3.44, not on npm on 2026-12-24)

It moves the packages from Three.js r187 to r188
([#996](https://github.com/ThreeNativeHQ/threenative-engine/pull/996)). Upgrade every
package together, including `@types/three`, and expect the reviewed module list in
`require-native.mjs` to need another look.
