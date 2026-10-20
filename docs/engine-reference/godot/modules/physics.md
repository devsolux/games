# Godot Physics — Quick Reference

Last verified: 2026-10-20 | Engine: Godot 4.7

4.7 entries checked 2026-10-20 against the [4.6→4.7 migration guide](https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.7.html), the [4.7 release notes](https://godotengine.org/releases/4.7/) and the 4.7 class reference; sections for 4.6 and earlier were last verified 2026-02-12.

## What Changed Since ~4.3 (LLM Cutoff)

### 4.7 Changes
- **`CollisionShape2D.one_way_collision_direction`** (`Vector2`, default `Vector2(0, 1)`):
  one-way collision in any direction, "relative and local to the shape"; before 4.7
  it "was assumed that the one-way direction was locally up". `one_way_collision`
  has no effect under an `Area2D`
  ([CollisionShape2D](https://docs.godotengine.org/en/4.7/classes/class_collisionshape2d.html))
- `PhysicsServer2D.body_set_shape_as_one_way_collision` gains optional `direction`;
  `PhysicsServer2DExtension._body_set_shape_as_one_way_collision` gains a required
  `direction` (GDExtension-breaking)
- Audio player default `area_mask` changed `1` → `0` — `Area2D`/`Area3D`
  `audio_bus_override` needs the mask set back to layer 1 (GH-107679)
- **Jolt 3D**: `WorldBoundaryShape3D` plane-distance sign reversed vs 4.6 (flip it,
  GH-118948); `SoftBody3D` mass defaults to 1 kg for the whole body and
  `linear_stiffness` is applied — re-tune `linear_stiffness`/`damping_coefficient`
  (GH-116041); `Area3D` reports `SoftBody3D` overlaps (GH-114198)

### 4.6 Changes
- **Jolt Physics is the DEFAULT 3D engine** for new projects
  - Existing projects keep their current physics engine setting
  - Better determinism, stability, and performance than GodotPhysics3D
  - Some HingeJoint3D properties (`damp`) only work with GodotPhysics3D
  - 2D physics UNCHANGED (still Godot Physics 2D)

### 4.5 Changes
- **3D physics interpolation rearchitected**: Moved from RenderingServer to SceneTree
  - User-facing API unchanged, but internal behavior may differ in edge cases

## Physics Engine Selection (4.6)

```
Project Settings → Physics → 3D → Physics Engine:
- Jolt Physics (DEFAULT for new projects)
- GodotPhysics3D (legacy, still available)
```

### Jolt vs GodotPhysics3D

| Feature | Jolt (default) | GodotPhysics3D |
|---------|---------------|----------------|
| Determinism | Better | Inconsistent |
| Stability | Better | Adequate |
| Performance | Better for complex scenes | Adequate |
| HingeJoint3D `damp` | NOT supported | Supported |
| Runtime warnings | Yes, for unsupported properties | No |
| Collision margins | May behave differently | Original behavior |

## Current API Patterns

### Basic Physics Setup (unchanged)
```gdscript
# CharacterBody3D movement — API unchanged across engines
extends CharacterBody3D

@export var speed: float = 5.0
@export var jump_velocity: float = 4.5

func _physics_process(delta: float) -> void:
    if not is_on_floor():
        velocity += get_gravity() * delta

    if Input.is_action_just_pressed("jump") and is_on_floor():
        velocity.y = jump_velocity

    var input_dir: Vector2 = Input.get_vector("left", "right", "forward", "back")
    var direction: Vector3 = (transform.basis * Vector3(input_dir.x, 0, input_dir.y)).normalized()
    velocity.x = direction.x * speed
    velocity.z = direction.z * speed

    move_and_slide()
```

### One-Way Platform (4.7 — direction configurable)
```gdscript
@onready var platform_shape: CollisionShape2D = %PlatformShape

func _ready() -> void:
    platform_shape.one_way_collision = true
    platform_shape.one_way_collision_direction = Vector2(0, 1)  # the default
    platform_shape.one_way_collision_margin = 1.0
```

### Raycasting (unchanged)
```gdscript
var space_state: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
var query := PhysicsRayQueryParameters3D.create(from, to)
query.collision_mask = collision_mask
var result: Dictionary = space_state.intersect_ray(query)
if result:
    var hit_point: Vector3 = result.position
    var hit_normal: Vector3 = result.normal
```

## Common Mistakes
- Keeping a 4.6 `WorldBoundaryShape3D` plane sign under Jolt in 4.7 (reversed)
- Assuming GodotPhysics3D is the default (Jolt since 4.6)
- Using HingeJoint3D `damp` property without checking physics engine (Jolt ignores it)
- Not testing collision edge cases when switching between physics engines
