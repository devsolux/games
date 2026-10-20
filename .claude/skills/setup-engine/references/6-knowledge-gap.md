# /setup-engine — Section 6: API Knowledge Risk

Assess the **selected version and the APIs/platforms this game needs** against
available official documentation and current project evidence. Do not copy a
fixed model-training cutoff from this template; different sessions can use
different models and reference coverage can be incomplete at any version.

Use the existing risk vocabulary:

- `LOW`: relevant APIs are documented for the selected version and verified
  project usage establishes the required behavior.
- `MEDIUM`: documentation is available but relevant changed behavior or native
  target integration still needs verification.
- `HIGH`: material API/version/platform changes are not yet verified or known
  incompatibilities require migration.
- `NOT ASSESSED`: required references or project/toolchain evidence could not be
  inspected. Name them; downstream specialist routing treats unknown as HIGH.

Report the reason and sources. A release date before some model cutoff does not
prove API knowledge or engine compatibility.

**Persist it per area.** Write the result to the `API knowledge risk` section of
the game's setup record, `production/engine-setup.md` (format in Section 12):
an overall rating plus one row per engine area this game uses (for example
input, 2D physics/collision, UI text, rendering, export target), each with the
APIs/features concerned, its rating, the reason and the sources. Name areas so a
story can be matched to them; `/create-stories` sets each story's Risk from the
rows for the areas that story touches. An area this run could not inspect is
`NOT ASSESSED`, never omitted.

This assessment is game-specific. `docs/engine-reference/<engine>/VERSION.md`
keeps the framework's version-wide rating; do not rewrite that rating to fit one
game. If this run's sourced checks show a version-wide fact in it is wrong,
surface that as a Section 7 reference finding. Historical notes there may remain
clearly historical, never override current engine or target facts.
