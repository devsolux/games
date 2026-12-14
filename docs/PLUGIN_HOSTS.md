# Gamestudio plugin packaging

`project.yaml` owns the `games` identity and framework version.
[The estimate skill](../.claude/skills/estimate/SKILL.md) owns the instructions.
It reads game workspace context, design, code, tests and sprint history. It
requires no bundled resources, agents, lifecycle hooks, tools or MCP servers.
The [estimate behavioral cases](../tests/behavioral/skills/analysis/estimate.md)
cover ambiguous input, missing sprint history, ranges, confidence and read-only
behavior. The full studio workflow uses the template's existing Claude Code
agents, settings and skills.

`make build` generates two archives with the same identity, instructions and
MIT license. `games-plugin-<version>.zip` keeps Claude's native frontmatter and
existing local catalog. `games-portable-plugin-<version>.zip` has an Agent
Plugins 1.0.0 root manifest. Its skill retains the authored name, description
and body, with native `argument-hint`, `user-invocable`, `allowed-tools` and
`model` fields confined to the native package. The portable skill uses normal
host invocation and permissions. Its read-only instructions are advisory at
runtime. Neither archive supplies an executable integration. The GitHub
repository is the source checkout. Each extracted archive directory is its
own package root and the catalog paths resolve relative to that root.

## Host contracts

Contract review on 2026-12-14. See the [installation guide](../README.md#installation)
for each route's registration, inspection, replacement and removal commands.
Release versions below are the assessment targets. Offline checks ran on macOS
arm64. The providers' other platforms have no Gamestudio runtime evidence.

| Host and release | Effective contract and source | Verification and limitations |
| --- | --- | --- |
| Claude Code [2.1.282](https://github.com/anthropics/claude-code/releases/tag/v2.1.282), `ddcb43a`, 2026-09-24, macOS arm64 | Native `.claude-plugin/plugin.json`, default `skills/` discovery and a `.claude-plugin/marketplace.json` catalog with local source `./`. There are no catalog-supplied component paths. The extracted native ZIP serves `games@games` and `/games:estimate`. [Manifest](https://code.claude.com/docs/en/plugins/manifest-reference) · [Marketplace](https://code.claude.com/docs/en/plugins/create-marketplace) · [Commands](https://code.claude.com/docs/en/plugins/cli-reference) | Offline contract checks and strict native manifest and catalog validation passed on the extracted ZIP. |
| Codex CLI [0.177.4](https://github.com/openai/codex/releases/tag/rust-v0.177.4), `50c90d2`, 2026-12-12, macOS arm64 | Portable 1.0.0 discovers `skills/` at the package root. `extensions.com.openai.interface` supplies the display metadata inline. `.agents/plugins/marketplace.json` points `games@games` at the extracted portable ZIP root with `AVAILABLE` policy. Registration and install use distinct commands. [Authoring](https://developers.openai.com/plugins/build/plugins) · [CLI](https://learn.chatgpt.com/docs/developer-commands?surface=cli) · [Tagged loader tests](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/core-plugins/src/agent_plugin_manifest_tests.rs) · [Tagged catalog resolver](https://github.com/openai/codex/blob/rust-v0.177.4/codex-rs/core-plugins/src/marketplace.rs) | Offline schema and tagged contract checks passed. The installed CLI listed `games@games` at the extracted path as available. The catalog retains an opt-in install. The evidence covers Codex CLI with a local catalog. |
| Antigravity CLI [1.5.29](https://antigravity.google/docs/changelog/), 2026-12-11, macOS arm64 target | Portable 1.0.0 support starts in 1.5.9. The root manifest uses fixed skill discovery. A native `.antigravity-plugin/plugin.json` would take precedence and is removed. Install from the extracted portable ZIP directory. `agy plugin validate --strict` checks the effective root. `agy plugin list --json` includes installed component names. [Authoring](https://antigravity.google/docs/build-plugins/#agent-plugins-specification-100-and-110) · [CLI](https://antigravity.google/docs/plugins/?tab=cli) | Offline schema and layout checks. `agy` was unavailable. The portable metadata uses `games` as the name. The previous native display label has no documented 1.0.0 Antigravity extension field. |
| DeepSeek Harness Desktop [0.3.0-rc.2](https://github.com/deepseek-ai/deepseek-harness/releases/tag/dsh-v0.3.0-rc.2), `3c8592f`, 2026-12-14, macOS arm64 assessment | Prerelease workspace route. Desktop initializes its own profile using the shared Web template and base bundle. The filesystem skill provider searches `.dsh/skills` before `.agents/skills` on the local project. A regular directory copy works without symlinks. [Desktop profile](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.3.0-rc.2/apps/desktop/README.md) · [Base bundle](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.3.0-rc.2/packages/bundle/base/cordis.patch.yml) · [Filesystem provider](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.3.0-rc.2/packages/skill/skill-filesystem/README.md) | Desktop was not launched. Installed macOS app metadata reports 0.3.0-rc.1. Native plugin installation is blocked. See the assessment below. |
| GitHub Copilot CLI [1.0.126](https://github.com/github/copilot-cli/releases/tag/v1.0.126), `ec33a30`, 2026-12-14, macOS arm64 target | Recognized portable root takes precedence over alternate manifests. `copilot plugin install` accepts the extracted portable ZIP directory directly. A Copilot marketplace and `com.github.copilot` components are unnecessary for this skill. [CLI reference](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference) | Offline schema and component checks. Host validation and runtime remain pending. |
| Cursor, version and platform unresolved | Existing `.cursor-plugin` manifest and local catalog from the native ZIP. The [Cursor URL](https://cursor.com/docs/plugins) redirected to [Grok Build](https://docs.grok.com/build/agents-window/plugins). | Existing payload checked offline. Current compatibility, discovery and migration are blocked pending a release-matched Cursor contract. |
| VS Code [1.150.0](https://github.com/microsoft/vscode/releases/tag/1.150.0), `c1c08d4`, 2026-12-09, macOS arm64 target | Stable editor with the Copilot harness. Install the extracted portable ZIP directory from Agent Customizations. Portable root discovery uses `skills/`. The packaged `chat.agentSkillsLocations` setting is removed. [Authoring](https://code.visualstudio.com/docs/agents/reference/agent-plugin-reference) · [Install and manage](https://code.visualstudio.com/docs/agent-customization/agent-plugins) · [Migration](https://code.visualstudio.com/docs/agent-customization/migrate-customizations) | Offline schema and component checks. Host validation and runtime remain pending. |
| Windsurf, version and platform unresolved | The native ZIP retains the existing workspace routing rule and workflow. The [Windsurf URL](https://docs.windsurf.com/windsurf/cascade/skills) redirected to [Devin Local](https://docs.devin.ai/desktop/devin-local/customizations). | Existing pointers checked offline. Discovery and migration are blocked pending a release-matched Windsurf contract. |

### DeepSeek native assessment

The prerelease documents Desktop's **Plugins → Add plugin** dialog and accepts
an npm spec, Git source, tarball or absolute local path. Install and bundle
activation are separate actions in that manager. The Desktop-supplied `dsh`
can manage the already initialized `desktop` profile while the app is closed.
The standalone CLI profile and its config output cannot establish Desktop
loading. The public upstream release list shows prereleases for the assessed
surface. [Desktop runtime](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.3.0-rc.2/apps/desktop/README.md) · [Plugin manager UI](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.3.0-rc.2/packages/client/ui-plugin-manager/README.md) · [CLI reference](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.3.0-rc.2/apps/cli/reference/README.md)

The `dsh.bundle.patch` declaration accepts a string or ordered list. Relative
module references resolve beside the patch. The filesystem provider resolves
`customSkillDirs` against its process working directory, and the base bundle
already owns the default filesystem row. A supported package-relative data path
and an additive provider mount with safe deduplication are still unverified.
Gamestudio therefore ships no DSH package, compatibility declaration or registry
entry. Native work needs a verified additive mount, relocation and coexistence
checks, and an isolated Desktop installation and skill load.
[Bundle authoring](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.3.0-rc.2/docs/user/develop/basic/publish.md) · [Provider implementation](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.3.0-rc.2/packages/skill/skill-filesystem/src/index.ts) · [Registry compatibility](https://github.com/deepseek-ai/deepseek-harness/blob/dsh-v0.3.0-rc.2/docs/user/guide/plugin-market.md)

## Package inventory and migrations

| Path | Result |
| --- | --- |
| `plugin.json` | Generated in the portable ZIP with the canonical schema and inline OpenAI presentation. |
| `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` | Retained in the native ZIP with existing identity and default skill discovery. |
| `.agents/plugins/marketplace.json` | Moved into the portable ZIP. Existing Codex registrations can be replaced using the same marketplace and plugin ID. |
| `.plugin/plugin.json` | Removed. Copilot CLI uses the portable root. |
| `.antigravity-plugin/plugin.json` | Removed. The portable root is effective in the selected release. |
| `.vscode/settings.json` | Removed from the package. VS Code uses direct plugin installation in the Copilot harness. |
| `.cursor-plugin/plugin.json`, `.cursor-plugin/marketplace.json` | Retained as generated inputs to the existing native ZIP route pending contract evidence. |
| `.windsurf/rules/games.md`, `.windsurf/workflows/estimate.md` | Retained in the native ZIP pending contract evidence. The portable ZIP contains neither routing file. |
| `skills/estimate/SKILL.md`, `LICENSE`, `README.md` | Generated in both ZIPs from canonical sources. Native skill bytes and portable body bytes preserve the authored implementation. |
| `.codex-plugin/plugin.json`, `mcp.json`, hooks and native namespace directories | Unneeded. The standalone plugin has one skill and an inline presentation extension. |
| `.dsh/skills/estimate/`, DSH native manifest and patch | Workspace location is documented for the prerelease. Native package generation is blocked. |
| `.gemini/` | No existing Gemini Code Assist review config to migrate. |

## Schema and reference provenance

- Agent Plugins [1.0.0](https://agent-plugins.org/specification) is the published
  interoperable version. The site [pins `bd38355`](https://github.com/agentplugins/agent-plugins-site/blob/main/specification-source.json)
  for its published source. Some client docs mention 1.1.0. Its [upstream text](https://github.com/agentplugins/agent-plugins-spec/blob/main/spec/1.1.0.md)
  is a working draft. [Schema index](https://agent-plugins.org/schemas)
- The offline fixture is the unmodified [1.0.0 manifest schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json),
  retrieved over HTTPS on 2026-12-14 without redirects. SHA-256
  `0a4aad95ce337878ad38802ebf0daa3fde76abe3f65400c86bcbb1ec0b3ab883`.
  The schema has no external `$ref` dependencies. The Draft 2020-12 validator
  runs with an offline registry. See the [third-party notices](../THIRD_PARTY_NOTICES.md).
- The [Agent Skills specification](https://agentskills.io/specification) and
  [Claude's frontmatter reference](https://code.claude.com/docs/en/skills)
  distinguish portable metadata from Claude-specific fields and tool approvals.
- The inspected [EGM revision `0ea9ff6`](https://github.com/google/elephant-goldfish-model/commit/0ea9ff6db731676878ede3385cf99a2e4fdf0c16)
  was published 2026-12-11. Its manifests, native adapters, catalogs, harness docs,
  packer and tests show why a release must ship its complete resource tree. The
  reference omits the root `$schema` and ships extra manifests for its own host
  requirements. Gamestudio targets the recognized 1.0.0 schema and has no
  packaged resource dependencies outside its estimate skill directory.

## Executed verification

- On macOS arm64 with Python 3.13.18, PyYAML 6.0.3 and jsonschema 4.26.0,
  `python3.13 -m unittest discover -s tests/framework -p test_plugin.py -v`
  passed all 6 packaging tests. The tests cover the README order, strict JSON,
  schema rejection, identity, archive members and modes, catalog paths after
  relocation, read-only skill metadata, skill body parity and reproducibility.
- `make PYTHON=python3.13 check` and `make PYTHON=python3.13 build` returned 0.
  Each suite ran 181 passing tests and reported 6 skipped Godot-runner tests
  because `godot` was unavailable. The same build from an extracted source
  archive produced identical archives and `SHA256SUMS`.
- `claude plugin validate --strict --json` returned 0 for each extracted
  `.claude-plugin` manifest with no errors or warnings.
  `codex plugin list --marketplace games --available --json` returned 0 and
  reported `games@games` version `1.0.0` as available at the extracted portable
  root. Both used scratch configuration with network access blocked.
- No plugin was installed or loaded, and no host executed the estimate
  behavioral cases. Antigravity, Copilot, Cursor, VS Code, Windsurf and DeepSeek
  did not run native validators. Hosted CI and non-macOS runtime checks remain
  unverified.

| Plugin archive | SHA-256 |
| --- | --- |
| `games-plugin-1.0.0.zip` | `0ec789e120779a0d6b04c4206282a9dcad447772681dc3e375be7d6c5dbfacfd` |
| `games-portable-plugin-1.0.0.zip` | `cd5036e219aee4b688ec206ed3a140108e7b65a9bf11ec2f8def6a9bb6762c2e` |
