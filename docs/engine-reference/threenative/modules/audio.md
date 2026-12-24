# ThreeNative Audio — Quick Reference

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

```ts
import { AudioBus } from "@threenative/core";
const effects = new AudioBus({ camera: ctx.camera, maxVoices: 24 });
effects.play(await ctx.assets.audio("audio/hit.ogg"), { cue: "player-hit", volume: 0.6 });
```

- Load buffers once in `load`. Call `play` on an event, not on each step.
- Browsers block audio until the first input. The bus queues sounds until then.
- `playAt(buffer, objectOrVector, options)` is positional. Tune `refDistance` to the
  world scale; the default is 1 m.
- Use one bus for each mix group. `setVolume`, `pause`, `resume` and `dispose` act on the bus.
- Use Ogg Vorbis or WAV. Native targets do not decode MP3.
- Give important sounds a `cue` so that a playtest can count them.

Source: [audio guide](https://github.com/ThreeNativeHQ/threenative-engine/blob/main/docs/guides/audio.md)
