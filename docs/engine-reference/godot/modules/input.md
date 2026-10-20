# Godot Input — Quick Reference

Last verified: 2026-10-20 | Engine: Godot 4.7

4.7 entries checked 2026-10-20 against the [4.6→4.7 migration guide](https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.7.html), the [4.7 release notes](https://godotengine.org/releases/4.7/) and the 4.7 class reference; sections for 4.6 and earlier were last verified 2026-02-12.

## What Changed Since ~4.3 (LLM Cutoff)

### 4.7 Changes
- **Keyboard/mouse device IDs**: `InputEvent.device` is `InputEvent.DEVICE_ID_KEYBOARD`
  (16) or `InputEvent.DEVICE_ID_MOUSE` (32), no longer `0` — some joypads use `0`
  (GH-116274; [InputEvent](https://docs.godotengine.org/en/4.7/classes/class_inputevent.html))
- **`VirtualJoystick` node** (a `Control`): simulates `action_left/right/up/down`
  (defaults `&"ui_left"` … `&"ui_down"`); modes `JOYSTICK_FIXED` (default),
  `JOYSTICK_DYNAMIC`, `JOYSTICK_FOLLOWING`; signals `pressed`, `released`, `tapped`,
  `flicked`, `flick_canceled` ([VirtualJoystick](https://docs.godotengine.org/en/4.7/classes/class_virtualjoystick.html))
- **`input_devices/joypads/ignore_joypad_on_unfocused_application`** (default `false`)
- iOS controllers use SDL3; controller gyroscope/accelerometer reading added
  (NOT SOURCEABLE — the gyro API names are not covered by this reference)
- 4.7.2 fixes simultaneous shift release (GH-120327) and Windows high-polling-rate
  mouse performance (GH-109639)

### 4.6 Changes
- **Dual-focus system**: Mouse/touch focus is now separate from keyboard/gamepad focus
  - Visual feedback differs by input method
  - Custom focus implementations may need updating
- **Select Mode keybind changed**: "Select Mode" is now `v` key; old mode renamed "Transform Mode" (`q` key)

### 4.5 Changes
- **SDL3 gamepad driver**: Gamepad handling delegated to SDL library for better cross-platform support
- **Recursive Control disable**: Single property disables mouse/focus for entire node hierarchies

### 4.3 Changes (in training data)
- **InputEventShortcut**: Dedicated event type for menu shortcuts (optional)

## Current API Patterns

### Input Actions (unchanged)
```gdscript
func _physics_process(delta: float) -> void:
    var input_dir: Vector2 = Input.get_vector(
        &"move_left", &"move_right", &"move_forward", &"move_back"
    )
    if Input.is_action_just_pressed(&"jump"):
        jump()
```

### Input Events (unchanged)
```gdscript
func _unhandled_input(event: InputEvent) -> void:
    if event is InputEventMouseButton:
        if event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
            handle_click(event.position)
    elif event is InputEventKey:
        if event.keycode == KEY_ESCAPE and event.pressed:
            toggle_pause()
```

### Device IDs (4.7 — CHANGED)
```gdscript
func _input(event: InputEvent) -> void:
    if event is InputEventJoypadButton or event is InputEventJoypadMotion:
        _active_pad = event.device  # a joypad may be device 0
    elif event.device == InputEvent.DEVICE_ID_KEYBOARD:
        _using_keyboard = true
```

### Touch Joystick (4.7 — NEW)
```gdscript
# VirtualJoystick feeds InputMap actions, so movement code stays unchanged
@onready var stick: VirtualJoystick = %VirtualJoystick

func _ready() -> void:
    stick.action_left = &"move_left"
    stick.action_right = &"move_right"
    stick.action_up = &"move_forward"
    stick.action_down = &"move_back"
    stick.joystick_mode = VirtualJoystick.JOYSTICK_DYNAMIC
```

### Focus Management (4.6 — CHANGED)
```gdscript
# Mouse/touch and keyboard/gamepad focus are now SEPARATE
# Visual styles may differ depending on which input method is active
# If you have custom focus drawing, test with both input methods

# Standard approach still works:
func _ready() -> void:
    %StartButton.grab_focus()  # Keyboard/gamepad focus

# But be aware: mouse hover focus != keyboard focus in 4.6
```

### Gamepad (4.5+ — SDL3 backend)
```gdscript
# API unchanged, but SDL3 provides:
# - Better device detection across platforms
# - Improved rumble support
# - More consistent button mapping

func _input(event: InputEvent) -> void:
    if event is InputEventJoypadButton:
        if event.button_index == JOY_BUTTON_A and event.pressed:
            confirm_selection()
```

## Common Mistakes
- Treating `event.device == 0` as keyboard/mouse (4.7: `DEVICE_ID_KEYBOARD` / `DEVICE_ID_MOUSE`; joypads may be `0`)
- Not testing both mouse and keyboard focus paths (dual-focus in 4.6)
- Assuming `grab_focus()` affects mouse focus (it only affects keyboard/gamepad in 4.6)
- Using string literals instead of `StringName` (`&"action"`) for action names in hot paths
