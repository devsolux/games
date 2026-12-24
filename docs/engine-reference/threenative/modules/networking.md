# ThreeNative Networking — Quick Reference

Last verified: 2026-12-24 | Engine: ThreeNative 0.3.43

`connect` from `@threenative/core/net` opens a message channel. It is transport only.

```ts
import { connect } from "@threenative/core/net";
const connection = await connect("https://game.example/play", {
  applicationProtocol: "my-game/1", credential,
  channels: [{ id: 1, delivery: "reliable-ordered" }, { id: 2, delivery: "unreliable" }],
});
```

- `send` on a reliable channel returns `false` when its queue is full. Handle that.
- Call `poll()` once per frame and process every message.
- The game writes replication, prediction, authority and validation. Never trust the client.
- The URL must use HTTPS. The game supplies the credential; do not commit one.

Hosted saves and rooms are a separate package, `@threenative/backend`. It sends data
to a server, so it needs an owner decision.

Source: [networking guide](https://github.com/ThreeNativeHQ/threenative-engine/blob/main/docs/guides/networking.md)
