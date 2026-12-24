# ThreeNative — Current Best Practices

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

## Look before you write

The engine ships 774 documented capabilities. Search them before you write a
system. This reads an installed file and needs no server or network:

```bash
jq -r --arg q "follow camera" '.entries[]
  | select(([.symbol, .summary] + .situations | join(" ")) | test($q; "i"))
  | "\(.symbol)  [\(.importPath)]  \(.summary)"' \
  node_modules/@threenative/core/capabilities.json
```

Each entry also has `signature`, `constraints` and `example`. The constraints are
binding. If there is no match, write the system in `src/` with plain TypeScript.

## Project layout

| Path | Owns |
|---|---|
| `src/game.ts` | `defineGame`: scenes, input, plugins. Portable, with no DOM access. |
| `src/main.ts` | The web page: startup, launch errors. The only place for DOM code. |
| `src/*.json` | Gameplay values. Code reads them; it does not hard-code them. |
| `src/*.ts` rules | Pure functions with no engine import, so `node --test` runs them. |
| `assets/` | Source models, images and audio. `.threenative/` holds compiled output. |
| `tests/unit/` | Node tests |
| `playtests/` | Scenarios for the built game in a real browser |

## Game code uses ThreeNative only

Import from `@threenative/*`. Do not import `three` in `src/`; the build refuses it.
Objects that the engine returns, such as `ctx.camera` or a loaded model, have the
familiar scene-graph members (`position`, `rotation`, `add`). Use those members
directly and copy vectors with `clone()`.

The rule is `refuseDirectImport` in `tools/threenative/require-native.mjs`. If a
game needs custom geometry or shader nodes that ThreeNative does not wrap, record
that as an architecture decision. Under this binding those imports also resolve to
the Wasm engine, so the owner can relax the rule without adding a second renderer.

## Scene lifecycle

```ts
import { defineGame, Scene, type ICtx } from "@threenative/core";

type State = { score: number };

class Play extends Scene<State> {
  static override readonly initialState = { score: 0 };

  override async load(ctx: ICtx<State>) {
    // Await what the first frame needs.
  }

  override enter(ctx: ICtx<State>) {
    // Build the scene, then return the fixed-step callback.
    return (frame: ICtx<State>, dt: number) => {};
  }
}

export default defineGame<State>({ scenes: { play: Play }, start: "play" });
```

- `dt` is a fixed step in seconds (1/60 by default). Multiply speeds by it.
- Follow a physics body in `ctx.afterPhysics`. Put visual-only work in `ctx.beforeRender`.
- Give the scene ownership of a release with `ctx.sceneResources?.own(label, dispose)`.
- `ctx.goto(name)` keeps state. `game.goto(name)` resets it.
- Write state with `ctx.state.set`. Keep it plain data.
- Do not allocate in the per-step callback.

## Make the game observable

Register objects that tests must see, with a small `debug()` view:

```ts
ctx.entities.add("player", { mesh: player, debug: () => ({ grounded: body.grounded }) });
```

`npm run playtest` runs `playtests/*.playtest.json` against `build/web/game`. See
`modules/playtesting.md`.

## Startup and errors

- Register `onLaunchFailure` before `game.start()` and show the message.
- Check `game.ctx.renderer.kind === "webgpu"` after start.
- Serve with `Cross-Origin-Opener-Policy: same-origin` and
  `Cross-Origin-Embedder-Policy: require-corp`. Without them the engine runs with no
  worker threads. The build adds a service worker for hosts that cannot send headers.

## Telemetry

Upstream sends engine fault reports by default. This project turns them off in both
`threenative.config.ts` and `defineGame`. Turning them on is a privacy decision for
the owner.
