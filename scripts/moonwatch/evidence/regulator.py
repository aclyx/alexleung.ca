"""Check individual working faces in the live, exported Co-Axial assembly."""

import csv
import json
import subprocess
import sys

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape

PAIRS = [
    ("long", "entry"),
    ("long", "exit"),
    ("long", "direct"),
    ("short", "middle"),
    ("pin", "hornLeft"),
    ("pin", "hornRight"),
    ("long", "pin"),
    ("guard", "safety"),
    ("guard", "pin"),
    ("hornLeft", "direct"),
    ("hornRight", "direct"),
]


def contacts():
    scene = trimesh.load_scene(MODEL, process=False)
    targets = {tag for pair in PAIRS for tag in pair}
    result = {}
    for node in scene.graph.nodes_geometry:
        parent = scene.graph.transforms.parents[node]
        tag = (
            scene.graph.transforms.edge_data[parent, node]
            .get("metadata", {})
            .get("contact")
        )
        if tag not in targets:
            continue
        assert tag not in result, tag
        origin = scene.graph[parent][0][:3, 3]
        transform, key = scene.graph[node]
        geo = scene.geometry[key].copy().apply_transform(transform)
        obj = fcl.CollisionObject(shape(geo.vertices - origin, geo.faces))
        obj.setTranslation(origin)
        result[tag] = (parent, obj)
    assert set(result) == targets
    return result


def measure(parts, pose):
    for parent, obj in parts.values():
        angle = pose[parent]
        c, s = np.cos(angle), np.sin(angle)
        obj.setRotation(np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]))
    return np.array(
        [
            fcl.distance(
                parts[a][1], parts[b][1], fcl.DistanceRequest(), fcl.DistanceResult()
            )
            for a, b in PAIRS
        ]
    )


def main():
    parts = contacts()
    poses = json.loads(subprocess.check_output(["node", POSES]))["clearance"]
    rows = np.array([measure(parts, pose) for pose in poses])
    log = csv.writer(sys.stdout)
    log.writerow(["beat"] + [a + "-" + b for a, b in PAIRS])
    for i, row in enumerate(rows):
        log.writerow([round(i / 360, 6), *np.round(row, 6)])
    print("minimum", rows.min(0), "maximum", rows.max(0), file=sys.stderr)
    assert len(rows) == 721 and np.all(rows > 0)
    for i, j, bank, other in [(12, 340, 0, 1), (372, 700, 1, 0)]:
        assert np.max(rows[i:j, bank]) < 0.012 and np.min(rows[i:j, other]) > 0.5
    for i, active, idle in [(353, 2, 3), (713, 3, 2)]:
        assert rows[i, active] < 0.016 and rows[i, idle] > 0.25
        assert np.max(rows[i, 4:6]) < 0.016
    assert np.min(rows[:, 6]) > 0.025
    # Positive control. With the balance turned away from the notch,
    # a forced switch to the other bank must be blocked by the guard.
    blocked = measure(parts, dict(poses[180], fork=0.0))
    assert blocked[7] <= 0, blocked[7]


if __name__ == "__main__":
    main()
