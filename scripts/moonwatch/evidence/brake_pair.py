"""Measure exported 3861 brake surfaces in the app and over a tooth pitch.

Positive gap means the two ideal surfaces are separated. Distances are
in model units. The exported hub/stud joint carries the yoke as a rigid
pair. Only that prescribed motion is tested here.
"""

import csv
import json
import math
import subprocess
import sys
from collections import defaultdict

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape

scene = trimesh.load_scene(MODEL, process=False)
groups = defaultdict(list)
centres = {}
parents = {}
for node in scene.graph.nodes_geometry:
    parent = scene.graph.transforms.parents[node]
    if parent not in (
        "brake",
        "brakePivot",
        "cam",
        "runner",
        "hammer",
        "bridge",
        "levers",
    ):
        continue
    tag = scene.graph.transforms.edge_data[parent, node]["metadata"].get("contact")
    if parent == "levers" and tag != "runnerSpring":
        continue
    group = tag if parent in ("brake", "levers") or tag == "brakeCam" else parent
    transform, key = scene.graph[node]
    mesh = scene.geometry[key].copy().apply_transform(transform)
    parents[group] = parent
    centres[group] = scene.graph[parent][0][:3, 3]
    groups[group].append(mesh)


def object_for(name):
    mesh = trimesh.util.concatenate(groups[name])
    return fcl.CollisionObject(shape(mesh.vertices - centres[name], mesh.faces))


objects = {k: object_for(k) for k in groups}


def set_angle(name, radians):
    c, s = math.cos(radians), math.sin(radians)
    mat = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    objects[name].setTransform(fcl.Transform(mat, centres[name]))


def gap(x, y):
    a, b = objects[x], objects[y]
    assert not fcl.collide(a, b, fcl.CollisionRequest(), fcl.CollisionResult()), (
        label,
        x,
        y,
    )
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())


writer = csv.writer(sys.stdout)
writer.writerow(
    [
        "pose",
        "brake_deg",
        "runner_deg",
        "cam_deg",
        "yoke_cam",
        "nose_runner",
        "stud_hammer",
        "lever_pivot",
        "yoke_spring",
        "lever_yoke",
    ]
)
poses = json.loads(subprocess.check_output(["node", POSES, "--mounts"]))["frames"]
for name in objects:
    set_angle(name, 0)
for label, pose in poses.items():
    rot = pose["rotation"]
    for key, parent in parents.items():
        if parent in rot:
            set_angle(key, rot[parent])
    a, b, c = (round(math.degrees(rot[k]), 6) for k in ["brake", "runner", "cam"])
    d = gap("brakeYoke", "brakeCam")
    g = gap("brakeShoe", "runner")
    if label.startswith("stop") or label == "held":
        assert d < 0.006, (label, d)
    if a > 1.5:
        assert g > 0.1, (label, g)
    writer.writerow(
        [
            label,
            a,
            b,
            c,
            *np.round(
                [
                    d,
                    g,
                    gap("brakeStud", "hammer"),
                    gap("brakeLever", "brakePivot"),
                    gap("brakeYoke", "runnerSpring"),
                    gap("brakeLever", "brakeYoke"),
                ],
                7,
            ),
        ]
    )

# Rotate the runner through a full pitch at the three measured end states.
for name, degrees in [("held", 0), ("running", 1.54), ("reset", 2.8)]:
    set_angle("brakeShoe", math.radians(degrees))
    for i in range(161):
        label = f"pitch_{name}_{i}"
        theta = 2 * math.pi * i / (160 * 160)
        set_angle("runner", theta)
        g = gap("brakeShoe", "runner")
        assert 0 < g < 0.01 if name == "held" else g > 0.1, (label, g)
        writer.writerow(
            [
                label,
                degrees,
                round(math.degrees(theta), 7),
                "",
                "",
                round(g, 7),
                "",
                "",
                "",
                "",
            ]
        )
