# Maintaining Gamestudio

`make framework-sync` never adds or replaces the ThreeNative starter game (`src/`,
`assets/`, `playtests/`, `tests/unit/`, `package.json` and the other files named in
`tools/games/distribution.py`). To move an existing game to ThreeNative, use
`/setup-engine`. For an engine upgrade, follow
`docs/engine-reference/threenative/VERSION.md`.

Gamestudio has one active configuration schema and command surface. There are no
runtime compatibility aliases, automatic migration scripts, or fallback config
sources. `framework.version` in `project.yaml` names the framework release.
`project.version` belongs to a game.

Existing games with a recorded base will see the retired root `VERSION` file
in the sync preview. Sync removes the original template copy and reports a
locally modified copy for review. Keep `framework.version` in your configured
`project.yaml` and update it there when adopting a different framework release.

Validate the actual `project.yaml` and engine export files. Keep personal
machine paths in the explicitly permitted `project.local.yaml` fields.
Never replace a configured game with the sparse template configuration.

Run `make install`, `make check`, `make game-validate`, relevant game tests, and
the affected behavioral specs. Regenerate one canonical game CI workflow only
after reviewing custom jobs. Signing, publication and store deployment remain
separate authorized operations.

Asset generation is optional and never runs during installation, build or CI.
Staged assets retain generation source, rights records and byte-bound evidence;
revalidate them after approved changes with `make assets-check`.

## Updating a game from a newer template

A game created with `make init` records the framework files it received in
`.claude/framework-base.json`. From the game's root, preview and then apply the
template's newer framework files:

```bash
make framework-sync SOURCE=../games
make framework-sync SOURCE=../games APPLY=1
```

The command runs the template's own `tools/games_cli.py`, so it works even when
the game's copy predates it. A file is updated only when the game has not
changed it since the base; a file the game changed (for example `CLAUDE.md`
after `/setup-engine`) is kept and listed, and replaced only when you name it:
`TAKE="CLAUDE.md"`. It never touches `project.yaml` or a file with uncommitted
changes, and it lists `REVIEW` lines for changes to skill or agent permissions,
hooks or `.claude/settings.json`; review those before committing. Then run
`make check` and commit the result as one `chore(framework): …` change.

A game created before the base record existed names the template commit it was
created from: `make framework-sync SOURCE=../games BASE=<commit>`. If its own
Makefile has no `framework-sync` target yet, run the template's CLI directly:
`<game>/.venv/bin/python ../games/tools/games_cli.py --root <game> framework-sync --base-ref <commit>`.
