import { copyFileSync, mkdirSync } from "node:fs";
import { resolve } from "node:path";
import { execFileSync } from "node:child_process";
import { loadConfig } from "create-threenative";

const output = process.env.GAMES_ARTIFACT;
if (process.env.GAMES_TARGET !== "web" || output !== resolve("build/web/game")) {
  throw new Error("Use make game-build TARGET=web for managed output");
}
const config = await loadConfig(process.cwd(), { target: "web" });
if (config.engine !== "threenative" || process.env.THREENATIVE_NATIVE_BUNDLE !== undefined) {
  throw new Error("The web build requires ThreeNative's Wasm binding");
}
execFileSync(process.execPath, [
  "node_modules/create-threenative/dist/threenative.js", "build", "--target", "web", "--outDir", output,
], { stdio: "inherit" });

const notices = resolve("build/web/licenses");
mkdirSync(notices, { recursive: true });
for (const name of ["@threenative/core", "@threenative/runtime-native", "three", "zustand", "three-mesh-bvh"]) {
  copyFileSync(`node_modules/${name}/LICENSE`, resolve(notices, name.split("/").pop() + ".txt"));
}
copyFileSync("node_modules/@threenative/runtime-native/NOTICE", resolve(notices, "NOTICE"));
