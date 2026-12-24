# ThreeNative Animation — Quick Reference

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

```ts
import { SkeletalMesh3D } from "@threenative/core";
const guard = new SkeletalMesh3D({
  source: model.scene, clips: model.animations,
  requiredClips: ["idle", "walk"], size: { metres: 1.8, axis: "height" },
});
ctx.add(guard.root);
guard.play("idle");
guard.update(dt); // Each step
```

- Create one `SkeletalMesh3D` for each character. It clones the skeleton.
- `requiredClips` throws at load when a clip is missing.
- `play(name, { fade, mode: "once" })` plays an action once and holds the last frame.
- Stride sync matches walk speed to ground speed. If game code moves a parent object,
  pass it as `strideRoot`.
- `AnimationComposer` layers clips. `BlendSpace1D` and `BlendSpace2D` give the weights.
- `attachToBone(character, "RightHand", item)` holds an item.
- Tween plain numbers with `ctx.tween(target, { x: 1 }, seconds)`.

Source: [animation guide](https://github.com/ThreeNativeHQ/threenative-engine/blob/main/docs/guides/animation.md)
