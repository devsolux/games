import type { IThreeNativeConfig } from "@threenative/core";

export default {
  engine: "threenative",
  app: { name: "Gamestudio" },
  nativeEntry: "src/game.ts",
  ui: { renderer: "native" },
  telemetry: { crashReports: false },
  assets: { source: "assets", output: ".threenative/public", models: "none" },
  // A device without WebGPU gets the launch error in src/main.ts, not another renderer.
  renderer: { preferWebGPU: true, webglFallback: false },
} satisfies IThreeNativeConfig;
