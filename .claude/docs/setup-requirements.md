# Setup Requirements

Run framework commands from the repository root. Install the Python environment
before starting config-dependent skills or hooks:

```bash
make install
make doctor
make check
```

The equivalent installation without Make is `python3 tools/bootstrap.py install`.
After installation, use `.venv/bin/python tools/games_cli.py doctor` on POSIX or
`.venv/Scripts/python.exe tools/games_cli.py doctor` in Git Bash on Windows.
`make build` checks the framework and packages the versioned studio template.
It does not compile a game; `make game-build TARGET=<target>` does that after
game setup.

## Required framework tools

| Tool | Purpose | Setup |
|---|---|---|
| Git | Source history, changed-file inspection and reproducible project identity | [Git installation](https://git-scm.com/downloads) |
| Python 3.10 or newer, with `venv` and `pip` | Shared strict configuration parser, framework validation, packaging and game command runner | [Python downloads](https://www.python.org/downloads/); install your distribution's `venv` package if it is separate |
| PyYAML 6.0.3 | Safe YAML parsing with the project's duplicate-key and schema checks | `make install` installs the exact pin in `requirements.txt` inside `.venv` |
| jsonschema 4.26.0 | Offline portable plugin manifest tests | `make install` installs the exact pin in `requirements.txt` inside `.venv` |
| Bash | The event hooks and shared skill configuration bridge | Use an available Bash shell on macOS/Linux; on Windows provide Git Bash, WSL Bash or another supported Bash environment |
| GNU Make | The documented `make` command surface | Install through your host's package manager; the Python entry points remain available without it |
| pre-commit, gitleaks, trivy | The commit and push gates in `.githooks/`; a missing tool blocks the commit or push | `make ci-tools` (Homebrew), or your own package manager |
| GitHub CLI (`gh`) | Publishes a release with `make release PUBLISH=1` | [GitHub CLI](https://cli.github.com), then `make github-auth` |
| Docker | Optional: `make ci-linux` runs the framework checks on Linux | [Docker installation](https://docs.docker.com/get-docker/) |
| Claude Code | Interactive studio agents and slash commands | Follow the current [official setup instructions](https://code.claude.com/docs/en/setup) |

Claude Code is needed for interactive skills, not for framework tests and
packaging. The repository does not require Node.js or npm. Follow the install
requirements for the Claude Code distribution you choose.

The config bridge finds the checkout's virtual environment first, then a
compatible `python3`, `python` or `py` executable. `GAMES_PYTHON` can select an
explicit interpreter with the pinned dependencies. Missing Python/PyYAML or
invalid YAML produces a named configuration error. A session bootstrap can
still explain how to repair it; validation and dependent builds fail instead
of silently selecting defaults.

## Optional tools

`jq` improves JSON input handling in the Bash event hooks. Install it from
[jq's download instructions](https://jqlang.org/download/) if desired. Existing
hooks retain their limited text-parser fallbacks when it is absent. Treat a
hook's explicit skipped-check warning as a gap; optional JSON convenience
tools do not replace the required Python config or data validation.

Engine editors, export templates, test runners, compilers, SDKs, signing tools
and devices are required only for the game and targets you select. Their
absence does not prevent packaging the studio template.

## Host and target setup

The framework supports the Python command surface on Windows, macOS and Linux.
Use Bash and GNU Make when exercising its Bash hooks and Makefile. A working
host environment alone does not establish game target support.

On Windows, verify that the environment launching the hooks can find `bash`.
Current Claude Code supports installation without Git Bash, but this
repository's hook commands explicitly invoke Bash. If using a configured Bash
path in Claude Code, follow its current official setup guidance. For Make in
Git Bash, `make install PYTHON=python` is available when the launcher is named
`python`; use the Python entry points directly if Make is unavailable.

`/setup-engine` records one exact engine version, selected `platform.targets`,
the primary test target and real target profiles in committed `project.yaml`.
`/test-setup` creates the deterministic test command, JUnit report and generated
local CI settings. Then use:

```bash
make game-validate
.venv/bin/python tools/games_cli.py doctor --game --target linux-x64
make game-test
make game-build TARGET=linux-x64
```

Replace the target and Python path with the selected target and host path.
Validation checks configuration and project files; the game doctor checks
actual local toolchain prerequisites. Native desktop observation requires the
target OS and graphics environment. Android and iOS device readiness also
requires the appropriate SDKs, package/signing prerequisites and physical
devices. An iOS export needs the configured macOS/Xcode build path. Report
unavailable stages as NOT VERIFIED, as described in
`.claude/docs/verification-evidence.md`.

CI consumes committed configuration, ignores `project.local.yaml`, and uses
the same command runner. Local configuration cannot change engine, platforms,
build profiles or test commands.

## Verify the installation

```bash
git --version
bash --version
make --version
python3 --version
claude --version
claude doctor
make doctor
make check
```

Use the appropriate Python launcher on your host. `make check` covers the
executable framework regression suite and structural checks. The Markdown
skill specifications additionally require an actual Claude Code `/skill-test`
run to assess interactive behavior; a Python test pass does not claim that run.

## Permissions and personal settings

The committed `.claude/settings.json` retains `permissions.defaultMode:
"default"`, hook registrations and deny rules. Keep those controls in place.
Inspect the active permission mode and loaded project settings in your Claude
Code session; a written skill instruction is not a substitute for the host's
permission system. Launching from the repository root also makes the relative
paths used by the project commands explicit.

Machine-specific Claude preferences belong in the gitignored
`.claude/settings.local.json`. The application's supported settings and
permission precedence can change, so use the current
[Claude Code permissions documentation](https://code.claude.com/docs/en/permissions)
and [setup documentation](https://code.claude.com/docs/en/setup) before changing
them. Project behavior overrides belong in `project.local.yaml` only when the
canonical config allowlist permits the key; see `.claude/docs/config-resolution.md`.
