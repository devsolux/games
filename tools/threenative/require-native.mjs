// ThreeNative is the only engine this project runs. create-threenative keeps
// upstream Three.js as a "final attempt": every generated binding module holds
// a branch that loads it. This plugin removes those branches, keeps game source
// on the @threenative packages, and checks the modules that were really bundled.
// Reviewed against create-threenative 0.2.48. Unknown code fails closed, so a
// CLI upgrade that changes the bindings needs a review here first.

const BINDING = "\0threenative:web-engine";

// "globalThis.__tnWebEngineFallback ? <upstream import> : " in the loader,
// skeleton, addon and post-effect bindings.
const FALLBACK = /globalThis\.__tnWebEngineFallback\s*\?\s*(?:\(await import\("[^"\n]+"\)\)\.\w+|await import\("[^"\n]+"\))\s*:\s*/g;

// Upstream files that ThreeNative packages are built from: math types, request
// tracking, codec decoders, noise and the sky mesh that core's Daylight uses.
// They run on the Wasm engine's classes. None of them is a renderer.
const ENGINE_OWNED = new RegExp("^(?:" + [
  "src/math/\\w+\\.js",
  "src/loaders/(?:Cache|FileLoader|Loader|LoadingManager)\\.js",
  "src/(?:constants|utils)\\.js",
  "examples/jsm/loaders/(?:DRACOLoader|KTX2Loader)\\.js",
  "examples/jsm/libs/(?:ktx-parse|meshopt_decoder|zstddec)\\.module\\.js",
  "examples/jsm/math/(?:ColorSpaces|ImprovedNoise)\\.js",
  "examples/jsm/objects/SkyMesh\\.js",
  "examples/jsm/utils/WorkerPool\\.js",
].join("|") + ")$");

const unreviewed = (id) =>
  new Error(`Unrecognized ThreeNative engine binding ${id.slice(1)}. Review the pinned CLI.`);

/** Remove the Three.js branch from one generated binding module. */
export function requireNative(code, id) {
  if (!id.startsWith(BINDING)) return null;
  let bound = code.replace(FALLBACK, "");
  if (id === BINDING) {
    const start = code.indexOf("    let __tnReloading = false;");
    const cleanup = code.indexOf("  } finally {", start);
    const fallback = code.indexOf("if (!__tnWebGpu.ok) {", cleanup);
    const exports = code.indexOf("export const {", fallback);
    if (start < 0 || cleanup <= start || fallback <= cleanup || exports <= fallback ||
        !code.slice(0, start).includes("await bindWebEngine(") ||
        !code.slice(fallback, exports).includes("__tnThree")) throw unreviewed(id);
    bound = code.slice(0, start) + code.slice(cleanup, fallback) +
      'if (!__tnWebGpu.ok) throw new Error("ThreeNative requires WebGPU and Wasm. " + __tnWebGpu.reason);\n' +
      'globalThis.__gamestudioNative = true;\n' + code.slice(exports);
  }
  if (bound.includes("__tnWebEngineFallback") || /node_modules[\\/]+three[\\/]/.test(bound)) throw unreviewed(id);
  return bound;
}

/** Name an upstream Three.js file that must not ship, or return null. */
export function upstreamModule(id) {
  const path = id.replaceAll("\\", "/").split("?")[0];
  const at = path.lastIndexOf("/node_modules/three/");
  if (at < 0) return null;
  const file = path.slice(at + "/node_modules/three/".length);
  return ENGINE_OWNED.test(file) ? null : `three/${file}`;
}

/** Refuse a direct Three.js import from game source. Type-only imports are erased earlier. */
export function refuseDirectImport(specifier, importer, root) {
  const path = (value) => value.replaceAll("\\", "/");
  if (importer && /^three(?:\/|$)/.test(specifier) && path(importer).startsWith(`${path(root)}/src/`)) {
    throw new Error(`${path(importer).slice(path(root).length + 1)} imports "${specifier}". ` +
      "Game source uses @threenative packages; see docs/engine-reference/threenative/current-best-practices.md.");
  }
}

/** Vite plugin that makes ThreeNative the only engine in dev and build. */
export function onlyThreeNative() {
  let root = process.cwd();
  return {
    name: "only-threenative",
    enforce: "pre",
    configResolved(config) { root = config.root; },
    resolveId: {
      order: "pre", // Before threenative() binds the specifier to its engine module.
      handler(specifier, importer) {
        refuseDirectImport(specifier, importer, root);
        return null;
      },
    },
    transform: requireNative,
    generateBundle(_options, bundle) {
      const upstream = Object.values(bundle)
        .flatMap((chunk) => (chunk.type === "chunk" ? Object.keys(chunk.modules) : []))
        .map(upstreamModule).filter(Boolean);
      if (upstream.length) throw new Error(`Upstream Three.js modules in the bundle: ${[...new Set(upstream)].join(", ")}`);
    },
  };
}
