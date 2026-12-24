---
name: release-checklist
description: "Review release readiness from current per-target test/build/artifact and native/device evidence, with separate distribution authorization."
argument-hint: "[--target configured-target|all]"
user-invocable: true
disable-model-invocation: true
allowed-tools: Read, Glob, Grep, Write, Bash, AskUserQuestion, Bash(bash "*/.claude/skills/release-checklist/../../hooks/yaml-helper.sh" resolve_config *)
model: sonnet
---

!`bash "${CLAUDE_SKILL_DIR}/../../hooks/yaml-helper.sh" resolve_config --keys rigor,workflow,project.stage,cert_tier,automation`

Resolved above — use as-is. If the config block is missing or reports CONFIG
ERROR, stop configuration-dependent work and name the repair; see
`.claude/docs/config-resolution.md`.
Apply `.claude/docs/automation-modes.md` and existing user approval.

# Release Checklist

Review the actual candidate and configured targets. This skill reports
readiness; it never builds a release claim from a template, signs packages,
uploads artifacts or publishes a store listing.

The mandatory evidence contract is `.claude/docs/verification-evidence.md`.
Minimal rigor may omit process-only paperwork. It never waives executed tests,
build/artifact verification, native launch or required device acceptance.

## Phase 1: Resolve Scope

Read `platform.targets` from canonical `project.yaml`. With no argument or
`--target all`, cover every selected target. A specific `--target` must already
be selected. Unselected targets are N/A — not selected; unknown target scope is
NOT ASSESSED, not a five-platform claim.

Read the intended candidate version, milestone and distribution intent from
approved project/release documents. Distinguish private unsigned candidate,
signed device/internal release and public store release. If that distinction is
unknown, mark distribution readiness NOT ASSESSED and ask only what is missing.

Certification is a separate axis: `platform.cert_tier` has
`none | itch | steam | console`. Emit only the matching track, if applicable to
the selected distribution route. `none` explicitly omits certification; unset
is unknown. Android/iOS device checks apply independently of store publication.
Play Store/App Store submission checks are included only when that release
actually targets those stores, never because a device target is mobile.

## Phase 2: Read Current Candidate Evidence

For each selected target, run:

```bash
python3 tools/games_cli.py evidence-check --target <target>
```

Read its actual CLI records, logs, test results and artifacts. Check command and
engine version, source/configuration identity, nonzero executed tests, artifact
hash and package contents. A missing, changed, malformed or stale record is
NOT VERIFIED; a known failed test/build/artifact check is FAIL. Do not replace
missing records with a user's recollection or rerun reasoning in another agent.
This skill can route missing execution to `/test-setup`, `/smoke-check` or the
canonical build command; it does not write passing records itself.

Inspect the artifact type, architecture, expected executable/content and assets,
size/budget and version. An empty archive, source-only folder, missing content,
Android AAB labeled APK or Xcode project labeled IPA fails the claim.

Read native/runtime and device records from `production/qa/evidence/` and
`production/qa/playtests/`. Verify candidate identity, OS/device, steps, date,
tester and retained media; open an image before describing it. Signed or
repackaged artifacts need their own identity and final-candidate acceptance.

Require a current local CI run: `make ci security` on the candidate commit, with its
logs under `build/evidence/`. Then run `make release`, which rehearses the whole
release and publishes nothing. A missing or stale run is a named release gap.

## Phase 3: Assess Required Quality and Platform Behavior

Read open bug records in `production/qa/bugs/`; a bug is open unless its Status
is Closed or Verified Fixed. At full workflow S1–S3 block; at standard/minimal
S1 blocks and S2/S3 remain explicit risks. A bug that contradicts a required
acceptance criterion still blocks that criterion regardless of severity label.
No bug records means “no records”, not proof that no defects exist.

Resolve the actual code root and state the scan denominator before TODO/FIXME/
HACK counts. Unresolved or empty source root is NOT ASSESSED; do not report zero
as a clean scan. Inspect current regression/performance results and asset/license
provenance; MIT framework licensing does not cover all game assets or engines.

Required target checks:

| Target | Candidate acceptance |
|---|---|
| windows-x64 | Correct package/architecture, native Windows clean launch and complete loop; configured input/window/display behavior |
| linux-x64 | Correct package/architecture and executable permissions, native Linux clean launch and complete loop; configured display/input behavior |
| macos | Correct app/package, native macOS launch and complete loop; final distribution signing/notarization state recorded separately |
| android | Correct APK/AAB designation and asset contents; actual installation/playthrough; emulator and representative physical-device touch/lifecycle/performance results separated |
| ios | Exported Xcode project, macOS/Xcode build, signing and final device artifact distinguished; simulator evidence separate from signed physical iPhone/iPad playthrough |

For mobile include supported orientation, safe areas, back/system navigation,
interruptions, background/foreground, pause/resume and save persistence. Device
permissions and privacy statements match actual game behavior. An untested
physical device remains NOT VERIFIED. Native evidence cannot be inferred from
an engine claiming export support.

## Phase 4: Produce the Checklist

Use `.claude/docs/templates/release-checklist-template.md`. Derive rows from the
configured target set and approved requirements, never an old fixed allowlist
of what used to be required. Show all five framework target names for visibility,
with unselected ones explicitly N/A.

Include separate states for:

- Configuration/toolchain and the local CI run.
- Test/smoke execution and evidence freshness.
- Build/export and artifact inspection.
- Native launch and complete player loop.
- Visual/input/lifecycle and physical-device acceptance where relevant.
- Asset/provenance, performance and outstanding required quality work.
- Signing and distribution/store readiness for the intended release only.

Each state is PASS / FAIL / NOT VERIFIED / N/A with evidence or a reason. Blank
checkboxes are not passes. Unsigned candidate success does not imply signed
release, physical-device readiness or store acceptance.

Certification examples are scoped, not universal: itch page/upload checks for
an itch release; Steam depot/SDK features actually used for a Steam release;
first-party checks only for an explicitly supported console release. Do not
invent console support in the target schema. If an external contract is not
sourceable for the actual pinned version/store, record NOT SOURCEABLE and the
unassessed item rather than filling it from memory.

**Go / No-Go precedence:**

1. **NOT READY** if any required check is known to fail.
2. **NOT ASSESSED** if any required check is missing, stale, unrun or unknown.
3. **READY** only if every required check for the identified release type and
   selected target set passed, with any scoped N/A reasons explicit.

READY describes the assessed candidate. It does not authorize release execution.

## Phase 5: Save the Concrete Result

Present the target matrix, critical findings and prerequisites. Within existing
scope, write `production/releases/release-checklist-<version>.md`; otherwise ask
“May I write this release checklist?” after presenting it. Retain evidence
needed beyond `make clean` in the release artifact or record.
Use `python3 tools/games_cli.py game-package --target <target>` for a verified
unsigned transfer archive with receipts/logs and preserved executable modes.
The package is transport evidence, not native/device approval. Never put
secrets, signing credentials or sensitive device identifiers in logs.

## Phase 6: Handoff

- Missing execution: run the canonical configured test/build path and recheck.
- Missing native/device evidence: collect it on the exact target candidate.
- Passing checklist: `/gate-check release`, then the existing launch/release
  workflow when the owner authorizes that release scope.

`make release` rehearses with unsigned candidates; `make release PUBLISH=1` uploads them
to GitHub and needs explicit authorization. Signing is a separate authorized step; no automatic store submission, tagging, commit or publication.
