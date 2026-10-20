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
prove API knowledge or engine compatibility. Keep the selected-version entry in
`docs/engine-reference/<engine>/VERSION.md` consistent with this assessment;
existing historical notes may remain clearly historical, never override current
engine or target facts.
