"""Test an axial extension of the existing two horn tips against the roller.

From the repo root run python scripts/moonwatch/evidence/horn_reach.py.
The target estimates come from the installed service frames. Stretch only
the flared ends, leaving their throat and heights fixed. This
screens one possible edit. A bent or stepped tip has different clearance.
"""

import csv
import json
import subprocess
import sys

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape
from bank_registration import affine, invert, pts
from fork_service import PICKS, controls


def main():
    scene = trimesh.load_scene(MODEL, process=False)
    axes = controls(MODEL)
    axis = axes[-1] - axes[0]
    axis /= np.linalg.norm(axis)
    samples = json.loads(subprocess.check_output(["node", POSES]))["clearance"]
    assert len(samples) == 721
    c, s = np.cos(-0.13), np.sin(-0.13)
    bank_axis = np.array([[c, -s], [s, c]]) @ axis
    output = csv.writer(sys.stdout)
    output.writerow(
        [
            "side",
            "min_picked_reach",
            "max_picked_reach",
            "extension",
            "model_reach",
            "minimum_gap",
            "colliding_samples",
            "worst_index",
            "roller_feature",
        ]
    )
    tips = {}
    other = []
    for n in scene.graph.nodes_geometry:
        parent = scene.graph.transforms.parents[n]
        if parent not in ["roller", "fork"]:
            continue
        tag = (
            scene.graph.transforms.edge_data[parent, n]
            .get("metadata", {})
            .get("contact")
        )
        t, key = scene.graph[n]
        m = scene.geometry[key].copy().apply_transform(t)
        origin = scene.graph[parent][0][:3, 3]
        if parent == "fork":
            if tag in ["hornLeft", "hornRight"]:
                tips[tag] = (origin, m)
            continue
        obj = fcl.CollisionObject(shape(m.vertices - origin, m.faces))
        obj.setTranslation(origin)
        other.append((tag or "hub", m.bounds[:, 2], obj))

    def turn(obj, angle):
        c, s = np.cos(angle), np.sin(angle)
        obj.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))

    assert len(tips) == 2
    for side, (origin, m) in sorted(tips.items()):
        picks = [
            (invert(row[side], affine(axes[:n], pts[i][:n])) - axes[0]) @ bank_axis
            for i, row in PICKS.items()
            for n in [4, 5]
        ]
        verts = m.vertices - origin
        along = verts[:, :2] @ axis
        zlo, zhi = m.bounds[:, 2]
        eligible = [(tag, obj) for tag, (z0, z1), obj in other if zlo < z1 and zhi > z0]
        for delta in [0, 0.025, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.225, 0.25]:
            stretched = verts.copy()
            # Advance the end while keeping the inner throat fixed.
            stretched[along > (along.min() + along.max()) / 2, :2] += delta * axis
            tip = fcl.CollisionObject(shape(stretched, m.faces))
            tip.setTranslation(origin)
            distances = []
            for pose in samples:
                turn(tip, pose["fork"])
                for _, obj in eligible:
                    turn(obj, pose["roller"])
                distances.append(
                    min((fcl.distance(tip, obj), name) for name, obj in eligible)
                )
            worst = min(distances)
            if delta == 0:
                assert 0.005 < worst[0] < 0.008, (side, worst)
            if delta == 0.025:
                assert worst[0] <= 0 and worst[1] == "pin", (side, worst)
            output.writerow(
                [
                    side,
                    round(min(picks), 4),
                    round(max(picks), 4),
                    delta,
                    round(along.max() + delta, 4),
                    round(worst[0], 6),
                    sum(d[0] <= 0 for d in distances),
                    distances.index(worst),
                    worst[1],
                ]
            )


if __name__ == "__main__":
    main()
