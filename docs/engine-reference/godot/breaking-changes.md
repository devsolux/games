# Godot — Breaking Changes

Last verified: 2026-10-20

Changes between Godot versions, focused on post-LLM-cutoff changes (4.4+).

## 4.6 → 4.7 (Jun 2026 — POST-CUTOFF, HIGH RISK)

Source (all rows unless marked): [Upgrading from Godot 4.6 to Godot 4.7](https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.7.html),
checked 2026-10-20. "GDScript-breaking" / "C#-breaking" / "GDExtension-breaking"
repeat that guide's compatibility columns. Class-reference values cite
`https://docs.godotengine.org/en/4.7/classes/`.

### Behaviour changes (no API error — code compiles and behaves differently)

| Subsystem | Change | Details |
|-----------|--------|---------|
| Input | Keyboard/mouse `InputEvent.device` is no longer `0` | Now `InputEvent.DEVICE_ID_KEYBOARD` / `InputEvent.DEVICE_ID_MOUSE`, "because some joypads may use `0` as their ID" (GH-116274). Class reference values: `DEVICE_ID_KEYBOARD = 16`, `DEVICE_ID_MOUSE = 32`, `DEVICE_ID_EMULATION = -1` ([InputEvent](https://docs.godotengine.org/en/4.7/classes/class_inputevent.html)). Check the event type, or compare `device` with these constants. |
| Rendering (2D) | `CanvasItem` no longer adds the antialiasing feather when drawing lines | Lines look thinner than in 4.6; projects that relied on the feather need a larger line width (GH-105122). |
| Rendering | `LinearToSRGB` visual shader no longer clamps to `[0.0, 1.0]` | Mobile and Forward+ renderers (GH-113956). |
| Audio / Physics | Default `area_mask` for `AudioStreamPlayer` changed from `1` to `0` (disabled) | `Area2D`/`Area3D` `audio_bus_override` with the player's default mask stops working; set the mask back to layer 1 (GH-107679). The guide names `AudioStreamPlayer`; the class reference shows `AudioStreamPlayer2D.area_mask` default `1` in [4.6](https://docs.godotengine.org/en/4.6/classes/class_audiostreamplayer2d.html) and `0` in [4.7](https://docs.godotengine.org/en/4.7/classes/class_audiostreamplayer2d.html). `AudioStreamPlayer3D` was not checked. |
| GDScript | Setting an element of a packed array no longer calls the setter for the whole packed-array property | GH-113228. |
| GDScript | Overrides of a method with a typed return now inherit that return type | The override needs an explicit return statement — the guide's fix is "Add `return null` to the end of the method" (GH-115763). |
| Physics (Jolt 3D) | `WorldBoundaryShape3D` uses Godot's plane convention | The sign of the plane distance is interpreted opposite to 4.6; flip it to keep 4.6 behaviour (GH-118948). |
| Physics (Jolt 3D) | `SoftBody3D` mass defaults to 1 kg for the whole body; `linear_stiffness` is now applied | Re-tune `linear_stiffness` and `damping_coefficient` on every `SoftBody3D` (GH-116041). |
| Physics (Jolt 3D) | `Area3D` reports overlaps with `SoftBody3D` | Use collision layers/masks to ignore unwanted interactions (GH-114198). |

### API changes

| Subsystem | Change | Details |
|-----------|--------|---------|
| GUI | `RichTextLabel` image sizing API | `add_image`/`update_image`: `width`/`height` `int` → `float`; `width_in_percent`/`height_in_percent` (`bool`) → `width_unit`/`height_unit` (`RichTextLabel.ImageUnit`, C#-source-breaking). `ImageUpdateMask.UPDATE_WIDTH_IN_PERCENT` → `UPDATE_WIDTH_UNIT` (GDScript-breaking). 4.7 `ImageUnit`: `IMAGE_UNIT_PIXEL = 0`, `IMAGE_UNIT_PERCENT = 1`, `IMAGE_UNIT_EM = 2` ([RichTextLabel](https://docs.godotengine.org/en/4.7/classes/class_richtextlabel.html)). |
| GUI | `Control.accessibility_live` type | `DisplayServer.AccessibilityLiveMode` → `AccessibilityServer.AccessibilityLiveMode` (C#-breaking; GDScript compatible). |
| Physics (2D) | One-way collision direction | `PhysicsServer2D.body_set_shape_as_one_way_collision` gains optional `direction`; `PhysicsServer2DExtension._body_set_shape_as_one_way_collision` gains a required `direction` (GDExtension-breaking). |
| Audio | `AudioEffectSpectrumAnalyzer.tap_back_pos` removed | Breaking for GDScript and C#. |
| Animation | `Animation.length` type metadata `float` → `double` | C#-breaking; GDScript compatible. |
| Core | `Object.is_class` parameter `String` → `StringName`; `OptimizedTranslation.generate` returns `bool` (was `void`) | `generate` is C#-binary-breaking; both GDScript compatible. |
| Rendering | `RenderingServer.particles_request_process_time` | `time` renamed `process_time` (C#-source-breaking), optional `process_time_residual` added. `get_format` moved from `ImageTexture`/`PortableCompressedTexture2D` to `Texture2D` (compatible). |
| Editor | `EditorSceneFormatImporter.IMPORT_*` constants moved into enum `ImportFlags` | C#-source-breaking. `EditorVCSInterface._commit` gains `amend` (GDExtension-breaking). |
| XR | `OpenXRExtensionWrapper._on_register_metadata` gains `interaction_profile_metadata` | GDExtension-breaking. |
| Several | New optional parameters (compatible) | `ZIPPacker.start_file`; `CPUParticles2D/3D` / `GPUParticles2D/3D.request_particles_process` (`process_time_residual`); `Font.find_variation`; `TreeItem.select`; `Image.save_exr`/`save_exr_to_buffer`; `RenderingServer.viewport_set_size`; `AnimationNodeBlendSpace1D/2D.add_blend_point` (`name`); `OpenXRSpatialAnchorCapability.create_new_anchor`. |

### Changed defaults

| Subsystem | Change | Details |
|-----------|--------|---------|
| Project | Stretch defaults for **newly created** projects | `display/window/stretch/mode` `disabled` → `canvas_items`; `display/window/stretch/aspect` `keep` → `expand`. The 4.7 [ProjectSettings](https://docs.godotengine.org/en/4.7/classes/class_projectsettings.html) reference still lists `"disabled"` / `"keep"` as the property defaults. |
| Animation | `LookAtModifier3D.relative` | `true` → `false`. |
| Rendering | `rendering/reflections/sky_reflections/roughness_layers` | `7` → `8`. |
| GUI | `RichTextLabel.add_image`/`update_image` `width_in_percent`/`height_in_percent` | `false` → `0` (the parameters' type change above). |
| Import | `ResourceImporterDynamicFont.hinting` | `1` → `3`. |

The 4.7 [release notes](https://godotengine.org/releases/4.7/) add two notes a 2D
game can observe: one-way collision was previously "assumed that the one-way
direction was locally up" (now `CollisionShape2D.one_way_collision_direction`,
default `Vector2(0, 1)` per [CollisionShape2D](https://docs.godotengine.org/en/4.7/classes/class_collisionshape2d.html));
and the new "ignore joypad on unfocused application" setting "is _disabled by
default_ to preserve existing behavior". The guide has no Navigation,
Networking, Export or command-line section.

## 4.7 → 4.7.1 / 4.7.2 (Jul / Aug 2026 — maintenance)

Both announcements state "there are no known incompatibilities with the previous"
release ([4.7.1](https://godotengine.org/article/maintenance-release-godot-4-7-1/),
14 July 2026; [4.7.2](https://godotengine.org/article/maintenance-release-godot-4-7-2/),
18 August 2026). Listed fixes a game can observe (fixes, not API changes):

| Release | Subsystem | Fix |
|---------|-----------|-----|
| 4.7.1 | Navigation | Navigation agents no longer unconditionally added to avoidance simulation after pause resume (GH-120249) |
| 4.7.1 | GUI | Virtual keyboard no longer opens automatically when a popup menu shows (GH-120768) |
| 4.7.2 | Core | Negative weights forbidden in `RandomPCG::rand_weighted` (GH-120004) |
| 4.7.2 | GUI | `BaseButton` input fixed when `enable_long_press_as_right_click` is true (GH-120962) |
| 4.7.2 | Input | Simultaneous shift release fixed (GH-120327); Windows high-polling-rate mouse performance fixed (GH-109639) |
| 4.7.2 | Multiplayer | Peers no longer stop replication on deleting a node they spawned with `MultiplayerSpawner` (GH-109864) |

NOT SOURCEABLE — the complete 4.7.1 (78 fixes) and 4.7.2 (57 fixes) lists are not
covered by the announcement pages, which list a subset; the interactive changelog
(https://godotengine.github.io/godot-interactive-changelog/) was not read.

## 4.5 → 4.6 (Jan 2026 — POST-CUTOFF, HIGH RISK)

| Subsystem | Change | Details |
|-----------|--------|---------|
| Physics | Jolt is now the DEFAULT 3D physics engine | New projects use Jolt automatically. Existing projects keep their setting. Some HingeJoint3D properties (like `damp`) only work with GodotPhysics. |
| Rendering | Glow processes BEFORE tonemapping | Was after tonemapping. Scenes with glow will look different. Adjust intensity/blend in WorldEnvironment. |
| Rendering | D3D12 default on Windows | Was Vulkan. For better driver compatibility. |
| Rendering | AgX tonemapper new controls | White point and contrast parameters added. |
| Core | Quaternion initializes to identity | Was zero. Unlikely to affect most code but technically breaking. |
| UI | Dual-focus system | Mouse/touch focus now separate from keyboard/gamepad focus. Visual feedback differs by input method. |
| Animation | IK system fully restored | CCDIK, FABRIK, Jacobian IK, Spline IK, TwoBoneIK via SkeletonModifier3D nodes. |
| Editor | New "Modern" theme default | Grayscale replaces blue-tint. Restore: Editor Settings → Interface → Theme → Style: Classic |
| Editor | "Select Mode" keybind changed | New "Select Mode" (v key) prevents accidental transforms. Old mode renamed "Transform Mode" (q key). |
| 2D | TileMapLayer scene tile rotation | Scene tiles can now be rotated like atlas tiles. |
| Localization | CSV plural form support | No longer requires Gettext for plurals. Context columns added. |
| C# | Automatic string extraction | Translation strings auto-extracted from C# code. |
| Plugins | New EditorDock class | Specialized container for plugin docks with layout control. |

## 4.4 → 4.5 (Late 2025 — POST-CUTOFF, HIGH RISK)

| Subsystem | Change | Details |
|-----------|--------|---------|
| GDScript | Variadic arguments added | Functions can accept `...` arbitrary params — new language feature |
| GDScript | `@abstract` decorator | Abstract classes and methods now enforceable |
| GDScript | Script backtracing | Detailed call stacks available even in Release builds |
| Rendering | Stencil buffer support | New capability for advanced visual effects |
| Rendering | SMAA 1x antialiasing | New post-processing AA option |
| Rendering | Shader Baker | Pre-compiles shaders — reportedly 20x faster startup on some demos |
| Rendering | Bent normal maps, specular occlusion | New material features |
| Accessibility | Screen reader support | Control nodes work with accessibility tools via AccessKit |
| Editor | Live translation preview | Test GUI layouts in different languages in-editor |
| Physics | 3D interpolation rearchitected | Moved from RenderingServer to SceneTree. API unchanged but internals differ. |
| Animation | BoneConstraint3D | New: AimModifier3D, CopyTransformModifier3D, ConvertTransformModifier3D |
| Resources | `duplicate_deep()` added | New explicit method for deep duplication of nested resources |
| Navigation | Dedicated 2D navigation server | No longer a proxy to 3D navigation; smaller export for 2D games |
| UI | FoldableContainer node | New accordion-style container for collapsible UI sections |
| UI | Recursive Control behavior | Disable mouse/focus interactions across entire node hierarchies |
| Platform | visionOS export support | New platform target |
| Platform | SDL3 gamepad driver | Delegated gamepad handling to SDL library |
| Platform | Android 16KB page support | Required for Google Play targeting Android 15+ |

## 4.3 → 4.4 (Mid 2025 — NEAR CUTOFF, VERIFY)

| Subsystem | Change | Details |
|-----------|--------|---------|
| Core | `FileAccess.store_*` return `bool` | Was `void`. Methods: `store_8`, `store_16`, `store_32`, `store_64`, `store_buffer`, `store_csv_line`, `store_double`, `store_float`, `store_half`, `store_line`, `store_pascal_string`, `store_real`, `store_string`, `store_var` |
| Core | `OS.execute_with_pipe` | Added optional `blocking` parameter |
| Core | `RegEx.compile/create_from_string` | Added optional `show_error` parameter |
| Rendering | `RenderingDevice.draw_list_begin` | Many parameters removed; `breadcrumb` parameter added |
| Rendering | `Shader.set_default_texture_parameter()` / `get_default_texture_parameter()` | Parameter/return type changed from `Texture2D` to `Texture`; the shading language did not change |
| Particles | `.restart()` method | Added optional `keep_seed` parameter (CPU/GPU 2D/3D) |
| GUI | `RichTextLabel.push_meta` | Added optional `tooltip` parameter |
| GUI | `GraphEdit.connect_node` | Added optional `keep_alive` parameter |

## 4.2 → 4.3 (In Training Data — LOW RISK)

| Subsystem | Change | Details |
|-----------|--------|---------|
| Animation | `Skeleton3D.add_bone` returns `int32` | Was `void` |
| Animation | `bone_pose_updated` signal | Replaced by `skeleton_updated` |
| TileMap | `TileMapLayer` replaces `TileMap` | One node per layer instead of multi-layer single node |
| Navigation | `NavigationRegion2D` | Removed `avoidance_layers`, `constrain_avoidance` properties |
| Editor | `EditorSceneFormatImporterFBX` | Renamed to `EditorSceneFormatImporterFBX2GLTF` |
| Animation | AnimationMixer base class | AnimationPlayer and AnimationTree now extend AnimationMixer |
