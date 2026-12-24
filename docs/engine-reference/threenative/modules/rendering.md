# ThreeNative Rendering — Quick Reference

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

The C++ engine runs as WebAssembly and draws with WebGPU. This project has no
WebGL2 path.

## Renderer settings (`threenative.config.ts`)

| Field | Use |
|---|---|
| `engine: "threenative"` | Required here |
| `renderer.preferWebGPU: true` | Required here |
| `renderer.webglFallback: false` | Stops core from opening a WebGL2 renderer |
| `renderer.resolutionScale` | `"auto"`, or a number in (0, 1] to pin it |
| `display.maxFps` | Unset follows the display, up to 120 on web |

## Light and sky

`applyEnvironment` takes plain values, and an omitted key changes nothing:

```ts
import { applyEnvironment } from "@threenative/core";

const environment = applyEnvironment(ctx.scene, ctx.renderer, {
  background: look.background,
  fog: { color: look.fog, density: look.fogDensity },
  sun: { color: look.sun, intensity: 3, position: { x: 4, y: 8, z: 2 }, castShadow: true },
  hemisphere: { skyColor: look.sky, groundColor: look.ground, intensity: 1 },
  world: { camera: ctx.camera },
});
ctx.sceneResources?.own("environment", () => environment.dispose());
```

`world` builds the `WorldEnvironment` post chain: filmic tone curve, automatic
exposure, ambient occlusion, bloom, antialiasing. Pass `options` to change a stage.
With `world`, put exposure in its options, not in the top-level `exposure`.
`Daylight` is the outdoor rig with a physical sky. It has no default values.

## Many objects

| Need | Use |
|---|---|
| One model many times | `InstancedModel`, `InstancedBatch` |
| Scenery that never moves | `markStatic(root)`; call `invalidateStatic(object)` after a change |
| Grass, scattered props | `GrassField3D`, `ScatterField3D` |
| Particles | `@threenative/core/vfx` factories, or `GPUParticles3D` |
| Large terrain | `TerrainTiles`, `Heightfield`, `WorldCells` from `@threenative/core/world` |

The engine merges static meshes that share a material without a request. Set
`userData.batch = "off"` to keep a subtree out.

## Diagnostics

Read the `TN_*` console lines. `TN_FRAME_BUDGET` splits CPU and GPU time,
`TN_RENDER_CHAIN` names each post stage as applied or refused, and
`TN_SCENE_WARNING` names a costly scene.

Source: [rendering guide](https://github.com/ThreeNativeHQ/threenative-engine/blob/main/docs/guides/rendering.md)
