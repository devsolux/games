# Games implementation record

This is the implementation record for the **studio distribution refactor**.
A game created from it has its own canonical brief, approved engine/targets,
stories, and implementation summary. No game premise or engine choice is
invented by this framework release.

## Established boundaries

- Preserve the 49 upstream agents, Godot/Unity/Unreal workflows, rigor modes,
  permissions, hooks, and Skill Testing Framework.
- Add only `/import-game-brief` for source normalization and provenance.
  `/start` routes, `/setup-engine` checks feasibility, existing design and story
  skills plan the game, and `/dev-story` owns implementation orchestration.
- Consolidate configuration in `project.yaml`; retain only whitelisted local
  preferences. Remove plaintext mirrors, configuration fallback documents,
  and the obsolete migration script. Policy guidance remains a policy document.
- Reuse the existing singular `platform` configuration owner. Engine files and
  exact export presets prove what is buildable; a target label does not.
- Keep CI deterministic, read-only by default, without Claude or signing keys.
  One generated `game-ci.yml` owns game tests and selected target candidates.

## Work packages and acceptance

| Package | Primary paths | Acceptance |
|---|---|---|
| Configuration | `tools/games/config.py`, `.claude/hooks/yaml-helper.sh`, effects map | Strict shared parser; rigor precedence preserved; no local engine/target bypass; malformed input diagnosed |
| Brief and planning handoff | `start`, `import-game-brief`, `setup-engine`, `create-stories` skills | Immutable source/provenance, unresolved contradictions, one canonical design input and story status authority |
| Delivery and quality | `dev-story`, `story-done`, `vertical-slice`, QA/release skills | Production source ownership; required executed tests, source-bound evidence, native/device acceptance independent of compile success |
| Deterministic lifecycle | `Makefile`, `tools/` | Isolated installation, executable checks, reproducible archives, protected cleanup and template initialization |
| Target tooling and CI | `tools/games/game.py`, `tools/games/ci.py`, test-setup | Validated target/preset, actual tool version and host checks, nonempty native artifact checks, one generated game workflow |
| Regression and release | `tests/framework/`, Skill Testing Framework, docs | Executed regression suite, framework catalog integrity, no obsolete runtime mirrors, complete 1.0.0 version/provenance |

## Same-version Games integration

The supplied 1.0.0 archive is the update baseline; no original working tree is
overwritten. Active project/package names and retained behavioral QA paths are
renamed coherently while keeping the framework release at 1.0.0 and preserving
attribution.

Optional asset production extends existing spec/technical-artist/audit owners.
`tools/games/assets.py` owns generation requests, explicit handoff and retained
evidence; `tools/codeverse_bridge.py` verifies the external documented entry
point/source pin; `tools/games/glb.py` owns narrow static geometry measurement.
`tools/games/process.py` is the shared deterministic subprocess owner for both
game and asset execution. No stage duplicates game planning or final art approval.

The external producer is not bundled. It is disabled until configured and
explicitly authorized, never invoked by CI. Retained candidate source is data
during offline verification. Scope and schemas are in `docs/ASSET_PIPELINE.md`.

## Framework verification

Run `make install`, `make doctor`, `make check`, and `make build`. Test
configuration errors, target mismatch, unsafe artifact paths, zero-test reports,
failed commands, stale evidence, safe cleanup, template installation, CI drift,
and archive reproducibility. Retain the human-reviewed skill specifications;
deterministic tests do not claim to exercise Claude's semantic decisions.

## Game platform gates

The template begins without an engine or selected targets. After a game owner
approves those decisions, run `/setup-engine` and `/test-setup`, then use the
same `game-test` and `game-build --target` entry points locally and in CI.
Godot/GDScript is the first built-in export adapter. Unity and Unreal retain
their existing workflows and require committed, verified target build scripts
and provisioned editors/licenses. MonoGame remains conditional on a real game
requirement; it is not added speculatively.

Windows/Linux require native executables and included content; macOS requires
an app bundle and native launch; Android requires an inspected candidate APK
and emulator/device acceptance; iOS requires macOS/Xcode, an unsigned build,
and separately signed physical-device acceptance. Tooling must report missing
prerequisites as blocked. No repository or YAML check proves device readiness.

## Outstanding external acceptance

The working environment has Python, Git, Bash and Make, but no Claude CLI,
Godot/Unity/Unreal editor, live 3DCodeVerse/Blender toolchain, Android device, macOS/Xcode host, or iOS device.
Engine exports, native gameplay, hosted GitHub Actions, physical-device tests,
signing and publication therefore require the corresponding environment and
explicit authorization where applicable. They remain unverified rather than
being represented by fabricated success records.
