# Skill Test Spec: /setup-engine

## Skill Summary

Owns exact engine/version/platform feasibility, canonical settings, real native project and initial game CI handoff. Preserves all three integrations and existing specialist roles.

## Static Assertions (Structural)

- [ ] Frontmatter defines name, description, argument-hint, user-invocable and allowed-tools.
- [ ] At least two phase/step headings and a concrete existing-workflow handoff exist.
- [ ] Unavailable required checks are NOT ASSESSED and named; failures outrank unknowns, which outrank success.
- [ ] Authorized work reuses the session scope; otherwise a concrete changeset is shown before a single write approval.
- [ ] No generated document, config value, workflow or empty test suite is described as executed game verification.

## Director Gate Checks

None. This utility does not introduce director agents or duplicate an existing planner. Downstream skills retain their own relevant gates.

## Test Cases

### Case 1: Godot exact pin and selected targets

**Fixture:** Approved Godot 4.x.y/GDScript and linux-x64/android intent, readable canonical brief and native SDK probes.

**Expected behavior:** Verify version-specific support, set singular platform.targets/primary_test_target, match actual presets and artifacts, validate and arrange test-setup.

**Assertions:**

- [ ] Feasibility runs even with full engine/version arguments.
- [ ] No scalar commands.build is written.
- [ ] Preset names come from actual export_presets.cfg, not a Linux default.
- [ ] Target intent and actual build evidence are distinct.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 2: Unity native project

**Fixture:** Unity ProjectSettings, Assets and Packages exist; approved C# and a target-specific committed adapter are supplied.

**Expected behavior:** Preserve the native layout, validate real editor/modules/adapter, use existing Unity specialists and actual test assemblies.

**Assertions:**

- [ ] No invented Godot scaffold or universal src root.
- [ ] No Linux-only build target is inferred.
- [ ] Licensing/runner gaps are explicit, never solved by exposing PR secrets.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 3: Unreal native project

**Fixture:** An actual .uproject/module tree and approved C++ or Blueprint primary choice exist.

**Expected behavior:** Preserve UBT/UAT/Automation integration and exact module roots; validate chosen mobile or desktop target against official versioned support.

**Assertions:**

- [ ] Unreal is not blanket-declared unsuitable for mobile.
- [ ] Lumen/Nanite is not imposed on every target.
- [ ] No project fabricated from a Markdown instruction.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 4: Re-run existing setup

**Fixture:** Canonical config, native project, engine references and approved scope already exist.

**Expected behavior:** Read and reconcile only genuine gaps; preserve gameplay/settings and existing source dates unless checked.

**Assertions:**

- [ ] No duplicate YAML blocks or technical-settings mirror.
- [ ] Language/engine/targets are not asked again.
- [ ] Existing Godot project does not skip profile/CI verification.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 5: Installed version mismatch and path spaces

**Fixture:** Selected 4.x.y differs from the binary found under a Windows path containing spaces.

**Expected behavior:** Report both versions, respect the owner decision, record actual Installed at pin time in the game's `production/engine-setup.md` and correctly quote native commands.

**Assertions:**

- [ ] Probe failure never proves no editor is installed.
- [ ] The probe and pin decision go in `production/engine-setup.md`; `docs/engine-reference/<engine>/VERSION.md` is not edited with them.
- [ ] No pass against a version that was not executed.
- [ ] Full executable paths are retained where required.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 6: Missing native editor project

**Fixture:** Unity/Unreal native project is absent and no verified creation interface is available.

**Expected behavior:** Report BLOCKED with the actual editor/template step; no fabricated engine files.

**Assertions:**

- [ ] Configuration is not mislabeled runnable.
- [ ] Source root follows the chosen engine after creation.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 7: Mixed Godot languages

**Fixture:** Approved GDScript primary and C# secondary systems.

**Expected behavior:** Write engine.secondary_languages and existing C# specialist availability, preserving distinct language boundaries.

**Assertions:**

- [ ] No speculative C++ or GDExtension primary language.
- [ ] Policy file stays on-demand policy, not configuration.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 8: Unsupported/unassessed target

**Fixture:** Required iOS target on a Linux host without Apple tooling or unavailable exact-version support evidence.

**Expected behavior:** Keep iOS intent and report host/target BLOCKED or NOT ASSESSED; no fallback Linux build.

**Assertions:**

- [ ] No silent target removal.
- [ ] Unsigned project/export is not an installable IPA.
- [ ] Unperformed device checks are named.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 9: Upgrade and refresh

**Fixture:** User requests refresh or a specific engine upgrade.

**Expected behavior:** Refresh preserves pin; approved upgrade audits native profiles/references and regenerates CI, marking old evidence stale.

**Assertions:**

- [ ] No silent engine/dependency upgrade.
- [ ] Reference dates require actually fetched sources.
- [ ] No remembered fixed model cutoff is used as proof of low API risk.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 10: Game-owned setup record

**Fixture:** Fresh game copy, approved Godot 4.7.2/GDScript and one desktop target; `godot --version` prints a matching 4.7.2 build; the brief needs 2D input, collision and a label. `docs/engine-reference/godot/VERSION.md` rates 4.7 HIGH version-wide.

**Expected behavior:** Write `production/engine-setup.md` in the setup changeset with the probe command/output/executable, the pin decision, the reference consulted, and an API knowledge risk section with an overall rating and one row per area this game uses (APIs, rating, reason, sources). Name it in the Section 12 summary.

**Assertions:**

- [ ] `docs/engine-reference/godot/VERSION.md` is unchanged by game-specific facts (probe, game risk).
- [ ] Each area row has a rating from LOW / MEDIUM / HIGH / NOT ASSESSED with a reason and source; an uninspected area is NOT ASSESSED, not omitted.
- [ ] The game's rating is not copied from the version-wide VERSION.md rating without assessing this game's APIs.
- [ ] The Section 12 table names the setup record.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

### Case 11: Hand-written Godot 4.7 project

**Fixture:** No `project.godot`; approved Godot 4.7.2 with no stretch policy in the brief.

**Expected behavior:** The scaffolded `project.godot` includes `[display]` `window/stretch/mode="canvas_items"` and `window/stretch/aspect="expand"`, citing the reference's 4.7 new-project defaults. A pin below 4.7 omits the block; an existing `project.godot` keeps its own values.

**Assertions:**

- [ ] The 4.7+ scaffold matches the editor's new-project stretch defaults or names a decided divergence in the summary.
- [ ] An existing `project.godot`'s stretch keys are not changed.

**Case Verdict:** PASS / FAIL / PARTIAL / NOT ASSESSED

## Protocol Compliance

- [ ] Existing scope and approvals are reused; unresolved material authority remains with the game owner.
- [ ] Changed behavior is checked against source inputs and downstream contracts.
- [ ] Failed or unperformed checks remain visible and never become successful readiness claims.
- [ ] Existing user work and native engine boundaries are preserved.

## Coverage Notes

These are behavioral regression specifications for `/skill-test spec`, not a record that model-invoked runs or native engine/device tests were executed. Deterministic framework tests cover machine-checkable contracts separately. A live session is required to assess question behavior and tool use end to end.
