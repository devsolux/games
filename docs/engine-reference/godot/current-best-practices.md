# Godot — Current Best Practices

Last verified: 2026-02-12 | Engine: Godot 4.6

Practices that are **new or changed** since the model's training data (~4.3).
This supplements (not replaces) the agent's built-in knowledge.

## GDScript (4.5+)

- **Variadic arguments**: Functions can accept arbitrary parameter counts. The
  rest parameter is written `...name`, comes last, and is typed `Array` or left
  untyped — `values: Variant...` and `...values: Array[int]` do not parse
  ```gdscript
  func log_values(prefix: String, ...values: Array) -> void:
      for v in values:
          print(prefix, ": ", v)
  ```

- **Lambdas capture local variables by value** (every Godot 4 version): a local
  is captured once, when the lambda is created, and a lambda cannot reassign an
  outer local — `var hit := false` / `func(): hit = true` leaves the caller's
  `hit` false. Share state through a reference type (a Dictionary, an Array or
  an object) and mutate its contents. A rest parameter works in a lambda too, so
  `func(...args)` connects to a signal with any number of arguments (observed on
  4.6.1; a one-argument lambda on a zero-argument signal errors "Method expected
  1 argument(s), but called with 0")
  ```gdscript
  var state := {"emitted": false}
  some_signal.connect(func(...args): state.emitted = true)
  ```

- **Abstract classes and methods**: Use `@abstract` to enforce inheritance
  ```gdscript
  @abstract
  class_name BaseEnemy extends CharacterBody3D

  # No body: "a newline or a semicolon is expected after the function header".
  # Subclasses MUST override it.
  @abstract func get_attack_pattern() -> Array[Attack]
  ```

- **Script backtracing**: Detailed call stacks available even in Release builds

## Physics (4.6)

- **Jolt Physics is the default 3D engine** for new projects
  - Better determinism and stability than GodotPhysics3D
  - Some HingeJoint3D properties (`damp`) only work with GodotPhysics
  - Switch: Project Settings → Physics → 3D → Physics Engine
  - 2D physics unchanged (still Godot Physics 2D)

## Rendering (4.6)

- **D3D12 is the default backend on Windows** (was Vulkan) — for better driver compatibility
- **Glow now processes before tonemapping** with screen blending mode — existing glow setups may look different
- **SSR overhauled** — significant improvement in realism, stability, and performance
- **AgX tonemapper** — new white point and contrast controls

## Rendering (4.5)

- **Shader Baker**: Pre-compile shaders to eliminate startup hitching
- **SMAA 1x**: New AA option — sharper than FXAA, cheaper than TAA
- **Stencil buffer**: Available for advanced masking/portal effects
- **Bent normal maps**: Directional occlusion in normal map textures
- **Specular occlusion**: Ambient occlusion now affects reflections

## Accessibility (4.5+)

- **Screen reader support**: Control nodes integrate with accessibility tools via AccessKit
- **Live translation preview**: Test GUI layouts in different languages directly in-editor
- **FoldableContainer**: New accordion-style UI node for collapsible sections
- **Recursive Control disable**: Disable mouse/focus interactions for entire node hierarchies with a single property

## Animation (4.5+)

- **BoneConstraint3D**: Bind bones to other bones with modifiers
  - AimModifier3D, CopyTransformModifier3D, ConvertTransformModifier3D

## Animation (4.6)

- **IK system fully restored**: Complete inverse kinematics reintroduced for 3D
  - Available modifiers: CCDIK, FABRIK, Jacobian IK, Spline IK, TwoBoneIK
  - Applied via `SkeletonModifier3D` nodes

## Resources (4.5+)

- **`duplicate_deep()`**: Explicit deep duplication for nested resource trees
  - Old `duplicate()` behavior retained for backward compatibility
  - Use `duplicate_deep()` when you need per-instance copies of nested resources

## Navigation (4.5+)

- **Dedicated 2D navigation server**: No longer proxied through 3D NavigationServer
  - Reduces export binary size for 2D-only games

## UI (4.6)

- **Dual-focus system**: Mouse/touch focus is now separate from keyboard/gamepad focus
  - Visual feedback differs depending on input method
  - Consider this when designing custom focus behavior

## Editor Workflow (4.6)

- Flexible dock drag-and-drop with blue outline preview (including bottom panel)
- Most panels support floating windows (except Debugger)
- New keyboard shortcuts: Alt+O (Output), Alt+S (Shader)
- Export variable auto-generation: drag resource from FileSystem into script editor
- Live preview in Quick Open dialog when "Live Preview" enabled
- New "Select Mode" (v key) prevents accidental transforms; old mode renamed "Transform Mode" (q key)

## Tooling

- **ripgrep has no `gdscript` type**: `*.gd` is registered under `gap` (GAP programming language).
  `rg --type gdscript` is a hard error — the search never executes.
  Always use `rg --glob "*.gd"` (shell) or `glob: "*.gd"` (Grep tool) to filter GDScript files.

## Command Line — Tests and Parse Check

Run `make game-test` (or `python tools/games_cli.py game-test`) from the repository
root. This uses the committed engine and test configuration, performs the Godot
editor import, runs the configured tests and smoke check, and validates fresh
JUnit evidence. Missing reports, zero executed tests, engine errors, and nonzero
runner exits fail the gate. A passing headless run establishes automated test
evidence; native play and device verification require their own observations.

`/test-setup` owns the compatible gdUnit4 version and `commands.test` invocation;
use its current setup reference when configuring or repairing the runner. The
runner script is `res://addons/gdUnit4/bin/GdUnitCmdTool.gd`, `-a` selects suites,
and `-rd` selects the report directory. Align that directory with
`testing.report`. The gdUnit4 documentation lists exit codes 0 for success, 100
for test failures, and 101 for warnings; inspect the retained log and report for
the installed runner's actual result.

For unattended execution, omit both `-d`/`--debug` and `--remote-debug`. Godot
documents the former as the local debugger and the latter as a connection to a
remote debugger. Tests do not need either debugger. Do not add an invalid remote
endpoint, filter engine errors, or relax the log gate to accommodate a command.

`--headless` selects the headless display and dummy audio driver; `--path` must
identify the directory containing `project.godot`. The shared test command
imports once before running tests. For direct diagnosis outside that wrapper,
use the configured executable to run `godot --headless --path . --editor --import`
from the game root first. Configure `engine.path` with the installed executable
when it is not available on `PATH`; on macOS the executable is inside the app
bundle at `Godot.app/Contents/MacOS/Godot`.

The repository's `.claude/scripts/godot-parse-check.gd` helper loads named scripts
after startup so registered autoloads are available. After the editor import,
run it from the game root with the configured executable:

```bash
godot --headless --path . --script res://.claude/scripts/godot-parse-check.gd -- res://src/example.gd
```

The helper returns 1 if a script cannot load or instantiate and 2 if no script
was supplied. This example assumes the helper is inside the engine project's
resource tree at that path; a nested game root must use a helper resource path
that exists within that root. An editor import or a fixed-duration startup alone
does not replace this check, the test suite, or the playable build's smoke check.

Sources and configuration contract:

- [Godot 4.6 command line tutorial](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html)
- [gdUnit4 command line tool](https://godot-gdunit-labs.github.io/gdUnit4/latest/advanced_testing/cmd/)
- [Framework test setup](../../../.claude/skills/test-setup/references/3-directories.md)

## Platform (4.5+)

- **visionOS export**: First new platform since open-sourcing (windowed app mode)
- **SDL3 gamepad driver**: Better cross-platform gamepad support
- **Android**: Edge-to-edge display, camera feed access, 16KB page support (Android 15+)
- **Linux**: Wayland subwindow support for multi-window capability
