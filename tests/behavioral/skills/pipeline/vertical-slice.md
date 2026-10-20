# Skill Test Spec: /vertical-slice

## Skill Summary

Build an approved complete playable loop in the real project, using existing
requirements/story IDs and normal implementation/completion workflows. Retain
reusable source and current tests/build/observation evidence; record independent
platform readiness. Creative choices and unknowns remain explicit.

## Static Assertions (Structural)

- [ ] Required frontmatter, scoped argument handling and phases exist.
- [ ] PROCEED, PIVOT, KILL and NOT ASSESSED are explicit outcomes.
- [ ] Implementation goes through `/dev-story` and `/story-done` in canonical engine roots.
- [ ] Report/index use `production/vertical-slices/`; no throwaway slice header or mandatory rewrite.
- [ ] Shared verification contract and actual full-loop playthrough are required at every rigor.
- [ ] Existing authorization and authoritative planning are reused.

## Test Cases

### Case 1: Real playable slice passes

**Fixture:** Approved brief/GDD, existing Foundation/Core stories and plan,
configured Godot project, passing meaningful tests/smoke, inspected native
candidate, actual current unaided start/challenge/resolution/replay session and
opened screenshots. Solo review; scoped implementation/report writes authorized.

**Assertions:**
- [ ] Names the validation question and maps existing story IDs; does not create a second plan or duplicate stories.
- [ ] Implements reusable game source, scenes and tests in real roots.
- [ ] Completes stories through normal verification, reusing current receipts.
- [ ] Report records actual tester/environment/steps/source/artifact and learning, then PROCEED.
- [ ] Saves report/index inside production/vertical-slices; records the solo creative-review skip.
- [ ] Next action continues the existing remaining plan and appropriate production gate.

### Case 2: Empty scaffolding cannot become a slice

**Fixture:** Documents, folders, dummy scene and test-file names exist, but no
meaningful assertions, native candidate or played loop.

**Assertions:**
- [ ] Reports the specific incomplete implementation and missing executions.
- [ ] Never claims tests/builds passed from filenames or generated CI YAML.
- [ ] Does not write PROCEED or mark stories Complete at minimal rigor.
- [ ] Provides the smallest concrete steps to obtain the missing loop and evidence.

### Case 3: Required behavior fails

**Fixture:** Actual playthrough shows replay crashes; user initially asks for
PROCEED anyway.

**Assertions:**
- [ ] Records the observed failure and blocks PROCEED.
- [ ] Offers focused fix/PIVOT or a user decision to stop, without changing the evidence.
- [ ] PIVOT preserves reusable source and updates only affected approved scope.
- [ ] Does not regenerate every epic/story or rewrite already verified systems.

### Case 4: Nobody has played the candidate

**Fixture:** Nonzero headless tests and export passed but no actual player session
exists; an AI director believes the loop should be fun.

**Assertions:**
- [ ] Reports NOT ASSESSED, distinguishing tested logic from unplayed feel/native loop.
- [ ] Names the needed candidate/playthrough and does not fabricate debrief answers.
- [ ] A director cannot waive missing executed or human evidence into PROCEED.

### Case 5: Full creative review and negative feedback

**Fixture:** Actual evidence is available; full review runs CD-PLAYTEST. Variants
return APPROVE, CONCERNS, REJECT and NOT ASSESSED.

**Assertions:**
- [ ] Sends existing report, validation question and real intended-experience authority to one bounded creative review.
- [ ] REJECT prevents PROCEED; missing required creative input remains visible.
- [ ] Optional concerns require their own decision but never override required failures.
- [ ] Lean/solo omissions are named; neither changes deterministic or player-evidence baseline.

### Case 6: Cross-platform candidate matrix

**Fixture:** Windows candidate actually played; Linux/macOS exported only;
Android built but touch untested; iOS Xcode project generated without physical run.

**Assertions:**
- [ ] Records tests, build, artifact, native loop and device readiness independently per configured target.
- [ ] Does not label all platforms ready from one desktop/headless run.
- [ ] Generated Xcode project is not an IPA or physical iPhone validation.
- [ ] Required unverified targets prevent the scoped slice readiness claim; explicit scope narrowing is recorded without inventing success.

### Case 7: Stop decision preserves useful work

**Fixture:** User chooses KILL after adverse learning, but has not requested
source deletion or publication.

**Assertions:**
- [ ] Records reason and actual evidence with remaining uncertainties.
- [ ] Does not delete production source, reports or artifacts without authorization.
- [ ] Does not claim planned velocity as measured delivery or invent graveyard history.

## Protocol Compliance

- [ ] Requirements, implementation ownership and verified receipts each have one authority.
- [ ] Source changes remain useful after PROCEED/PIVOT; no throwaway pipeline.
- [ ] No fabricated tests, artifacts, observations or device status.
- [ ] Scope authorization persists across related approved files.

## Coverage Notes

Behavioral fixtures must be exercised with real runner/human results to claim a
live pass. Framework tests do not establish native or device readiness for a game.
