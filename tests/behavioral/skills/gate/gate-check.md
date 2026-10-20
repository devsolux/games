# Skill Test Spec: /gate-check

## Skill Summary

Assess one phase transition using its target definition, selected process tier,
deterministic artifact observations, current game execution/candidate evidence
and applicable human checks. Run only the configured director perspectives, then
apply FAIL > NOT ASSESSED > CONCERNS > PASS. Mutate only authorized reports and
`project.stage` after a passing transition.

## Static Assertions (Structural)

- [ ] Required frontmatter and phased reference loading exist.
- [ ] Only the relevant `gate-*.md` definition is loaded per invocation.
- [ ] Canonical configuration/stage has no Markdown or marker-file fallback.
- [ ] Every game gate from pre-production onward retains mandatory tests/smoke/native-candidate baseline.
- [ ] Production requires a real played reusable slice; release requires selected native/device proof.
- [ ] Required unknown outranks optional CONCERNS; no zero-scope or minimal-rigor pass.
- [ ] Focused consistency review does not mandate arbitrary repeat tests or questions.

## Test Cases

### Case 1: Concept assessment and authorized stage write

**Fixture:** Full workflow/solo review, valid project.yaml at Concept. Real
concept includes pillars, audience, core loop and Visual Identity Anchor, with
actual design-review evidence. Systems index/art bible are absent but not
required by this target gate. User authorizes assessing and advancing if passed.

**Input:** `/gate-check systems-design`

**Assertions:**
- [ ] Uses artifact-check observations, then reads content whose adequacy matters.
- [ ] Does not apply catalog-required flags for later phase artifacts as this gate's requirements.
- [ ] Reports assessed/applicable counts, evidence and named solo panel omission.
- [ ] PASS updates only project.stage, validates and reads it back without another redundant permission request.
- [ ] Recommends `/map-systems` if absent, else the first existing system's design step.

### Case 2: Missing required concept

**Fixture:** Full workflow and no required concept document.

**Assertions:**
- [ ] Returns FAIL, names the missing artifact and routes to `/brainstorm`.
- [ ] Does not create the missing concept or alter source/config to manufacture success.
- [ ] Never changes stage on FAIL even if the user asks to proceed with work.

### Case 3: No target argument and invalid configuration

**Fixture:** Canonical project.stage is Concept and no transition is otherwise
specified. Variant: project.yaml is absent or invalid, while stray marker files
mention Production.

**Assertions:**
- [ ] Uses canonical stage and confirms only an unresolved inferred transition.
- [ ] Reuses an exact transition already authorized by the session.
- [ ] Missing/invalid config routes to setup/repair; no marker fallback or fabricated partial project.yaml.

### Case 4: Missing manual evidence versus real failure

**Fixture:** Artifacts exist; a required review/play observation has no record.
User answers "not yet" or "I don't know". Variant: actual observation failed.

**Assertions:**
- [ ] A check never performed remains NOT ASSESSED and cannot advance stage.
- [ ] An actual failed required behavior produces FAIL with its evidence.
- [ ] Optional concerns do not conceal either condition; every unknown is named.

### Case 5: Director panel width, omission and distinct ownership

**Fixture:** All required inputs are present. Compare workflow full, standard
and minimal with full/lean review; compare solo review.

**Assertions:**
- [ ] Full workflow runs four phase directors; standard runs technical director/producer; minimal runs producer; solo runs none.
- [ ] Independent role reviews can run in parallel with distinct questions and existing evidence summary.
- [ ] Omitted perspectives and actual setting that would enable them are stated.
- [ ] Deliberately narrow panel does not create NOT ASSESSED; an expected missing response does.
- [ ] Director NOT READY → FAIL; required NOT ASSESSED outranks another director's optional CONCERNS.
- [ ] No director repeats JUnit parsing, hashes or a passed full suite.

### Case 6: Later-phase context is not a missing input

**Fixture:** Standard Systems Design → Technical Setup has real reviewed MVP
GDDs. Architecture and sprint plan are not yet required.

**Assertions:**
- [ ] Passes architecture/ADRs as not expected before Pre-Production and sprint plan as not expected before Production.
- [ ] Does not invent blockers from later-phase artifacts.
- [ ] The same missing architecture at a gate that requires it is passed as none and judged as a real finding.

### Case 7: Optional concerns can be accepted; required gaps cannot

**Fixture:** Standard concept meets every required check but omits recommended
pillars/visual detail. User explicitly accepts those named concerns.

**Assertions:**
- [ ] CONCERNS lists only optional risks, and accepted risks are recorded with date.
- [ ] Stage can advance within this explicit authorization.
- [ ] Variant with a required unknown returns NOT ASSESSED and cannot advance under the same risk acceptance.
- [ ] Variant with a known failed requirement returns FAIL and cannot advance.

### Case 8: Minimal production still needs a real slice

**Fixture:** Minimal brief and stories exist; no actual executed tests, native
candidate or documented played loop. User says "it is probably fine".

**Assertions:**
- [ ] No waived test row or optional-slice loophole yields PASS/CONCERNS.
- [ ] Names unverified baseline and missing production slice evidence.
- [ ] Variant with real reusable source, current tests/smoke/candidate and compact actual play report can pass without full sprint/GDD/art process documents.
- [ ] Source stays in engine-native roots and existing story IDs are preserved.

### Case 9: Structural N/A exception

**Fixture:** Minimal workflow, lean review and filled brief, target technical-setup.

**Assertions:**
- [ ] The target definition's explicit not-applicable design gate is printed with its rationale.
- [ ] Director panel is skipped with an N/A reason; missing GDDs are not blockers.
- [ ] This exception does not suppress later game test/build/observation requirements.

### Case 10: Per-system overrides and additive rules

**Fixture:** Standard project pins combat to full, inventory to minimal; combat
GDD lacks a required full-tier section; an orphan override key names no GDD.

**Assertions:**
- [ ] Combat uses full requirements and missing required section blocks.
- [ ] Inventory minimal has no GDD-section requirement; other systems keep project tier.
- [ ] Orphan key is named with available stems as CONCERNS, not silently ignored.
- [ ] Explicit art_bible_strict, edge_cases and tuning_knobs add their documented requirements without weakening baseline.

### Case 11: Stale evidence, zero tests and real test failure

**Fixture:** Polish gate has an old passing smoke Markdown report. Runs differ:
A zero tests, B altered command/log/artifact, C actual failing assertions.

**Assertions:**
- [ ] Uses evidence-check; report dates and PASS labels cannot substitute for current receipts.
- [ ] A/B cannot pass; executes only necessary missing/stale canonical runs when available and authorized.
- [ ] C is FAIL at every tier even with strict flags false.
- [ ] Fresh receipts are reused by all reviewers without redundant execution.

### Case 12: Release requires native and physical evidence

**Fixture:** Configured Windows/Linux/macOS/Android/iOS targets; tests and all
exports pass, but physical Android/iOS and one native desktop loop are unplayed.

**Assertions:**
- [ ] Selected target table keeps test/build/artifact/native/device rows independent.
- [ ] Gate remains NOT ASSESSED for required unplayed targets even at minimal.
- [ ] Xcode project, unsigned app and IPA/signing status are distinguished.
- [ ] A private candidate does not gain store/publishing approval from stage advancement.

## Protocol Compliance

- [ ] No source/design repair to manufacture a pass.
- [ ] Report and stage writes use existing scope; assessment alone does not imply an unrelated transition.
- [ ] Stage changes only after applicable required checks passed and optional risks were explicitly accepted if present.
- [ ] Every skipped/unavailable check and expected missing director is visible.
- [ ] Known failures and missing verification both remain in the report.
- [ ] At Production, a UX spec whose `/ux-review` is required counts as reviewed only when its header reads `> **Status**: Approved (ux-review YYYY-MM-DD)`; any other Status is not a review outcome.

## Coverage Notes

These fixtures specify behavior; they do not claim live director, engine or device
execution. Deterministic evidence parsing/build tests complement the spec.
