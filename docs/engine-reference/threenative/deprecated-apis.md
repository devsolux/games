# ThreeNative — Replacements for Three.js Habits

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

Model knowledge of Three.js is the main risk on this engine. If generated code
uses the left column, replace it with the right one. "Refused" means that the
build or the config check fails.

| Do not write | Use instead | Enforced |
|---|---|---|
| `import … from "three"`, `three/webgpu`, `three/tsl`, `three/addons/*` in `src/` | `@threenative/core` and its subpaths, `@threenative/physics` | Refused |
| `three` or `threenative` in `package.json` | The pinned packages in `VERSION.md` | Refused |
| `new WebGLRenderer()`, `new WebGPURenderer()` | `defineGame({ renderer })`; read `ctx.renderer` | Refused with the import |
| `requestAnimationFrame` or a `Clock` loop | The callback returned from `enter`, or `update(ctx, dt)` | Review |
| Your own time accumulator | `step` and `maxSteps` in `defineGame` | Review |
| `new GLTFLoader()` | `ctx.assets.model("art/name.glb")` in `load` | Refused with the import |
| Hard-coded compiled asset names | The source name; `ctx.assets.resolve(path)` for other loaders | Review |
| `window.addEventListener("keydown", …)` | `defineGame({ input })` and `ctx.input` | Review |
| `new Raycaster()` | `ctx.raycast()` and `ctx.pointer.on()` | Refused with the import |
| `setTimeout` for gameplay | `ctx.after(seconds, callback)` | Review |
| `Math.random()` in rules | `ctx.random` with `defineGame({ seed })` | Review |
| `new DirectionalLight()`, `scene.fog = …` | `applyEnvironment(scene, renderer, config)` or `Daylight` | Refused with the import |
| `new Mesh(new BoxGeometry(), …)` for content | A GLB from `assets/` | Refused with the import |
| `EffectComposer`, addon post effects | `WorldEnvironment` | Refused with the import |
| `AnimationMixer` | `SkeletalMesh3D` or `AnimationComposer` | Refused with the import |
| `AudioListener`, `PositionalAudio` | `AudioBus` | Refused with the import |
| `rapier3d-compat` | `@threenative/physics` | Throws on this engine |
| `engine: "threejs"` | `engine: "threenative"` | Refused |

Type-only imports are erased before the check. Prefer types that ThreeNative
exports, such as `ICtx`, or derive one: `Parameters<Context["add"]>[0]`.
