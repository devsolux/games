"""Executable GLB boundary tests; fixture meshes are not generated game assets."""
from copy import deepcopy
import math
from pathlib import Path
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

from games import glb as glb_module
from games.common import parse_json
from games.glb import inspect_glb, image_dimensions
from support import temporary_directory
from asset_support import budgets, geometry, glb, png


class GlbTests(unittest.TestCase):
    def setUp(self):
        self.temp = temporary_directory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "fixture.glb"

    def inspect(self, document=None, binary=None, limits=None):
        self.path.write_bytes(glb(document, binary))
        return inspect_glb(self.path, limits or budgets())

    def test_valid_geometry_is_measured_not_trusted(self):
        result = self.inspect()
        self.assertEqual(result["triangles"], 1)
        self.assertEqual(result["mesh_instances"], 1)
        self.assertEqual(result["dimensions_m"], [1, 1, 0])
        self.assertIn("visual quality", result["not_assessed"])
        self.assertIn("self-intersection", result["not_assessed"])

    def test_invalid_binary_headers_lengths_and_chunks(self):
        original = glb()
        variants = [
            b"nope" + original[4:],
            original[:4] + struct.pack("<I", 1) + original[8:],
            original[:8] + struct.pack("<I", len(original)+4) + original[12:],
            original[:-1], original + b"junk", b"glTF",
            original[:12] + struct.pack("<I", 5) + original[16:],
        ]
        for raw in variants:
            with self.subTest(length=len(raw)):
                self.path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    inspect_glb(self.path, budgets())

    def test_accessor_ranges_types_and_views_reject_invalid_data(self):
        for change in ({"byteOffset": 100}, {"count": 100}, {"bufferView": 30},
                       {"componentType": True}, {"type": "MAT4"}, {"type": []}, {"count": 0}):
            data, binary = geometry()
            data["accessors"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.inspect(data, binary)

    def test_out_of_bounds_index_is_rejected(self):
        data, binary = geometry()
        binary = binary[:36] + struct.pack("<HHH", 0, 1, 99)
        with self.assertRaisesRegex(ValueError, "index"):
            self.inspect(data, binary)

    def test_nonfinite_geometry_is_rejected(self):
        data, binary = geometry()
        with self.assertRaisesRegex(ValueError, "NaN|infinity"):
            self.inspect(data, struct.pack("<f", math.nan)+binary[4:])

    def test_declared_position_bounds_are_recomputed(self):
        for change in ("incorrect", "missing"):
            data, binary = geometry()
            if change == "incorrect":
                data["accessors"][0]["max"] = [200, 200, 200]
            else:
                del data["accessors"][0]["min"]
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.inspect(data, binary)

    def test_world_bounds_include_parent_translation_and_scale(self):
        data, binary = geometry()
        data["nodes"] = [{"translation": [10, 0, 0], "children": [1]},
                         {"mesh": 0, "scale": [2, 3, 1]}]
        result = self.inspect(data, binary)
        self.assertEqual(result["bounds_min_m"], [10, 0, 0])
        self.assertEqual(result["bounds_max_m"], [12, 3, 0])
        self.assertEqual(result["dimensions_m"], [2, 3, 0])

    def test_normalized_quaternion_rotation_is_applied(self):
        data, binary = geometry()
        data["nodes"][0]["rotation"] = [0, 0, math.sqrt(.5), math.sqrt(.5)]
        result = self.inspect(data, binary)
        self.assertAlmostEqual(result["bounds_min_m"][0], -1)
        self.assertAlmostEqual(result["bounds_max_m"][1], 1)

    def test_world_transform_sums_are_correctly_rounded_on_every_python(self):
        # Arrange: rotation/scale/shear matrices (column-major) whose 3-4 term
        # sums differ in the last bit between left-to-right addition (the
        # builtin sum() on Python <= 3.11) and compensated summation (3.12+).
        parent = [1.38, 0.53, -0.14, 0, 1.11, -0.02, -1.35, 0,
                  -1.96, 1.26, 0.71, 0, -0.9, 0.67, 0.71, 1]
        child = [0.16, -1.11, -0.09, 0, -1.12, 0.51, -0.93, 0,
                 1.02, -0.1, -1.56, 0, -1.66, 0.24, -0.47, 1]
        data, binary = geometry()
        data["nodes"] = [{"matrix": parent, "children": [1]}, {"mesh": 0, "matrix": child}]
        world = [math.fsum(parent[k*4+row] * child[col*4+k] for k in range(4))
                 for col in range(4) for row in range(4)]
        points = [[math.fsum((world[j]*x, world[4+j]*y, world[8+j]*z, world[12+j])) for j in range(3)]
                  for x, y, z in ((0., 0., 0.), (1., 0., 0.), (0., 1., 0.))]

        # Act
        result = self.inspect(data, binary)

        # Assert: exact equality with the version-independent fsum expectation.
        self.assertEqual(result["bounds_min_m"], [min(p[j] for p in points) for j in range(3)])
        self.assertEqual(result["bounds_max_m"], [max(p[j] for p in points) for j in range(3)])

    def test_huge_integer_components_are_validation_errors_not_overflow(self):
        huge = 10**400
        changes = [
            ("node", {"translation": [huge, 0, 0]}), ("node", {"scale": [1, huge, 1]}),
            ("node", {"rotation": [0, 0, 0, huge]}),
            ("node", {"matrix": [huge, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]}),
            ("accessor", {"min": [0, 0, -huge]}), ("accessor", {"max": [huge, 1, 0]}),
        ]
        for target, change in changes:
            data, binary = geometry()
            (data["nodes"][0] if target == "node" else data["accessors"][0]).update(change)
            with self.subTest(change=sorted(change)), self.assertRaisesRegex(ValueError, "finite|non-finite"):
                self.inspect(data, binary)

    def test_preflight_cap_errors_name_the_exceeded_cap(self):
        data, binary = geometry()
        data["accessors"][1]["count"] = glb_module.MAX_ELEMENTS + 1
        with self.assertRaisesRegex(ValueError, "per-accessor preflight cap of 1,000,000"):
            self.inspect(data, binary)
        # 9 position + 3 index components exceed a lowered aggregate cap.
        with mock.patch.object(glb_module, "MAX_DECODED_COMPONENTS", 10), \
             self.assertRaisesRegex(ValueError, "aggregate preflight cap of 10 decoded components"):
            self.inspect()

    def test_mesh_instances_count_against_the_budget(self):
        data, binary = geometry()
        data["nodes"].append({"mesh": 0, "translation": [2, 0, 0]})
        data["scenes"][0]["nodes"].append(1)
        self.assertEqual(self.inspect(data, binary)["triangles"], 2)
        with self.assertRaisesRegex(ValueError, "max_triangles"):
            self.inspect(data, binary, {**budgets(), "max_triangles": 1})

    def test_cycles_shared_children_and_invalid_roots_fail(self):
        variants = [
            ([{"mesh": 0, "children": [0]}], [0]),
            ([{"children": [2]}, {"children": [2]}, {"mesh": 0}], [0, 1]),
            ([{"mesh": 0}], [3]),
            ([{"mesh": 0}], [{}]),
            ([{"mesh": 0}], [0, 0]),
        ]
        for nodes, roots in variants:
            data, binary = geometry()
            data["nodes"], data["scenes"][0]["nodes"] = nodes, roots
            with self.subTest(nodes=nodes), self.assertRaises(ValueError):
                self.inspect(data, binary)

    def test_invalid_transforms_fail(self):
        transforms = [
            {"rotation": [0, 0, 0, 0]}, {"scale": [1, "2", 3]},
            {"matrix": [1]*16}, {"translation": [0, 0, 0], "matrix": [1]*16},
            {"translation": [float("inf"), 0, 0]},
        ]
        for transform in transforms:
            data, binary = geometry()
            data["nodes"][0].update(transform)
            with self.subTest(transform=transform), self.assertRaises(ValueError):
                self.inspect(data, binary)

    def test_zero_area_geometry_fails(self):
        data, binary = geometry()
        with self.assertRaisesRegex(ValueError, "zero-area"):
            self.inspect(data, binary[:36] + struct.pack("<HHH", 0, 1, 1))

    def test_remote_data_and_filesystem_uris_are_never_resolved(self):
        for uri in ("../secret", "https://example.invalid/mesh.bin", "data:x"):
            data, binary = geometry()
            data["buffers"][0]["uri"] = uri
            with self.subTest(uri=uri), self.assertRaisesRegex(ValueError, "URI"):
                self.inspect(data, binary)

    def test_deforming_and_compressed_geometry_is_not_silently_certified(self):
        for kind in ("skins", "animations", "sparse", "compression", "mode", "targets"):
            data, binary = geometry()
            if kind in ("skins", "animations"):
                data[kind] = [{}]
            elif kind == "sparse":
                data["accessors"][0]["sparse"] = {}
            elif kind == "compression":
                data["extensionsUsed"] = ["KHR_draco_mesh_compression"]
            elif kind == "mode":
                data["meshes"][0]["primitives"][0]["mode"] = 1
            else:
                data["meshes"][0]["primitives"][0]["targets"] = [{"POSITION": 0}]
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                self.inspect(data, binary)

    def test_empty_or_uninstantiated_geometry_fails(self):
        for kind in ("roots", "mesh", "primitives"):
            data, binary = geometry()
            if kind == "roots":
                data["scenes"][0]["nodes"] = []
            elif kind == "mesh":
                del data["nodes"][0]["mesh"]
            else:
                data["meshes"][0]["primitives"] = []
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                self.inspect(data, binary)

    def test_invalid_material_reference_fails(self):
        data, binary = geometry()
        data["meshes"][0]["primitives"][0]["material"] = 0
        with self.assertRaises(ValueError):
            self.inspect(data, binary)

    def test_file_extent_and_material_limits_are_enforced(self):
        for limits in ({**budgets(), "max_file_bytes": 28},
                       {**budgets(), "max_extent_m": [.5, 1, 1]},
                       {**budgets(), "max_materials": 0}):
            data, binary = geometry()
            data["materials"] = [{}]
            with self.subTest(limits=limits), self.assertRaises(ValueError):
                self.inspect(data, binary, limits)

    def test_oversized_accessor_count_fails_before_allocation(self):
        data, binary = geometry()
        data["accessors"][0]["count"] = 10**12
        with self.assertRaises(ValueError):
            self.inspect(data, binary)

    def test_ambiguous_json_and_nonfinite_constants_fail(self):
        for text in ('{"a":1,"a":2}', '{"v":NaN}', '{"v":Infinity}', '{"v":1e999}', '[] garbage'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_json(text)

    def test_image_headers_do_not_claim_visual_quality(self):
        self.assertEqual(image_dimensions(png()), (1, 1))
        for raw in (b"fake", b"\x89PNG\r\n\x1a\n", b"\xff\xd8\x00\x00"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                image_dimensions(raw)

    def test_embedded_texture_dimensions_and_references(self):
        data, binary = geometry()
        binary += b"\0" * (-len(binary) % 4)
        offset = len(binary)
        image = png()
        binary += image
        data["buffers"][0]["byteLength"] = len(binary)
        data["bufferViews"].append({"buffer": 0, "byteOffset": offset, "byteLength": len(image)})
        data["images"] = [{"bufferView": 2, "mimeType": "image/png"}]
        self.assertEqual(self.inspect(data, binary)["images"], 1)
        data["images"][0]["bufferView"] = 99
        with self.assertRaises(ValueError):
            self.inspect(data, binary)

    def test_invalid_extension_shape_is_a_validation_error(self):
        data, binary = geometry()
        data["extensions"] = [[]]
        with self.assertRaises(ValueError):
            self.inspect(data, binary)


if __name__ == "__main__":
    unittest.main()
