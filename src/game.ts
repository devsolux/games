import { defineGame, Scene, type ICtx } from "@threenative/core";
import { playtest } from "@threenative/core/playtest";
import config from "../threenative.config.ts";
import settings from "./scene.json";
import { advance } from "./rotation.ts";

type State = { paused: boolean };
type Context = ICtx<State>;
type Model = { scene: Parameters<Context["add"]>[0] };

/** A small interactive scene for checking the asset, input and frame pipelines. */
class Beacon extends Scene<State> {
  static override readonly initialState = { paused: false };
  private model?: Model;

  override async load(ctx: Context) {
    this.model = await ctx.assets.model<Model>(settings.model);
  }

  override enter(ctx: Context) {
    if (!this.model) throw new Error("Beacon model was not loaded");
    ctx.camera.position.set(0, 0, settings.cameraDistance);
    ctx.camera.lookAt(0, 0, 0);
    const beacon = ctx.add(this.model.scene);
    ctx.entities.add("beacon", { mesh: beacon, debug: () => ({ yaw: beacon.rotation.y }) });
    return (frame: Context, dt: number) => {
      if (frame.input.justPressed("pause")) {
        frame.state.set(({ paused }) => ({ paused: !paused }));
      }
      const speed = frame.state.getState().paused ? 0 : settings.radiansPerSecond;
      beacon.rotation.y = advance(beacon.rotation.y, speed, dt);
    };
  }
}

export default defineGame<State>({
  scenes: { beacon: Beacon },
  start: "beacon",
  input: { pause: { keys: ["Space"], pointer: true } },
  plugins: [playtest()], // Lets playtests/ observe entities and state.
  renderer: config.renderer,
  telemetry: false,
});
