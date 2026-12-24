"""One-sided normal work during the last portion of the hour reset release.

Run from project root. Requires trimesh, python-fcl, numpy and Node with
TypeScript stripping. Model units only. No static pose is a source of force.
"""

import csv
import json
import subprocess
import sys
from pathlib import Path

import fcl
import numpy as np
import trimesh

sys.path.insert(0, str(Path.cwd() / "scripts/moonwatch/evidence"))
from assembly import MODEL, shape

rows = json.loads(
    subprocess.check_output(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import {initialClock,pose,resetStroke,takeUp,hourHammerAngle} from './src/features/moonwatch/mechanism.ts'
const samples=[]
const seek=(f,x,lo,hi)=>{for(let k=0;k<60;++k){const m=(lo+hi)/2;if(f(m)>x)lo=m;else hi=m;}return (lo+hi)/2}
for(let i=0;i<=360;++i){
 const stroke=i<180?seek(hourHammerAngle,.24+i*.0005,takeUp,1):takeUp*(360-i)/180
 const t=seek(resetStroke,stroke,.84,1)
 const p=pose({...initialClock(),hammer:1-t,stroke:1-t,pusher:"lower",beforeReset:21600})
 samples.push([t,resetStroke(t),p.rotation,p.translation])
}
console.log(JSON.stringify(samples))
""",
        ]
    )
)
scene = trimesh.load_scene(MODEL, process=False)
H, S, L, R = "hourHammer", "hourSlide", "hourLock", "hourRecorder"
origins = {}
objects = {}


def add(k):
    ms = []
    origins[k] = scene.graph[k][0][:3, 3]
    for n in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[n] != k:
            continue
        if scene.graph.transforms.edge_data[k, n]["metadata"].get("fixed"):
            continue
        transform, g = scene.graph[n]
        ms.append(scene.geometry[g].copy().apply_transform(transform))
    mesh = trimesh.util.concatenate(ms)
    objects[k] = fcl.CollisionObject(shape(mesh.vertices - origins[k], mesh.faces))


keys = [H, S, L, R, "lockSpring", "lowerPusherRod", "hourBridge", "settingBridge"]
for k in keys:
    add(k)
axis = origins[S][:2] / np.linalg.norm(origins[S][:2])


def transform(k, a, xy):
    c, s = np.cos(a), np.sin(a)
    objects[k].setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]))
    objects[k].setTranslation(np.r_[xy, origins[k][2]])


def gap(k=S):
    return fcl.distance(
        objects[H], objects[k], fcl.DistanceRequest(), fcl.DistanceResult()
    )


def diff(i, x, delta):
    transform(i, *x[0])
    hi = gap()
    transform(i, *x[1])
    lo = gap()
    transform(i, *x[2])
    return (hi - lo) / (2 * delta)


out = csv.writer(sys.stdout)
out.writerow(
    [
        "time",
        "stroke",
        "hammer",
        "lock",
        "outward",
        "dg_d_angle",
        "dg_d_outward",
        *keys[1:],
        "rod_slide_gap",
    ]
)
stats = []
for t, stroke, a, b in rows:
    for k in keys:
        transform(k, a.get(k, 0), b.get(k, origins[k][:2]))
    e = 1e-5
    arm = diff(H, [(a[H] + u, origins[H][:2]) for u in [e, -e, 0]], e)
    direction = diff(S, [(0, b[S] + axis * u) for u in [e, -e, 0]], e)
    outward = (b[S] - origins[S][:2]) @ axis
    values = [
        t,
        stroke,
        a[H],
        a[L],
        outward,
        arm,
        direction,
        *[gap(k) for k in keys[1:]],
        fcl.distance(
            objects["lowerPusherRod"],
            objects[S],
            fcl.DistanceRequest(),
            fcl.DistanceResult(),
        ),
    ]
    stats.append(values)
    out.writerow(np.round(values, 8))

stats = np.array(stats)
opened = stats[:181]
tail = stats[180:]
assert np.allclose(opened[:, 2], np.linspace(0.24, 0.33, 181))
assert np.allclose(tail[:, 2], 0.33)
assert np.allclose(stats[:, 3], 0)
assert np.all(np.diff(stats[:, 0]) > 0)
assert np.all(np.diff(opened[:, 4]) > 0)
assert np.ptp(tail[:, 4]) < 1e-8
assert np.all((stats[:, 7] > 0.00599) & (stats[:, 7] < 0.0062))
assert np.all((stats[:, 5] < -1.9) & (stats[:, 5] > -1.96))
assert np.allclose(stats[:, 6], 1)
assert np.min(np.diff(stats[:, 8])) > -1e-8
assert np.min(np.diff(opened[:, 9])) > 0
assert np.min(stats[:, 10:]) > 0.0049
assert np.ptp(opened[:, -1]) < 1e-7
assert np.min(np.diff(tail[:, -1])) > 0
assert np.isclose(np.ptp(tail[:, -1]), -tail[-1, 4], atol=1e-7)
# The rod translates after the slide has stopped. Every triangle
# moves the same distance, so the midpoint bound uses the rod step.
rod_step = np.linalg.norm(
    np.diff([b["lowerPusherRod"] for _, _, _, b in rows[180:]], axis=0), axis=1
)
bounds = np.minimum(tail[1:, -1], tail[:-1, -1]) - rod_step / 2
assert np.min(bounds) > 0.0054
# Negative control. Force the slide all the way out to the pin seat,
# then ask how far beyond normal opening the hammer would have to go
# to regain the same clearance. This is not a permissible excursion.
goal = tail[0, 7]
transform(S, 0, origins[S][:2])
prev = 0.33
for theta in np.arange(0.3305, 0.70, 0.0005):
    transform(H, theta, origins[H][:2])
    if gap() <= goal:
        break
    prev = theta
assert 0.61 < theta < 0.62
for _ in range(32):
    m = (prev + theta) / 2
    transform(H, m, origins[H][:2])
    if gap() > goal:
        prev = m
    else:
        theta = m
summary = {
    "poses": len(stats),
    "drive_min": opened[:, 5].min(),
    "drive_max": opened[:, 5].max(),
    "lock_first": stats[0, 8],
    "lock_last": stats[-1, 8],
    "recorder_first": stats[0, 9],
    "recorder_last": stats[-1, 9],
    "slide_first": opened[0, 7],
    "slide_open": tail[0, 7],
    "slide_last": tail[-1, 7],
    "rod_tail_step_bound": min(bounds),
    "rod_tail_travel": np.ptp(tail[:, -1]),
    "travel_open": np.ptp(opened[:, 4]),
    "travel_tail": np.ptp(tail[:, 4]),
    "hypothetical_opening": theta,
    "overshoot_deg": np.rad2deg(theta - 0.33),
}
print(json.dumps(summary, indent=2), file=sys.stderr)
