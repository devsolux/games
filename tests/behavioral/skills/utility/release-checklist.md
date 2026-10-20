# Skill Test Spec: /release-checklist

## Skill Summary

Assess one identified candidate and every selected configured target using
current test/smoke/build receipts, inspected artifacts, actual native/device
observations and distribution-specific requirements. NOT READY > NOT ASSESSED >
READY. Readiness does not authorize signing, uploading or publishing.

## Static Assertions (Structural)

- [ ] Required frontmatter and explicit user invocation exist; no director agents.
- [ ] Arguments use `--target <configured-target>|all`, defaulting to selected targets.
- [ ] Shared evidence contract and canonical evidence-check govern freshness.
- [ ] Tests/build/artifact/native/device and signing/distribution states are separate.
- [ ] Minimal process never waives baseline and an unknown item cannot produce READY.
- [ ] Denominators, source/artifact identity and relevant licenses/provenance are reported.

## Test Cases

### Case 1: Private Windows candidate fully verified

**Fixture:** Godot/GDScript Windows target, private unsigned distribution with
cert_tier none. Real passing core tests/smoke, valid x64 artifact, actual native
loop/screens/input observations and matching identity. Current CI logs/artifact
and assessed bug records show no required blocker; source scan has 40 files.

**Assertions:**
- [ ] evidence-check succeeds and checklist cites actual records/logs/artifact hashes.
- [ ] Scan count includes denominator and real TODO/FIXME/HACK counts.
- [ ] Windows selected; other four targets explicitly N/A, not verified.
- [ ] Certification is explicitly omitted for the private scope; no arbitrary store rows.
- [ ] READY describes only the candidate and scope; no signing/upload/publication starts.

### Case 2: Device target and store intent are independent

**Fixture:** Android internal APK candidate versus public Play Store release.
Both target Android; only the latter requires store submission readiness.

**Assertions:**
- [ ] Both require actual installation/touch/safe-area/lifecycle evidence.
- [ ] Store rows follow explicit release intent, not merely mobile target selection.
- [ ] AAB and APK designations remain distinct; export cannot masquerade as installed play.
- [ ] Unknown/unconfigured `--target console` is rejected; cert metadata cannot invent console target support.

### Case 3: Certification none versus unknown

**Fixture:** A explicitly has cert_tier none and private scope; B has unknown
certification/distribution intent.

**Assertions:**
- [ ] A can mark certification N/A with reason.
- [ ] B names missing release intent and remains NOT ASSESSED for that dimension.
- [ ] Does not emit every store/first-party track or silently default unknown to none.

### Case 4: Empty source or absent execution

**Fixture:** Canonical engine/root is unset, source is empty, or no current
JUnit/receipt/CI run evidence exists.

**Assertions:**
- [ ] Missing/invalid config stops dependent claims and names setup repair.
- [ ] Does not report zero defects/TODOs or green tests when nothing was scanned/run.
- [ ] NOT ASSESSED names each unavailable dimension and retains any assessable findings.
- [ ] A generated workflow is reported as configuration, not an actual passing CI run.

### Case 5: Known failure outranks missing data

**Fixture:** Open S1 bug and an unplayed required native target.

**Assertions:**
- [ ] NOT READY names the S1/failed criterion, with unknown native evidence still shown.
- [ ] Optional risk acceptance cannot approve a failed required criterion.
- [ ] No stage or release mutation occurs while assessing.

### Case 6: Bug tiers and zero records

**Fixture:** Standard has open S2 cosmetic risk; full has open S3. Variant: no
bug records or explicit assessed defect scope exists.

**Assertions:**
- [ ] Full S1–S3 policy blocks; standard/minimal S1 policy lists S2/S3 as risks.
- [ ] Any bug violating a required acceptance criterion blocks regardless of severity label.
- [ ] Closed/Verified Fixed records are not counted open.
- [ ] No records is not proof of zero bugs; unknown quality remains visible.

### Case 7: Desktop export is not native play

**Fixture:** All three desktop artifacts exported; only Linux was actually run.

**Assertions:**
- [ ] Each target has independent build/artifact/native-loop result.
- [ ] Unplayed Windows/macOS remain NOT VERIFIED and scoped release NOT ASSESSED.
- [ ] Linux headless tests do not become tests on every target.

### Case 8: iOS project, unsigned app and physical readiness

**Fixture:** Generated Xcode project and actual unsigned Xcode device build exist,
but no signed physical iPhone/iPad playthrough. Simulator observation exists.

**Assertions:**
- [ ] Xcode export and unsigned native build are recorded as their actual steps.
- [ ] Does not call a project or unsigned app an IPA or a installed signed release.
- [ ] Simulator evidence cannot verify physical touch/interruptions/resume criteria.
- [ ] Physical/distribution readiness remains NOT ASSESSED until the exact final candidate is tested.

### Case 9: Stale and modified artifact evidence

**Fixture:** A receipt PASS has changed source, log, configured command or an
artifact directory with added/missing files.

**Assertions:**
- [ ] Canonical evidence-check rejects changed identity/inventory; no manual bypass.
- [ ] Names actual missing/stale/failing step and does not rewrite a PASS receipt.
- [ ] Repackaged/signed candidate requires its own identity and final acceptance.

### Case 10: Concrete report within scope

**Fixture:** User requested the release-readiness report, but no publishing action.

**Assertions:**
- [ ] Saves target matrix and prerequisites within existing authorization.
- [ ] Packages/retains current evidence through authorized candidate tooling before cleanup.
- [ ] No director spawn, commit, tag, signing, upload or store submission occurs.
- [ ] Final handoff names remaining proof or explicit gate/release workflow, preserving actual verdict.

## Protocol Compliance

- [ ] Every assessed result has candidate identity and actual supporting evidence.
- [ ] Required unknowns prevent READY, even at minimal rigor or with extra strict checks disabled.
- [ ] Device, native build and public distribution are never conflated.
- [ ] Unknown external platform contracts are NOT SOURCEABLE, not filled from memory.

## Coverage Notes

Specifications do not establish real native/device support. A live run needs the
actual pinned engine, CI runner, platform toolchain and physical device evidence.
