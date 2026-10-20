# Godot Rendering — Quick Reference

Last verified: 2026-10-20 | Engine: Godot 4.7

4.7 entries checked 2026-10-20 against the [4.6→4.7 migration guide](https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.7.html), the [4.7 release notes](https://godotengine.org/releases/4.7/) and the 4.7 class reference; sections for 4.6 and earlier were last verified 2026-02-12.

## What Changed Since ~4.3 (LLM Cutoff)

### 4.7 Changes
- **2D lines thinner**: `CanvasItem` no longer adds an antialiasing feather when
  drawing lines; increase the width where the old look mattered (GH-105122)
- **New-project stretch defaults**: `display/window/stretch/mode = canvas_items`,
  `display/window/stretch/aspect = expand` (was `disabled` / `keep`) — newly created
  projects only; the 4.7 [ProjectSettings](https://docs.godotengine.org/en/4.7/classes/class_projectsettings.html)
  reference still lists `"disabled"` / `"keep"` as property defaults
- **HDR output**: Windows, macOS, iOS, visionOS, Linux (Wayland)
- **Nearest-neighbor filtering for 3D rendering** in viewports; `AreaLight3D` node;
  clearcoat reworked (materials may look different); 3D particles scale/rotate
- `LinearToSRGB` visual shader no longer clamps to `[0.0, 1.0]` (Mobile, Forward+)
- `get_format` moved to `Texture2D`; `RenderingServer.particles_request_process_time`
  `time` → `process_time`; `sky_reflections/roughness_layers` default `7` → `8`
- 4.7.1/4.7.2 fix lighting with non-uniform scale (GH-119784), orthographic
  directional shadow culling (GH-120711) and PCSS shadow range (GH-120774)

### 4.6 Changes
- **D3D12 is the default rendering backend on Windows** (was Vulkan)
- **Glow processes before tonemapping** (was after) — uses screen blending mode
- **AgX tonemapper**: new white point and contrast controls
- **SSR overhauled**: better realism, visual stability, and performance

### 4.5 Changes
- **Shader Baker**: Pre-compiles shaders to reduce startup time
- **SMAA 1x**: New anti-aliasing option (sharper than FXAA, cheaper than TAA)
- **Stencil buffer support**: Enables selective geometry masking/portal effects
- **Bent normal maps**: Directional occlusion encoded in normal map textures
- **Specular occlusion**: Ambient occlusion now correctly affects reflections

### 4.4 Changes
- **`RenderingDevice.draw_list_begin`**: Many parameters removed; optional `breadcrumb` added
- **`Shader` default-texture methods**: `set_default_texture_parameter()` takes and
  `get_default_texture_parameter()` returns `Texture`, not `Texture2D` (the shading
  language's `sampler2D` / `texture()` did not change)
- **Particles `.restart()`**: Added optional `keep_seed` parameter

### 4.3 Changes (in training data)
- **Compositor node**: `Compositor` + `CompositorEffect` for post-processing chains

## Current API Patterns

### Post-Processing (4.3+)
```gdscript
# Use Compositor node — NOT manual viewport shader chains
# Add Compositor as child of WorldEnvironment or Camera3D
# Create CompositorEffect resources for each post-process step
```

### Anti-Aliasing Options (4.6)
```
Project Settings → Rendering → Anti Aliasing:
- MSAA 2D/3D: Hardware MSAA (quality but expensive)
- Screen Space AA: FXAA (fast, blurry) or SMAA (sharp, moderate cost)  # SMAA new in 4.5
- TAA: Temporal (best quality, ghosting on fast motion)
```

### Stretch Settings (4.7 — set explicitly)
```
project.godot [display]:
window/stretch/mode="canvas_items"   # new-project default in 4.7
window/stretch/aspect="expand"       # new-project default in 4.7
# Property defaults remain "disabled" / "keep"; write the keys explicitly
```

### Rendering Backend Selection (4.6)
```
Project Settings → Rendering → Renderer:
- Forward+ (default): Full featured, desktop-focused
- Mobile: Optimized for mobile/low-end, limited features
- Compatibility: OpenGL 3.3 / WebGL 2, broadest hardware support

Windows default backend: D3D12 (was Vulkan pre-4.6)
```

## Common Mistakes
- Expecting 4.6 line thickness from `CanvasItem` line drawing (`draw_line()` etc.) in 4.7 (antialiasing feather removed)
- Assuming a hand-written `project.godot` gets the 4.7 new-project stretch defaults
- Assuming Vulkan is the default backend on Windows (D3D12 since 4.6)
- Using manual viewport chains instead of Compositor for post-processing
- Passing or expecting `Texture2D` in `Shader.set_default_texture_parameter()` /
  `get_default_texture_parameter()` (the type is `Texture` since 4.4 — the shading
  language's `sampler2D` / `texture()` did not change)
- Not using Shader Baker for projects with many shader variants
