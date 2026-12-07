# Third-party notices and provenance

## Gamestudio framework

The distribution includes Gamestudio adapter/validation code, not the external
3DCodeVerse implementation or its dataset. Its original framework dependency,
PyYAML 6.0.3, is installed separately; its own distribution carries its license.
Do not distribute environment package files without their applicable notices.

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

The static GLB preflight was implemented from the public Khronos glTF 2.0 format
contract; no Khronos validator implementation is vendored. It is intentionally
narrower than the full Khronos glTF Validator and must not be advertised as
complete format conformance or certified native-engine support.
