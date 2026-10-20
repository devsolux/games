# /story-done — Phase 7: Update Story Status

> Part of `/story-done`. Applies only after a passing Phase 6 verdict.

## Phase 7: Update Story Status

Enter only after COMPLETE or COMPLETE WITH NOTES. BLOCKED or NOT ASSESSED keeps
the story open and records the blocker in session state. There is no “close
anyway” option for missing execution, failed criteria or unobserved behavior.

Present the concrete report and apply the user's existing approval for story
completion. If not already authorized, ask “May I update the story file?” with
these choices:

- Close the verified story.
- Close and log advisory improvements as tech debt.
- Keep it open to address the remaining advisory improvements.

Use `.claude/docs/automation-modes.md`; do not request the same approved status
update separately for each related file. Do not edit source or tests here.

1. Set the story's `Status: Complete` and `Last Updated: YYYY-MM-DD`.
2. Write its persistent completion record:

```markdown
## Completion Notes
**Completed:** [date]
**Criteria:** [all required criteria verified; explicit N/A scope reasons]
**Deviations:** [none or approved nonblocking observations]
**Test Evidence:** [CLI test/smoke record + executed count]
**Build Evidence:** [target record + artifact/hash]
**Runtime Evidence:** [observation record + retained image/video paths]
**Code Review:** [actual result or permitted skip]
```

3. If requested, append advisory improvements as rows in
   `docs/tech-debt-register.md`, using `/tech-debt`'s documented schema with an
   `Added` date. Do not put failed or untested required criteria there to close
   them silently.
4. If `production/sprint-status.yaml` exists, update the matching story entry to
   `status: done`, set `completed` and top-level `updated`. Verify the entry was
   found and changed; if not, surface the tracking mismatch instead of claiming
   a silent update succeeded.
5. Overwrite the CHECKPOINT block in `production/session-state/active.md`:

```markdown
<!-- CHECKPOINT -->
**Updated:** [date]
**Branch:** [branch]
**Current task:** /story-done — [story path]: [verdict]
**Next step:** [Phase 8 next story or exact blocker]
**Blocked on:** [nothing or unresolved prerequisite]
**Files in progress:** [none for closed story; unfinished files otherwise]
**Evidence:** [persistent story evidence path]
**Open questions:** [none or advisory follow-up]
<!-- /CHECKPOINT -->
```

Use the session-state template if the file is absent. On a non-passing verdict,
record the failed/unverified checks and the resume action without changing the
story to Complete. No commit, push or release is implied by story closure.
