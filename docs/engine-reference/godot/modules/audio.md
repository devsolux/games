# Godot Audio — Quick Reference

Last verified: 2026-10-20 | Engine: Godot 4.7

4.7 entries checked 2026-10-20 against the [4.6→4.7 migration guide](https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.7.html), the [4.7 release notes](https://godotengine.org/releases/4.7/) and the 4.7 class reference; sections for 4.6 and earlier were last verified 2026-02-12.

## What Changed Since ~4.3 (LLM Cutoff)

No major breaking changes to the audio API in 4.4–4.6. The core audio system
remains stable. Key updates are workflow improvements:

### 4.7 Changes
- **Default `area_mask` changed `1` → `0` (disabled)**: an `Area2D`/`Area3D`
  `audio_bus_override` no longer affects a player left at the default mask; set
  `area_mask` to layer 1 (GH-107679). The guide names `AudioStreamPlayer`; the class
  reference shows `AudioStreamPlayer2D.area_mask` default `1` in
  [4.6](https://docs.godotengine.org/en/4.6/classes/class_audiostreamplayer2d.html)
  and `0` in [4.7](https://docs.godotengine.org/en/4.7/classes/class_audiostreamplayer2d.html)
  (`AudioStreamPlayer3D` not checked)
- **`AudioEffectSpectrumAnalyzer.tap_back_pos` removed** (no replacement listed)

### 4.6 Changes
- **No audio-specific breaking changes** in this release

### 4.5 Changes
- **No audio-specific breaking changes** in this release

## Current API Patterns

### Playing Audio
```gdscript
@onready var sfx_player: AudioStreamPlayer = %SFXPlayer
@onready var music_player: AudioStreamPlayer = %MusicPlayer

func play_sfx(stream: AudioStream) -> void:
    sfx_player.stream = stream
    sfx_player.play()

func play_music(stream: AudioStream, fade_time: float = 1.0) -> void:
    var tween: Tween = create_tween()
    tween.tween_property(music_player, "volume_db", -80.0, fade_time)
    await tween.finished
    music_player.stream = stream
    music_player.volume_db = 0.0
    music_player.play()
```

### Area Bus Override (4.7 — set the mask)
```gdscript
@onready var sfx_2d: AudioStreamPlayer2D = %Waterfall

func _ready() -> void:
    sfx_2d.area_mask = 1  # 4.7 default is 0; layer 1 restores 4.6 Area2D bus overrides
```

### 3D Spatial Audio
```gdscript
@onready var audio_3d: AudioStreamPlayer3D = %AudioPlayer3D

func _ready() -> void:
    audio_3d.max_distance = 50.0
    audio_3d.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
    audio_3d.unit_size = 10.0
```

### Audio Buses
```gdscript
# Set bus volumes
AudioServer.set_bus_volume_db(AudioServer.get_bus_index(&"Music"), volume_db)
AudioServer.set_bus_volume_db(AudioServer.get_bus_index(&"SFX"), volume_db)

# Mute a bus
AudioServer.set_bus_mute(AudioServer.get_bus_index(&"Music"), true)
```

### Object Pooling for SFX
```gdscript
# Pre-create multiple AudioStreamPlayer nodes for concurrent sounds
var _sfx_pool: Array[AudioStreamPlayer] = []

func _ready() -> void:
    for i in range(8):
        var player := AudioStreamPlayer.new()
        player.bus = &"SFX"
        add_child(player)
        _sfx_pool.append(player)

func play_pooled(stream: AudioStream) -> void:
    for player in _sfx_pool:
        if not player.playing:
            player.stream = stream
            player.play()
            return
```

## Common Mistakes
- Relying on the default `area_mask` for `Area2D`/`Area3D` bus overrides (`0` since 4.7)
- Creating new AudioStreamPlayer nodes at runtime instead of pooling
- Not using audio buses for volume categories (Music, SFX, UI, Voice)
- Using `_process()` for audio timing instead of signals (`finished`)
