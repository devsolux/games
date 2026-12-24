# Verification Evidence

This is the shared completion contract for `/dev-story`, `/story-done`,
`/vertical-slice`, `/smoke-check`, QA, and release checks. Process rigor changes
documentation and review depth. It never turns an unrun check into a pass.

## Responsibility and authority

- The game brief, approved stories and ADRs own requirements and scope.
- `/dev-story` implements the story and produces execution evidence.
- `tools/games_cli.py` runs the configured commands and checks evidence identity.
  It does not decide game design, approve scope, or judge screenshots.
- `/story-done` consumes current evidence and verifies the acceptance criteria.
  It runs a required check only when evidence is missing or stale; it does not
  create a second test command or repeat the implementation agent's reasoning.
- `/vertical-slice` validates a complete loop in the canonical engine project.
- Human observation owns feel, native usability and physical-device acceptance.
- The owner separately authorizes signing, publication and distribution.

No mode, local `testing.strict.<type>: false` value, reviewer approval or user request
to close a story can manufacture test execution or platform support. The owner
may explicitly revise scope or defer work to another story; record that change
and re-evaluate the remaining criteria. Keep unresolved work open otherwise.

## Minimum game verification

The following applies at `qa.level: minimal`, `standard` and `full` alike:

| Change or milestone | Required evidence |
|---|---|
| Any game source, asset or configuration change | Successful configured smoke check and the existing deterministic game test suite, with more than zero executed tests |
| Core logic, state, saves, scoring, economy or input rules | Meaningful deterministic tests for the affected criteria and boundaries; a bug fix includes a regression that fails against the bug |
| Integration behavior | Executed integration checks and a recorded playthrough where automated tests cannot establish the behavior |
| A player-visible change | Launch and retained observation of every changed surface; a screenshot proves only its visible state |
| Timing, audio, control feel or lifecycle behavior | Recorded steps, results and tester; video or a documented interactive session where a still cannot show the behavior |
| A production slice or target candidate | Successful build, inspected artifact and native launch evidence for the target being claimed |
| Android or iOS device readiness | Target-specific package/build evidence and physical-device testing; emulator/simulator evidence is recorded separately |

Do not add a new unit test solely for a text, layout or constant edit if existing
tests and the appropriate observation already cover it. Do run the applicable
baseline. Additional coverage targets, soak durations and director panels may
vary with rigor; the baseline above may not.

## One deterministic command path

Read `project.yaml` and the resolver's allowed local overrides. CI uses committed
configuration only. The approved `platform.targets` list and
`platform.primary_test_target` identify coverage; never infer five-platform
support from the framework's target vocabulary.

```bash
python3 tools/games_cli.py validate --game
python3 tools/games_cli.py doctor --game --target <target>
python3 tools/games_cli.py game-test
python3 tools/games_cli.py game-build --target <target>
python3 tools/games_cli.py evidence-check --tests
python3 tools/games_cli.py evidence-check --target <target>
python3 tools/games_cli.py game-package --target <target>
```

The corresponding entry points are `make game-validate`, `make game-test`,
`make game-build TARGET=<target>` and `make game-package TARGET=<target>`.
`make ci` runs them together, and the `pre-push`
hook runs that before each push. CI adds `--ci` to its
validation and execution commands. `/test-setup` owns the committed
scripts the configuration calls.

`commands.test` and `commands.smoke` are the authoritative verification commands;
`testing.report` identifies their test results. `build.targets.<target>` owns
the export preset or command and expected artifact under `build/<target>/`.
Do not invent shell commands, silently substitute an engine, or claim that a
successful editor import is a packaged build.

Execution records and logs live under `build/evidence/`. The CLI records the
actual command, exit code, UTC time, engine/version, source digest, test counts,
log and artifact hashes. **Never write or edit a passing execution record by
hand.** The test record identifies `target: headless` and its actual execution
host; it does not claim native or device testing on every export target. Refer
to the actual generated record paths in story evidence.

`evidence-check` does not run commands. It fails on missing, malformed, changed
or stale evidence, including source/config/command identity and referenced
log/artifact changes. A timestamp or Git commit alone does not prove freshness:
uncommitted changes matter. If it fails, report the reason and re-run the
applicable test/build command when authorized and available. Do not recreate
its digest algorithm in a skill.

## Evidence status and closure

Each required check has its own status and reason:

| Status | Meaning | Completion consequence |
|---|---|---|
| PASS | The check ran against the identified current inputs and passed | Covers only the named check |
| FAIL | A required assertion, build or observed behavior failed | BLOCKED; fix and verify again |
| NOT VERIFIED | Missing tool, host, device, input, run, log, fresh record or observation | NOT ASSESSED; identify the prerequisite |
| N/A | The check does not apply to the approved scope, with a concrete reason | Does not claim support or count as a pass |

Known failures take precedence over missing evidence. A failed tool invocation
must not be rewritten as N/A. Zero executed tests, skipped test discovery,
placeholder commands, a blank checklist and a claimed screenshot without its
file cannot establish PASS. A manual statement that tests passed is useful
context; current execution logs and results are still required.

`/story-done` requires the baseline and every in-scope acceptance criterion.
It may report COMPLETE WITH NOTES for nonblocking observations only. Untested,
deferred or failed required criteria cannot be hidden in completion notes.
Its report records the command evidence and human observations independently.

## Runtime observation record

Retain each story's observations in one folder, `production/qa/evidence/<story-slug>/`:
the evidence record `evidence.md` (from `.claude/docs/templates/test-evidence.md`)
and its screenshots, video and logs beside it. An observation that belongs to a
target rather than one story (a smoke or device check) uses
`production/qa/evidence/<target>/` the same way. Every record names:

- Story/criteria, target OS and version, device or machine and input method.
- Source digest and the build record; for a distributed candidate, artifact
  path and SHA-256. Signed/repackaged candidates have their own identity.
- Actual launch/install command or manual steps, date and tester.
- Observed results and retained image/video/log paths. Open an image before
  describing it. Preserve failures and gaps as well as successful observations.
- Whether the run was editor, packaged desktop, emulator, simulator or physical
  device. These are different observations and cannot substitute silently.

Do not run concurrent engine/editor builds in the same project, share an
emulator/device with another task, or use the same output/signing directory
from parallel jobs. A Git worktree does not isolate GPUs, ports, SDK caches or
signing identities; reserve or serialize those resources.

## Target and release evidence

Report `windows-x64`, `linux-x64`, `macos`, `android` and `ios` independently;
unselected targets are N/A — not selected. For each selected target record
configuration/toolchain, tests, build/export, artifact inspection, native
launch, visual/input/lifecycle, physical device where applicable, and signing
as separate rows or columns. One green build cannot fill the other columns.

- Desktop: inspect the package contents and launch the candidate on its native
  OS with a display/graphics stack. Headless compilation is build evidence.
- Android: identify APK versus AAB. Record installation, complete loop, touch,
  supported orientation, safe areas, back navigation, save persistence and
  background/foreground behavior. Retain emulator and representative physical
  device results separately; an AAB is not an installed application.
- iOS: distinguish exported Xcode project, Xcode build, signed device package,
  simulator run and physical iPhone/iPad run. An exported project is not an IPA.
  Record touch, safe areas, supported orientation, interruptions, resume and
  saves on the final device candidate. macOS/Xcode and signing prerequisites
  remain explicit blockers until provisioned.

Package inspection includes expected executable/content, assets, package type,
size and hash. Keep secrets out of logs, evidence, PR workflows and artifacts.
Unsigned candidate success never means signed release or store acceptance.
Store requirements apply only to the intended distribution route; private
device testing does not implicitly request store submission.

Use `game-package --target <target>` to transfer a verified unsigned candidate.
It checks current evidence first and writes
`build/packages/game-<target>-unsigned.tar.gz` plus its `.sha256` file. The
archive keeps repo-relative native files, receipts, prerequisite JUnit results
and logs, preserving executable permission bits and rejecting symlinks. It is
byte-preserving transport for the assessed candidate, not new runtime/device or
release approval. CI uploads this archive and checksum after the relevant runs.

Before cleaning `build/`, retain the archive/evidence needed in the authorized
CI artifact or release record. If local logs/packages are removed, checks that
need them become NOT VERIFIED until restored from the retained package or
reproduced. Never place signing credentials or secrets in candidate evidence.
