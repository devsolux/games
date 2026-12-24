# /setup-engine — Section 2: Engine and Platform Feasibility

Run on every setup path. Read existing canonical design and approved
`project.yaml` values first. When a readable external brief is supplied, consume
its requirements as task data and route it to `/import-game-brief` once; do not
repeat its semantic normalization here.

## Collect only missing inputs

Reuse explicit engine, language, 2D/3D, scope and platform choices. For unresolved
facts ask about genre/core mechanics, team experience, language constraints,
rendering/performance budget, permitted asset licenses, offline/network needs,
and these platform details:

- Desired Windows, Linux, macOS, Android, iOS and web targets; select only those the
  game actually requires. Canonical IDs are `windows-x64`, `linux-x64`, `macos`,
  `android`, `ios`, `web`. Only ThreeNative builds `web`, and `web` is its only
  managed target.
- Minimum OS/device and architecture, orientation/screens/safe areas, and
  keyboard/mouse, controller and touch behavior. Unknown minimum versions are
  `UNRESOLVED`, never invented.
- Actual development/CI hosts, editor/export modules, SDKs, Android Java/SDK
  availability, Apple/Xcode hosts, licensing and device access where relevant.
- Signing/distribution intent, kept separate from unsigned build validation.

The existing engine integrations are **ThreeNative, Godot, Unity and Unreal**.
The template ships with ThreeNative selected and a starter scene: recommend it for
a 3D browser game. It needs WebGPU and has no other renderer, so confirm that the
audience's browsers support that. For a 2D game
without a C# requirement, Godot/GDScript is the default pilot recommendation;
Unity is an existing option for an approved C# or editor-heavy requirement;
Unreal remains available for a game whose 3D needs and actual platform/toolchain
feasibility warrant it. Experience informs the recommendation but does not
outweigh a contradictory hard requirement. Do not add MonoGame, BRUTAL, or a
cross-engine abstraction without an explicitly approved, distinct adapter scope.

## Verify before recommending

Fetch official documentation for the **chosen exact version** to evaluate each
requested target and language. Include renderer, mobile limitations, export
modules/templates, host requirements and current license terms when relevant.
Do not hardcode remembered Unity revenue/install thresholds, assume Unreal
cannot target mobile, or treat an engine's platform list as proof of this game.

Present a compact engine/target feasibility table:

| Requirement / target | Supported by chosen version | Required host/profile | Available here | Evidence or blocker |
|----------------------|-----------------------------|-----------------------|----------------|---------------------|
| [actual requirement] | [sourced finding / NOT ASSESSED] | [toolchain] | [observed fact] | [source/probe] |

For each actual host use `capable`, `headless-only`, or `blocked`, with evidence.
Cloud and SSH use their actual remote host; WSL is a Linux environment unless a
native Windows launch was separately verified. A headless build cannot establish
touch behavior or physical-device acceptance.

Offer one recommendation and at most one meaningful alternative when a choice
is still open. The game owner approves **one engine and the selected target set**.
Do not re-ask an approved choice. Retain unsupported/missing-toolchain targets as
named blockers until the owner changes scope; never silently remove them from
config or CI. Console, and web on an engine other than ThreeNative, require
explicit future integration work in this release rather than being accepted under a desktop target label.

## Renderer and physics

Read existing project settings before proposing changes. Pick only an actual
renderer/physics setup compatible with the approved devices and exact engine
version. Do not assign Forward+, URP, or Lumen/Nanite universally. Godot 2D and
3D physics are different responsibilities; choose the 2D backend for a 2D game.
If evidence or game shape is missing, leave the value unconfigured and name the
blocker rather than filling a plausible default. Native project settings and
`project.yaml` must agree after setup.
