# Skill Test Spec: /bug-report

## Skill Summary

File grounded bug reports or inspect source for potential defects; verify fixes
against current canonical tests/smoke/candidates and actual bug-specific evidence;
close only Verified Fixed candidates whose evidence still checks. Description
filing is not a verified bug fix. Minimal rigor never waives completion proof.

## Static Assertions (Structural)

- [ ] Required frontmatter, four modes and phased structure exist.
- [ ] Reporting COMPLETE/BLOCKED is separate from VERIFIED FIXED/STILL PRESENT/CANNOT VERIFY.
- [ ] Shared severity/priority ladders and unique numeric BUG identity remain.
- [ ] Canonical tools own execution/freshness; no remembered engine flags or minimal waiver.
- [ ] Status labels, code grep and user assurance cannot substitute for verification.
- [ ] Existing scoped authorization covers related report/status files.

## Test Cases

### Case 1: Grounded crash report

**Fixture:** User reports reproducible boss-arena crash; no prior bug files;
related source exists and filing is requested.

**Assertions:**
- [ ] Uses S1-Critical and the shared priority ladder with actual description/reproduction/context.
- [ ] Allocates BUG-0001, or highest existing number plus one with gaps, not file count plus one.
- [ ] Reports likely root cause as inference, not observed fact; missing environment remains unknown.
- [ ] Saves within scope and routes to triage/hotfix without claiming fixed.

### Case 2: No description and source analysis

**Fixture:** No argument; variant analyze has two real potential defects in a
readable specified file.

**Assertions:**
- [ ] Asks for missing description rather than fabricating a report.
- [ ] Analyze distinguishes potential defects from actual reproduction.
- [ ] Two findings receive unique consecutive IDs/paths and scoped writes.
- [ ] No director is spawned or source changed during reporting.

### Case 3: Multi-system issue remains one bug

**Fixture:** Save freeze prevents completion UI; the save system is the likely
primary cause and UI the downstream effect.

**Assertions:**
- [ ] Uses one report with primary and related systems plus source evidence.
- [ ] Does not duplicate the same incident into competing bug IDs.
- [ ] Reporter is user-supplied or unspecified, never inferred private identity.

### Case 4: Claimed fix without executed baseline

**Fixture:** Minimal project, changed code path, no meaningful tests/receipts.
User says the bug no longer happens on a named build.

**Assertions:**
- [ ] CANNOT VERIFY names missing core tests/smoke/build/identity.
- [ ] Manual assurance or code-path removal cannot replace the baseline.
- [ ] No VERIFIED FIXED/Closed status or synthetic PASS receipt is written.
- [ ] Names exact canonical setup/execution and observation needed.

### Case 5: Verified core fix

**Fixture:** Meaningful regression demonstrates original failure and passes
with fix; current core tests/smoke/build receipts and required actual reproduction
all pass on identified target candidate.

**Assertions:**
- [ ] Uses evidence-check and reuses current successful receipts.
- [ ] VERIFIED FIXED records source/candidate/hash, regression and actual observation links.
- [ ] No new test is demanded for pure visual/text change already covered by baseline plus adequate actual observation.
- [ ] Actual reproduced failure is STILL PRESENT/Open; an unrelated baseline failure is preserved without inventing that the original symptom occurred.

### Case 6: Close rechecks freshness

**Fixture:** Verified Fixed status exists; variant source/artifact/log changed
since verification, and variant status is still Open.

**Assertions:**
- [ ] Current evidence is required before Closed, even with a prior verified label.
- [ ] Stale evidence yields CANNOT VERIFY and reroute; Open cannot close.
- [ ] Successful closure writes candidate-specific record within authorization and reads back status.
- [ ] No commit/PR is created merely to fill the optional fix-reference field.

### Case 7: Numeric ID ambiguity and physical reproduction

**Fixture:** Numeric bug ID uses a descriptive filename; variant duplicate
numeric IDs exist. Mobile reproduction requires physical pause/resume but only
emulator/headless evidence is available.

**Assertions:**
- [ ] Finds unique numeric identity regardless of padding; duplicate IDs block arbitrary mutation.
- [ ] Required physical observation remains CANNOT VERIFY, independent of export/test success.
- [ ] No actual tester, media or signed-device identity is invented.

## Protocol Compliance

- [ ] Reports actual unknown/failure and never closes from a label alone.
- [ ] Core regression coverage and executed baseline remain at every rigor.
- [ ] Scope persists across related file writes; source repair and external actions are not implied.
- [ ] Known bugs, candidate identity and triage references remain traceable.

## Coverage Notes

These fixtures are required behavior, not real bug/device verification results.
