"""Nearest surfaces for independently placed hardware in a common GLB node.

See REVISION-3.md. A gap to a nearby part is not evidence that it seats there.
"""

import csv
import json
import subprocess
import sys
from collections import defaultdict

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape
from catch_leg import catch_shapes
from supports import links, pieces
from yoke_leaf import REAR_LEAVES, leaf_shapes

scene = trimesh.load_scene(MODEL, process=False)
data = json.loads(subprocess.check_output(["node", POSES]))
parts = pieces(scene)
fixtures = {"levers", "startPivot", "hammerFeet"}
by_mesh = defaultdict(list)
for n in scene.graph.nodes_geometry:
    name = scene.graph.transforms.parents[n]
    if name == "resetScale":
        continue
    m, k = scene.graph[n]
    origin = scene.graph[name][0][:3, 3]
    fixed = scene.graph.transforms.edge_data[name, n]["metadata"].get("fixed", False)
    by_mesh[name, fixed].append(
        scene.geometry[k].copy().apply_transform(m).apply_translation(-origin)
    )
body = {}
for pair, meshes in by_mesh.items():
    mesh = trimesh.util.concatenate(meshes)
    body[pair] = fcl.CollisionObject(shape(mesh.vertices, mesh.faces))


def move(obj, name, pose, fixed=False):
    c = scene.graph[name][0][:3, 3]
    xy = (
        pose["coupling"] if name == "coupling" else pose["translation"].get(name, c[:2])
    )
    a = 0 if fixed else pose["axial"].get(name, pose["rotation"].get(name, 0))
    axis = [1, 0, 0] if name in pose["axial"] else [0, 0, 1]
    obj.setRotation(trimesh.transformations.rotation_matrix(a, axis)[:3, :3])
    obj.setTranslation(np.array([*xy, c[2]]))


def nearest(items, others):
    def gap(o):
        return min(
            max(0, fcl.distance(x, o, fcl.DistanceRequest(), fcl.DistanceResult()))
            for x in items
        )

    return min((gap(obj), name) for (name, _), obj in body.items() if name in others)


static = {
    "plate",
    "bridge",
    "works",
    "levers",
    "supports",
    "startPivot",
    "brakePivot",
    "camPivot",
    "escapeBridge",
    "balanceCock",
    "buttonScrews",
}
out = csv.writer(sys.stdout)
out.writerow(
    [
        "assembly",
        "island",
        "solids",
        "state",
        "fixed_neighbor",
        "fixed_gap",
        "other_neighbor",
        "other_gap",
        "x",
        "y",
        "z",
    ]
)
states = ["ready", "enter12", "run155", "held", "reset"]
leaf, = by_mesh["tripSpring", False]
bends = leaf_shapes(leaf, np.zeros(3), (data["frames"][s] for s in states))
blade, = by_mesh["minuteLeaf", False]
minute_shapes = leaf_shapes(blade, np.zeros(3), (data["frames"][s] for s in states), driver="minuteJumper")
rear_spans = {n: trimesh.util.concatenate(by_mesh[n, False]) for n in REAR_LEAVES}
rear_bends = {
    n: leaf_shapes(span, np.zeros(3), (data["frames"][s] for s in states), driver=n)
    for n, span in rear_spans.items()
}
legs, leg_faces = catch_shapes(data["frames"][s]["rotation"]["boltSpring"] for s in states)
for name in sorted(fixtures):
    islands = defaultdict(list)
    keys = {}
    lookup = {q[:2]: q for q in parts[name]}
    for k, i, p, j, gap, *other in links(parts[name]):
        key = (k, i)
        root = keys[p, j] if p and gap <= 1e-5 else key
        keys[key] = root
        islands[root].append(lookup[key])
    for state in states:
        pose = data["frames"][state]
        for n, span in rear_spans.items():
            body[n, False] = fcl.CollisionObject(
                shape(rear_bends[n][pose["rotation"][n]], span.faces)
            )
        body["tripSpring", False] = fcl.CollisionObject(
            shape(bends[pose["rotation"]["resetTrip"]], leaf.faces)
        )
        body["minuteLeaf", False] = fcl.CollisionObject(
            shape(minute_shapes[pose["rotation"]["minuteJumper"]], blade.faces)
        )
        body["boltSpring", False] = fcl.CollisionObject(
            shape(legs[pose["rotation"]["boltSpring"]], leg_faces)
        )
        for (n, fixed), obj in body.items():
            move(obj, n, pose, fixed)
        for index, items in enumerate(islands.values(), 1):
            origin = scene.graph[name][0][:3, 3]
            for item in items:
                obj = item[2]
                move(obj, name, pose)
                obj.setTranslation(obj.getTranslation() - obj.getRotation() @ origin)
            fixed_gap, f = nearest([q[2] for q in items], static - {name})
            other_gap, g = nearest(
                [q[2] for q in items], parts.keys() - static - {name, "coil", "spring"}
            )
            pos = (items[0][3] + items[0][4]) / 2
            out.writerow(
                [
                    name,
                    index,
                    len(items),
                    state,
                    f,
                    round(fixed_gap, 6),
                    g,
                    round(other_gap, 6),
                    *np.round(pos, 3),
                ]
            )
