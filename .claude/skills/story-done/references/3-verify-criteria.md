# /story-done — Phase 3: Verify Acceptance Criteria

> Part of `/story-done`. The shared contract is
> `.claude/docs/verification-evidence.md`; it applies at every `qa.level`.

## Phase 3: Verify Acceptance Criteria

### 1. Verify current execution evidence

Resolve the code/test roots and `platform.primary_test_target` from canonical
configuration. An unresolved root or target is NOT ASSESSED; never guess `src/`
or use `tests/` for every engine. Read the story's persistent evidence paths,
not only `production/session-state/active.md`, which another story may replace.

Run:

```bash
python3 tools/games_cli.py evidence-check --target <primary_test_target>
```

This read-only command validates current test/smoke and target-build records,
source/config/command identity, logs and artifact hashes. If valid, consume the
records without executing the same commands again. If absent or stale, execute
the required `python3 tools/games_cli.py game-test` and/or
`python3 tools/games_cli.py game-build --target <primary_test_target>` when available
and authorized, then check again. Do not add a second command path.

Record the actual result, exit code, number of tests executed and evidence
paths. More than zero tests must execute. A test that exists but fails, is
skipped, or has never run does not verify a criterion. A known failed assertion
or build is BLOCKED. Missing toolchain, inaccessible record or stale evidence
is NOT ASSESSED with its reason. Do not accept a verbal “tests passed” as a
substitute for the current result records.

### 2. Verify each acceptance criterion

Read each criterion in full and choose the appropriate evidence:

- File existence verifies only that a promised artifact exists. It does not
  prove behavior, test success or that an engine includes the file in its build.
- Core logic requires executed deterministic assertions for the stated behavior
  and important boundaries. Inspect the tests' assertions, not only function
  names. Use engine-native roots and the exact path in `## Test Evidence`.
- Integration criteria require executed integration evidence; a documented
  playthrough covers behavior that those tests cannot establish. Core logic
  tests remain required.
- Player-visible criteria require current retained images for each changed
  surface. Open each image with `Read` before describing it. A previous agent's
  `Run result: OBSERVED` text is a prior report until the image is inspected.
- Motion, sound, timing, input feel and lifecycle criteria require interactive
  evidence with tester, steps and results; a still image is insufficient.
- Performance criteria require measurements on the target/configuration named
  by the criterion. Do not accept “assumed” as a passing result.

For manual evidence not yet collected, request the specific missing observation
with `Yes — observed`, `No — failed`, `Not tested yet`, and retain the result's
build/artifact identity and steps in the evidence record. Do not repeat questions
already answered by a current playtest report. An empty/skipped answer is not a
passing observation.

If a required criterion needs a later playtest, mark it
`DEFERRED — requires playtest session` and keep the story open. Deferral does
not waive a criterion, regardless of what percentage is untested.

### 3. Apply story-type evidence

| Type | Required evidence at every QA level |
|---|---|
| Logic | Meaningful executed unit tests mapped to criteria |
| Integration | Executed integration checks and recorded runtime interaction where needed |
| Visual/Feel | Current retained screenshot(s), interactive evidence for feel and lead sign-off |
| UI | Current retained screenshot for each changed screen; no separate lead sign-off required |
| Config/Data | Current smoke/core-suite and primary-target build; observation where values affect a surface |

The baseline execution check in step 1 applies to every type. `testing.strict`
can make additional process checks advisory; it cannot waive any row above.
A missing Type is NOT ASSESSED until classified, not an advisory bypass.
A Visual/Feel sign-off can be by the solo developer acting as lead, but is never
invented by the reviewer. A deferred sign-off remains incomplete.

Every observation names the current source digest and candidate artifact hash,
target OS/device, date, tester, steps and retained evidence paths, per the shared
contract. Desktop screenshots do not establish mobile touch or device lifecycle.
For mobile-specific criteria require the stated emulator/simulator/device and
report any remaining physical-device gap separately.

### 4. Traceability and result

| Criterion | Evidence | Result |
|---|---|---|
| AC-1: [text] | [test result + test function] | PASS |
| AC-2: [text] | [opened screenshot + observation record] | PASS |
| AC-3: [text] | [failed test/log] | FAIL |
| AC-4: [text] | — | NOT VERIFIED — [reason] |

All required criteria must PASS or be explicitly N/A for an approved scope
reason. A failing criterion blocks; an untested, unassessable or deferred one
prevents Complete. Record known failures before unknowns. Continue read-only
deviation checks so the user receives one actionable report, then apply the
Phase 6 verdict rules.
