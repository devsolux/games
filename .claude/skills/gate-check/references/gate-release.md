> Gate definition, loaded only for Polish → Release.

# Gate: Polish → Release

## Delivery baseline — all tiers

- [ ] The selected release scope and all required story criteria are satisfied
      on a specific candidate; features deferred by an explicit scope change are
      identified, not marked complete without execution.
- [ ] Executed nonzero core tests and smoke pass with no regressions. Retained
      screenshots and actual input/feel evidence cover required changed screens
      and behavior.
- [ ] `/release-checklist --target all` (or the explicitly selected release
      subset) reports READY on current evidence. `evidence-check --target <T>`
      passes for every selected target with a real inspected native artifact.
- [ ] `docs/platform-validation.md` links each selected target's source digest,
      execution records, `make ci security` result, artifact/hash, environment, native core-loop
      observation, and required physical-device evidence. A generated workflow,
      successful export, emulator or unsigned Xcode project proves only its own
      step; no one is inferred to be an installed/tested release.
- [ ] Windows/macOS/Linux candidates actually run on their relevant environment.
      Android/iOS required touch, safe-area, pause/resume, interruptions and
      install/relaunch checks run on physical devices before those targets are
      called ready. Signing/distribution status remains separate from game tests.
- [ ] There is no S1 Critical bug or failed required acceptance criterion.
- [ ] Candidate source and artifact identities match the records being approved;
      known secrets/signing materials are not in the distributed candidate.
- [ ] Required licenses/notices are included; store metadata, privacy disclosures,
      age ratings and signing are checked only when applicable to the requested
      distribution scope. An unsigned private build is not store certification.

## Full process checklist

- [ ] All planned release features and referenced content are complete.
- [ ] QA plan and executed QA sign-off exist; no required unknown is approved
      through conditions or a documented workaround.
- [ ] Balance review and changelog/patch notes are complete.
- [ ] Current measurements meet configured performance targets across the selected
      targets; required performance criteria remain blocking at every tier.
- [ ] No open S2 High or S3 Medium bug remains.
- [ ] The newest full-scope `production/security/security-audit-*.md`, updated by
      later applicable remediation checks, has no open CRITICAL/HIGH finding.
      A narrower report cannot clear an unscanned category; absent/NOT ASSESSED
      required audit remains NOT ASSESSED.
- [ ] Player-facing strings are externalized and shipped translated locales have
      `/localize qa` PASS or PASS WITH CONDITIONS with actual play evidence.
      Source-only localization is N/A with a reason. An unverified locale cannot
      be silently included in a passed target.
- [ ] Accessibility is verified against committed requirements.

## Workflow process adjustments

- **full**: baseline plus full checklist required; no open S1–S3 bugs.
- **standard**: baseline, approved feature scope and no S1 required; formal
  content/localization/QA process audits and S2/S3 closure are recommended unless
  already required by scope, a target or a known blocking defect.
- **minimal**: baseline required; extra process documentation is optional.

Verdict is FAIL for a required failed check, NOT ASSESSED for required unknown or
stale evidence, and CONCERNS only when all required checks passed. Neither risk
acceptance nor minimal rigor waives mobile/native proof. Advancing the stage does
not authorize signing, publishing, store submission or external uploads.
