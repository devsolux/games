# ThreeNative State and UI — Quick Reference

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

Gameplay owns state. The UI reads a published copy and sends intents back.

```ts
ctx.state.set((state) => ({ score: state.score + 1 }));
game.ui.onIntent((intent) => { if (intent === "pause") game.pause(); });
```

| `ui.renderer` | Result |
|---|---|
| `"native"` (this project) | HUD drawn in the scene through `ctx.canvasLayer`. No `src/ui/`. |
| `"web"` | React DOM in `src/ui/` with `@threenative/ui` |

- State reaches the UI once per drawn frame. Do not poll.
- With the web UI, mark interactive elements `data-tn-interactive`, and handle
  `undefined` from `useUiState` before the first update.
- The status line in `index.html` is page chrome for startup and launch errors. It is
  not a HUD system.
- To switch to `"web"`, install `@threenative/ui`, `react` and `react-dom` with exact
  versions, and record the decision.

Source: [state and UI guide](https://github.com/ThreeNativeHQ/threenative-engine/blob/main/docs/guides/ui-state.md)
