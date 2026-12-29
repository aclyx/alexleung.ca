"""Check the two banking limits using exported meshes and live regulator poses.

Run at the checkout root with the assembly.py environment. Dimensions are
in model millimetres. A probe beyond each bank is a deliberate interference.
"""

import csv
import json
import subprocess
import sys

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape

PINS = ("bankNegative", "bankPositive")


def surfaces():
    scene = trimesh.load_scene(MODEL, process=False)
    grouped = {tag: [] for tag in (*PINS, "forkTail")}
    for n in scene.graph.nodes_geometry:
        parent = scene.graph.transforms.parents[n]
        tag = (
            scene.graph.transforms.edge_data[parent, n]
            .get("metadata", {})
            .get("contact")
        )
        if tag not in grouped:
            continue
        assert parent == ("fork" if tag == "forkTail" else "plate")
        t, g = scene.graph[n]
        grouped[tag].append(scene.geometry[g].copy().apply_transform(t))
    return scene.graph["fork"][0][:3, 3], {
        tag: trimesh.util.concatenate(meshes) for tag, meshes in grouped.items()
    }


def main():
    origin, parts = surfaces()
    tail = parts["forkTail"]
    t = fcl.CollisionObject(shape(tail.vertices - origin, tail.faces))
    t.setTranslation(origin)
    stops = [
        fcl.CollisionObject(shape(parts[k].vertices, parts[k].faces)) for k in PINS
    ]

    def gaps(a):
        c, s = np.cos(a), np.sin(a)
        t.setRotation(np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]))
        return [
            fcl.distance(t, obj, fcl.DistanceRequest(), fcl.DistanceResult())
            for obj in stops
        ]

    poses = json.loads(subprocess.check_output(["node", POSES]))["clearance"]
    samples = np.array([pose["fork"] for pose in poses])
    assert len(samples) == 721 and abs(samples.min() + samples.max()) < 1e-9
    limit = samples.max()
    assert 0.12 < limit < 0.14
    # The in-plane fit of the loose end alone would turn it by about
    # -0.14 rad relative to the web. Even in the neutral pose this
    # would put it through the negative pin if the stops stayed put.
    assert gaps(-0.14)[0] <= 0
    out = csv.writer(sys.stdout)
    out.writerow(["sample", "index", "radians", *PINS])
    for name, angles in (("live", samples), ("angle", np.linspace(-limit, limit, 521))):
        rows = np.array([gaps(a) for a in angles])
        assert np.all(rows > 0)
        for i, end in enumerate((-limit, limit)):
            held = rows[angles == end]
            assert len(held) and np.max(held[:, i]) < 0.002
            assert np.min(held[:, 1 - i]) > 0.30
            assert gaps(end * 1.025)[i] <= 0, "Overtravel should hit a pin"
        if name == "angle":
            assert np.all(np.diff(rows[:, 0]) > 0) and np.all(np.diff(rows[:, 1]) < 0)
        for j, (a, d) in enumerate(zip(angles, rows, strict=True)):
            out.writerow([name, j, round(a, 9), *np.round(d, 7)])
        print(name, len(rows), rows.min(0), rows.max(0), file=sys.stderr)


if __name__ == "__main__":
    main()
