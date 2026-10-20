"""Bounded, dependency-free technical preflight for core static GLB assets.

This is deliberately not a full glTF conformance validator or a physics solver.
Unsupported geometry is rejected, not estimated. Source programs are never run.
Reference: Khronos glTF 2.0, buffers/accessors, node transforms and GLB sections.
"""

from __future__ import annotations

import math
from pathlib import Path
import struct

from .common import parse_json

MAX_BYTES = 64 * 1024 * 1024
# Decode safety caps, deliberately independent of per-asset budgets. A single
# indexed triangle primitive therefore holds at most MAX_ELEMENTS // 3 triangles.
MAX_ELEMENTS = 1_000_000            # elements (rows) per accessor
MAX_DECODED_COMPONENTS = 4_000_000  # scalar components across all accessors
IDENTITY = (1., 0., 0., 0., 0., 1., 0., 0., 0., 0., 1., 0., 0., 0., 0., 1.)
COMPONENTS = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2),
              5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
DIMENSIONS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def _integer(value, label: str, *, low: int = 0, high: int | None = None) -> int:
    if type(value) is not int or value < low or (high is not None and value > high):
        raise ValueError(f"{label}: invalid integer {value!r}")
    return value


def _mapping(value, label: str) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{label}: expected an object")
    return value


def _list(value, label: str) -> list:
    if not isinstance(value, list):
        raise ValueError(f"{label}: expected an array")
    return value


def _ref(items: list, value, label: str):
    index = _integer(value, label, high=len(items) - 1)
    return _mapping(items[index], label)


def _vector(value, size: int, label: str) -> tuple:
    if not isinstance(value, (list, tuple)) or len(value) != size:
        raise ValueError(f"{label}: expected {size} finite numbers")
    if any(type(v) not in (int, float) for v in value):
        raise ValueError(f"{label}: non-finite or nonnumeric component")
    try:
        # float() of a huge JSON integer raises OverflowError, not ValueError.
        result = tuple(float(v) for v in value)
    except OverflowError as error:
        raise ValueError(f"{label}: non-finite or nonnumeric component") from error
    if not all(math.isfinite(v) for v in result):
        raise ValueError(f"{label}: non-finite or nonnumeric component")
    return result


def image_dimensions(data: bytes) -> tuple[int, int]:
    """Inspect PNG/JPEG dimensions only; this is not a pixel/content evaluation."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        if len(data) < 33 or data[8:16] != b"\x00\x00\x00\rIHDR":
            raise ValueError("Malformed PNG image header")
        width, height = struct.unpack_from(">II", data, 16)
    elif data.startswith(b"\xff\xd8"):
        offset = 2
        width = height = 0
        while offset + 4 <= len(data):
            if data[offset] != 255:
                raise ValueError("Malformed JPEG marker")
            while offset < len(data) and data[offset] == 255:
                offset += 1
            if offset >= len(data):
                break
            marker = data[offset]
            offset += 1
            if marker in (0xD9, 0xDA):
                break
            if marker in (0x01, *range(0xD0, 0xD8)):
                continue
            if offset + 2 > len(data):
                break
            size = struct.unpack_from(">H", data, offset)[0]
            if size < 2 or offset + size > len(data):
                raise ValueError("Truncated JPEG segment")
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                if size < 8:
                    raise ValueError("Invalid JPEG frame")
                height, width = struct.unpack_from(">HH", data, offset + 3)
                break
            offset += size
    else:
        raise ValueError("Only PNG or JPEG image data is accepted")
    if not 0 < width <= 32768 or not 0 < height <= 32768:
        raise ValueError("Image dimensions are missing or exceed the preflight limit")
    return width, height


def _multiply(a, b) -> tuple:
    # glTF stores matrices in column-major order. math.fsum is correctly
    # rounded on every Python; builtin sum() changed its float algorithm in
    # 3.12, which would make retained measurements differ across interpreters.
    return tuple(math.fsum(a[k * 4 + row] * b[col * 4 + k] for k in range(4))
                 for col in range(4) for row in range(4))


def _transform(node: dict) -> tuple:
    if "matrix" in node:
        if any(key in node for key in ("translation", "rotation", "scale")):
            raise ValueError("A node cannot mix matrix and TRS transforms")
        matrix = _vector(node["matrix"], 16, "node.matrix")
        if matrix[3:12:4] != (0., 0., 0.) or matrix[15] != 1:
            raise ValueError("Node matrix must be affine")
        return matrix
    translation = _vector(node.get("translation", (0, 0, 0)), 3, "node.translation")
    scale = _vector(node.get("scale", (1, 1, 1)), 3, "node.scale")
    x, y, z, w = _vector(node.get("rotation", (0, 0, 0, 1)), 4, "node.rotation")
    if not math.isclose(x*x + y*y + z*z + w*w, 1., rel_tol=1e-5, abs_tol=1e-5):
        raise ValueError("Node quaternion is not normalized")
    rotation = (
        1-2*(y*y+z*z), 2*(x*y+z*w), 2*(x*z-y*w), 0.,
        2*(x*y-z*w), 1-2*(x*x+z*z), 2*(y*z+x*w), 0.,
        2*(x*z+y*w), 2*(y*z-x*w), 1-2*(x*x+y*y), 0.,
        *translation, 1.,
    )
    return tuple(rotation[c*4+r] * (scale[c] if c < 3 else 1)
                 for c in range(4) for r in range(4))


def inspect_glb(path: Path, budgets: dict) -> dict:
    """Measure supported triangle geometry and enforce the approved budgets."""
    size = path.stat().st_size
    if size < 28 or size > min(MAX_BYTES, budgets["max_file_bytes"]):
        raise ValueError("GLB is empty, truncated, or exceeds max_file_bytes")
    raw = path.read_bytes()
    if raw[:4] != b"glTF" or struct.unpack_from("<II", raw, 4) != (2, size):
        raise ValueError("GLB magic, version or declared file length is invalid")
    offset = 12
    chunks = []
    while offset < size:
        if offset + 8 > size:
            raise ValueError("Truncated GLB chunk header")
        length, kind = struct.unpack_from("<II", raw, offset)
        offset += 8
        if length % 4 or offset + length > size:
            raise ValueError("Invalid GLB chunk length or alignment")
        chunks.append((kind, raw[offset:offset+length]))
        offset += length
    if [kind for kind, _ in chunks] != [0x4E4F534A, 0x004E4942]:
        raise ValueError("Expected exactly one JSON chunk followed by one embedded BIN chunk")
    if len(chunks[0][1]) > 4 * 1024 * 1024:
        raise ValueError("GLB JSON metadata exceeds the preflight limit")
    data = _mapping(parse_json(chunks[0][1].decode("utf-8")), "GLB")
    if _mapping(data.get("asset"), "asset").get("version") != "2.0":
        raise ValueError("GLB asset.version must be 2.0")
    # No fetching, path resolution or silent loss of unsupported geometry.
    def check_tree(value):
        if isinstance(value, dict):
            if "uri" in value:
                raise ValueError("External/data URIs are unsupported; embed buffers and images in the GLB")
            if "extensions" in value and set(_mapping(value["extensions"], "extensions")) - {"KHR_materials_unlit"}:
                raise ValueError("Unsupported glTF extension; export a core static GLB")
            for item in value.values():
                check_tree(item)
        elif isinstance(value, list):
            for item in value:
                check_tree(item)
    try:
        check_tree(data)
    except RecursionError as error:
        raise ValueError("Excessively nested GLB metadata") from error
    for key in ("extensionsUsed", "extensionsRequired"):
        extensions = _list(data.get(key, []), key)
        if any(not isinstance(item, str) or item != "KHR_materials_unlit" for item in extensions):
            raise ValueError("Unsupported glTF extension declaration")
    if data.get("skins") or data.get("animations"):
        raise ValueError("Skinned/animated assets need an engine-specific verifier; static preflight cannot certify them")
    binary = chunks[1][1]
    buffers = _list(data.get("buffers"), "buffers")
    if len(buffers) != 1:
        raise ValueError("Exactly one embedded buffer is required")
    byte_length = _integer(_mapping(buffers[0], "buffer").get("byteLength"), "buffer.byteLength", low=1)
    if not 0 <= len(binary) - byte_length <= 3:
        raise ValueError("Embedded buffer length does not match the BIN chunk")
    binary = binary[:byte_length]
    views = _list(data.get("bufferViews"), "bufferViews")
    for view in views:
        _mapping(view, "bufferView")
        if view.get("buffer") != 0 or type(view.get("buffer")) is not int:
            raise ValueError("bufferView must reference embedded buffer 0")
        start = _integer(view.get("byteOffset", 0), "bufferView.byteOffset")
        length = _integer(view.get("byteLength"), "bufferView.byteLength", low=1)
        if start + length > len(binary):
            raise ValueError("bufferView exceeds the embedded buffer")
    accessors = _list(data.get("accessors"), "accessors")
    cache = {}
    decoded_components = 0

    def read_accessor(index):
        nonlocal decoded_components
        _ref(accessors, index, "accessor")
        if index in cache:
            return cache[index]
        accessor = accessors[index]
        if ("sparse" in accessor or not isinstance(accessor.get("type"), str)
                or accessor["type"] not in DIMENSIONS):
            raise ValueError("Sparse/matrix accessors are unsupported by static preflight")
        kind = accessor.get("componentType")
        if type(kind) is not int or kind not in COMPONENTS:
            raise ValueError("Unsupported accessor componentType")
        normalized = accessor.get("normalized", False)
        if type(normalized) is not bool or normalized and kind in (5125, 5126):
            raise ValueError("Invalid accessor normalization")
        code, item_size = COMPONENTS[kind]
        count = _integer(accessor.get("count"), "accessor.count", low=1)
        if count > MAX_ELEMENTS:
            raise ValueError(f"accessor.count {count:,} exceeds the per-accessor preflight cap of "
                             f"{MAX_ELEMENTS:,} elements (at most {MAX_ELEMENTS // 3:,} triangles per index accessor)")
        dimensions = DIMENSIONS[accessor["type"]]
        decoded_components += count * dimensions
        if decoded_components > MAX_DECODED_COMPONENTS:
            raise ValueError(f"Decoded geometry reaches {decoded_components:,} components, exceeding the "
                             f"aggregate preflight cap of {MAX_DECODED_COMPONENTS:,} decoded components")
        view = _ref(views, accessor.get("bufferView"), "accessor.bufferView")
        packed = dimensions * item_size
        stride = _integer(view.get("byteStride", packed), "accessor stride", low=packed)
        if "byteStride" in view and (stride > 252 or stride % 4):
            raise ValueError("Invalid vertex byteStride")
        relative = _integer(accessor.get("byteOffset", 0), "accessor.byteOffset")
        start = view.get("byteOffset", 0) + relative
        if start % item_size or relative + (count-1)*stride + packed > view["byteLength"]:
            raise ValueError("Accessor alignment or byte range is invalid")
        values = [struct.unpack_from("<" + code * dimensions, binary, start + i*stride) for i in range(count)]
        if kind == 5126 and any(not math.isfinite(v) for row in values for v in row):
            raise ValueError("Geometry contains NaN or infinity")
        for key, fn in (("min", min), ("max", max)):
            if key in accessor:
                declared = _vector(accessor[key], dimensions, "accessor."+key)
                actual = tuple(fn(row[j] for row in values) for j in range(dimensions))
                if any(not math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-7) for a, b in zip(actual, declared)):
                    raise ValueError(f"Accessor {key} does not match decoded geometry")
        cache[index] = accessor, values
        return cache[index]

    for index in range(len(accessors)):
        read_accessor(index)

    materials = _list(data.get("materials", []), "materials")
    if len(materials) > budgets["max_materials"]:
        raise ValueError("GLB exceeds max_materials")
    images = _list(data.get("images", []), "images")
    for image in images:
        _mapping(image, "image")
        view = _ref(views, image.get("bufferView"), "image.bufferView")
        start = view.get("byteOffset", 0)
        payload = binary[start:start+view["byteLength"]]
        width, height = image_dimensions(payload)
        actual_mime = "image/png" if payload.startswith(b"\x89PNG") else "image/jpeg"
        if image.get("mimeType") != actual_mime:
            raise ValueError("Image MIME type does not match its embedded header")
        if max(width, height) > budgets["max_texture_dimension"]:
            raise ValueError("Embedded image exceeds max_texture_dimension")
    textures = _list(data.get("textures", []), "textures")
    samplers = _list(data.get("samplers", []), "samplers")
    for texture in textures:
        _mapping(texture, "texture")
        _ref(images, texture.get("source"), "texture.source")
        if "sampler" in texture:
            _ref(samplers, texture["sampler"], "texture.sampler")
    for material in materials:
        _mapping(material, "material")
        for container in (material, _mapping(material.get("pbrMetallicRoughness", {}), "material.pbr")):
            for key, value in container.items():
                if key.endswith("Texture"):
                    _ref(textures, _mapping(value, key).get("index"), key+".index")
    meshes = _list(data.get("meshes"), "meshes")
    geometry = []
    for mesh in meshes:
        _mapping(mesh, "mesh")
        if mesh.get("weights"):
            raise ValueError("Morph weights need an engine-specific verifier")
        primitives = _list(mesh.get("primitives"), "mesh.primitives")
        if not primitives:
            raise ValueError("Empty mesh")
        mesh_data = []
        for primitive in primitives:
            _mapping(primitive, "primitive")
            if primitive.get("mode", 4) != 4 or primitive.get("targets"):
                raise ValueError("Only static triangle primitives are supported")
            attributes = _mapping(primitive.get("attributes"), "primitive.attributes")
            positions_spec, positions = read_accessor(attributes.get("POSITION"))
            if positions_spec["componentType"] != 5126 or positions_spec["type"] != "VEC3":
                raise ValueError("POSITION must be a FLOAT VEC3 accessor")
            if "min" not in positions_spec or "max" not in positions_spec:
                raise ValueError("POSITION must declare verified min/max bounds")
            for semantic, index in attributes.items():
                spec, values = read_accessor(index)
                if len(values) != len(positions):
                    raise ValueError(f"{semantic}: attribute count differs from POSITION")
            if "indices" in primitive:
                indices_spec, index_rows = read_accessor(primitive["indices"])
                if indices_spec["componentType"] not in (5121, 5123, 5125) or indices_spec["type"] != "SCALAR":
                    raise ValueError("Indices must be an unsigned SCALAR accessor")
                indices = [row[0] for row in index_rows]
                if any(index >= len(positions) for index in indices):
                    raise ValueError("Triangle index exceeds POSITION vertex count")
            else:
                indices = list(range(len(positions)))
            if not indices or len(indices) % 3:
                raise ValueError("Triangle index/vertex count must be a nonzero multiple of three")
            if "material" in primitive:
                _ref(materials, primitive["material"], "primitive.material")
            mesh_data.append((positions, indices))
        geometry.append(mesh_data)

    nodes = _list(data.get("nodes"), "nodes")
    if len(nodes) > 10000:
        raise ValueError("Node count exceeds preflight limit")
    parents = {}
    transforms = []
    for index, node in enumerate(nodes):
        _mapping(node, "node")
        if "skin" in node or node.get("weights"):
            raise ValueError("Skin/morph nodes are unsupported")
        transforms.append(_transform(node))
        if "mesh" in node:
            _ref(meshes, node["mesh"], "node.mesh")
        children = _list(node.get("children", []), "node.children")
        for child in children:
            _ref(nodes, child, "node.child")
            if child in parents:
                raise ValueError("Nodes must form a tree, not share children")
            parents[child] = index
    for index in range(len(nodes)):
        seen = set()
        current = index
        while current in parents:
            if current in seen or len(seen) > 512:
                raise ValueError("Cyclic or excessively deep node hierarchy")
            seen.add(current)
            current = parents[current]
    scenes = _list(data.get("scenes"), "scenes")
    scene = _ref(scenes, data.get("scene", 0), "scene")
    roots = _list(scene.get("nodes"), "scene.nodes")
    for root_index in roots:
        _ref(nodes, root_index, "scene.node")
    if len(set(roots)) != len(roots) or not roots:
        raise ValueError("Scene root nodes must be nonempty and unique")
    queue = []
    for node_index in roots:
        _ref(nodes, node_index, "scene.node")
        if node_index in parents:
            raise ValueError("A scene root cannot have a parent")
        queue.append((node_index, IDENTITY))
    lower, upper = [math.inf]*3, [-math.inf]*3
    triangles = instances = degenerate = 0
    while queue:
        node_index, parent = queue.pop()
        node = nodes[node_index]
        matrix = _multiply(parent, transforms[node_index])
        if not all(math.isfinite(x) for x in matrix):
            raise ValueError("World transform overflow")
        if "mesh" in node:
            instances += 1
            for positions, indices in geometry[node["mesh"]]:
                triangles += len(indices)//3
                if triangles > budgets["max_triangles"]:
                    raise ValueError("Instantiated geometry exceeds max_triangles")
                points = {}
                for index in set(indices):
                    point = positions[index]
                    transformed = tuple(math.fsum((matrix[j]*point[0], matrix[4+j]*point[1],
                                                   matrix[8+j]*point[2], matrix[12+j])) for j in range(3))
                    if not all(math.isfinite(v) for v in transformed):
                        raise ValueError("Transformed position overflow")
                    points[index] = transformed
                    for j, value in enumerate(transformed):
                        lower[j], upper[j] = min(lower[j], value), max(upper[j], value)
                for offset in range(0, len(indices), 3):
                    a, b, c = (points[index] for index in indices[offset:offset+3])
                    ab, ac = [b[j]-a[j] for j in range(3)], [c[j]-a[j] for j in range(3)]
                    cross = (ab[1]*ac[2]-ab[2]*ac[1], ab[2]*ac[0]-ab[0]*ac[2], ab[0]*ac[1]-ab[1]*ac[0])
                    if all(v == 0 for v in cross):
                        degenerate += 1
        for child in node.get("children", []):
            queue.append((child, matrix))
    if not triangles:
        raise ValueError("The default scene contains no instantiated triangle geometry")
    if degenerate:
        raise ValueError(f"Geometry contains {degenerate} zero-area triangles")
    dimensions = [upper[j]-lower[j] for j in range(3)]
    if any(actual > limit + 1e-7 for actual, limit in zip(dimensions, budgets["max_extent_m"])):
        raise ValueError("World-space dimensions exceed max_extent_m")
    return {
        "scope": "core-static-glb-preflight-v1", "file_bytes": size,
        "triangles": triangles, "mesh_instances": instances, "materials": len(materials),
        "images": len(images), "bounds_min_m": lower, "bounds_max_m": upper,
        "dimensions_m": dimensions, "degenerate_triangles": degenerate,
        "not_assessed": ["full glTF conformance", "solid connectivity", "self-intersection",
                         "articulation/physics", "visual quality", "engine import", "device performance"],
    }
