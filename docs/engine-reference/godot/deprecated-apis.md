# Godot — Deprecated APIs

Last verified: 2026-10-20

If an agent suggests any API in the "Deprecated" column, it MUST be replaced
with the "Use Instead" column.

## 4.6 → 4.7

Sources: [4.6→4.7 migration guide](https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.7.html)
and the [4.7 class reference](https://docs.godotengine.org/en/4.7/classes/), checked
2026-10-20. Neither 4.7.1 nor 4.7.2 lists a deprecation or incompatibility
([4.7.1](https://godotengine.org/article/maintenance-release-godot-4-7-1/),
[4.7.2](https://godotengine.org/article/maintenance-release-godot-4-7-2/)).

| Deprecated | Use Instead | Since | Notes |
|------------|-------------|-------|-------|
| `type_exists()` | `ClassDB.class_exists()` | 4.7 | [@GDScript](https://docs.godotengine.org/en/4.7/classes/class_@gdscript.html): "Deprecated: Use ClassDB.class_exists() instead."; `CHANGELOG.md` 4.7: "Deprecate `type_exists()` global function" |
| `RichTextLabel.UPDATE_WIDTH_IN_PERCENT` | `RichTextLabel.UPDATE_WIDTH_UNIT` | 4.7 | Renamed; GDScript-breaking |
| `add_image`/`update_image(..., width_in_percent, height_in_percent)` (`bool`) | `width_unit`, `height_unit` (`RichTextLabel.ImageUnit`: `IMAGE_UNIT_PIXEL`, `IMAGE_UNIT_PERCENT`, `IMAGE_UNIT_EM`) | 4.7 | `width`/`height` are now `float` |
| `DisplayServer.AccessibilityLiveMode` (type of `Control.accessibility_live`) | `AccessibilityServer.AccessibilityLiveMode` | 4.7 | C#-breaking |
| `AudioEffectSpectrumAnalyzer.tap_back_pos` | NOT SOURCEABLE — a replacement is not covered by the migration guide (it lists the property as removed) | 4.7 | Removed |
| `EditorSceneFormatImporter.IMPORT_*` constants | Members of enum `EditorSceneFormatImporter.ImportFlags` | 4.7 | C#-source-breaking |
| `RenderingServer.particles_request_process_time(time)` | Parameter name `process_time` | 4.7 | Matters for C# named arguments |
| Treating `InputEvent.device == 0` as keyboard/mouse | Check the event type, or compare `device` with `InputEvent.DEVICE_ID_KEYBOARD` / `InputEvent.DEVICE_ID_MOUSE` | 4.7 | Some joypads use `0` (GH-116274) |
| Relying on the `CanvasItem` line antialiasing feather for thickness | Draw with an explicit, larger width | 4.7 | Feather removed (GH-105122) |
| Relying on the default `area_mask` of an audio player for `Area2D`/`Area3D` `audio_bus_override` | Set `area_mask` to layer 1 explicitly | 4.7 | Default `1` → `0` (GH-107679) |
| Untyped override of a typed-return method without a final `return` | Add an explicit return (e.g. `return null`) | 4.7 | Overrides inherit the return type (GH-115763) |

## Nodes & Classes

| Deprecated | Use Instead | Since | Notes |
|------------|-------------|-------|-------|
| `TileMap` | `TileMapLayer` | 4.3 | One node per layer instead of multi-layer node |
| `VisibilityNotifier2D` | `VisibleOnScreenNotifier2D` | 4.0 | Renamed for clarity |
| `VisibilityNotifier3D` | `VisibleOnScreenNotifier3D` | 4.0 | Renamed for clarity |
| `YSort` | `Node2D.y_sort_enabled` | 4.0 | Property on Node2D, not a separate node |
| `Navigation2D` / `Navigation3D` | `NavigationServer2D` / `NavigationServer3D` | 4.0 | Server-based API |
| `EditorSceneFormatImporterFBX` | `EditorSceneFormatImporterFBX2GLTF` | 4.3 | Renamed |

## Methods & Properties

| Deprecated | Use Instead | Since | Notes |
|------------|-------------|-------|-------|
| `yield()` | `await signal` | 4.0 | GDScript 2.0 coroutine syntax |
| `connect("signal", obj, "method")` | `signal.connect(callable)` | 4.0 | Callable-based connections |
| `instance()` | `instantiate()` | 4.0 | Renamed |
| `PackedScene.instance()` | `PackedScene.instantiate()` | 4.0 | Renamed |
| `get_world()` | `get_world_3d()` | 4.0 | Explicit 2D/3D split |
| `OS.get_ticks_msec()` | `Time.get_ticks_msec()` | 4.0 | Time singleton preferred |
| `duplicate()` for nested resources | `duplicate_deep()` | 4.5 | Explicit deep copy control |
| `Skeleton3D` signal `bone_pose_updated` | `skeleton_updated` | 4.3 | Renamed |
| `AnimationPlayer.method_call_mode` | `AnimationMixer.callback_mode_method` | 4.3 | Moved to base class |
| `AnimationPlayer.playback_active` | `AnimationMixer.active` | 4.3 | Moved to base class |

## Patterns (Not Just APIs)

| Deprecated Pattern | Use Instead | Why |
|--------------------|-------------|-----|
| String-based `connect()` | Typed signal connections | Type-safe, refactor-friendly |
| `$NodePath` in `_process()` | `@onready var` cached reference | Performance: path lookup every frame |
| Untyped `Array` / `Dictionary` | `Array[Type]`, typed variables | GDScript compiler optimizations |
| `Texture2D` in `Shader.set_default_texture_parameter()` / `get_default_texture_parameter()` | `Texture` base type | Changed in 4.4; the shading language's `sampler2D` / `texture()` did not change |
| Manual post-process viewport chains | `Compositor` + `CompositorEffect` | Structured post-processing (4.3+) |
| GodotPhysics3D for new projects | Jolt Physics 3D | Default since 4.6; better stability |
