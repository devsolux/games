# Third-party notices and provenance

## Gamestudio framework

The framework installs PyYAML 6.0.3 and jsonschema 4.26.0 separately. Their
Python distributions include the applicable license notices. The optional
3DCodeVerse implementation and dataset are external to Gamestudio.

## ThreeNative engine

npm installs the ThreeNative packages listed in `package.json`; this repository does
not contain them. Source: https://github.com/ThreeNativeHQ/threenative-engine

The runtime, asset, playtest and CLI packages declare MIT. `@threenative/core` 0.3.43
declares `MIT AND GPL-2.0-or-later`. Its LICENSE file contains the MIT text, and its
README assigns the GPL part to Blender scripts in a separate package. No GPL text was
found in the published core package or in the web build. Ask the maintainers to
confirm this before a commercial release.

Three.js (MIT) is a dependency of those packages, and small parts of it are in the
build. `tools/threenative/build.mjs` copies the license files for the shipped
packages to `build/web/licenses/`. Ship them with the game.

## Optional 3DCodeVerse producer

Source: https://github.com/gaoypeng/3dcodeverse
Code license: https://github.com/gaoypeng/3dcodeverse/blob/main/LICENSE

The reviewed repository declares Apache-2.0 for its code. Its dataset is a
separate licensing surface, including non-commercial and source-specific terms.
Gamestudio does not download, bundle, train on, or imply permission to use that
dataset. Retain the external installation's own LICENSE/NOTICE files and review
the terms at the specific revision and sources you choose.

A producer's software license is not an automatic license for source assets,
borrowed textures, generated content, models, engine SDKs or store distribution.
Every retained candidate needs an explicit rights/provenance declaration and
authorized review against the project's allowed-license policy. The allowlist
is a gate on declared rights, not a legal determination.

## Format references

The framework regression suite includes the unmodified Agent Plugins manifest
schema 1.0.0 under the Apache License 2.0. The fixture and its license are in
`tests/framework/fixtures/`. [Published schema](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json)
· [Upstream licensing](https://github.com/agentplugins/agent-plugins-spec/blob/main/LICENSE.md)

The static GLB preflight was implemented from the public Khronos glTF 2.0 format
contract; no Khronos validator implementation is vendored. It is intentionally
narrower than the full Khronos glTF Validator and must not be advertised as
complete format conformance or certified native-engine support.
