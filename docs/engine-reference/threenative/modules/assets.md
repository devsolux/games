# ThreeNative Assets — Quick Reference

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

Put source files in `assets/`. The Vite plugin compiles them into
`.threenative/public` and writes `assets.manifest.json`. Do not edit or commit that
output.

```ts
this.model = await ctx.assets.model<Model>("art/beacon.glb"); // In Scene.load
ctx.add(this.model.scene);                                    // In Scene.enter
```

| Call | Returns |
|---|---|
| `ctx.assets.model<T>(path)` | A parsed, cached GLB |
| `ctx.assets.texture(path, options?)` | A texture |
| `ctx.assets.audio(path)` | An audio buffer |
| `ctx.assets.resolve(path)` | URLs to try, for another loader |
| `ctx.assets.release(kind, path)` | Drops one cached asset |

- Paths are source names relative to `assets/`. Compiled names are hashed.
- The same path returns the same object. For animated copies use `SkeletalMesh3D`.
- `loadAll` loads a list and keeps its order.
- `assets.models: "none"` in this project's config ships GLB files as authored.
  Remove it to compress geometry and textures, then compare the result in the game.
- `.fbx`, `.blend`, `.obj` and `.dae` need Blender 4.2 or newer at build time.

Reviewed Gamestudio assets go to `assets/art/generated/`. See
`docs/ASSET_PIPELINE.md`.

Source: [assets guide](https://github.com/ThreeNativeHQ/threenative-engine/blob/main/docs/guides/assets.md)
