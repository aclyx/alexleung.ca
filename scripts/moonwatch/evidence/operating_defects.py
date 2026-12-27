"""Exercise verify.mjs against independent temporary R72 GLBs from the repo root."""

import json
from pathlib import Path
import struct
import subprocess
import tempfile

import numpy as np

MODEL = Path("public/assets/moonwatch/movement.glb")
VERIFY = Path("scripts/moonwatch/verify.mjs").resolve()


def fixture(original, defects):
    # Edit POSITION in a private copy. Keep the other accessors, extras,
    # materials and scene graph intact, including the two merged steel solids.
    length = struct.unpack_from("<I", original, 12)[0]
    doc = json.loads(original[20:20 + length])
    binary = bytearray(original[28 + length:])
    changed = set()
    for group in doc["nodes"]:
        name = group.get("name")
        if name not in ("bridge", "upperLever"):
            continue
        for child in group["children"]:
            node = doc["nodes"][child]
            seat = node["extras"].get("seat")
            primitive, = doc["meshes"][node["mesh"]]["primitives"]
            finish = doc["materials"][primitive["material"]]["name"]
            acc = doc["accessors"][primitive["attributes"]["POSITION"]]
            view = doc["bufferViews"][acc["bufferView"]]
            assert acc["componentType"] == 5126 and acc["type"] == "VEC3"
            pos = np.ndarray(
                (acc["count"], 3), "<f4", binary,
                offset=view.get("byteOffset", 0) + acc.get("byteOffset", 0),
                strides=(view.get("byteStride", 12), 4),
            )
            before = pos.copy()
            z = pos[:, 2]
            if name == "bridge" and seat == "arm" and finish == "polish":
                if "head" in defects:
                    z[np.isclose(z, 2.370)] += 0.020
                    changed.add("head")
            elif name == "upperLever" and not seat and finish == "steel":
                if "stud" in defects:
                    z[(pos[:, 1] > 0) & (z > 2)] -= 0.100
                    changed.add("stud")
                if "socket" in defects:
                    z[(pos[:, 1] < 0) & (z < 2.480)] = 2.480
                    changed.add("socket")
            elif name == "upperLever" and finish == "brushed":
                # Measured local centers, independent of the generator and
                # the verifier's section fixture. Operate on each end alone.
                axis = np.array([1.297, -0.683])
                axis /= np.linalg.norm(axis)
                uv = (pos[:, :2] - [5.914, -3.950]) @ np.array(
                    [axis, [-axis[1], axis[0]]]
                ).T
                for tag, sign in (("minus", -1), ("plus", 1)):
                    if tag in defects:
                        mask = (uv[:, 0] > 0.280) & (uv[:, 1] * sign > 0)
                        assert mask.any()
                        pos[mask, :2] -= 0.95 * (uv[mask, :1] - 0.280) * axis
                        changed.add(tag)
            if not np.array_equal(pos, before):
                acc["min"] = pos.min(axis=0).tolist()
                acc["max"] = pos.max(axis=0).tolist()
    assert changed == set(defects)
    header = json.dumps(doc, separators=(",", ":")).encode()
    header += b" " * (-len(header) % 4)
    return (
        struct.pack("<4sIII4s", b"glTF", 2, 28 + len(header) + len(binary), len(header), b"JSON")
        + header + struct.pack("<I4s", len(binary), b"BIN\0") + binary
    )


if __name__ == "__main__":
    original = MODEL.read_bytes()
    for label, message in [
        ("head", "Pivot head flat"), ("stud", "Stud top"), ("socket", "Socket floor"),
        ("tips", "prong section"), ("minus", "prong section"), ("plus", "prong section"),
    ]:
        with tempfile.TemporaryDirectory() as cwd:
            path = Path(cwd) / MODEL
            path.parent.mkdir(parents=True)
            defects = ["minus", "plus"] if label == "tips" else [label]
            path.write_bytes(fixture(original, defects))
            result = subprocess.run(["node", VERIFY], cwd=cwd, text=True, capture_output=True)
            assert result.returncode and message in result.stderr, (label, result.stderr)
            print(label, next(line for line in result.stderr.splitlines() if message in line))
    assert MODEL.read_bytes() == original
