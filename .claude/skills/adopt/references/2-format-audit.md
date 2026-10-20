# /adopt — Phase 2: Format Audit

> Part of `/adopt`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## Phase 2: Format Audit

**In this file:**

- 2a: GDD Format Audit
- 2b: ADR Format Audit
- 2c: systems-index.md Format Audit
- 2d: Story Format Audit
- 2e: Infrastructure Audit
- 2f: Project Config Audit
- 2g: Canonical configuration compatibility

For each artifact type in scope (based on argument mode **and the resolved
workflow tier**), check not just that the file exists but that it contains the
internal structure the template requires. At `minimal`, scope the audit to
`design/game-brief.md` — do not audit for GDDs, ADRs, or UX specs (they are not expected).
Universal story fields, native engine/test/CI readiness, project config and
source authority checks run at every tier. Documentation tiers do not waive
mandatory verification.

### 2a: GDD Format Audit

**Gather section presence deterministically — do not read the GDDs to count
headings.** For each GDD discovered in Phase 1, pass its path explicitly to the
structure-check script:

```
Bash: bash .claude/scripts/gdd-structure-check.sh [path-to-gdd]
```

**Pass paths one at a time; do not invoke it bare.** The no-argument form sweeps
`design/gdd/` only, and a brownfield project's GDDs are not guaranteed to live
there — pass whatever paths Phase 1 found. The script prints a `PRESENT:` list
and, when applicable, an `ABSENT:` list per file. It reports **presence only**
and makes no REQUIRED/ADVISORY judgment (that is the tier logic below), and it
already accepts `## Detailed Design` as satisfying the `Detailed Rules`
requirement, so do not flag that alias as missing.

If the script prints `Not found:` for a path or errors, that is a **discovery
failure, not a format gap** — report it as "could not audit [path]" and do not
count it as a missing-sections finding.

**Then apply the workflow tier** resolved above to each file's PRESENT/ABSENT
lists. Which sections are **required** (a miss = gap) vs **advisory** (a miss =
informational):
- **`full`** — all 8 sections are required.
- **`standard`** — the 5 required (Overview, Detailed Rules, Edge Cases,
  Dependencies, Acceptance Criteria) + Formulas for any system that defines
  numeric rules (rates, curves, thresholds, costs — the system's `Category` is a
  hint, not the test); Player Fantasy and Tuning Knobs are advisory.
- **`minimal`** — GDDs are not expected; audit `design/game-brief.md` instead,
  against `.claude/docs/templates/game-brief.md`: each of the six required fields
  present and not a placeholder; the three one-liners advisory; imported requirement/acceptance/provenance
  sections remain intact even if the brief exceeds one page. Any GDD that
  does exist is checked at the `standard` bar, advisorily.

The script's 8 canonical labels are: Overview, Player Fantasy, Detailed Rules,
Formulas, Edge Cases, Dependencies, Tuning Knobs, Acceptance Criteria.

A section reported PRESENT can still be an empty heading. For each GDD, also
record with a targeted grep (not a full read):
- Placeholder-only sections — `Grep pattern="\[To be designed\]"` (or an
  equivalent empty/single-line body) marks a present-but-unwritten section.
- The `**Status**:` header field — `Grep pattern="^>?[[:space:]]*\*\*Status\*\*:"`.
  Valid values: `Draft`, `In Design`, `Designed`, `In Review`, `Approved`,
  `Implemented`, `Needs Revision`.

> **The `>?` is load-bearing, and so are `Draft`/`Implemented`.** Both emitters
> write this field inside a blockquote — `.claude/docs/templates/game-design-document.md`
> and `/design-system` produce `> **Status**: …` — so an anchor of
> `^\*\*Status\*\*:` matches nothing and reports *every* template-compliant GDD
> as missing its Status. The template's own value list offers `Draft` and
> `Implemented`, so both must count as valid.

### 2b: ADR Format Audit

For each ADR file found, check for these critical sections:

| Section | Impact if missing |
|---|---|
| `## Status` | **BLOCKING** — `/story-readiness` ADR status check silently passes everything |
| `## ADR Dependencies` | HIGH — dependency ordering in `/architecture-review` breaks |
| `## Engine Compatibility` | HIGH — post-cutoff API risk is unknown |
| `## GDD Requirements Addressed` | MEDIUM — traceability matrix loses coverage |
| `## Performance Implications` | LOW — not pipeline-critical |

For each ADR, record: which sections present, which missing, current Status value
if the Status section exists.

### 2c: systems-index.md Format Audit

If `design/gdd/systems-index.md` exists:

1. **Parenthetical status values** — Grep for any Status cell containing
   parentheses: `"Needs Revision ("`, `"In Progress ("`, etc.
   These break exact-string matching in `/gate-check`, `/create-stories`,
   and `/architecture-review`. **BLOCKING.**

2. **Valid status values** — check that Status column values are only from:
   `Not Started`, `In Progress`, `In Review`, `Designed`, `Approved`, `Needs Revision`
   Flag any unrecognised values.

3. **Column structure** — check that the table has at minimum: System name,
   Layer, Priority, Status columns. Missing columns degrade skill functionality.

### 2d: Story Format Audit

For each story file found:

- **`Manifest Version:` field** — present when this tier uses a control manifest?
  Missing required freshness information is NOT ASSESSED and blocks readiness;
  minimal uses the explicit N/A marker instead of fabricating a version.
- **TR-ID reference** — does story contain `TR-[a-z]+-[0-9]+` pattern? (MEDIUM — no staleness tracking)
- **ADR reference** — does story reference at least one ADR? (check for `ADR-` pattern)
- **Status field** — present and readable?
- **Acceptance criteria** — does the story have sourced checkbox criteria
  (`- [ ]` or `- [x]`), with retained imported IDs where applicable?
- **Executed evidence** — required checks include current command/result/test
  counts and source identity, not just test-file paths.

### 2e: Infrastructure Audit

| Artifact | Path | Impact if missing |
|---|---|---|
| TR registry | `docs/architecture/tr-registry.yaml` | HIGH — no stable requirement IDs |
| Control manifest | `docs/architecture/control-manifest.md` | HIGH — no layer rules for stories |
| Manifest version stamp | In manifest header: `Manifest Version:` | MEDIUM — staleness checks blind |
| Sprint status | `production/sprint-status.yaml` | MEDIUM — `/sprint-status` falls back to markdown |
| Stage file | `project.stage` in `project.yaml` | MEDIUM — phase auto-detect unreliable |
| Engine reference | `docs/engine-reference/[engine]/VERSION.md` | HIGH — ADR engine checks blind |
| Architecture traceability | `docs/architecture/requirements-traceability.md` | MEDIUM — no persistent matrix |

At `workflow: minimal` the Engine reference row applies; TR registry, control
manifest/version, sprint and architecture traceability are not required. At
**every tier**, also check the actual native project, test runner/results,
selected export/build profiles, canonical `.github/workflows/game-ci.yml` and
`.claude/docs/verification-evidence.md` baseline. A missing build/device result
is reported as NOT VERIFIED/NOT ASSESSED, never implied by file presence.

### 2f: Project Config Audit

Read `project.yaml` and run `python tools/games_cli.py validate --game`. Check:

- Approved engine name/exact version/language and actual native project agree.
- `platform.targets` and `platform.primary_test_target` are valid; every declared
  target has an actual native `build.targets` mapping and safe artifact path.
- Local overrides cannot change CI engine/target/build truth.
- Native run/test/smoke commands and fresh `testing.report` match the actual runner.
- Rendering/physics/input/performance settings agree with applicable approved
  requirements. Do not treat optional unchosen budgets as invented mandatory data.
- `.claude/docs/technical-preferences.md` retains on-demand Forbidden Patterns,
  Allowed Libraries/Addons and ADR links; it is not an engine/platform fallback.

Read canonical source provenance  when present.
The summary links actual story IDs and selected targets; individual story status
and acceptance remain authoritative in the story files. Flag stale summaries,
unmapped source acceptance or competing canonical requirements documents.

### 2g: Canonical Configuration Compatibility

This release uses canonical YAML settings only. If adopting an older project,
identify outdated config fields, scalar build commands, plain-text stage/review
mirrors and duplicated game-test workflows in the report. Do not execute a
removed converter or silently resolve settings from those files. Their contents
are migration evidence, not active configuration.

Produce a concrete mapping into the current schema with conflicts/unmapped
values identified. Preserve user policy and existing native project settings.
An approved migration changes the canonical config and dependent readers
atomically, validates it with the shared deterministic tool, and retires only
proven redundant sources. No fallback remains to conceal incomplete conversion.
The audit itself is read-only; its report states which changes still need
execution and verification.
