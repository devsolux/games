# Godot — Current Best Practices

Last verified: 2026-10-20 | Engine: Godot 4.7

Practices that are **new or changed** since the model's training data (~4.3).
This supplements (not replaces) the agent's built-in knowledge.

The `(4.7)` sections were checked on 2026-10-20 against the
[4.6→4.7 migration guide](https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.7.html),
the [4.7 release notes](https://godotengine.org/releases/4.7/) and the
[4.7 class reference](https://docs.godotengine.org/en/4.7/classes/). Sections for
4.6 and earlier were last verified 2026-02-12 unless they say otherwise.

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

## GDScript (4.7)

- **An override of a typed-return method inherits the return type** and needs an
  explicit return — the migration guide's fix is to add `return null` (GH-115763;
  `CHANGELOG.md`: "Inherit parent method return types for untyped overrides")
  ```gdscript
  # base_enemy.gd
  func get_loot() -> Item:
      return null

  # goblin.gd — untyped override; in 4.7 it inherits "-> Item"
  func get_loot():
      drop_coins()
      return null  # required in 4.7
  ```
- **Setting a packed-array element no longer calls the property's setter** for
  the whole array (GH-113228). A setter on a `PackedVector2Array` property no
  longer runs for `points[0] = v`; assign the whole property to run it
- **`type_exists()` is deprecated** — use `ClassDB.class_exists()`
  ([@GDScript](https://docs.godotengine.org/en/4.7/classes/class_@gdscript.html))
- The 4.7 release notes have no GDScript language section; NOT SOURCEABLE —
  other 4.7 GDScript language changes are not covered by the migration guide or
  https://godotengine.org/releases/4.7/ (`CHANGELOG.md` lists a new
  `CONFUSABLE_TEMPORARY_MODIFICATION` warning without describing it)

## Input (4.7)

- **Keyboard and mouse events no longer use device `0`**: `event.device` is
  `InputEvent.DEVICE_ID_KEYBOARD` (16) or `InputEvent.DEVICE_ID_MOUSE` (32);
  joypads may use `0`. Distinguish devices by event type or these constants
  ([InputEvent](https://docs.godotengine.org/en/4.7/classes/class_inputevent.html))
- **`VirtualJoystick`** (new `Control`) simulates the directional actions
  `action_left/right/up/down` (defaults `&"ui_left"` … `&"ui_down"`);
  `joystick_mode` is `JOYSTICK_FIXED` (default), `JOYSTICK_DYNAMIC` or
  `JOYSTICK_FOLLOWING`; `deadzone_ratio` defaults to `0.0`, so InputMap action
  deadzones apply ([VirtualJoystick](https://docs.godotengine.org/en/4.7/classes/class_virtualjoystick.html))
- **`input_devices/joypads/ignore_joypad_on_unfocused_application`** (default
  `false`) ignores gamepad input while the window is unfocused
- Controller gyroscope/accelerometer reading is new (release notes); NOT
  SOURCEABLE — its API names are not covered by this reference

## Physics (4.7)

- **`CollisionShape2D.one_way_collision_direction`** (`Vector2`, default
  `Vector2(0, 1)`) sets the one-way direction, "relative and local to the shape";
  before 4.7 it "was assumed that the one-way direction was locally up". It has
  no effect when the shape is a child of an `Area2D`
  ([CollisionShape2D](https://docs.godotengine.org/en/4.7/classes/class_collisionshape2d.html))
- Jolt 3D: `WorldBoundaryShape3D` plane sign reversed, `SoftBody3D` mass and
  stiffness changed, `Area3D` reports `SoftBody3D` overlaps — see `breaking-changes.md`

## Physics (4.6)

- **Jolt Physics is the default 3D engine** for new projects
  - Better determinism and stability than GodotPhysics3D
  - Some HingeJoint3D properties (`damp`) only work with GodotPhysics
  - Switch: Project Settings → Physics → 3D → Physics Engine
  - 2D physics unchanged (still Godot Physics 2D)

## Rendering (4.7)

- **2D lines are thinner**: `CanvasItem` no longer adds an antialiasing feather
  to lines; widen lines that relied on it (GH-105122)
- **Newly created projects default to `display/window/stretch/mode = canvas_items`
  and `display/window/stretch/aspect = expand`** (was `disabled` / `keep`). The
  4.7 [ProjectSettings](https://docs.godotengine.org/en/4.7/classes/class_projectsettings.html)
  reference still lists `"disabled"` / `"keep"` as property defaults, so
  (inference) a `project.godot` that omits the keys keeps the old behaviour —
  write both keys explicitly when scaffolding a project outside the Project Manager
- **HDR output** on Windows, macOS, iOS, visionOS and Linux (Wayland)
- **Nearest-neighbor filtering for 3D rendering** in viewports (release notes, GUI section)
- `LinearToSRGB` visual shader no longer clamps to `[0.0, 1.0]` on Mobile/Forward+
- Clearcoat reworked — existing `BaseMaterial3D` clearcoat may look different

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

## Animation (4.7)

- **`Tween.tween_await(signal)`** returns an `AwaitTweener` and pauses the tween
  until the signal is emitted or the connection becomes invalid; add
  `AwaitTweener.set_timeout()` when the emission may not happen
  ([Tween](https://docs.godotengine.org/en/4.7/classes/class_tween.html))
  ```gdscript
  var tween := create_tween()
  tween.tween_callback(launch)
  tween.tween_await(collided).set_timeout(4.0)
  tween.tween_callback(explode)
  ```
- `LookAtModifier3D.relative` now defaults to `false`; `Animation.length` is
  `double` in C#

## Audio (4.7)

- **Audio player `area_mask` defaults to `0`** (was `1`; the guide names
  `AudioStreamPlayer`, the class reference confirms `AudioStreamPlayer2D`). Set it
  to layer 1 explicitly when using `Area2D`/`Area3D` `audio_bus_override` (GH-107679)
- `AudioEffectSpectrumAnalyzer.tap_back_pos` was removed

## Resources (4.5+)

- **`duplicate_deep()`**: Explicit deep duplication for nested resource trees
  - Old `duplicate()` behavior retained for backward compatibility
  - Use `duplicate_deep()` when you need per-instance copies of nested resources

## Navigation (4.5+)

- **Dedicated 2D navigation server**: No longer proxied through 3D NavigationServer
  - Reduces export binary size for 2D-only games

## UI (4.7)

- **`Control.offset_transform_*`** (`offset_transform_enabled`, `_position`,
  `_rotation`, `_scale`, `_pivot`, …) transform a control without affecting
  container layout. `offset_transform_visual_only` defaults to `true`: input
  still registers at the untransformed location
  ([Control](https://docs.godotengine.org/en/4.7/classes/class_control.html))
- **`RichTextLabel` images** size in pixels, percent or em
  (`RichTextLabel.ImageUnit`); `width_in_percent`/`height_in_percent` became
  `width_unit`/`height_unit`
- `PopupMenu` optional search bar; `TextureRect` can tile part of an
  `AtlasTexture`; `Tree` drag and drop shows a drop indicator; landmark
  navigation for screen readers
- `Control.accessibility_live` is typed `AccessibilityServer.AccessibilityLiveMode`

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

`/test-setup` owns the runner and `commands.test` invocation; use its current
setup reference when configuring or repairing the runner. The default is the
framework's bundled dependency-free runner (`tests/support/run_tests.gd` +
`test_case.gd`, no download). It writes `reports/junit.xml` and exits 0 pass,
1 failure, 2 no tests; the framework executes it on 4.7.2 in
`tests/framework/test_godot_runner.py`:

```bash
godot --headless --path . --script res://tests/support/run_tests.gd
```

gdUnit4 is an optional upgrade, installed only after the owner approves its
download. Its runner script is `res://addons/gdUnit4/bin/GdUnitCmdTool.gd`, `-a`
selects suites, and `-rd` selects the report directory. Align that directory with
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

The Godot 4.7 command line tutorial lists the same options as 4.6 (option tables
compared 2026-10-20); the rows compared read the same for `--headless`, `--path`,
`--import`, `--export-release`/`--export-debug`/`--export-pack`/`--export-patch`,
`--write-movie`, `-d`/`--debug`, `--remote-debug`, `--script` and `--check-only`.
NOT SOURCEABLE — gdUnit4 compatibility with Godot 4.7 is not covered by the Godot
4.7 docs or the gdUnit4 documentation (its install page maps no Godot versions;
its overview states only "GdUnit4 v6.x+ requires at least Godot 4.5!"). Treat an
owner-approved gdUnit4 runner as unverified on 4.7 until `/test-setup` executes it.

Sources and configuration contract:

- [Godot 4.7 command line tutorial](https://docs.godotengine.org/en/4.7/tutorials/editor/command_line_tutorial.html)
- [Godot 4.6 command line tutorial](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html)
- [gdUnit4 command line tool](https://godot-gdunit-labs.github.io/gdUnit4/latest/advanced_testing/cmd/)
- [Framework test setup](../../../.claude/skills/test-setup/references/3-directories.md)

## Platform (4.7)

- **Export templates download per platform and architecture** (editor template
  downloader; release notes, Export)
- iOS controller support uses SDL3; initial Wayland touch support (gestures not
  yet implemented); Android can export and publish from the Android editor (GABE)

## Platform (4.5+)

- **visionOS export**: First new platform since open-sourcing (windowed app mode)
- **SDL3 gamepad driver**: Better cross-platform gamepad support
- **Android**: Edge-to-edge display, camera feed access, 16KB page support (Android 15+)
- **Linux**: Wayland subwindow support for multi-window capability
