"""Measure the nearest faces in the exported movement through both press
directions and the return. Run in the assembly.py environment from the
checkout with two output CSV paths for the tooth and follower measurements.
"""

import csv
import json
import subprocess
import sys
from collections import defaultdict

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape
from yoke_leaf import leaf_shapes

scene = trimesh.load_scene(MODEL, process=False)

neighbors = [
    "upperLever",
    "resetTrip",
    "cam",
    "camPivot",
    "brake",
    "levers",
    "bridge",
    "buttonScrews",
    "hammer",
    "hammerFeet",
    "startPivot",
    "lowerLever",
]
needed = set(neighbors + ["pawl", "camJumper"])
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
    angle = s["rotation"]["camJumper"]
    bodies["camJumper"][False] = fcl.CollisionObject(shape(bends[angle], strip.faces))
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
import {initialClock,push,advance,pose,pivots,camTeeth,dogFace} from "./src/features/moonwatch/mechanism.ts";
const c=initialClock(),data=[];
advance(c,0);
for (const [label,at] of [['start',100],['stop',30900],['resume',32500],['stopAgain',40100],['reset',42100]]){
 advance(c,at);
 push(c,label==='reset'?'reset':'toggle',at);
 for(let i=0;i<=600;i+=1){
  advance(c,at+i); const {translation,rotation,axial,coupling}=pose(c);
  data.push([label,i,{translation,rotation,axial,coupling}]);
 }
}
console.log(JSON.stringify({data,pivots,camTeeth,dogFace}));
"""
d = json.loads(
    subprocess.check_output(["node", "--input-type=module", "-e", operating])
)
assert set(bodies) == needed, needed - set(bodies)
cam = complex(*d["pivots"]["cam"])
strip = trimesh.util.concatenate(pieces["camJumper", False])
bends = leaf_shapes(
    strip, origins["camJumper"], (row[2] for row in d["data"]), driver="camJumper"
)


def cam_moment(part):
    gap, foot, edge = measure(part, "cam")
    normal3d = (edge - foot) / gap
    radius3d = edge - origins["cam"]
    moment3d = radius3d[0] * normal3d[1] - radius3d[1] * normal3d[0]
    return [gap, moment3d]


rows = []
operating_faces = []
previous = {}
for label, ms, state in d["data"]:
    setpose(state)
    rot = state["rotation"]
    theta = rot["cam"]
    delta = theta - previous.get(label, theta)
    previous[label] = theta
    gap, foot, edge = measure("pawl", "cam")
    assert gap > 0, (label, ms, gap)
    moving = abs(delta) > 1e-9
    close = gap < 0.013
    pivot = complex(*state["translation"]["pawl"])
    tooth = (complex(*edge[:2]) - cam) * np.exp(-1j * theta)
    local = (complex(*foot[:2]) - pivot) * np.exp(
        -1j * (rot["pawl"] + d["dogFace"]["angle"])
    )
    start = abs(tooth - complex(*d["camTeeth"]["start"]))
    stop = abs(tooth - complex(*d["camTeeth"]["stop"]))
    moments = [cam_moment(name) for name in ("pawl", "camJumper", "hammer", "brake")]
    operating_faces.append([label, ms, delta, *[v for pair in moments for v in pair]])
    rows.append(
        [
            label,
            ms,
            theta,
            rot["pawl"],
            gap,
            local.real,
            local.imag,
            start,
            stop,
            edge[2],
            int(moving),
            int(close),
            np.sign(delta) * moments[0][1],
            np.sign(delta) * moments[1][1],
        ]
    )
for path, header, values in [
    (
        sys.argv[1],
        [
            "event",
            "ms",
            "cam",
            "pawl",
            "gap",
            "normal",
            "along",
            "radius_start",
            "radius_stop",
            "z",
            "moving",
            "close",
            "pawl_signed",
            "jumper_signed",
        ],
        rows,
    ),
    (
        sys.argv[2],
        [
            "event",
            "ms",
            "delta_cam",
            *[
                part + "_" + key
                for part in ("pawl", "camJumper", "hammer", "brake")
                for key in ("gap", "arm")
            ],
        ],
        operating_faces,
    ),
]:
    with open(path, "w") as f:
        out = csv.writer(f)
        out.writerow(header)
        for row in values:
            out.writerow([*row[:2], *np.round(row[2:], 9)])

# An open gap is not a driving contact. While the cam is still moving
# after separation, the change of spring load must favor that direction.
for label in previous:
    group = [row for row in rows if row[0] == label]
    moving = [r for r in group if r[10]]
    engaged = [r for r in moving if r[11]]
    if label == "reset":
        assert not moving and not any(r[11] for r in group)
        continue
    start = not label.startswith("stop")
    assert len(engaged) > 0.8 * len(moving)
    assert engaged == moving[: len(engaged)]
    assert group[0][4] > 0.15 and group[-1][4] > 0.15
    assert not any(r[11] for r in group if r[1] > moving[-1][1])
    face = d["dogFace"]
    tip = d["camTeeth"]["bevel"] + d["camTeeth"]["radius"]
    for r in engaged:
        assert r[12] > 0, (label, "opposed drive", r[1])
        assert abs(r[5] - face["reach"]) < 0.0001
        assert face["near"] + 0.05 < r[6] < face["far"] - 0.085
        assert abs(r[7 if start else 8] - tip) < 0.0002
        assert 2.404 < r[9] < 2.447
    coast = moving[len(engaged) :]
    assert coast and all(r[13] > 0 for r in coast), (label, "opposed jumper", coast[:1])
    print(
        label,
        len(moving),
        "moving",
        len(engaged),
        "on flat",
        len(coast),
        "on jumper",
        "minimum signed arms",
        round(min(r[12] for r in engaged), 6),
        round(min(r[13] for r in coast), 6),
    )
