"""Check both spring ends during illustrative withdrawal from the catches.

Run from the project root. Geometry uses the GLB lugs and the actual ribbon
function. Only the brief opening and closing sequence employs this flex.
"""

import csv
import json
import subprocess
import sys

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape
from ribbon import between, ribbons

scene = trimesh.load_scene(MODEL, process=False)
lugs = {}
for node in scene.graph.nodes_geometry:
    parent = scene.graph.transforms.parents[node]
    tag = scene.graph.transforms.edge_data[parent, node]["metadata"].get("contact")
    if tag in ("windingHook", "wallCatch"):
        mesh = scene.geometry[scene.graph[node][1]]
        lugs[tag] = fcl.CollisionObject(shape(mesh.vertices, mesh.faces))

levels = np.linspace(0, 1, 201).tolist()
angles = json.loads(
    subprocess.check_output(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import {initialClock,hookRegistration,pose,calibre} from './src/features/moonwatch/mechanism.ts';
console.log(JSON.stringify(Array.from({length:201},(_,i)=>{
 const c=initialClock(calibre.reserveHours*i/200);
 const r=pose(c).rotation;
 return r.arbor+hookRegistration(c.preload)-r.coil;
})));
""",
        ]
    )
)
writer = csv.writer(sys.stdout)
writer.writerow(
    ["release", "levels", "adjacent_min", "max_length_change", "hook_min", "catch_min"]
)
base = {}
for step in range(11):
    # Fully clear at every 0.5% reserve. Sample the motion at 10% reserve intervals.
    indices = range(0, 201, 1 if step in (0, 10) else 20)
    xyz, faces, n = ribbons([levels[i] for i in indices], step / 10)
    gaps = []
    for i, ribbon in zip(indices, xyz):
        a = ribbon[:n:4, :2].astype(float)
        b = ribbon[1:n:4, :2].astype(float)
        length = np.linalg.norm(np.diff((a + b) / 2, axis=0), axis=1).sum()
        if not step:
            base[i] = length
        live = fcl.CollisionObject(shape(ribbon.astype(float), faces))
        distances = []
        c, s = np.cos(angles[i]), np.sin(angles[i])
        lugs["windingHook"].setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))
        for tag in ("windingHook", "wallCatch"):
            gap = fcl.distance(
                live, lugs[tag], fcl.DistanceRequest(), fcl.DistanceResult()
            )
            assert gap > 0, (i, step, tag, gap)
            if step == 10:
                # Project onto the full hook depth. The hole cannot hide a crossing.
                for offset in (-0.34, -0.02, 0.02, 0.34):
                    live.setTranslation(np.array([0.0, 0.0, offset]))
                    assert not fcl.collide(
                        live, lugs[tag], fcl.CollisionRequest(), fcl.CollisionResult()
                    )
                live.setTranslation(np.zeros(3))
            distances.append(gap)
        gaps.append(
            [
                min(between(b, a, 1), between(a, b, -1)),
                abs(length - base[i]),
                *distances,
            ]
        )
    gap, _, hook, catch = np.min(gaps, axis=0)
    delta = max(row[1] for row in gaps)
    assert gap > 0.005 and delta < 0.04, (step, gap, delta)
    writer.writerow([step / 10, len(indices), *np.round([gap, delta, hook, catch], 8)])
