"""Probe the rear supports and signed moment arm of the pawl at the cam.

Run from the 3861 checkout and pass a new CSV path. Supply the same Python
environment as evidence/assembly.py. Fits the exported meshes at 5 ms
intervals, including resume. The cam force direction is an independent
diagnostic on the shortest line between the two nearest surfaces.
"""

import csv
import json
import subprocess
import sys
from collections import defaultdict
from itertools import pairwise

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape
from catch_leg import catch_shapes
from yoke_leaf import leaf_shapes

scene = trimesh.load_scene(MODEL, process=False)

joints = [
    "camPivot bridge",
    "brakePivot bridge",
    "buttonScrews bridge",
    "tripSpring levers",
    "hammer bridge",
    "hammer cam",
    "hammer hammerBolt",
    "hammerBolt boltGuide",
    "boltSpring hammerBolt",
    "lowerLever hammerBolt",
    "buttonScrews resetTrip",
    "buttonScrews lowerLever",
    "tripSpring resetTrip",
    "resetTrip pawl",
    "resetTrip brake",
    "pawl upperLever",
    "pawl cam",
    "camPivot cam",
    "brakePivot brake",
]
needed = set(" ".join(joints).split())
pieces = defaultdict(list)
origins = {}
for node in scene.graph.nodes_geometry:
    group = scene.graph.transforms.parents[node]
    if group not in needed:
        continue
    m, k = scene.graph[node]
    meta = scene.graph.transforms.edge_data[group, node]["metadata"]
    origins[group] = scene.graph[group][0][:3, 3]
    pieces[group, meta.get("fixed", False)].append(
        scene.geometry[k].copy().apply_transform(m)
    )


def object_of(mesh, origin):
    return fcl.CollisionObject(shape(mesh.vertices - origin, mesh.faces))


bodies = defaultdict(dict)
for (name, fixed), meshes in pieces.items():
    bodies[name][fixed] = object_of(trimesh.util.concatenate(meshes), origins[name])


def setpose(s):
    for name, meshes in bodies.items():
        pivot = origins[name]
        xy = (
            s["coupling"]
            if name == "coupling"
            else s["translation"].get(name, pivot[:2])
        )
        a = s["axial"].get(name, s["rotation"].get(name, 0))
        c, t = np.cos(a), np.sin(a)
        rot = np.array(
            [[1, 0, 0], [0, c, -t], [0, t, c]]
            if name in s["axial"]
            else [[c, -t, 0], [t, c, 0], [0, 0, 1.0]]
        )
        for fixed, body in meshes.items():
            if not fixed:
                body.setRotation(rot)
            body.setTranslation(np.array([*xy, pivot[2]]))


def distance(a, b):
    r = fcl.DistanceResult()
    gap = fcl.distance(a, b, fcl.DistanceRequest(enable_nearest_points=True), r)
    return gap, *r.nearest_points


def measure(x, y):
    return min(
        (distance(a, b) for a in bodies[x].values() for b in bodies[y].values()),
        key=lambda e: e[0],
    )


operating = """
import {initialClock,push,advance,pose} from "./src/features/moonwatch/mechanism.ts";
const c=initialClock(),data=[];
advance(c,0);
for (const [label,at] of [['start',100],['stop',30900],['resume',32500],['stopAgain',40100],['reset',42100]]){
 advance(c,at);
 push(c,label==='reset'?'reset':'toggle',at);
 for(let i=0;i<=600;i+=5){
  advance(c,at+i); const {translation,rotation,axial,coupling}=pose(c);
  data.push([label,i,{translation,rotation,axial,coupling}]);
 }
}
console.log(JSON.stringify(data));
"""
data = json.loads(
    subprocess.check_output(["node", "--input-type=module", "-e", operating])
)
rows = []
cache = {}
leaf = trimesh.util.concatenate(pieces["tripSpring", False])
bends = leaf_shapes(leaf, origins["tripSpring"], (p for _, _, p in data))
legs, leg_faces = catch_shapes(p["rotation"]["boltSpring"] for _, _, p in data)
for label, ms, s in data:
    bodies["boltSpring"][False] = fcl.CollisionObject(
        shape(legs[s["rotation"]["boltSpring"]], leg_faces)
    )
    bodies["tripSpring"][False] = fcl.CollisionObject(
        shape(bends[s["rotation"]["resetTrip"]], leaf.faces)
    )
    setpose(s)

    def joint(name, s=s):
        a, b = name.split()

        def transform(x):
            if x == "tripSpring":
                return (s["rotation"]["resetTrip"],)
            return (s["rotation"].get(x), *s["translation"].get(x, ()))

        key = (name, transform(a), transform(b))
        if key not in cache:
            cache[key] = measure(a, b)
        return cache[key]

    gaps = [joint(name)[0] for name in joints]
    d, p, q = joint("pawl cam")
    u = (q - p) / d
    v = q - origins["cam"]
    torque = v[0] * u[1] - v[1] * u[0]
    # For a second test rotate the cam alone by a tiny signed step.
    # The derivative of the nearest gap should agree in sign and size.
    ca = s["rotation"]["cam"]
    values = []
    for delta in (-1e-6, 1e-6):
        c, t = np.cos(ca + delta), np.sin(ca + delta)
        bodies["cam"][False].setRotation(np.array([[c, -t, 0], [t, c, 0], [0, 0, 1.0]]))
        values.append(measure("pawl", "cam")[0])
    derivative = (values[1] - values[0]) / 2e-6
    rows.append(
        [
            label,
            ms,
            s["rotation"]["cam"],
            s["rotation"]["pawl"],
            s["rotation"]["hammer"],
            *s["translation"]["hammerBolt"],
            torque,
            derivative,
            *gaps,
        ]
    )
with open(sys.argv[1], "w") as f:
    out = csv.writer(f)
    out.writerow(
        [
            "event",
            "ms",
            "cam",
            "pawl",
            "hammer",
            "bolt_x",
            "bolt_y",
            "pawl_arm",
            "gap_derivative",
            *joints,
        ]
    )
    for row in rows:
        out.writerow([*row[:2], *np.round(row[2:], 7)])
assert len(rows) == 605
for i, name in enumerate(joints):
    a = [r[9 + i] for r in rows]
    print(name, len(a), round(min(a), 7), round(max(a), 7))
    assert min(a) > 0, name
    if i < 5:
        assert max(a) < 0.006, name
    if name == "resetTrip pawl":
        assert max(a) < 0.0063, name
    if name == "pawl cam":
        for sample, gap in zip(rows, a):
            event, ms = sample[:2]
            if ms == 0 or ms == 600 or event == "reset":
                assert gap > 0.15, (event, ms, gap)
            elif 25 <= ms <= 145:
                assert gap < 0.013, (event, ms, gap)
            if gap < 0.013:
                assert sample[7] * (1 if event.startswith("stop") else -1) > 0
                assert abs(sample[7] - sample[8]) < 0.001
print("Normal sign disagreements", sum(x[7] * x[8] < 0 for x in rows))
for event in dict.fromkeys(r[0] for r in rows):
    r = [u for u in rows if u[0] == event]
    moving = [
        k[7] * np.sign(k[2] - j[2]) for j, k in pairwise(r) if abs(k[2] - j[2]) > 1e-7
    ]
    print(
        event,
        len(moving),
        sum(x > 0 for x in moving),
        np.round([min(moving or [0]), max(moving or [0])], 5),
    )
