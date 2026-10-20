# Maintaining Games

Games has one active configuration schema and command surface. There are no
runtime compatibility aliases, automatic migration scripts, or fallback config
sources. `VERSION` remains **1.0.0**; `project.version` belongs to a game.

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
