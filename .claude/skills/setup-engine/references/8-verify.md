# /setup-engine — Section 8: Read Back and Verify

The `CLAUDE.md` engine import was written with the Section 4 changeset. Read it
back and check it matches the selected `engine.name`; do not prompt for or repeat
the same edit. Compare its version reference, `project.yaml` and native project
settings. Keep existing curated references for other engines. Read back
`production/engine-setup.md`: its pinned version matches `engine.version`, its
`Installed at pin time` field holds the Section 3 probe (or NOT DETERMINED with
the reason) and its API knowledge risk rows came from Section 6.

Run the deterministic entry points from the repository root:

```bash
python tools/games_cli.py validate --game
python tools/games_cli.py doctor --game
```

For a **managed** Godot/GDScript-only workflow also run
`python tools/games_cli.py game-ci --check`. Unity/Unreal/.NET/native workflows are
explicitly authored by `/test-setup` after their own verified provisioning;
inspect their actual canonical workflow, as well as any custom user-owned
Godot workflow, rather than invoking an unsupported
generator or reporting a managed drift check as passed.

For each selected target, run the target preflight when relevant:

```bash
python tools/games_cli.py doctor --game --target <selected-target>
```

Report exact command, exit status, host, detected version and every failed or
unperformed check. Resolve configuration/native-profile mismatches before setup
is complete. A missing binary, display, SDK, license, export template or device is
**NOT ASSESSED** or **BLOCKED** with the reason; it is never a pass.

`doctor` reports available capabilities; it does not prove gameplay or release
readiness. Build evidence comes from the actual per-target build command and
runtime/device evidence follows `.claude/docs/verification-evidence.md`.
Do not advance `docs/platform-validation.md` merely because a tool is installed,
a project parses, or game CI has been generated.
