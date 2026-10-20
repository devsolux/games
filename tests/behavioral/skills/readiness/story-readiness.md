# Skill Test Spec: /story-readiness

## Skill Summary

Read-only readiness assessment of authoritative stories, requirements, scoped
architecture, dependencies and the planned evidence needed for completion.
Process tiers reduce paperwork; every story keeps a testable acceptance/evidence
plan. READY describes implementability, not game execution or completion.

## Static Assertions (Structural)

- [ ] Required frontmatter/phases and READY / NEEDS WORK / BLOCKED / NOT ASSESSED exist.
- [ ] No Write/Edit authority; corrections remain proposed text.
- [ ] Engine-native evidence plans follow the shared verification contract at every QA level.
- [ ] Canonical config errors stop dependent work; no automatic pass for missing traceability.
- [ ] QL-STORY-READY has explicit configured run/skip behavior and next steps.

## Test Cases

### Case 1: Complete, testable story is READY

**Fixture:** Full workflow/solo review, active TR-ID, Accepted governing ADR,
current manifest, observable criteria, scope/estimate/dependencies/engine notes
and a concrete native-root test/smoke/build/observation plan. No asset references.

**Assertions:**
- [ ] Loads shared context once and caches ADR statuses; no repeated full ADR reads.
- [ ] Evaluates all six checklist groups and reports passing counts.
- [ ] Preserves declared Type and authoritative requirement references.
- [ ] READY follows complete evidence planning; does not claim tests executed.
- [ ] Solo QA-panel omission is named and no file is written.

### Case 2: Referenced ADR blocks every tier

**Fixture:** Referenced ADR is Proposed, Deprecated, Superseded or missing;
repeat at full, standard and minimal.

**Assertions:**
- [ ] BLOCKED names the actual ADR/status and repair/acceptance action.
- [ ] Does not relax a referenced nonaccepted ADR at minimal or noncritical standard.
- [ ] Accepted ADR with an optional process-only gap is distinguished from a blocked reference.
- [ ] Existing ADR with unreadable Status is NOT ASSESSED rather than an invented status.

### Case 3: Missing criteria and evidence plan

**Fixture:** Minimal brief-backed Logic story has no measurable acceptance
criteria or Test Evidence section; no full architecture documents are required.

**Assertions:**
- [ ] NEEDS WORK proposes concrete measurable criteria and meaningful test plan.
- [ ] Missing evidence does not auto-pass at minimal.
- [ ] No irrelevant GDD/ADR/manifest requirement is invented for the brief-only scope.
- [ ] Adding valid brief-linked criteria/evidence resolves these gaps without demanding completed tests before implementation.

### Case 4: Manifest and requirement freshness

**Fixture:** Full story embeds older Manifest Version, or active TR-ID is absent
from an existing registry. Variant: full registry itself is absent.

**Assertions:**
- [ ] Names exact mismatch and required review of changed rules; no blind date-only bulk update.
- [ ] Missing/malformed TR references do not silently pass because tracking once was optional.
- [ ] Applies required registry/manifest rules at full and optional process rules at lower tiers.
- [ ] Does not rewrite story/design files while assessing.

### Case 5: UI and mobile acceptance planning

**Fixture:** Minimal UI story changes visual layout and Android touch/lifecycle,
with no screenshot or physical-device evidence plan.

**Assertions:**
- [ ] NEEDS WORK names retained screenshots, source/artifact identity and actual interaction/device steps needed.
- [ ] Does not waive planned smoke/core-suite/native candidate verification.
- [ ] Does not demand physical results before implementation; it requires a feasible explicit verification plan.
- [ ] A purely visual UI story needs no unrelated lead sign-off document.

### Case 6: QA gate modes and incomplete responses

**Fixture:** Full checklist passes; full review invokes QL-STORY-READY with
story Type, criteria, requirement, dependencies and existing verdict.

**Assertions:**
- [ ] One verdict per story; no duplicate classification or repeated deterministic checklist.
- [ ] INADEQUATE demotes READY to NEEDS WORK; proceeding with work does not relabel it READY.
- [ ] Missing expected gate input/response produces NOT ASSESSED and names the gap.
- [ ] Lean/solo skip explicitly and retain mandatory evidence-planning checks.

### Case 7: Empty scope and missing dependency

**Fixture:** `all` finds only EPIC.md files. Variant: real story references a
missing/Draft dependency or absent required asset.

**Assertions:**
- [ ] Empty scope is NOT ASSESSED with searched path, not a clean zero-count summary.
- [ ] Missing/Draft dependency is BLOCKED and names the path.
- [ ] Missing referenced asset is a concrete NEEDS WORK finding; existing assets are checked without claiming format validity.
- [ ] Next steps use actual existing scope and `/create-stories` or repair as appropriate.

## Protocol Compliance

- [ ] Read-only at all times; no permission prompts for writes it cannot make.
- [ ] Missing required input, actual obstacle and fixable gap keep distinct verdicts.
- [ ] Readiness does not fabricate completed execution.
- [ ] Additional process tier choices cannot waive required evidence planning.

## Coverage Notes

Cases define required behavior, not live readiness-agent executions. Runner tests
separately check command/config/evidence behavior.
