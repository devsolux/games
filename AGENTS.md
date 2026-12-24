# Repository engineering guidance

Gamestudio is a template for creating games. Preserve its existing agent/skill
architecture and MIT attribution. Read `CLAUDE.md`, the
relevant `.claude/docs/` contracts, config consumers and behavioral specs before
changing code or instructions.

- User-approved task scope authorizes the necessary coherent multi-file changes;
  do not repeat per-file consent already covered by that scope. Host permissions
  remain enforced. Signing and publication require explicit authorization;
  commits and pushes follow the main-only rule below.
- Git: work only on `main`. Never create, switch to or push another branch, and
  open no worktrees or pull requests. Make one logical commit per independently
  reviewable change. Keep implementation, tests, documentation and generated
  output for that change together. Stage only the intended changes and check
  `git diff --cached --check` before committing. Once the relevant checks pass,
  use `git commit` with a Conventional Commits subject. When all task commits are
  ready, run `make github-push` from the clean working tree. The git `commit-msg`
  hook in `.githooks/`, enabled by `make install` or `make git-hooks`, enforces
  the message format.
  If a check fails and you cannot fix it, report it instead of pushing. Never
  force-push or rewrite pushed history.
- Keep one authority: `project.yaml` for project facts; whitelisted local settings
  for personal preferences; actual engine files for compilation; stories for
  acceptance/status; machine and observed evidence for verification.
- `tools/games/config.py` owns YAML/schema/resolution. The Bash helper preserves the
  skill-facing API. Do not reintroduce ad-hoc parsers, legacy mirrors or markdown
  configuration fallbacks.
- `tools/games_cli.py` exposes deterministic lifecycle, tests, builds and evidence.
  CI executes those commands without an LLM. Do not add another orchestrator.
- CI and releases are local. `make ci` and `make security` run only when the user
  asks. Never add a `.github/` workflow or a hook that starts them. `make release`
  rehearses a release; `make release PUBLISH=1` uploads it and needs explicit
  authorization.
- Never call an empty, skipped, failed, stale or unavailable check successful.
  A real game/target claim needs the corresponding engine/native/device evidence.
- Use the engine's actual source root. Accepted slices belong to production
  source; explicitly disposable prototypes have an extraction/rejection decision.
- Preserve existing permission deny rules and user modifications. Cleanup may
  remove only generated output the tool owns; do not use destructive Git resets.
- Before finishing run the affected meaningful regression tests and
  `git diff --check`. Run the full `make ci security` only on request or for a release. `make build` creates reproducible release archives.
  Report executed results honestly; no native platform claim from mocked fixtures.

- Optional asset production extends `/asset-spec`, `technical-artist` and
  `/asset-audit`; read `.claude/docs/asset-production.md`. Never add another game
  planner, auto-run a paid provider, self-approve art, or mistake static preflight
  for full geometry/engine/device acceptance. Keep generation out of CI.
