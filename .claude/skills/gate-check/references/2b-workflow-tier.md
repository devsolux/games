# /gate-check — Section 2b: Workflow Tier Adjustment

> Part of `/gate-check`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## 2b. Workflow Tier Adjustment

## Tier rules

Apply the selected gate file's `full`, `standard` or `minimal` process checklist.
**drop** removes an optional process artifact; **recommended** reports a missing
artifact as CONCERNS. The baseline delivery requirements explicitly marked
**all tiers** in the gate file always remain. `qa.level`, `review_mode`, team size
and `testing.strict.<type>: false` cannot waive executed smoke/core tests, a real
candidate, affected acceptance criteria, or required visual/interaction evidence.

Count assessed, required and not-assessed items separately. If a gate has no
required applicable checks, report NOT ASSESSED, not a pass earned from an empty
checklist. The one structural exception is Systems Design → Technical Setup at
`workflow: minimal`: that gate file declares the transition not applicable, so
print its explicit N/A rationale and skip its director panel. A later game gate
still requires the delivery baseline.

`performance.enforce` controls additional project budget checks independently of
tier: `block` makes a measured breach blocking from the Polish gate, `warn` makes
it CONCERNS, and `off` omits that extra budget check. A performance threshold that
is an actual story, milestone or target acceptance criterion always needs current
measurements and cannot be waived by this setting.

### Per-system overrides (`workflow_overrides.system_overrides`)

Independent of the project-level tier above, and applied **only** on the gates
that validate MVP GDDs (Systems Design → Technical Setup, and the GDD-completeness
checks at Pre-Production → Production). For each system, resolve its effective
tier:

1. If the block's `system_overrides` lists `<system>` → that tier
2. Else the project-level `workflow`

**Before applying any of them, check the block the other way round: does every
KEY match a system?** `<system>` is the GDD filename stem
(`.claude/docs/workflow-modes.md`), so for each key in `system_overrides`, look
for `design/gdd/<key>.md`. Any key with no matching stem is reported, naming the
key and listing the stems that do exist:

> `system_overrides key 'no-such-system' matches no GDD in design/gdd/. Available stems: combat, inventory, forge-heat-system. This override is doing nothing.`

Surface it as a **CONCERNS**-level finding, not a Blocker — the project is still
gateable, but an override the user believes is in force and is not is exactly how
a documented escape hatch silently stops working.

This is the rule in `.claude/docs/workflow-modes.md`: a key that matches no
system is an error, not a no-op. The story skills resolve only in the system →
override direction, so an orphan key is invisible to them; `/gate-check`, which
resolves the whole block, is where it is caught.

Validate each GDD against its own effective tier's section count:

- A system pinned **higher** than the project (e.g. `system_overrides.combat:
  full` on a `standard` project) **blocks the gate** until that system's GDD
  meets the higher bar (combat → all 8 sections). This is the one case where a
  per-system setting makes the gate *stricter* than the project tier.
- A system pinned **lower** (e.g. `inventory: minimal`) relaxes only that system
  — its GDD is checked at the lower tier; every other system stays at the project
  level. A system pinned **`minimal` imposes no GDD section requirement at all**
  (`minimal` = "game brief replaces GDDs" — `.claude/docs/workflow-modes.md`): it
  never blocks the gate on a missing or incomplete GDD. Do not invent an
  "acceptance-criteria-only" floor for it — there is none.

> **Additive process overrides.**
> - `workflow_overrides.art_bible_strict: true` forces the complete (9-section)
>   art bible at the Technical Setup → Pre-Production and Pre-Production →
>   Production gates regardless of tier or whether visual-asset stories exist.
> - `workflow_overrides.edge_cases: true` and `workflow_overrides.tuning_knobs:
>   true` force those GDD sections required when validating GDD completeness,
>   additive on top of the resolved tier (e.g. at `standard`, `tuning_knobs: true`
>   makes the otherwise-optional Tuning Knobs section blocking). These never
>   relax — a `false` value is the default/no-op, never a way to drop a section
>   the tier already requires.

---
