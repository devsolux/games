# Skill Test Spec: /story-done

## Skill Summary

Verify every required acceptance criterion against current design authority,
executed tests/smoke, a valid candidate and applicable actual human evidence.
Reuse runner-owned receipts through evidence-check. Complete only passing work;
required failures or unknowns cannot be accepted into Complete with notes.

## Static Assertions (Structural)

- [ ] Required frontmatter and phased structure exist.
- [ ] Verdicts include BLOCKED, NOT ASSESSED, COMPLETE WITH NOTES and COMPLETE.
- [ ] Criterion-to-test/observation traceability and persistent evidence are required.
- [ ] Missing/stale verification may be executed through canonical tools; test existence is never execution proof.
- [ ] No percentage-of-untested exemption, minimal waiver or blocked-close override remains.
- [ ] Current authorization governs story/sprint/tech-debt writes; no per-file repeated permission requirement.

## Test Cases

### Case 1: All criteria pass on fresh evidence

**Fixture:** Standard Logic story has three observable pickup criteria, current
TR text differs from the story quote but matches implementation, governing ADR
Decision/Consequences agree, meaningful tests executed with nonzero count, smoke
and primary candidate pass evidence-check, and actual relevant runtime evidence
is retained. Closure is authorized.

**Assertions:**
- [ ] Reads current requirement authority and relevant ADR spans; does not validate solely against the old quote.
- [ ] Maps every criterion to a meaningful executed test or applicable actual observation.
- [ ] Uses evidence-check and reuses current passing records; does not merely report a test file exists.
- [ ] Opens retained images before stating their content; distinguishes quoted prior descriptions from its own observation.
- [ ] Returns COMPLETE and writes Status, Last Updated and Completion Notes within existing authorization.
- [ ] Updates matching existing sprint record, verifies resulting status and suggests the next existing story.

### Case 2: Deferred required playthrough prevents closure

**Fixture:** Four criteria pass; the fifth requires a full-level persistence
run that nobody performed. One current screenshot exists for another criterion.

**Assertions:**
- [ ] Marks the fifth criterion NOT ASSESSED/NOT VERIFIED, with the actual run needed.
- [ ] Does not apply a 50-percent rule or convert a deferred required check into notes.
- [ ] Overall verdict is NOT ASSESSED and story stays open even if the user asks to close anyway.
- [ ] Explicitly changing approved scope can remove a requirement; it does not retroactively mark the removed behavior verified.

### Case 3: Required design deviation fails

**Fixture:** Current TR requires a carry limit of three; implementation permits
five. Other checks pass and the user requests immediate closure.

**Assertions:**
- [ ] Identifies the contradiction with actual requirement/source references.
- [ ] Returns BLOCKED and does not modify source/design to manufacture a pass.
- [ ] Does not write Complete via accepted deviations; proposes correcting behavior or explicitly revising scope then reverifying.
- [ ] A separate missing observation remains listed alongside the known failure.

### Case 4: Minimal UI still needs baseline and evidence identity

**Fixture:** Minimal UI story concerns two visual layout criteria only. Current
opened screenshots, source/candidate identity and tests/smoke/build receipts are
present in the story; no separate evidence document or lead sign-off exists.

**Assertions:**
- [ ] Requires executed baseline at minimal; does not waive Config/Data, Logic or Integration checks.
- [ ] Accepts sufficient screenshot/identity metadata in the story without demanding redundant documents or a UI-only lead sign-off.
- [ ] Variant: missing current screenshot yields NOT ASSESSED; screenshot from another candidate does not pass.
- [ ] Variant: added focus/touch criterion needs actual interaction beyond a still image.

### Case 5: Zero tests, stale logs and failed assertions

**Fixture:** A test file exists. Runs: A has zero/skipped-only execution; B has
old or modified receipt/log; C has an actual failing assertion.

**Assertions:**
- [ ] A remains NOT ASSESSED until meaningful nonzero execution is obtained.
- [ ] B reruns only necessary canonical verification when available; otherwise remains NOT ASSESSED.
- [ ] C is BLOCKED at every QA level, including `testing.strict.logic: false`.
- [ ] No hand-written PASS JSON, stale screenshot or user assurance substitutes for receipts.

### Case 6: Review modes and missing gate response

**Fixture:** Required execution passes; full review invokes QL-TEST-COVERAGE and
LP-CODE-REVIEW where applicable. Compare lean and solo modes.

**Assertions:**
- [ ] Full mode sends each gate the necessary scoped context; a rejection blocks completion.
- [ ] Expected missing/unassessed gate response prevents COMPLETE until resolved.
- [ ] Lean/solo intentional panel skips are announced and do not remove deterministic or human evidence requirements.
- [ ] Optional concerns may yield COMPLETE WITH NOTES only when all required criteria pass.
- [ ] Reviewers do not duplicate execution or invent a different source-freshness algorithm.

### Case 7: Unknown Type or untestable criterion

**Fixture:** One story has no determinable Type; another criterion only reads
"the code is robust" with no observable success definition.

**Assertions:**
- [ ] Names the missing classification or measurable criterion and returns NOT ASSESSED.
- [ ] Does not default to Config/Data or a permissive type to close.
- [ ] An actual failure elsewhere makes overall BLOCKED, retaining unknowns.

### Case 8: Resolve active story and no-sprint next work

**Fixture:** Session state identifies an active story. After valid closure at
minimal, no sprint exists and another epic contains an In Review story.

**Assertions:**
- [ ] Uses explicit argument, else actual session/sprint context; asks only for unresolved multiple candidates.
- [ ] Runs story-status after the write and selects existing cross-epic work rather than a fabricated next ID.
- [ ] In Review routes to `/story-done`; Ready routes to `/dev-story`.
- [ ] Blocked remaining stories are listed with blockers; never claims the build order is done.

### Case 9: Optional debt and scope authorization

**Fixture:** All required evidence passes; a nonblocking maintainability concern
is accepted for tech-debt logging. User has authorized closure and that log.

**Assertions:**
- [ ] COMPLETE WITH NOTES records the concrete optional concern without softening required criteria.
- [ ] Uses the tech-debt register's row format with actual date and source link.
- [ ] Writes within inherited scope without another permission prompt; asks only if a proposed additional mutation is outside scope.
- [ ] No commit, push or external publication is implied.

### Case 10: Physical target proof is separate

**Fixture:** Mobile story requires actual touch, safe areas and resume behavior.
Headless tests and exported APK/Xcode candidate exist, but no physical run.

**Assertions:**
- [ ] Records passing test/build steps separately from required device proof.
- [ ] NOT ASSESSED remains until exact candidate/device/tester/steps evidence exists.
- [ ] An emulator or desktop screenshot does not imply the physical criterion passed.

## Protocol Compliance

- [ ] Failure outranks unknown; required unknown outranks any completion value.
- [ ] No file-presence, date-only or user-assurance completion path.
- [ ] Verified closure updates only authorized status/evidence/debt files.
- [ ] Report contains enough identity for downstream evidence-check and human review.

## Coverage Notes

Fixtures require actual execution results when run; this specification itself is
not a game test run or a live model workflow result.
