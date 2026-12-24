"""Check local force directions in the six-hour reset with the exported solids.
Use only directions, lever arms and free lengths. No forces or friction
coefficients are assumed. Positive running gaps are virtual contact allowances.
"""

import csv
import json
import subprocess
import sys

import numpy as np
import trimesh
from assembly import MODEL

series = json.loads(
    subprocess.check_output(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import {initialClock,pose,resetStroke} from './src/features/moonwatch/mechanism.ts';
const samples=[];
for(let i=0;i<=500;i++){
 const t=i/500;
 const p=pose({...initialClock(),hammer:1-t,stroke:1-t,pusher:"lower",beforeReset:21600});
 const a=p.rotation, b=p.translation;
 samples.push([t,resetStroke(t),a.hourHammer,a.hourLock,a.lockSpring,b.lowerPusher,b.lowerPusherRod,b.hourSlide]);
}
console.log(JSON.stringify(samples));
""",
        ]
    )
)
scene = trimesh.load_scene(MODEL, process=False)


def origin(k):
    return scene.graph[k][0][:3, 3]


def vertices(k):
    parts = []
    for n in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[n] == k:
            transform, g = scene.graph[n]
            parts.append(scene.geometry[g].copy().apply_transform(transform).vertices)
    assert parts
    return np.vstack(parts)


def turn(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, s], [-s, c]])


def cross(r, f):
    return r[0] * f[1] - r[1] * f[0]


# Recover the button axis in the plane. Distances increase outwards.
button = origin("lowerPusher")
n = button[:2] / np.linalg.norm(button[:2])
v = np.array([-n[1], n[0]])


def coords(k):
    verts = vertices(k)
    return np.column_stack([verts[:, :2] @ n, verts[:, :2] @ v, verts[:, 2]])


def radial(a):
    return np.hypot(a[:, 1], a[:, 2] - button[2])


cap = coords("lowerPusher")
rod = coords("lowerPusherRod")
fixed = coords("lowerSleeve")
slide = coords("hourSlide")
rim = rod[np.abs(rod[:, 2] - button[2]) < 1.3]
width = 2 * radial(rim).max()
overlap = rod[:, 0].max() - cap[:, 0].min()
assert 0.35 < overlap < 0.39, ("button to rod engagement", overlap)
assert 1.84 < width < 2.14, ("DTK inner end width", width)
# Locate the bottom of the socket, and the inner lip of the fixed tube.
floor = cap[(cap[:, 0] < 17) & (radial(cap) < 0.03), 0].min() - rod[:, 0].max()
lip = fixed[:, 0].min() - rim[radial(rim) > 0.8, 0].max()
assert 0.005 < floor < 0.015 and 0.015 < lip < 0.025, (floor, lip)
# Compare opposing points on the pin and upper slide end.
pin = rod[rod[:, 2] < -2.9]
pin_slide = pin[:, 0].min() - slide[:, 0].max()
assert 0.004 < pin_slide < 0.009, pin_slide
# Probe the slide's short lower working face. The folded upper flange
# passes above the heel, so the full face silhouette would give a false hit.
face = slide[np.abs(slide[:, 2] + 2.915) < 1e-5]
face = face[face[:, 0] < face[:, 0].min() + 0.001]
assert len(face) >= 2
drive = face[:, 0].min()
ha = origin("hourHammer")[:2]
la = origin("hourLock")[:2]
hammer = vertices("hourHammer")
# The hook end has a convex circular arc. Only the outward arc between
# the two end heights is in the working face's plane on the metal web.
h = hammer[np.abs(hammer[:, 2] + 2.969) < 1e-5, :2] - ha
arc = h[(h[:, 0] <= 0) & (h[:, 0] > -0.28) & (h[:, 1] > 1.67) & (h[:, 1] < 2.12)]
assert len(arc) > 20
# The separate pin near the head bears on a flat in the lock.
pin = hammer[(hammer[:, 2] < -3.09) & (hammer[:, 0] > -3), :2] - ha
assert len(pin) > 24
lock = vertices("hourLock")
# Recover the straight segment itself rather than copying the ramp
# offset and angle from the equations that produced these poses.
flat = lock[np.abs(lock[:, 2] + 3.108) < 1e-5, :2] - la
flat = np.unique(flat.round(6), axis=0)
distance = np.linalg.norm(flat[:, None] - flat[None, :], axis=2)
pairs = np.argwhere(np.abs(distance - 2.15) < 1e-4)
assert len(pairs) == 2, len(pairs)
a, b = flat[pairs[0]]
if a[1] > b[1]:
    a, b = b, a
normal = (b - a) @ turn(-np.pi / 2) / np.linalg.norm(b - a)
stats = []
w = csv.writer(sys.stdout)
w.writerow(
    [
        "progress",
        "stroke",
        "insertion",
        "floor_gap",
        "lip_gap",
        "pin_slide",
        "heel_gap",
        "heel_arm",
        "ramp_gap",
        "lock_arm",
        "backdrive_arm",
        "hammer_angle",
        "lock_angle",
        "spring_angle",
    ]
)
for t, stroke, ang, lock_angle, spring_angle, button_xy, rod_xy, slide_xy in series:
    shift = np.asarray(button_xy) - button[:2]
    travel = -shift @ n
    slide_delta = np.asarray(slide_xy) - origin("hourSlide")[:2]
    assert np.allclose(shift, np.asarray(rod_xy) - button[:2], atol=1e-8)
    assert abs(shift @ v) < 1e-8 and abs(slide_delta @ v) < 1e-8
    # Measure the rod and folded end independently from the bind pose.
    slide_in = -slide_delta @ n
    clearance = pin_slide + slide_in - travel
    assert 0.004 < clearance < 0.58
    if t in (0, 1):
        assert clearance > 0.57
    if ang < 0.33 - 1e-8:
        assert abs(clearance - pin_slide) < 1e-7
    tip = arc @ turn(ang)
    heel = tip[np.argmax(tip @ n)]
    heel_gap = drive - slide_in - (heel + ha) @ n
    # Axial push should close the hammer (negative angle) rather than pull it open.
    arm = cross(heel, -n)
    transverse = (heel + ha) @ v
    assert face[:, 1].min() < transverse < face[:, 1].max()
    assert 0.0055 < heel_gap < 0.0065 and arm < -1.7, (t, arm, heel_gap)
    direction = normal @ turn(lock_angle)
    offsets = pin @ turn(ang)
    point = offsets[np.argmax(offsets @ direction)]
    r = ha + point - la
    ramp_gap = a @ normal - r @ direction
    # The contact normal drives the lock clockwise. The reaction at
    # the hammer can assist return while the ramp is still in range.
    lock_arm = cross(r, direction)
    backdrive = cross(point, -direction)
    assert ramp_gap > 0.0055 and lock_arm < 0 and backdrive > 0, (
        t,
        ramp_gap,
        lock_arm,
        backdrive,
    )
    if lock_angle < -0.000001:
        # A 20-sided pin gives up to 0.00207 radial chord sag over
        # the 0.006 analytic offset. Require the line of action to
        # actually cross the finite straight face as well.
        along = (r @ turn(-lock_angle) - a) @ (b - a) / np.linalg.norm(b - a)
        assert 0 < along < np.linalg.norm(b - a)
        assert ramp_gap < 0.0081 and spring_angle < 0
    stats.append([t, stroke, ang, lock_angle, spring_angle, heel_gap, ramp_gap])
    w.writerow(
        [
            t,
            *np.round(
                [
                    stroke,
                    overlap,
                    floor,
                    lip + travel,
                    clearance,
                    heel_gap,
                    arm,
                    ramp_gap,
                    lock_arm,
                    backdrive,
                    ang,
                    lock_angle,
                    spring_angle,
                ],
                7,
            ),
        ]
    )

states = np.array(stats)
assert len(states) == 501
assert np.allclose(states[0, 1:], states[-1, 1:])
moving = states[(states[:, 0] > 0.84) & (states[:, 1] < 1)]
assert np.all(np.diff(moving[:, 1]) <= 0)
assert np.all(np.diff(moving[:, 2:5], axis=0) > -1e-7)
# The ramp can only return the hammer over part of the opening. Record
# the last portion explicitly rather than inferring a hidden return.
free = moving[(moving[:, 3] == 0) & (moving[:, 2] < 0.33)]
assert len(free) > 0 and free[-1, 6] > 0.19
