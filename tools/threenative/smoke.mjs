import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import create from "../../node_modules/@threenative/runtime-native/build/web/tn-native-engine-web.mjs";

// Exercise the published single-threaded engine ABI in Node. Browser rendering
// and worker initialization have their own acceptance checks.
const binary = await readFile(new URL("../../node_modules/@threenative/runtime-native/build/web/tn-native-engine-web.wasm", import.meta.url));
const engine = await create({
  instantiateWasm(imports, receive) {
    const module = new WebAssembly.Module(binary);
    receive(new WebAssembly.Instance(module, imports), module);
    return {};
  },
});
// Layout from @threenative/three-native/src/browser-wasm-runtime.ts.
const version = engine._malloc(48);
assert.ok(version);
const out = version + 32;
const diagnostic = out + 8;
try {
  engine._tn_engine_version(version);
  assert.equal(engine._tn_context_create(out, version, diagnostic), 0);
  const context = new DataView(engine.HEAPU8.buffer).getUint32(out, true);
  assert.ok(context);
  assert.equal(engine._tn_context_destroy(context, diagnostic), 0);
  console.log("Created and destroyed a ThreeNative Wasm context.");
} finally {
  engine._free(version);
}
