# ThreeNative Input — Quick Reference

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

Declare actions in `defineGame({ input })` and read them from `ctx.input`.

```ts
input: {
  move: { up: ["KeyW"], down: ["KeyS"], left: ["KeyA"], right: ["KeyD"] },
  jump: { keys: ["Space"], buttons: [0] },
  fire: { mouseButtons: [0] },
  look: { pointerRelative: true },
  zoom: { scroll: true, pinch: true },
}
```

| Read | Meaning |
|---|---|
| `pressed(name)` | Held |
| `justPressed(name)`, `justReleased(name)` | Edge, once |
| `vector(name)` | Direction or relative pointer. `move.y` is **up-positive**; convert to world Z with one `-move.y`. |
| `axis(name)` | Wheel, pinch or gamepad axis |

- `buttons` means **gamepad** buttons. Mouse buttons are `mouseButtons`.
- `pointer: true` means any pointer or touch is down.
- A `move` action on WASD and the arrow keys exists by default. Declare your own to replace it.
- Rebind with `ctx.input.setBinding(action, binding)`. An undeclared action throws.
- Pick objects with `ctx.raycast()` or `ctx.pointer.on(object, "tapped", callback)`.

Source: [input guide](https://github.com/ThreeNativeHQ/threenative-engine/blob/main/docs/guides/input.md)
