import { threenative } from "create-threenative";
import { defineConfig } from "vite";
import { onlyThreeNative } from "./tools/threenative/require-native.mjs";

const headers = {
  "Cross-Origin-Opener-Policy": "same-origin",
  "Cross-Origin-Embedder-Policy": "require-corp",
};

export default defineConfig({
  plugins: [threenative({ assetLibrary: false }), onlyThreeNative()],
  publicDir: ".threenative/public",
  server: { headers },
  preview: { headers },
});
