"""Test the two hidden spring catches using exported solids and live poses.

Positive running gaps alone cannot distinguish a missed shoulder. Also require
the loaded shoulder to intercept a deliberate small relative advance, while
the same excursion in reverse stays free.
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
from ribbon import ribbons


def body(mesh):
    return fcl.CollisionObject(shape(mesh.vertices, mesh.faces))


def spin(piece, angle):
    c, s = np.cos(angle), np.sin(angle)
    piece.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))


def collision(a, b):
    return bool(fcl.collide(a, b, fcl.CollisionRequest(), fcl.CollisionResult()))


scene = trimesh.load_scene(MODEL, process=False)
lugs, roots = {}, defaultdict(list)
for node in scene.graph.nodes_geometry:
    parent = scene.graph.transforms.parents[node]
    if parent not in ("arbor", "barrel"):
        continue
    meta = scene.graph.transforms.edge_data[parent, node]["metadata"]
    mesh = scene.geometry[scene.graph[node][1]].copy()
    if meta.get("contact") in ("windingHook", "wallCatch"):
        assert parent not in lugs
        lugs[parent] = body(mesh)
    else:
        roots[parent].append(mesh)
assert set(lugs) == {"arbor", "barrel"}
for name, lug in lugs.items():
    assert collision(lug, body(trimesh.util.concatenate(roots[name]))), name

poses = json.loads(subprocess.check_output(["node", POSES, "--minute", "--mounts"]))
observed = [
    (
        k,
        p["compaction"],
        p["rotation"]["arbor"] + p["hookIndex"] - p["rotation"]["coil"],
    )
    for t in ("frames", "controls")
    for k, p in poses[t].items()
]
# Start with the exported 36-hour assembly. Add a full wind and run
# starting empty, independent of the compaction-to-angle strip formula.
sweep = json.loads(
    subprocess.check_output(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import {initialClock, fullWind, keyless, turnCrown, pose, advance, hookRegistration}
  from './src/features/moonwatch/mechanism.ts';
const c = initialClock(0);
const out = [];
const capture = id => {
  const {rotation:r,compaction} = pose(c);
  out.push([id,compaction,r.arbor+hookRegistration(c.preload)-r.coil]);
};
capture('empty');
// Releasing the crown lets an incomplete ratchet step recoil. Round the
// cumulative travel to whole clicks so 200 releases lose at most one click
// at the reserve ceiling. Keep the original pose times and winding rate.
const clicks = keyless.windingLeaves;
let requested = 0;
for(let i=1;i<=200;i++){
  const target = Math.ceil(i * fullWind * clicks / 200);
  turnCrown(c,(target-requested)/clicks,1000*i);
  requested = target;
  advance(c,1000*i+990);
  capture('wind'+i);
}
for(let i=1;i<=201;i++){
  advance(c,201000+900000*i);
  capture('run'+i);
}
console.log(JSON.stringify(out));
""",
        ]
    )
)
wind = np.array([q for label, q, _ in sweep if label.startswith("wind")])
assert len(wind) == 200 and np.all(np.diff(wind) > 0), "stalled winding sweep"
assert wind[-1] > 0.99 and sweep[-1][1] < 0.001, (wind[-1], sweep[-1])
observed.extend(sweep)
levels = list(dict.fromkeys(p[1] for p in observed))
strips, faces, _ = ribbons(levels)
base = trimesh.Trimesh(strips[0], faces, process=False)
assert base.is_volume and base.euler_number == -2, (
    "Expected a closed strip with two eyes"
)
writer = csv.writer(sys.stdout)
writer.writerow(
    ["pose", "reserve", "arbor_gap", "drum_gap", "blocked_loaded", "free_reverse"]
)
for label, q, theta in observed:
    strip = fcl.CollisionObject(shape(strips[levels.index(q)].astype(float), faces))
    gaps = []
    for name, angle, perturb in (("arbor", theta, -0.002), ("barrel", 0, 0.0004)):
        lug = lugs[name]
        spin(lug, angle)
        gap = fcl.distance(lug, strip, fcl.DistanceRequest(), fcl.DistanceResult())
        assert 0.0005 < gap < 0.0011, (label, name, gap)
        gaps.append(round(gap, 7))
        spin(lug, angle + perturb)
        assert collision(lug, strip), (label, name, "missed working shoulder")
        spin(lug, angle - perturb)
        assert not collision(lug, strip), (label, name, "blocked reverse travel")
    writer.writerow([label, round(q, 8), *gaps, 2, 2])
