# /setup-engine — Section 4: Update CLAUDE.md Technology Stack

> Part of `/setup-engine`. `SKILL.md` names when to read this file; the settings it
> resolved and the rules under its later headings still apply here.

## 4. Update CLAUDE.md Technology Stack

### Language Selection (Godot only)

If Godot was chosen, reuse the already approved primary/secondary language from
the canonical requirements or config. Ask only when language is unresolved,
**before** showing the proposed Technology Stack:

> "Godot supports two primary languages:
>
>   **A) GDScript** — Python-like, Godot-native, fastest iteration. Best for beginners, solo devs, and teams coming from Python or Lua.
>   **B) C#** — use the .NET SDK supported by the chosen Godot release; verify
>      target support and required tooling.
>   **C) Both** — GDScript for gameplay/UI scripting, C# for performance-critical systems. Advanced setup — requires .NET SDK alongside Godot.
>
> Which will this project primarily use?"

Record the choice. It determines the CLAUDE.md template, naming conventions, specialist routing, and which agent is spawned for code files throughout the project.

### Primary Language (Unreal)

If Unreal was chosen and the primary language is not already established, ask via `AskUserQuestion`: "Will most gameplay logic live in
C++ or in Blueprints?" — `[A] C++ (Blueprints for tuning and prototyping)` /
`[B] Blueprint-primary (C++ only where needed)`. Default to C++ if the user has no
preference. The answer sets `engine.language` (`"C++"` or `"Blueprint"`).

---

Read `CLAUDE.md` and show the user the proposed Technology Stack changes.
Apply the approved setup changeset. If these edits are not yet authorized, ask:
"May I write these engine settings to `CLAUDE.md`?" The answer covers the import
and stack update together; do not repeat the same question later.

Create a `## Technology Stack` section if it is absent; otherwise update its
existing engine-derived lines. Place a new section after the project/engine
truth section and before the shared standards. Treat it as a concise derived
summary of the approved `project.yaml` settings, never a second configuration
authority. Preserve unrelated project guidance and replace any existing
`[CHOOSE]` placeholders with the actual approved values:

**For Godot** — use the template matching the language chosen above. See `references/godot-language-config.md` (**A1**) for all three variants (GDScript, C#, Both).

**For Unity:**
```markdown
- **Engine**: Unity [version]
- **Language**: C#
- **Build System**: Unity Build Pipeline
- **Asset Pipeline**: Unity Asset Import Pipeline [plus already-approved packages]
```

**For Unreal:**
```markdown
- **Engine**: Unreal Engine [version]
- **Language**: [C++ (primary), Blueprint (gameplay prototyping) | Blueprint (primary), C++ where needed]
- **Build System**: Unreal Build Tool (UBT)
- **Asset Pipeline**: Unreal Content Pipeline
```
The Language line follows the primary-language answer above: the first form for
`[A]` (`engine.language: "C++"`), the second for `[B]` (`"Blueprint"`).

**For ThreeNative:**
```markdown
- **Engine**: ThreeNative [version] — C++ engine as Wasm, WebGPU only
- **Language**: TypeScript
- **Build System**: Vite through `tools/threenative/build.mjs`
- **Asset Pipeline**: `@threenative/assets`
```

### Engine reference import

In the same CLAUDE.md write, locate and preserve the complete
`ENGINE-REFERENCE-IMPORT` comment. The template ships with the ThreeNative
import active. In a file with no active import, insert the selected import immediately **below the closing
comment**, on its own line. If an active `@docs/engine-reference/<engine>/VERSION.md`
line already follows that marker, replace that line with the selected import.
Do not put the import inside the comment or append duplicates. Preserve other
imports and project guidance. If adopting a file without the marker, add the
marker and selected import together in the project/engine truth section:
- Godot → `@docs/engine-reference/godot/VERSION.md`
- Unity → `@docs/engine-reference/unity/VERSION.md`
- Unreal → `@docs/engine-reference/unreal/VERSION.md`
- ThreeNative → `@docs/engine-reference/threenative/VERSION.md`

Re-running `/setup-engine` for the same engine leaves one selected import;
changing engines updates that same import after the engine change is approved.
The target `docs/engine-reference/<engine>/` directory is created in Section 7
below if it does not yet exist.

---
