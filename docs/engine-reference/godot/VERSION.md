# Godot Engine — Version Reference

| Field | Value |
|-------|-------|
| **Engine Version** | Godot 4.7 |
| **Installed at pin time** | NOT DETERMINED in this framework reference — each game's `/setup-engine` §3 probes the installed editor and records the result in that game's `production/engine-setup.md`. |
| **Release Date** | 18 June 2026 (4.7.1: 14 July 2026; 4.7.2: 18 August 2026) |
| **Project Pinned** | 2026-10-20 (re-pinned from Godot 4.6, pinned 2026-02-12) |
| **Last Docs Verified** | 2026-10-20 |
| **LLM Knowledge Cutoff** | May 2025 |

Release dates: the godotengine.org release blog lists "Godot 4.7 – Lights, Camera,
Action!" on 18 June 2026, "Maintenance release: Godot 4.7.1" on 14 July 2026 and
"Maintenance release: Godot 4.7.2" on 18 August 2026
(https://godotengine.org/blog/release/); the 4.7-stable download archive page
and `CHANGELOG.md` (`## 4.7 - 2026-06-18`) give the same 4.7 date.

Installed-version observation (2026-10-20, not a `/setup-engine` probe of a
configured game): the owner reported, and this reference update re-ran,
`godot --version` → `4.7.2.stable.official.ed1daf0bf` (`godot` on `PATH`). The
owner decided the pilot game pins 4.7.2; that game's `/setup-engine` run records
its own probe in its `production/engine-setup.md`.

## Knowledge Gap Warning

The LLM's training data likely covers Godot up to ~4.3. Versions 4.4, 4.5,
4.6 and 4.7 introduced significant changes that the model does NOT know about.
Always cross-reference this directory before suggesting Godot API calls.

## Installed-Version Gap Warning

The warning above is one-directional — it covers the **model** knowing less than
this pin. The reverse gap is real and `/setup-engine` §3 creates it deliberately
("pin the newer one and upgrade later"): this reference can sit **ahead of the
installed editor**, and an agent citing it correctly then emits APIs that do not
compile locally. **Check the game's installed-editor probe — `Installed at pin time`
in its `production/engine-setup.md` — before trusting a version-qualified claim**;
a missing record or `NOT DETERMINED` means the gap is unknown, not absent.

## Post-Cutoff Version Timeline

| Version | Release | Risk Level | Key Theme |
|---------|---------|------------|-----------|
| 4.4 | ~Mid 2025 | MEDIUM | Jolt physics option, FileAccess return types, shader texture type changes |
| 4.5 | ~Late 2025 | HIGH | Accessibility (AccessKit), variadic args, @abstract, shader baker, SMAA |
| 4.6 | Jan 2026 | HIGH | Jolt default, glow rework, D3D12 default on Windows, IK restored |
| 4.7 | 18 Jun 2026 | HIGH | Keyboard/mouse device IDs, VirtualJoystick, CollisionShape2D one-way direction, thinner CanvasItem lines, new-project stretch defaults, Control offset transforms, HDR output, GDScript override return types |

4.7 is HIGH because the 4.6 → 4.7 migration guide lists behaviour changes that
reach 2D games without an API error (input device IDs, line drawing, audio
`area_mask`, GDScript overrides); see `breaking-changes.md`. 4.7.1 and 4.7.2
each state "no known incompatibilities" with the previous release.

## Verified Sources

- Official docs: https://docs.godotengine.org/en/stable/
- 4.6→4.7 migration: https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.7.html (served as the 4.7 docs, checked 2026-10-20)
- 4.5→4.6 migration: https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.6.html
- 4.4→4.5 migration: https://docs.godotengine.org/en/stable/tutorials/migrating/upgrading_to_godot_4.5.html
- 4.7 class reference: https://docs.godotengine.org/en/4.7/classes/
- 4.7 command line: https://docs.godotengine.org/en/4.7/tutorials/editor/command_line_tutorial.html
- Changelog: https://github.com/godotengine/godot/blob/master/CHANGELOG.md
- Release notes: https://godotengine.org/releases/4.7/ (the 4.7 announcement https://godotengine.org/article/godot-4-7-lights-camera-action/ redirects here)
- Release notes (previous): https://godotengine.org/releases/4.6/
- Maintenance: https://godotengine.org/article/maintenance-release-godot-4-7-1/ and https://godotengine.org/article/maintenance-release-godot-4-7-2/
- Download archive: https://godotengine.org/download/archive/4.7-stable/
