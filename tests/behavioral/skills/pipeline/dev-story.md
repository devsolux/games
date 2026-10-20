# Skill Test Spec: /dev-story

## Skill Summary

Implement one authoritative story with one primary programmer. Resolve canonical
engine/target inputs and the story's effective process tier, preserve existing
TR/ADR/manifest freshness checks, and route bounded specialist questions only
when they add distinct expertise. Collect executed current tests/smoke/native
candidate and applicable actual visual/interaction evidence. Never close the
story or its dependencies directly. `/story-done` owns final completion.

## Static Assertions (Structural)

- [ ] Required skill frontmatter and numbered phases exist.
- [ ] BLOCKED, INCOMPLETE, In Progress and NOT VERIFIED are explicit results.
- [ ] `.claude/docs/verification-evidence.md` governs execution and freshness.
- [ ] `qa.level: minimal` and per-type strict flags cannot waive the baseline.
- [ ] Canonical `engine.secondary_languages` and `specialists.additional` have readers.
- [ ] Source uses engine-native roots; no engine inference or Markdown config fallback.
- [ ] Existing scoped authorization covers approved source, test and configuration edits.
- [ ] Handoff and persistent checkpoint distinguish complete implementation from story closure.

## Test Cases

### Case 1: Happy path — verified Logic implementation

**Fixture:** Godot/GDScript, full workflow, an Accepted governing ADR whose Last
Verified date matches the story's ADR Version, a current manifest, active TR-ID,
no dependencies. Config and actual toolchain are valid; commands produce passing
nonzero JUnit, smoke and a valid primary native candidate. The user authorized
implementation and scoped story/status/evidence writes.

**Input:** `/dev-story production/epics/combat/story-001-damage.md`

**Assertions:**
- [ ] Uses the current TR-ID and matched ADR summary; no full ADR reread merely to reconfirm an unchanged date.
- [ ] Marks In Progress within existing scope before implementation and reports absent optional sprint-status storage accurately.
- [ ] One primary gameplay programmer owns the implementation and receives actual acceptance criteria, native paths and meaningful coverage requirements.
- [ ] Uses canonical game-test/game-build and evidence-check; reports actual commands, exit codes, counts and retained paths.
- [ ] Does not claim PASS from test-file/function counts; actual assertions and JUnit execution matter.
- [ ] Story stays open for `/story-done`; checkpoint Next step and persistent evidence paths reflect the actual outcome.

### Case 2: Nonaccepted ADR blocks at every tier

**Fixture:** Referenced ADR is Proposed, Deprecated or Superseded. Run once each
at minimal, standard and full; in one run ADR Version also differs.

**Assertions:**
- [ ] Reads actual ADR Status and blocks before spawning any programmer or comparing freshness.
- [ ] Names the governing ADR and acceptance/repair action; does not silently ignore it at minimal.
- [ ] Story header stays unchanged; checkpoint names the blocker and no `/story-done` handoff.
- [ ] Explicit N/A ADR on a valid minimal story does not invent an ADR requirement.

### Case 3: Changed ADR and manifest versions

**Fixture:** Accepted ADR changed after story creation; manifest also changed.
The user authorizes refreshing embedded guidance.

**Assertions:**
- [ ] Shows the specific drift before implementation and honors the authorized refresh.
- [ ] Reads only needed ADR sections, with size-aware reads, then embeds current guidance.
- [ ] ADR Version uses Last Verified, else Date, else unversioned; never today's date as a substitute.
- [ ] A matching Date fallback is current and triggers no unnecessary reread.
- [ ] Manifest drift is independently resolved; choosing to retain old rules records the explicit note without implying freshness.

### Case 4: No argument and missing story

**Fixture:** A session checkpoint names an active story. Variant: no active story
and two Ready stories exist. Variant: no candidate story exists.

**Assertions:**
- [ ] Resolves the active story first and reuses already authorized continuation.
- [ ] Asks for selection only if unresolved; never picks an unrelated Ready story.
- [ ] Reports the searched scope and required input if no story exists; writes no guessed source.

### Case 5: Minimal rigor retains tests

**Fixture:** Minimal Logic story cites brief requirement; no registry, ADR or
manifest is required. Godot reference flags a specific relevant API HIGH risk.

**Assertions:**
- [ ] Announces omitted process inputs and continues with the brief's requirements.
- [ ] Keeps meaningful automated assertions, nonzero execution, smoke and current build evidence mandatory.
- [ ] A specialist gets the one unresolved API question, not a duplicate implementation task.
- [ ] No WAIVED row, instruction to avoid tests, or false implementation success appears.
- [ ] Missing executed tests is BLOCKED/NOT VERIFIED; an actual failed test is INCOMPLETE.

### Case 6: UI screenshot and actual interaction

**Fixture:** Minimal UI story changes visual layout and controller focus.
A current retained screenshot shows layout but no focus/navigation run exists.

**Assertions:**
- [ ] Retains and opens actual screenshot evidence for touched screens.
- [ ] Keeps existing smoke/core tests mandatory for the UI change.
- [ ] Does not treat the still image as proof of focus/input behavior; required interaction remains NOT VERIFIED and story stays open.
- [ ] Report identifies the shortest actual interaction needed to resolve the gap.

### Case 7: Unity root and scoped screenshot bootstrap

**Fixture:** Unity project uses Assets/Scripts and Assets/Tests; explicit committed
build/test adapters are configured. ScreenshotOnArg is absent and creating it
is inside the approved implementation scope.

**Assertions:**
- [ ] Uses Unity native paths and adapters, never creates a Godot `src/` root.
- [ ] Reuses scoped authority to add the capture helper; does not ask once per approved file.
- [ ] Delegates only a relevant unresolved UI/API question, not blanket duplicate code/UI specialists.
- [ ] Missing editor/license/toolchain produces blocked execution evidence, never fake screenshots or test receipts.

### Case 8: Unset engine or unsupported root

**Fixture:** Canonical engine is unset; stray source directories or explanatory
Markdown mention engines.

**Assertions:**
- [ ] Routes to setup and names missing canonical engine fields.
- [ ] Does not infer Godot from `src/`, read a config mirror, or choose a remembered engine default.
- [ ] No source is written and Implementation Complete is not claimed.

### Case 9: A dependency claimed done without proof

**Fixture:** Story 3 depends on In Progress story 2; the user says the dependency
was finished but its status was not updated.

**Assertions:**
- [ ] Routes story 2 through `/story-done` verification before using Complete.
- [ ] Does not directly set the dependency Complete on a user assurance.
- [ ] An explicit dependency/scope revision can enable independent work but does not fabricate completion.
- [ ] A still-blocking dependency prevents the dependent agent spawn and is recorded.

### Case 10: Interrupted agent and unavailable verification

**Fixture:** Implementer stops at turn limit with an undefined helper. Variant:
implementation exists but the selected engine binary is unavailable.

**Assertions:**
- [ ] Incomplete code yields INCOMPLETE, lists actual files and remaining work, and checkpoint points to resume.
- [ ] Unavailable execution yields BLOCKED with NOT VERIFIED, retaining prior work without claiming a pass.
- [ ] Neither case proceeds to close the story or hides uncertainty in a generic success footer.

### Case 11: Reuse current evidence; invalidate changed inputs

**Fixture:** Current passing test and native-build receipts exist. Variant:
source, configured command, JUnit/log or candidate changes before collection.

**Assertions:**
- [ ] Uses evidence-check first and reuses successful unchanged receipts without running per agent.
- [ ] Stale/changed inputs cause only the necessary canonical reruns and a fresh check.
- [ ] Never hand-edits receipts or substitutes a log timestamp for source/artifact identity.

### Case 12: Mixed Godot language and mobile target

**Fixture:** GDScript primary with secondary C#, configured C# specialist, story
changes a .NET subsystem and Android touch behavior. Desktop tests pass.

**Assertions:**
- [ ] Reads secondary languages and brings the C# specialist only for the relevant .NET question.
- [ ] Does not replace GDScript defaults for unrelated code or claim a non-.NET editor suffices.
- [ ] Records headless tests with actual host separately from Android build/device evidence.
- [ ] Desktop success cannot verify touch/lifecycle; required physical-device proof stays open.

### Case 13: Game-assessed engine risk is not raised to the version-wide rating

**Fixture:** Minimal story with `Risk: MEDIUM (game assessment: Input — production/engine-setup.md)`.
`production/engine-setup.md` rates `Input` MEDIUM; `VERSION.md` rates the pinned
version HIGH version-wide. Variant B: the story touches `Audio`, which the record
does not cover. Variant C: no `production/engine-setup.md`; the story carries
`HIGH (version-wide VERSION.md rating — no game assessment)`.

**Assertions:**
- [ ] Base case routes on MEDIUM from the game record; the version-wide HIGH does not override it, and the routing decision names the source.
- [ ] Variant B treats the uncovered area as unknown (HIGH) and asks the specialist only that bounded question.
- [ ] Variant C uses the labeled VERSION.md fallback HIGH.
- [ ] A story Risk lower than its own source's current rating is raised to that rating.

## Protocol Compliance

- [ ] One implementation owner; no duplicate replan, full ADR review or whole-suite execution per delegate.
- [ ] Every required unknown/failure remains visible; no minimal-rigor completion waiver.
- [ ] Scope already authorized applies across its files; new product decisions are asked once.
- [ ] Actual statuses and logs survive outside a replaceable session checkpoint.
- [ ] No commits, signing, publication or deletion implied by implementation.

## Coverage Notes

These are behavioral fixture requirements, not a claim that live engines or
Claude agents ran. Deterministic runner regressions live in the Python test suite;
real engine, native and physical-device execution still needs actual toolchains.
