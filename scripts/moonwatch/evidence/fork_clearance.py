"""Check every escape-wheel/fork interface in the two live impulse windows.

Run from the repository root with the assembly.py environment. Positive
model clearances measure proximity, not contact forces or real endshake.
"""

import json
import subprocess
from collections import defaultdict
from itertools import product
from pathlib import Path

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape
from fork_projection import STONES

WHEEL = ("long", "short", "pinionHubStaff")
LEVER = (*STONES, "body")
WORKING = {("long", "entry"), ("long", "exit"), ("short", "middle")}


def bodies(scene):
    groups = defaultdict(list)
    for node in scene.graph.nodes_geometry:
        group = scene.graph.transforms.parents[node]
        if group not in ("escape", "fork"):
            continue
        meta = scene.graph.transforms.edge_data[group, node]["metadata"]
        tag = meta.get("contact")
        # Keep pinion, hub and staff together. Include horns,
        # guard, tail and the entire staff in the non-jewel fork body.
        if group == "escape":
            key = tag if tag in ("long", "short") else "pinionHubStaff"
        else:
            key = tag if tag in STONES else "body"
        matrix, geom = scene.graph[node]
        groups[key].append(scene.geometry[geom].copy().apply_transform(matrix))
    assert set(groups) == set(WHEEL + LEVER)
    result = {}
    for key, meshes in groups.items():
        mesh = trimesh.util.concatenate(meshes)
        origin = scene.graph["escape" if key in WHEEL else "fork"][0][:3, 3]
        obj = fcl.CollisionObject(shape(mesh.vertices - origin, mesh.faces))
        obj.setTranslation(origin)
        result[key] = obj
    return result


def main():
    script = Path(__file__).with_name("lock.mjs")
    data = json.loads(subprocess.check_output(["node", script]))
    # A cycle covers dwell. The additional samples resolve both releases.
    assert len(data["cycles"]) == 721 and len(data["beats"]) == 2202
    angles = [q[:2] for q in data["cycles"]] + [q[2:4] for q in data["beats"]]
    poses = np.unique(angles, axis=0)
    parts = bodies(trimesh.load_scene(MODEL, process=False))
    pairs = list(product(WHEEL, LEVER))

    def gaps(e, f):
        for tags, a in ((WHEEL, e), (LEVER, f)):
            c, s = np.cos(a), np.sin(a)
            matrix = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
            for tag in tags:
                parts[tag].setRotation(matrix)
        return [
            fcl.distance(
                parts[a], parts[b], fcl.DistanceRequest(), fcl.DistanceResult()
            )
            for a, b in pairs
        ]

    rows = np.array([gaps(*pose) for pose in poses])
    print(len(angles), "samples", len(poses), "distinct wheel/fork poses")
    for pair, distances in zip(pairs, rows.T, strict=True):
        i = distances.argmin()
        d = distances[i]
        print(*pair, "min mm", d, "at radians", *poses[i])
        # Regression separator. The closest unrelated faces are 0.014
        # apart, the most distant working pair approaches within 0.0062.
        if pair in WORKING:
            assert 0 < d < 0.01, pair
        else:
            assert d > 0.01, pair

    # Lower the middle stone into the path of the long tooth at the
    # measured closest approach. Normally it works only with the short star.
    j = pairs.index(("long", "middle"))
    middle = parts["middle"]
    middle.setTranslation(middle.getTranslation() - [0, 0, 0.100])
    assert gaps(*poses[rows[:, j].argmin()])[j] <= 0, "Missed wrong-level collision"


if __name__ == "__main__":
    main()
