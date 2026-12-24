# Gamestudio changelog

## Unreleased

### Security

- Update Vite to 8.2.6 in the starter game. Vite 8.2.0, which v2.0.0 ships, has a
  critical remote code execution flaw (CVE-2026-140097). Existing games: set the same
  `vite` version and `overrides` in `package.json`, then run
  `npm install --ignore-scripts`.
- Force fixed versions of `sharp` and `@modelcontextprotocol/sdk`.

### Changed

- CI, builds and releases run locally. The `pre-push` git hook runs `make ci` and
  `make security`, and the `pre-commit` hook runs fast checks. Both block when a tool is
  missing: run `make ci-tools` once.
- **Breaking:** `.github/` and `make game-ci` are gone, and `make lint` rejects a hosted
  workflow. Existing games: remove `.github/workflows/`, and move a job you still need
  to a local command.

### Added

- `make release` rehearses a GitHub release from your machine, for the template or a
  game. `make release PUBLISH=1` uploads it and verifies the uploaded files.
- `make ci`, `security`, `audit`, `ci-linux` and `ci-tools`.
- `make clean-all` removes everything installed and generated, and keeps your files.
- `make game-install`, `game-dev`, `game-playtest` and `game-doctor`.

### Fixed

- `make install check` in one command uses the new environment.
- `make github-push GITHUB_COMMIT_MSG=...` accepts quotes and no longer runs them as
  shell code. It needs Git only, not the GitHub CLI.
- A missing `TARGET`, `DEST` or similar argument shows an example command.
- `make help` lists the Git and GitHub commands.

## v2.0.0 — 2026-12-24

### Added

- ThreeNative 0.3.43 is the default engine, with a starter scene, the `web` target,
  a build adapter, hosted CI, browser playtests and an engine reference.

### Changed

- The game runs on ThreeNative's C++/Wasm engine only. The build removes the
  Three.js fallback, refuses `three` imports in `src/`, and fails if an unreviewed
  Three.js module is bundled. A browser without WebGPU shows a message.
- `make framework-sync` leaves the starter game's files to the game. It does not add
  them to games on another engine.
- **Breaking:** asset requests no longer accept the 3DCodeVerse `threejs` language or
  the `scene` track.

### Packaging

- Build a dedicated Agent Plugins 1.0.0 archive for Codex CLI, Antigravity
  CLI, Copilot CLI and VS Code from the shared `estimate` skill. The Claude
  Code archive keeps its existing install ID and native skill metadata.
- Validate the portable manifest offline against a pinned official schema.

## v1.0.0 — 2026-12-07

### Added

- A reproducible multi-host plugin package ships the shared read-only
  `estimate` skill for local distribution.

### Changed

- Gamestudio is the public name of the framework and its packaged skill.
  Existing installations continue to use the `games` package identifier.
- `make clean` removes managed builds and distributions, Python bytecode, and
  tagged project caches.

### Fixed

- Framework archives, manifest versions and sync provenance read
  `project.yaml` directly. The root `VERSION` file has been retired.
- Godot: `project.godot` with a real `[input]` map, `x.y.0` engine versions
  (reported as `4.3.stable`) and `uid://` main scenes now validate. Import-generated
  `*.uid`/`*.import` sidecars fail with that cause instead of "source changed".
- Evidence identity: source folders named `build/`, `reports/`, `dist/` etc. below
  the root are hashed again (edits there no longer leave stale evidence "fresh");
  private-file filtering is case-insensitive; report inventories sort portably.
- Config: no `OverflowError`/`RecursionError` tracebacks; a crashing config can no
  longer drop an always-ask approval; `resolve_config --keys … <system>` works.
- CLI: malformed archives, plists, YAML and huge numbers report `ERROR:`;
  unconfigured projects no longer create `build/`; a held lock names its PID.
- Assets: cross-Python float drift in GLB measurements, nested forged receipts,
  crash-safe staging/collection, OS junk files, Godot `.gdignore`, case-insensitive
  secrets, portable review timestamps and machine paths in receipts.
- Hooks (bash 3.2/macOS): `set -u` crash in `yaml-helper.sh`; an unreadable config
  is reported as such instead of "NEW PROJECT", `standard` tier or a guessed
  stage; git commit aliases are checked; push warnings follow refspecs;
  notifications work on macOS and Linux.
- Instructions: flaky-test quarantine no longer makes CI "green"; `/ux-review`
  approval has a checkable record; no markdown config fallbacks in `/test-helpers`
  or `/perf-profile`; `/start` validates what it writes; stale docs corrected.
- Makefile: no automatic `.git/index.lock` deletion; `python` on Windows;
  `GITHUB_REPO` defaults to the folder name.

## 1.0.0 template baseline — 2026-10-17

This is the requested same-version integration and project rename, based on the
supplied 1.0.0 distribution. It is not a new numerical release or a claim that
all native game/platform acceptance has completed.

### Added

- Optional 3DCodeVerse console adapter using a separately provisioned,
  operator-reviewed exact Git pin and external Python environment.
- Preview-first `asset-generate`, explicit live execution authorization and a
  CI block; literal argv, unique workspace, timeout and execution receipts.
- Deterministic explicit-output collection, supported static GLB preflight,
  source/render/report provenance, declared-license allowlist and hash-bound review.
- Non-overwriting raw GLB staging with retained evidence under `artifacts/assets/`;
  offline revalidation in audits, game validation, source packaging and initialization.
- Asset environment inspection, safe request/handoff/pending-review templates,
  production/security/licensing documentation and executable offline regressions.
- Preserved asset logs/reports through Git-backed and filesystem source packaging,
  with independent archive roundtrip verification.

### Renamed and consolidated

- Active project/package/distribution branding is **Games**, version **1.0.0**.
- Python package: `tools/games/`; public CLI: `tools/games_cli.py`.
- Environment variables and output ownership markers use Games names.
- Behavioral QA lives under `tests/behavioral/`, alongside `tests/framework/`.
- Existing game and asset commands share the process execution/timeout owner.
- Existing `/asset-spec`, `technical-artist` and `/asset-audit` own the optional
  production path; all 49 agents and 75 skills are retained. No extra planner.
- README, Makefile, CI names, documentation, catalogs and examples use current paths.

### Removed or corrected

- Old active project/package aliases, obsolete naming/path conventions, stale
  extracted source manifest and superseded migration instructions.
- Invalid upstream-derived Games repository links and inherited unsupported
  security response-time promises.
- The technical-artist's blanket asset-creation prohibition; approved procedural
  candidates are allowed, independent final art approval remains forbidden.
- Descriptions claiming asset specs only ever produce prompt text.
- No duplicated parser, legacy config mirrors, extra orchestration or auto-provider
  installation was introduced. Original license and required attribution remain.

### Preserved from the supplied distribution

Make installation/build/clean/init lifecycle, strict shared project configuration,
brief import, target-aware engine builds, existing skills/agents, rigor modes,
permissions, executable game evidence, one game CI path, reproducible archives
and separate native/device/release gates.

### Acceptance boundary

Executable tests use labeled synthetic producer/geometry fixtures. Real
3DCodeVerse generation, renderer execution, full format/geometry checks, engine
imports, native/device behavior and hosted CI remain external acceptance gates.
See `docs/VALIDATION.md` for the actual executed results and limitations.
