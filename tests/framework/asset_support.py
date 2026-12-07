"""Synthetic asset/provider fixtures. None are model-generated or native-engine proof."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib

import yaml

from support import game_fixture


def png(rgb=(255, 0, 0)) -> bytes:
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind+data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\0"+bytes(rgb))) + chunk(b"IEND", b""))


def geometry():
    positions = [(0., 0., 0.), (1., 0., 0.), (0., 1., 0.)]
    binary = b"".join(struct.pack("<fff", *p) for p in positions) + struct.pack("<HHH", 0, 1, 2)
    data = {
        "asset": {"version": "2.0", "generator": "Gamestudio test fixture; not 3DCodeVerse"},
        "buffers": [{"byteLength": len(binary)}],
        "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 36},
                        {"buffer": 0, "byteOffset": 36, "byteLength": 6}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC3",
                       "min": [0, 0, 0], "max": [1, 1, 0]},
                      {"bufferView": 1, "componentType": 5123, "count": 3, "type": "SCALAR"}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
        "nodes": [{"mesh": 0}], "scenes": [{"nodes": [0]}], "scene": 0,
    }
    return data, binary


def glb(data=None, binary=None) -> bytes:
    if data is None:
        data, binary = geometry()
    document = json.dumps(data, separators=(",", ":")).encode()
    document += b" " * (-len(document) % 4)
    binary += b"\0" * (-len(binary) % 4)
    total = 12 + 8 + len(document) + 8 + len(binary)
    return (b"glTF" + struct.pack("<II", 2, total)
            + struct.pack("<II", len(document), 0x4E4F534A) + document
            + struct.pack("<II", len(binary), 0x004E4942) + binary)


def budgets() -> dict:
    return {"max_file_bytes": 1024*1024, "max_triangles": 10, "max_materials": 4,
            "max_texture_dimension": 1024, "max_extent_m": [10, 10, 10]}


def write_yaml(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def request_fixture(root: Path):
    data = game_fixture(root)
    data["assets"] = {"enabled": True, "allowed_licenses": ["CC0-1.0"], "timeout_seconds": 5,
                      "codeverse": {"revision": "a"*40, "python": sys.executable,
                                   "checkout": str(root.parent / "external-provider")}}
    write_yaml(root / "project.yaml", data)
    refs = {}
    for key, name, text in (
        ("spec", "design/assets/specs/test-assets.md", "# ASSET-001\nFixture triangle, reviewed scope.\n"),
        ("art_bible", "design/art/art-bible.md", "# Fixture standards\nOne metre geometry.\n"),
    ):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        refs[key] = {"path": name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    request = {
        "schema_version": 1, "id": "ASSET-001", **refs,
        "prompt": "An approved test prop; this request exercises plumbing, not an actual model.",
        "track": "static_object", "language": "blender", "budgets": budgets(),
        "destination": "assets/art/generated/prop_test.glb",
    }
    request_path = "design/assets/requests/ASSET-001.yaml"
    write_yaml(root / request_path, request)
    provenance = root / "design/assets/provenance/ASSET-001.md"
    provenance.parent.mkdir(parents=True, exist_ok=True)
    provenance.write_text("# Synthetic fixture\nOriginal generated test bytes. CC0-1.0 test declaration, no dataset.\n")
    return data, request_path, request


def fake_provider_script(path: Path, *, exit_code=0, delay=0) -> None:
    """A real subprocess emits clearly labelled test files in its working directory."""
    text = f"""
from pathlib import Path
import json
import time
import sys
assert not Path("project.yaml").exists(), "Provider must not run in game source"
time.sleep({delay!r})
out = Path("output")
out.mkdir()
(out / "model.glb").write_bytes(bytes.fromhex({glb().hex()!r}))
(out / "model.py").write_text("raise RuntimeError('Retained source must not execute during intake')\\n")
(out / "front.png").write_bytes(bytes.fromhex({png().hex()!r}))
(out / "side.png").write_bytes(bytes.fromhex({png((0,0,255)).hex()!r}))
(out / "record.json").write_text(json.dumps({{"fixture": True, "native_or_model_verified": False}}))
print("Synthetic provider fixture executed. NOT an actual 3DCodeVerse run.")
sys.exit({exit_code})
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def handoff(root: Path, run: Path):
    data = {
        "schema_version": 1, "run": run.relative_to(root).as_posix(),
        "artifact": "workspace/output/model.glb", "sources": ["workspace/output/model.py"],
        "renders": ["workspace/output/front.png", "workspace/output/side.png"],
        "record": "workspace/output/record.json",
        "rights": {"license_id": "CC0-1.0", "provenance": "design/assets/provenance/ASSET-001.md"},
    }
    path = root / "design/assets/handoffs/ASSET-001.yaml"
    write_yaml(path, data)
    return path.relative_to(root).as_posix(), data
