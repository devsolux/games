import { test } from "node:test";
import assert from "node:assert/strict";
import { createWebBrandPlugin, loadConfig } from "create-threenative";
import { refuseDirectImport, requireNative, upstreamModule } from "../../tools/threenative/require-native.mjs";

const root = process.cwd();
const SPECIFIERS = [
  "three", "three/webgpu", "three/tsl",
  "three/addons/loaders/GLTFLoader.js",
  "three/addons/utils/SkeletonUtils.js",
  "three/addons/geometries/RoundedBoxGeometry.js",
  "three/addons/tsl/display/BloomNode.js",
  "three/addons/tsl/display/GTAONode.js",
];

test("the actual config selects ThreeNative with no WebGL2 path", async () => {
  const config = await loadConfig(root);
  assert.equal(config.engine, "threenative");
  assert.equal(config.renderer.preferWebGPU, true);
  assert.equal(config.renderer.webglFallback, false);
});

for (const command of ["build", "serve"]) {
  test(`every generated ${command} binding loads only the Wasm engine`, async () => {
    const plugin = createWebBrandPlugin();
    await plugin.configResolved({ root, command });
    for (const specifier of SPECIFIERS) {
      const id = plugin.resolveId(specifier);
      const upstream = await plugin.load(id);
      // Proves the check below can fail: the CLI still generates the branch.
      assert.match(upstream, /__tnWebEngineFallback/, specifier);
      const code = requireNative(upstream, id);
      assert.doesNotMatch(code, /__tnWebEngineFallback|node_modules\/three\/|__tnThree|location\.reload/, specifier);
      if (specifier === "three") assert.match(code, /await bindWebEngine/);
    }
  });
}

test("unrecognized upstream binding code fails closed", () => {
  assert.throws(() => requireNative("changed", "\0threenative:web-engine"), /binding/);
  assert.throws(() => requireNative("globalThis.__tnWebEngineFallback && load()", "\0threenative:web-engine-gltf-loader"), /binding/);
  assert.equal(requireNative("untouched", "/project/src/game.ts"), null);
});

test("only engine-owned Three.js files may ship", () => {
  const at = (file) => upstreamModule(`/project/node_modules/three/${file}`);
  for (const file of ["src/math/Vector3.js", "src/loaders/FileLoader.js", "examples/jsm/loaders/KTX2Loader.js",
    "examples/jsm/objects/SkyMesh.js"]) {
    assert.equal(at(file), null, file);
  }
  for (const file of ["build/three.webgpu.js", "src/renderers/WebGLRenderer.js", "src/loaders/ObjectLoader.js",
    "examples/jsm/loaders/GLTFLoader.js", "examples/jsm/tsl/display/BloomNode.js"]) {
    assert.equal(at(file), `three/${file}`);
  }
  assert.equal(upstreamModule("C:\\game\\node_modules\\three\\build\\three.module.js?v=1"), "three/build/three.module.js");
  assert.equal(upstreamModule("/project/node_modules/@threenative/core/dist/index.js"), null);
});

test("game source cannot import Three.js directly", () => {
  for (const specifier of ["three", "three/webgpu", "three/addons/loaders/GLTFLoader.js"]) {
    assert.throws(() => refuseDirectImport(specifier, "/project/src/game.ts", "/project"), /src\/game\.ts imports "three/);
  }
  assert.throws(() => refuseDirectImport("three", "C:\\project\\src\\game.ts", "C:\\project"), /src\/game\.ts/);
  refuseDirectImport("three", "/project/node_modules/@threenative/core/dist/index.js", "/project");
  refuseDirectImport("@threenative/core", "/project/src/game.ts", "/project");
  refuseDirectImport("three-mesh-bvh", "/project/src/game.ts", "/project");
});
