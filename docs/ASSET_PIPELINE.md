# Gamestudio — optional executable 3D assets

## Scope and current acceptance boundary

This integration extends the existing `/asset-spec` → `technical-artist` →
`/asset-audit` flow. Gamestudio still owns game planning, approved art direction,
configuration, stories and delivery gates. An external 3DCodeVerse installation
owns only creation/refinement of a bounded asset task. No provider source,
models, dataset, mandatory service or second game orchestrator is bundled.

The adapter uses the documented `3dcode make "<prompt>" --track ... --language ...`
console interface. It deliberately does not import private provider APIs, guess
a run directory layout, or manufacture a source revision. The installed
distribution's entry point is resolved by `tools/codeverse_bridge.py` with the
provider's Python interpreter.

**Implemented intake:** self-contained core static GLB meshes/scenes, retained
editable code, render files, provenance and reports. Authoring previews support
the documented tracks/languages, but articulated/graphics outputs cannot be
collected through the static GLB gate. The provider's Three.js languages are not
accepted: a request that names one is refused. URDF and GLSL are not silently converted into native game assets.

**Verification level:** the runner and intake/staging pipeline have executable
offline regression coverage with clearly labeled synthetic subprocess fixtures.
An actual pinned 3DCodeVerse run, rendering, paid models and engine import have
not been verified in this delivery. See `VALIDATION.md`. Treat the first real
asset as an integration acceptance exercise, not proven production output.

## Responsibility and data flow

```text
Approved art bible + existing ASSET-NNN specification
  -> hash-bound execution request
  -> explicit operator-authorized external generation
  -> explicit output handoff (actual paths, source, renders, record, rights)
  -> deterministic static GLB preflight + evidence inventory
  -> authorized visual/rights review bound to candidate evidence
  -> non-overwriting raw GLB staging + retained source/provenance
  -> offline asset audit / game checks / CI
  -> actual engine import, visual gameplay and platform/device acceptance
```

The request is compiled execution data, not a second art bible or planner.
Canonical input changes invalidate its evidence. Generation exit zero is only
`RUN_EXECUTED`. Provider judge reports remain untrusted supporting evidence;
they cannot override a failed deterministic limit or approve their own output.

## 1. Provision the optional producer separately

Gamestudio itself needs only its declared framework dependencies. `make install`
does not fetch or execute 3DCodeVerse, renderers, models or datasets.

The reviewed upstream harness documents Linux x86-64, Python 3.13 and Node.js
20.6+. Its Blender, JavaScript/headless-browser, CAD and vendor-model tooling
depends on the selected language/backend. The Gamestudio bridge enforces that host
and Python boundary rather than assuming game-target support means producer-host
support. Windows/macOS developers can use a separately provisioned Linux host;
copy/review source and evidence through their normal workflow.

Review and install the external repository **outside** your game checkout.
Select and record the exact reviewed 40-character Git commit. Follow that
revision's `harness/README.md`, `docs/INSTALL.md` and backend configuration.
The reviewed README lists an editable harness install and `runtime_js`'s
`npm ci`; do not run an unreviewed setup script merely because it is convenient.
Install native/render dependencies and configure model credentials/cost limits
there. A Git pin covers harness source, not all transitive dependencies or
mutable model endpoints; retain actual provider environment information.

The bridge verifies the clean pinned harness checkout, the Python version,
the installed distribution's `3dcode` entry point and its module origin inside
that checkout. "Clean" also excludes gitignored `*.py`/`*.pth` files under
`harness/` and index entries flagged assume-unchanged or skip-worktree. Keep
the provider virtual environment and any build output outside `harness/`. `make asset-doctor` checks that import boundary and Node version.
It does not prove credentials, renderability, model access or asset quality.

## 2. Commit policy; keep machine paths personal

After approving the optional capability, extend the existing `project.yaml`:

```yaml
assets:
  enabled: true
  timeout_seconds: 900
  allowed_licenses: [CC0-1.0]   # Example policy; approve rights for YOUR project.
  codeverse:
    revision: "<reviewed 40-character lowercase Git commit>"
```

The placeholder must be replaced; it intentionally fails validation. No
upstream SHA was guessed for this distribution. A license identifier is an
explicit declaration/allowlist, not automatic proof of rights.

Use gitignored `project.local.yaml` for the provider paths:

```yaml
assets:
  codeverse:
    python: "/absolute/path/to/provider-venv/bin/python"
    checkout: "/absolute/path/to/3dcodeverse"
```

Only those two asset fields may be overridden locally. The source revision,
enabled flag, timeout and allowed licenses remain committed policy. CI ignores
the local file and never needs the provider to validate staged assets.

```bash
make asset-doctor
```

## 3. Derive a request from the approved specification

Copy `.claude/docs/templates/asset-request.yaml` to
`design/assets/requests/ASSET-001.yaml`, preserving the actual manifest ID.
Replace every placeholder using the canonical art bible/spec and their actual
SHA-256 hashes. Record budget values approved for this asset, not guesses.
The template's numerical limits are illustrative and must be reviewed.

Request schema version 1 has exactly these fields:

| Field | Contract |
|---|---|
| `schema_version` | Integer 1 |
| `id` | Existing `ASSET-` ID with 3–6 digits |
| `spec`, `art_bible` | Nonempty canonical file under `design/`; exact `path` and `sha256` |
| `prompt` | Approved bounded asset task, up to 12,000 characters; no permission changes |
| `track`, `language` | Documented matching authoring pair |
| `budgets.max_file_bytes` | Integer, 28 through 67,108,864 bytes |
| `budgets.max_triangles` | Integer, 1 through 1,000,000; counts instantiated triangles (see decode caps below) |
| `budgets.max_materials` | Integer, 0 through 4096 |
| `budgets.max_texture_dimension` | Integer, 1 through 32768 pixels |
| `budgets.max_extent_m` | Three finite positive world-space maximum extents in metres |
| `destination` | `.glb` under the selected engine's approved source-art prefix |

**Preflight decode caps.** Independently of these budgets, the static preflight
decodes at most 1,000,000 elements per accessor and 4,000,000 scalar components
across all accessors (a VEC3 position counts 3, a VEC2 UV 2, an index 1), within
a 64 MiB file and a 4 MiB JSON chunk. A single indexed triangle primitive
therefore holds at most 333,333 triangles. Unique geometry is further bounded by
the aggregate cap: for example, an indexed POSITION+NORMAL+TEXCOORD_0 mesh with
about half as many vertices as triangles reaches roughly 570,000 triangles, split
across at least two primitives. A `max_triangles` near 1,000,000 is reachable
only through instanced reuse of a mesh by several nodes. These caps are safety
limits, not tuning knobs. An error names the cap it exceeded. Split dense
geometry into primitives, or use an engine-native validator for larger meshes.

Calculate file hashes with an installed SHA-256 utility or Python's
`hashlib.sha256(Path(path).read_bytes()).hexdigest()`. The production request
never uses the synthetic tests' placeholder pin, fixture hashes or approval.

## 4. Preview, then execute only under explicit authorization

```bash
make asset-generate REQUEST=design/assets/requests/ASSET-001.yaml
```

This prints literal argv and timeout, without invoking a model or creating a
generation workspace. Prompt text is passed as one argv item, not a shell script.

After explicit authorization for provider execution and external model spend:

```bash
make asset-generate REQUEST=design/assets/requests/ASSET-001.yaml EXECUTE=1
```

A unique workspace is created under `build/asset-runs/`. The provider runs
there, not at the game root, with a shared output lock, process-tree timeout
and retained exit/log evidence. Output stays unaccepted even on exit zero.
Failed or input-changing runs keep a failure receipt. Gamestudio performs no
automatic paid retries. Live generation is rejected when CI is active.
The receipt's retained argv keeps its structure but replaces machine paths
(provider Python, bridge, checkout) with a project-relative path or basename.

**Security/cost:** this workspace is not an OS sandbox. Generated programs can
execute with the provider user's privileges and network access. Use a restricted
account/environment and provider-side spending controls. The timeout is not a
monetary cap. The provider inherits its operator environment for model access:
do not expose unrelated production/signing secrets. Never weaken Claude host
permissions. Inspect source, prompts and logs for private data before retention.

## 5. Map actual output; do not guess the latest run

Copy `.claude/docs/templates/asset-handoff.yaml` to
`design/assets/handoffs/ASSET-001.yaml`. Use the exact run path printed by Gamestudio.
It must be a direct child, `build/asset-runs/<run>`. A nested path is rejected,
because generated code could plant a receipt inside its own workspace.
Map the actual output paths relative to that run, each below `workspace/`.
The provider's internal output directory/schema is not assumed by the adapter.

Required mapping: GLB `artifact`, explicit editable `sources`, two to eight
byte-distinct PNG/JPEG `renders`, an object-shaped JSON `record`, and `rights`
with `license_id` and a nonempty repository provenance file. Optional
`measurements` lists up to 16 JSON reports. Source code must match the language;
a README alone is not source. Hidden/private files, traversal, symlinks,
missing/empty files and oversized payloads are rejected.

Rights provenance should identify the approved source inputs, authoring tool,
any borrowed material, applicable terms, dataset usage (including none),
reviewer and outstanding questions. Unknown rights block approval. The adapter
does not interpret a provider's own quality score or certify legal conclusions.

```bash
make asset-collect \
  REQUEST=design/assets/requests/ASSET-001.yaml \
  HANDOFF=design/assets/handoffs/ASSET-001.yaml

make asset-verify CANDIDATE=build/asset-candidates/<printed-candidate-directory>
```

Collection retains a model, editable source, request, original execution/log
evidence, render files, provider/measurement reports and provenance in a
hash-inventoried candidate. Intake/audit never executes those source programs.

## 6. Review exact evidence, then stage without overwriting

An authorized reviewer inspects the candidate against the spec/art bible,
renders, numerical results, rights and sensitive-content risks. Copy
`.claude/docs/templates/asset-review.yaml` to
`design/assets/reviews/ASSET-001.yaml`. Its default decision is `pending`.
Only the authorized reviewer can supply approval: exact candidate evidence
SHA-256 (printed by `asset-verify`), reviewer, timezone-aware ISO timestamp and
substantive review notes. An agent must not self-approve for the user.
Write the timestamp quoted, as `YYYY-MM-DDTHH:MM[:SS[.ffffff]]` (a space may
replace `T`) followed by `Z`, `+HH:MM` or `+HHMM`. Other ISO-8601 forms (week
dates, basic format, an hour-only offset) are rejected on every Python version,
so acceptance does not depend on the CI interpreter.

```bash
make asset-stage \
  CANDIDATE=build/asset-candidates/<printed-candidate-directory> \
  REVIEW=design/assets/reviews/ASSET-001.yaml

make assets-check
```

The review is an attestation under your normal permission/review controls, not
a signature or identity authentication system. Staging refuses an existing
destination or asset ID; updates require an explicitly reviewed replacement
workflow rather than automatic overwrite. If staging fails or is interrupted
(Ctrl-C included), it removes only the bundle and GLB that this call created.

For a Godot project the repository root is `res://`, so the editor would import
retained renders/models and write `*.import` sidecars into the evidence. Staging
and collection therefore create an empty `artifacts/.gdignore` and
`build/asset-candidates/.gdignore`. Do not delete them. The offline checks
ignore only `.DS_Store`, `Thumbs.db` and `desktop.ini` (any case). Any other
extra file, including an `.import` sidecar, fails the inventory.

| Engine | Raw source-art destination | Still required |
|---|---|---|
| Godot | `assets/art/generated/*.glb` | Actual import, materials/scale/orientation and runtime observation |
| ThreeNative | `assets/art/generated/*.glb` | Load with `ctx.assets.model`, then check materials, scale and orientation in a playtest |
| Unity | `Assets/Art/Generated/*.glb` | Provision and verify the game's chosen importer; no importer is assumed installed |
| Unreal | `art-source/generated/*.glb` | Import/convert in the actual editor into native Content assets; raw GLB is not `.uasset` |

Staging copies only the raw GLB into the source-art destination. The retained
source, reports, renders, review and staging receipt are stored under
`artifacts/assets/ASSET-NNN/`. These are versioned inputs and survive
`make clean`, archive builds and project initialization. Review before committing;
retained logs may contain sensitive material. No automatic commit is performed.

Offline `assets-check`, framework lint, distribution packaging and game
validation recheck all retained files, current canonical inputs, policy, review,
recomputed geometry and staged bytes. Integer measurements must match exactly.
Float measurements use a 1e-9 relative tolerance, so last-bit differences
between supported Python versions are not reported as a geometry change. Changed inputs or files fail, even if an
old JSON verdict says passed. Keep the manifest as a summary referencing the
evidence; do not maintain an independent second acceptance truth.

## What static preflight does and does not prove

It inspects GLB v2 structure, embedded buffers, accessor ranges and finite
positions, actual index bounds, triangle instances, world transforms/bounds,
material count, image-header dimensions, zero-area triangles and configured
file/triangle/texture/extent limits. It rejects external/data URIs, unsupported
extensions/compression, sparse/matrix accessors and deforming/skinned assets.
It bounds input sizes and decoded geometry to constrain resource use.

This is not a complete glTF conformance validator, connectivity/intersection
solver, UV/tangent/material-quality check, image decoder or articulation/physics
test. Two byte-distinct render files are not proof of two correct camera views.
Original upstream geometric/visual reports are retained, not independently
reproduced by this adapter. Use the appropriate actual validator/tool evidence
for those requirements and retain any failures. Native engine/runtime/device
acceptance and license approval are never inferred from preflight.

## Sources and operator acceptance

Reviewed upstream interface: [3DCodeVerse harness README](https://github.com/gaoypeng/3dcodeverse/blob/main/harness/README.md).
Format reference: [Khronos glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html).
Independent full format validator: [Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator).
License/provenance boundary: [third-party notices](../THIRD_PARTY_NOTICES.md).

Before adopting a specific provider revision, run its real doctor and offline
suite, generate a small static prop, map real output and retain an engine-import
test. Then evaluate a representative static environment. Articulated objects
need a separate engine-aware verifier before widening this intake contract.
Measure actual generation cost, visual quality, import correctness and target
performance; do not substitute the Gamestudio synthetic regression suite for those
acceptance results.
