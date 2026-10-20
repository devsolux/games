# /setup-engine — Section 7: Sourced Engine Reference Docs

Read `docs/engine-reference/<engine>/VERSION.md` before changing it. Preserve
curated references and historical migration notes; update only the selected
engine's current pin, sourced findings, relevant module notes and actual
verification dates. The selected engine must match `project.yaml` and the
`CLAUDE.md` import.

## Source every new factual claim

Fetch official documentation for the exact engine version and relevant platform.
Record source URL and verified date. For unavailable facts use
`NOT SOURCEABLE — <fact> is not covered by <source/path>`; a material gap forces
NOT ASSESSED in the affected setup/target result. Never substitute training data
for a missing engine/API fact. Label any inference explicitly.

## Maintain the existing reference set

- Missing VERSION.md: create it within authorized setup scope, naming exact
  Engine Version, Project Pinned date, Installed at pin time probe result,
  current Risk Level and its evidence, and Last Docs Verified when fetched.
- Matching version: keep existing material; record the actual installation
  probe and only refresh source dates for checks performed in this run.
- Older pin: append verified breaking/deprecated API changes and migration
  notes. Preserve older spans that existing games may need.
- Newer pin or conflicting project settings: surface the inconsistency before
  downgrading anything. Use the already approved version decision or ask the
  owner when authority is unclear.

Reuse `breaking-changes.md`, `deprecated-apis.md`,
`current-best-practices.md` and relevant `modules/` entries. Add a module only
when the game uses that capability and existing coverage is missing. Do not
create empty scaffolds or rewrite every reference as setup ceremony.

The setup changeset approval covers its named reference edits. If those files
were outside the authorized scope, show the proposed additions and ask "May I
write these engine reference updates?" once. A date stamp without an executed
source check is forbidden. Record unavailable installed versions and sources
explicitly rather than claiming the project is verified.
