# Godot UI — Quick Reference

Last verified: 2026-10-20 | Engine: Godot 4.7

4.7 entries checked 2026-10-20 against the [4.6→4.7 migration guide](https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.7.html), the [4.7 release notes](https://godotengine.org/releases/4.7/) and the 4.7 class reference; sections for 4.6 and earlier were last verified 2026-02-12.

## What Changed Since ~4.3 (LLM Cutoff)

### 4.7 Changes
- **`Control.offset_transform_*`**: visual transform independent of container layout;
  `offset_transform_visual_only` defaults to `true` (input stays at the original
  location) ([Control](https://docs.godotengine.org/en/4.7/classes/class_control.html))
- **`RichTextLabel` images**: `add_image`/`update_image` `width`/`height` are `float`;
  `width_in_percent`/`height_in_percent` → `width_unit`/`height_unit`
  (`IMAGE_UNIT_PIXEL`, `IMAGE_UNIT_PERCENT`, `IMAGE_UNIT_EM`); `UPDATE_WIDTH_IN_PERCENT`
  → `UPDATE_WIDTH_UNIT` ([RichTextLabel](https://docs.godotengine.org/en/4.7/classes/class_richtextlabel.html))
- **`Control.accessibility_live`** typed `AccessibilityServer.AccessibilityLiveMode` (C#-breaking)
- `PopupMenu` search bar; `TextureRect` tiles part of an `AtlasTexture`; `Tree` drop
  indicator; landmark navigation for screen readers; `VirtualJoystick` (see `input.md`)
- 4.7.1: popup menus no longer open the virtual keyboard automatically (GH-120768);
  4.7.2: `BaseButton` with `enable_long_press_as_right_click` fixed (GH-120962)

### 4.6 Changes
- **Dual-focus system**: Mouse/touch focus is now SEPARATE from keyboard/gamepad focus
  - Visual feedback differs by input method
  - Custom focus implementations may need updating
- **TabContainer**: Tab properties editable directly in Inspector
- **TileMapLayer scene tile rotation**: Scene tiles can be rotated like atlas tiles

### 4.5 Changes
- **FoldableContainer**: New accordion-style UI node for collapsible sections
- **Recursive Control behavior**: Disable mouse/focus for entire node hierarchies
  with a single property
- **Screen reader support**: Control nodes work with AccessKit
- **Live translation preview**: Test different locales in-editor
- **`RichTextLabel.push_meta`**: Added optional `tooltip` parameter (from 4.4)

### 4.4 Changes
- **`GraphEdit.connect_node`**: Added optional `keep_alive` parameter

## Current API Patterns

### Theme and Style (4.6)
```gdscript
# Editor uses new "Modern" theme by default
# For game UI, use custom themes as before:
var theme := Theme.new()
theme.set_color(&"font_color", &"Label", Color.WHITE)
theme.set_font_size(&"font_size", &"Label", 24)
```

### Focus Management (4.6 — CHANGED)
```gdscript
# Keyboard/gamepad focus (grab_focus still works)
func _ready() -> void:
    %StartButton.grab_focus()

# IMPORTANT: In 4.6, mouse hover is separate from keyboard focus
# Both can be active simultaneously on different controls
# Test your UI with BOTH mouse and keyboard/gamepad

# Focus neighbors (unchanged)
%Button1.focus_neighbor_bottom = %Button2.get_path()
%Button1.focus_neighbor_right = %Button3.get_path()
```

### Offset Transform (4.7 — NEW)
```gdscript
# Pop a button inside a container without fighting the layout
func _on_play_button_mouse_entered() -> void:
    %PlayButton.offset_transform_enabled = true
    %PlayButton.offset_transform_scale = Vector2(1.1, 1.1)
    # offset_transform_visual_only = true (default): hit area stays unscaled
```

### FoldableContainer (4.5 — NEW)
```gdscript
# Accordion-style collapsible container
# Add as parent of content you want to make collapsible
# Children show/hide when header is clicked
# Configure via editor properties or code
```

### Recursive Disable (4.5 — NEW)
```gdscript
# Disable all mouse/focus interactions for a hierarchy
# Useful for disabling entire menu sections
%SettingsPanel.mouse_filter = Control.MOUSE_FILTER_IGNORE
# In 4.5+, this can propagate recursively to children
```

### Localization-Ready UI (best practice)
```gdscript
# Use tr() for all visible strings
label.text = tr("MENU_START_GAME")

# Use auto-wrap for labels (text length varies by language)
label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART

# Test with live translation preview in editor (4.5+)
```

## Common Mistakes
- Using `width_in_percent` / `UPDATE_WIDTH_IN_PERCENT` on `RichTextLabel` images (renamed in 4.7)
- Animating `scale`/`position` of a container child instead of `offset_transform_*` (4.7)
- Assuming `grab_focus()` affects mouse focus (keyboard/gamepad only in 4.6)
- Not testing UI with both mouse and gamepad after upgrading to 4.6
- Hardcoding strings instead of using `tr()` for localization
- Not using `FoldableContainer` for collapsible UI (new in 4.5, cleaner than custom)
