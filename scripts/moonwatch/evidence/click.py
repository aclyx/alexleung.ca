"""Probe both flanks of the exported ratchet while the click is seated.

Freeze the click at each whole-tooth advance, find first touch and measure
the signed lever arm by differentiating the gap with respect to click angle.
The gradient is the moment per unit normal force in a frictionless test.
This checks the tendency to lift or seat. It does not model spring force,
friction, elastic deformation or a free release from between detents.
"""

import csv
import json
import math
import subprocess
import sys

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape


def body(scene, group):
    meshes = []
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != group:
            continue
        if scene.graph.transforms.edge_data[group, node]["metadata"].get("fixed"):
            continue
        matrix, key = scene.graph[node]
        meshes.append(scene.geometry[key].copy().apply_transform(matrix))
    mesh = trimesh.util.concatenate(meshes)
    center = scene.graph[group][0][:3, 3]
    obj = fcl.CollisionObject(shape(mesh.vertices - center, mesh.faces))
    obj.setTranslation(center)
    return obj


def rotate(obj, angle):
    c, s = math.cos(angle), math.sin(angle)
    obj.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))


def audit():
    trial = json.loads(subprocess.check_output(["node", POSES]))["click"]
    pitch = trial[-1][0]
    teeth = round(math.tau / pitch)
    assert teeth == 56
    rest = trial[0][1]
    scene = trimesh.load_scene(MODEL, process=False)
    wheel = body(scene, "ratchet")
    lever = body(scene, "click")

    def gap(w, a):
        rotate(wheel, w)
        rotate(lever, a)
        return fcl.distance(wheel, lever, fcl.DistanceRequest(), fcl.DistanceResult())

    output = csv.writer(sys.stdout)
    output.writerow(
        ["tooth", "drive", "gap", "pitch_fraction", "lever_arm", "fine_arm"]
    )
    for i in range(teeth):
        start = -i * pitch
        clearance = gap(start, rest)
        assert 0 < clearance < 0.012
        for sign, drive in [(-1, "wind"), (1, "reverse")]:
            # Bracket each first contact before lifting the lever. Take the
            # derivative just outside contact so clipping cannot flip its sign.
            delta = sign * pitch
            for k in range(1, 257):
                hi = k / 512
                if gap(start + delta * hi, rest) <= 0.0001:
                    break
            else:
                raise AssertionError(f"Tooth {i} failed to engage on {drive}")
            lo = hi - 1 / 512
            for _ in range(20):
                mid = (lo + hi) / 2
                if gap(start + delta * mid, rest) > 0.0001:
                    lo = mid
                else:
                    hi = mid
            angle = start + delta * lo
            assert 0.000099 < gap(angle, rest) < 0.000101
            arms = []
            for eps in (0.00001, 0.000001):
                arms.append(
                    (gap(angle, rest + eps) - gap(angle, rest - eps)) / (2 * eps)
                )
            output.writerow([i, drive, clearance, lo, *arms])
            assert abs(arms[0] - arms[1]) < 0.005
            assert 0.002 < lo < 0.05
            assert all(-sign * arm > 0.05 for arm in arms), (drive, i, arms)
    assert rest - min(row[1] for row in trial) < 0.002


if __name__ == "__main__":
    audit()
