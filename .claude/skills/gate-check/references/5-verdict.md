# /gate-check — Verdict and evidence consistency

## 5. Output the verdict

Report the target transition, date, resolved process tier, selected targets,
required/assessed counts, item-level evidence and omissions. Keep optional
recommendations apart from required blockers and missing verification.

```markdown
## Gate Check: [Current] → [Target]
Date: [UTC]
Workflow / QA / review mode: [resolved values]
Targets: [configured gate scope]

### Required checks: [assessed / applicable]
| Check | Result | Current evidence | Next action |
|-------|--------|------------------|-------------|
| [requirement] | PASS / FAIL / NOT ASSESSED / N/A | [path + identity] | [if needed] |

### Director panel
[Responses and intentionally omitted perspectives, or solo/N/A reason]

### Blockers and missing verification
[Concrete failure or missing input for each required non-passing item]

### Optional concerns
[Process recommendations that do not conceal required failures or unknowns]

### Verdict: [FAIL / NOT ASSESSED / CONCERNS / PASS]
### Evidence consistency review
[Specific contradictions resolved, or none found; any additional check and why]
### Accepted Risks
[Only when the user explicitly accepted the listed optional concerns, with date]
```

Use this precedence, first matching rule wins:

1. **FAIL** — a required check ran and failed, or a known required artifact is
   missing/invalid under the selected process checklist. No acceptance of risk
   turns a failed required check into stage advancement.
2. **NOT ASSESSED** — a required execution, native/device observation, meaningful
   test count, readable input or expected director response is unavailable or
   stale. A template, a generated CI YAML file, and a report claiming PASS without
   current supporting records do not establish success.
3. **CONCERNS** — all required checks passed; only optional process/artifact gaps
   or nonblocking risks remain. Advancing requires explicit acceptance of those
   particular risks. An unknown required item cannot hide under CONCERNS.
4. **PASS** — all applicable required checks passed on current evidence and no
   optional concerns remain. Record N/A reasons and the assessed denominator.

A failed runner with real failing assertions is FAIL. An unavailable runner or a
zero-test run is NOT ASSESSED. A genuine blocker plus an unknown is FAIL, with
both listed. A required upstream NOT ASSESSED propagates. A narrower panel
selected by workflow or solo mode is an intentional omission, not a missing
response; a director the selected panel expected but did not receive is unknown.
`qa.level: minimal` changes neither execution nor freshness requirements.

## 5a. Focused consistency review

Before finalizing, check that every required item has an admissible result and
current evidence, the verdict follows the precedence above, and the proposed
stage change matches authorization. If a concrete contradiction remains, reread
that source or run the one check needed to resolve it. Record what was checked
and any verdict correction. Do not require arbitrary challenge-question counts,
second full-panel reviews or repeat a successful suite merely to create activity.
An unverified item is cleared by obtaining valid evidence, never by rewording it.
