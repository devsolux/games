# ThreeNative Physics and Navigation — Quick Reference

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

`@threenative/physics` is not installed. Add it only for a game that needs it:

```bash
npm install --save-exact --ignore-scripts @threenative/physics@0.3.43
```

```ts
import { rapier, type IPhysicsContext } from "@threenative/physics";
defineGame<State, IPhysicsContext>({ plugins: [rapier(), playtest()], /* … */ });
```

| Class | Use |
|---|---|
| `RigidBody3D` | `"dynamic"` (default), `"fixed"`, `"kinematic"` |
| `CharacterBody3D` | Set `velocity`, call `moveAndSlide(dt)`, read `grounded` |
| `Area3D` | Triggers: `area.on("bodyEntered", callback)` returns an unsubscribe function |
| `CollisionShape3D` | `box`, `sphere`, `capsule`, `fromMesh` |
| `VehicleBody3D`, `Joint3D`, `Buoyancy3D` | Vehicles, joints, floating bodies |

- Create bodies in `enter` or later. `ctx.physics` does not exist in `load`
  (`TN_PHYSICS_NOT_READY`).
- `buildStaticColliders(ctx, level)` turns level meshes into fixed bodies.
- Dispose bodies when the scene exits.
- Avoid `.raw`. It is not portable.

Navigation is `@threenative/physics/navigation`. Add `recast()` **after** `rapier()`,
bake a `NavigationRegion3D`, then create `NavigationAgent3D`. It works on the web only.

Source: [physics guide](https://github.com/ThreeNativeHQ/threenative-engine/blob/main/docs/guides/physics.md)
