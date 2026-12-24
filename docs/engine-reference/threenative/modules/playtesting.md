# ThreeNative Playtesting — Quick Reference

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

`npm run playtest` serves `build/web/game`, opens a Chromium window with WebGPU, runs
each `playtests/*.playtest.json`, and writes reports and screenshots to
`build/playtest/`. Build first with `make game-build TARGET=web`. If Chromium is
missing, run `npx playwright install chromium`.

A run needs a GPU and a display. CI has neither, so `make game-test` does not include
it. Copy screenshots that support a story to `production/qa/evidence/`.

| Command | Use |
|---|---|
| `npx threenative-playtest validate playtests/*.json` | Check scenario files. No browser. |
| `npx threenative-playtest probe --url <url>` | Print live entities, state and bindings |
| `npx threenative-playtest doctor --text` | Check this machine |

- Ticks are fixed steps: `waitTicks: 60` is one second of game time.
- Component assertions read the values that `debug()` returns on a registered entity.
- Resource `state` holds the game state.
- Assert a change **and** a hold. `playtests/pause.playtest.json` shows both.
- A missing entity, component or screenshot fails the run.

Exit codes: 0 passed, 1 assertion failed, 2 did not reach the assertions.

Source: `node_modules/@threenative/playtest/docs/reference.md`
