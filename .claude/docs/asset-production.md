# Optional asset production contract

## Single ownership chain

The user and `/art-bible` own visual direction. `/asset-spec` owns specifications
and existing ASSET-NNN IDs. The current `technical-artist` prepares the approved
execution request and invokes an explicitly authorized external producer.
3DCodeVerse handles that asset's creation/repair only. Gamestudio' deterministic
tools measure supported outputs and bind evidence. An authorized reviewer owns
visual/rights approval. The existing implementation story owns engine import,
runtime observation and target/device acceptance.

No new skill, agent, game planner, model router or mandatory MCP server is needed.
A provider may internally use models/tools; it receives the bounded asset task,
not authority to replan or modify the game.

## Inputs, outputs and authority

Derive `design/assets/requests/ASSET-NNN.yaml` from the approved target spec and
art bible. Retain both canonical document paths and actual hashes, explicit
geometry/texture/file budgets, track/language and selected engine destination.
Do not add a second canonical art requirement document. Budgets cannot exceed
the preflight decode caps in `docs/ASSET_PIPELINE.md`. For example, one indexed
primitive holds at most 333,333 triangles; only instancing approaches 1,000,000.

The runner previews by default. External code execution/model spend requires
specific authorization and `EXECUTE=1`; CI rejects live generation.
Use `docs/ASSET_PIPELINE.md`, including its host isolation and cost caveats.
The external checkout stays outside the game; one managed workspace owns each run.

Map the actual run's output using an explicit handoff that names the direct run
directory `build/asset-runs/<run>`. Collection retains source,
a GLB, at least two byte-distinct render files, provider reports, rights
provenance and execution logs. These are untrusted data. Do not execute retained
source during verification or convert an AI rating into a successful hard gate.

| Status | Meaning |
|---|---|
| RUN_EXECUTED | Provider subprocess exited zero with unchanged inputs; no quality claim |
| TECHNICAL_PREFLIGHT_PASSED | Supported static GLB checks and evidence inventory passed |
| STAGED_NOT_ENGINE_VERIFIED | Exact reviewed GLB copied to approved art source destination |
| STAGED_EVIDENCE_VERIFIED | Offline recheck confirms current staged bytes, inputs and review |
| NOT_CONFIGURED | No staged asset evidence exists; no generated asset was tested |

An infrastructure error is not a measured geometry defect. Record the actual
failure and repair its owner; do not automatically rerun paid generations.
Deterministic failures block acceptance even when a visual judge approves.
Connectivity, self-intersection, articulation, full format conformance, visual
quality and engine/device behavior require their own actual evidence.

## Parallel work and acceptance

Assign disjoint asset IDs, request files and provider workspaces. Shared
manifest edits and shared output operations are serialized; a second agent
does not independently produce the same asset. The build lock protects Gamestudio'
shared output only, not remote provider costs, GPU/display or native engines.

A visual/rights review is a hash-bound attestation under host/user authority,
not cryptographic identity verification. An AI agent must not impersonate the
reviewer or self-approve on the user's behalf. `asset-stage` refuses overwrite.
`/asset-audit`, game validation and CI recheck committed evidence offline.
The asset manifest remains a navigation/status summary of these records, not
a replacement for them. `/story-done` still requires real engine/runtime evidence.
