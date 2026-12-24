const status = document.querySelector<HTMLElement>("#status")!;
const app = document.querySelector<HTMLElement>("#app")!;
const fail = (message: string) => {
  document.getElementById("tn-boot-splash")?.remove();
  status.role = "alert";
  status.textContent = message;
  app.replaceChildren();
};

try {
  const { onLaunchFailure } = await import("@threenative/core");
  if (!Reflect.get(globalThis, "__gamestudioNative")) throw new Error("ThreeNative binding missing");
  onLaunchFailure(({ message }) => fail(message));
  const { default: game } = await import("./game.ts");
  await game.start();
  if (!game.ctx || game.ctx.renderer.kind !== "webgpu") throw new Error("WebGPU is required");
  if (status.role !== "alert") {
    app.append(game.ctx.renderer.domElement);
    status.textContent = "Click or press Space to pause or resume";
  }
} catch (error) {
  fail(error instanceof Error ? error.message : String(error));
}
export {};
