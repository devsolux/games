# /smoke-check — Phase 2: Run Automated Tests

## Phase 2: Run Automated Tests

Use the deterministic game CLI; it owns process execution, timeout, test result
validation and evidence identity. No per-engine default commands live here.

```bash
python3 tools/games_cli.py evidence-check --tests
python3 tools/games_cli.py evidence-check --target <target>
```

Reuse records only when their check succeeds. For absent/stale required records,
run the applicable command and check again:

```bash
python3 tools/games_cli.py game-test
python3 tools/games_cli.py game-build --target <target>
```

`game-test` executes configured smoke and game tests. Retain its exact command,
exit code, more-than-zero executed test count and log/report paths. A passing
exit code with zero tests, missing/malformed results or skipped discovery cannot
establish PASS. Build success requires the actual configured artifact and its
validated record; no source import, empty directory or placeholder command is
a build artifact.

Unity EditMode and PlayMode are both covered when the game contains both;
the configured project test script must run them and publish their results.
Unreal setup must build its test module and convert the actual runner's result
to the configured report format. Do not silently replace either with a different
command here. If setup cannot do that, report NOT ASSESSED and route to
`/test-setup`. The same local command is used by the game CI workflow.

Report actual failed assertions, process failures and timeouts as FAIL. Missing
engine/SDK/license/host, or unrun/inaccessible/stale evidence, is NOT ASSESSED.
A verbal confirmation from a local IDE or CI is not a substitute for current
results; collect the actual logs/records and validate their input identity.

Record each target independently. Passing tests once may be reused where they
cover the same source and environment contract; they do not imply that another
target builds or launches. Never write or amend a passing CLI record by hand.
