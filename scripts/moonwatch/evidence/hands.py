"""Read all the separate solids on the six hands, their seats and drivers.
Run in a movement source checkout with NumPy, trimesh, python-fcl and Node.
"""

import csv
import json
import subprocess
import sys
from itertools import combinations
from pathlib import Path

import fcl
import numpy as np
import trimesh

model = (
    Path(sys.argv[1])
    if len(sys.argv) > 1
    else Path("public/assets/moonwatch/movement.glb")
)
scene = trimesh.load_scene(model, process=False)
poses = json.loads(
    subprocess.check_output(
        ["node", "scripts/moonwatch/evidence/poses.mjs", "--minute"]
    )
)
pairs = {
    "second": "fourth",
    "minutes": "counter",
    "hours": "hourRecorder",
    "hour": "hourWheel",
    "minute": "cannon",
    "sweep": "runner",
}


def solid(tri):
    m = fcl.BVHModel()
    m.beginModel(len(tri), len(tri) * 3)
    m.addSubModel(
        tri.reshape((-1, 3)), np.arange(len(tri) * 3, dtype=np.int32).reshape((-1, 3))
    )
    m.endModel()
    return fcl.CollisionObject(m)


def solids(parent):
    pieces = []
    for child in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[child] != parent:
            continue
        transform, mesh = scene.graph[child]
        faces = scene.graph.transforms.edge_data[parent, child]["metadata"][
            "solidFaces"
        ]
        tri = scene.geometry[mesh].copy().apply_transform(transform).triangles
        assert sum(faces) == len(tri)
        pieces.extend(np.split(tri, np.cumsum(faces)[:-1]))
    return pieces


def rotation_span(hand, drive):
    differences = [
        p["rotation"][hand] - p["rotation"][drive]
        for k in ("frames", "controls")
        for p in poses[k].values()
    ]
    assert len(differences) == 1052
    return np.ptp(np.unwrap(differences))


w = csv.writer(sys.stdout)
w.writerow(
    ["hand", "shaft", "solids", "components", "axis_error", "axial_overlap", "nearest_3d", "hand_parent_phase_range_rad", "hand_heart_phase_range_rad"]
)
for hand, drive in pairs.items():
    pieces = solids(hand)
    bodies = list(map(solid, pieces))
    contacts = np.eye(len(pieces), dtype=bool)
    for i, j in combinations(range(len(pieces)), 2):
        contacts[i, j] = contacts[j, i] = fcl.distance(bodies[i], bodies[j]) < 1e-6
    for k in range(len(bodies)):
        contacts |= contacts[:, [k]] & contacts[[k], :]
    hand_xyz = scene.graph[hand][0][:2, 3]
    axis_error = np.linalg.norm(hand_xyz - scene.graph[drive][0][:2, 3])
    driver = np.concatenate(solids(drive))
    end = driver[:, :, 2].min()
    hand_mesh = np.concatenate(pieces)
    dims = np.linalg.norm(hand_mesh[:, :, :2] - hand_xyz, axis=2)
    overlap = hand_mesh[:, :, 2][dims < 1.4].max() - end
    clearance = fcl.distance(solid(hand_mesh), solid(driver))
    span = rotation_span(hand, drive)
    delta = rotation_span(hand, "heart") if hand == "sweep" else None
    row = [
        hand,
        drive,
        len(pieces),
        len(np.unique(contacts, axis=0)),
        round(axis_error, 8),
        round(overlap, 8),
        round(clearance, 8),
        round(span, 8),
        round(delta, 8) if delta is not None else "",
    ]
    w.writerow(row)
    if len(sys.argv) == 1:
        assert row[3] == 1 and row[4] < 1e-6 and row[5] > 0.04 and 0 < row[6] < 0.001, (
            row
        )
        assert (delta if delta is not None else span) < 1e-8, row
