# /gate-check — Update the canonical stage

## 6. Update stage

Only PASS or CONCERNS with every listed optional risk explicitly accepted may
advance the stage. FAIL and NOT ASSESSED keep the stage unchanged. The user can
continue working on blockers; the gate controls its own stage write.

Check the active request and earlier authorization. If they already authorize
this exact passing transition and report, continue without another permission
prompt. Otherwise show the concrete final verdict and ask once whether to set
`project.stage` in `project.yaml` to the proposed phase. A bare request to assess
a gate authorizes assessment, not an unrequested transition. For CONCERNS, record
the user's acceptance of each listed optional risk and date before advancing.

1. Read and validate the existing canonical `project.yaml`. If absent or invalid,
   report that `/setup-engine` or configuration repair is required; do not create
   a partial configuration or infer engine settings during the stage write.
2. Change only `project.stage` to the phase's canonical name. Preserve all other
   config values and comments. The stage has one source of truth.
3. Run `python3 tools/games_cli.py validate` and read back the changed value. If
   validation fails, restore only the stage edit made by this operation and report
   the problem. Do not claim a successful transition.
4. Save the gate report within authorized scope, with verdict, evidence and any
   accepted optional concerns. Report the actual resulting stage.

### Rigor guidance

If entering Production or later with `workflow: minimal`, an advisory sentence
may point to `/settings modes.rigor=standard` for additional process checks.
Never change rigor automatically or imply that choosing minimal removed tests,
native candidates or required player/device evidence.
