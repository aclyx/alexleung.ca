"""Check actual triangle gaps at the two lifts and the hidden supports.

Run from the project root. All distances are in model mm. A small positive
gap represents a seat. These estimates do not measure force or preload.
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

from assembly import MODEL, shape
from supports import pieces, links
from yoke_leaf import leaf_shapes

command = """
import {pose,primerClock,initialClock,advance,push}
  from './src/features/moonwatch/mechanism.ts';
const c = initialClock(36), series=[];
advance(c,0);
for (const [name,time] of [['start',0],['stop',3697500],['restart',3698000]]) {
  push(c,'toggle',time);
  for(let i=0;i<=300;i++) {
    advance(c,time+i);
    series.push([name,i/300,pose(c).rotation]);
  }
}
for(let i=0;i<=400;i++) series.push(['cycle',i/400,pose(primerClock(i/400)).rotation]);
console.log(JSON.stringify(series));
"""
series = json.loads(subprocess.check_output(["node", "--input-type=module", "-e", command]))
scene = trimesh.load_scene(MODEL, process=False)
moving = ("hourLock", "lockSpring", "hourSwitch", "hourHammer")
names = (*moving, "hourBridge", "dialPlate")
parts = pieces(scene)
# A stationary boss must connect back to the bed, even when the cap
# is hidden by other geometry. Tags below identify the five turned feet.
bosses = {}
journals = ("hourLock", "hourSwitch")
for name in names:
    if name == "dialPlate":
        continue
    # Each side of an open pivot must remain connected. Measure the
    # clearance between moving blade and stationary screw in every pose.
    fixed_keys = {
        scene.graph[node][1] for node in scene.graph.nodes_geometry
        if scene.graph.transforms.parents[node] == name
        and scene.graph.transforms.edge_data[name, node]["metadata"].get("fixed")
    }
    for fixed in ([False, True] if name in journals else [None]):
        subset = [p for p in parts[name] if fixed is None or (p[0] in fixed_keys) == fixed]
        assert subset, (name, fixed)
        for link in links(subset):
            assert link[5] < 1e-5, (name, fixed, link)
# Identify the hour supports by their mating axes. Three more posts
# under the setting spring share the same height range on this plate.
axes = {name: scene.graph[name][0][:2, 3] for name in moving[:3]}
axes.update(wing=(-10.46, -6.75), foot=(1.91, -12.12))
plate = [p[2] for p in parts["dialPlate"] if p[3][2] >= -2.231 and p[4][0] > 13]
for key, off, body, lo, hi in parts["dialPlate"]:
    center = (lo[:2] + hi[:2]) / 2
    for seat, axis in axes.items():
        if np.linalg.norm(center - axis) > .005:
            continue
        assert seat not in bosses, (seat, center)
        bosses[seat] = body
        assert any(fcl.collide(body, q, fcl.CollisionRequest(), fcl.CollisionResult()) for q in plate)
assert len(bosses) == 5
mesh = defaultdict(list)
for node in scene.graph.nodes_geometry:
    parent = scene.graph.transforms.parents[node]
    if parent not in names:
        continue
    m, k = scene.graph[node]
    fixed = scene.graph.transforms.edge_data[parent, node]["metadata"].get("fixed", False)
    mesh[parent, fixed].append(scene.geometry[k].copy().apply_transform(m))
bodies = defaultdict(dict)
for (parent, fixed), geom in mesh.items():
    data = trimesh.util.concatenate(geom)
    center = scene.graph[parent][0][:3, 3]
    body = fcl.CollisionObject(shape(data.vertices - center, data.faces))
    body.setTranslation(center)
    bodies[parent][fixed] = body


def gap(a, b):
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())


def between(a, b):
    return min(gap(x, y) for x in bodies[a].values() for y in bodies[b].values())


# Replay the exported strip with the same bend as the viewer. The
# circular hook is included here so its seat can be checked directly.
origin = scene.graph["lockSpring"][0][:3, 3]
span = trimesh.util.concatenate(mesh["lockSpring", False])
rest = span.vertices - origin
local_shapes = leaf_shapes(span, origin, ({"rotation": v} for _, _, v in series), driver="lockSpring")
# The first two pairs on the steel face bracket the whole clamped lap.
# Identify eight pairs of stations, excluding the bevel and rolled tip.
steel, = [m for m in mesh["lockSpring", False] if m.visual.material.name == "steel"]
end = steel.vertices[:, 2].min() - origin[2]
edge = np.flatnonzero(np.isclose(rest[:, 2], end, atol=1e-7, rtol=0) & (rest[:, 0] > -7.6))
_, idx = np.unique(rest[edge], axis=0, return_index=True)
edge = edge[idx]
rows = edge[np.argsort(-rest[edge, 1])].reshape(8, 2)
clamp = rest[:, 1] > -3.41
tip = (rest[:, 1] < -10) | (rest[:, 0] < -8)
normals = span.triangles_cross

def lengths(xyz):
    center = xyz[rows].mean(axis=1)
    return np.linalg.norm(np.diff(center, axis=0), axis=1)

def widths(xyz):
    return np.linalg.norm(xyz[rows[:, 0]] - xyz[rows[:, 1]], axis=1)

def inspect(local, angle):
    c, s = np.cos(angle), np.sin(angle)
    xyz = local @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    a, b, z = xyz[span.faces].transpose(1, 0, 2)
    # Retain all 252 steel triangles. The adjacent silver disc
    # includes zero-area triangles at its axis. All disc vertices
    # must remain unchanged in the moving frame, including the pole.
    area = (np.cross(b-a, z-a) * normals).sum(1)
    assert np.all(area > 0, where=np.any(normals != 0, axis=1))
    assert np.all(area[np.all(normals == 0, axis=1)] == 0)
    return [
        np.linalg.norm(xyz[clamp] - rest[clamp], axis=1).max(),
        np.abs(lengths(xyz) / lengths(rest) - 1).max(),
        np.abs(widths(xyz) - widths(rest)).max(),
        np.linalg.norm(local[tip] - rest[tip], axis=1).max(),
    ]

rigid = "--rigid" in sys.argv
errors = np.array([inspect(rest if rigid else local, angle) for angle, local in local_shapes.items()])
print("Hour lock spring, clamp motion, chord strain, width and hook error", errors.max(0), file=sys.stderr)
assert errors[:, 0].max() < 1e-6 and errors[:, 1].max() < 0.0005
assert errors[:, 2:].max() < 1e-6

writer = csv.writer(sys.stdout)
writer.writerow(["event", "fraction", "lock_rad", "leaf_rad", "hook", "bridge",
                 "rocker", "hammer", *bosses])
for label, phase, rot in series:
    local = local_shapes[rot["lockSpring"]]
    spring = fcl.CollisionObject(shape(local, span.faces))
    spring.setTranslation(origin)
    bodies["lockSpring"][False] = spring
    for name in moving:
        t = rot[name]
        c, s = math.cos(t), math.sin(t)
        bodies[name][False].setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]]))
    for name in journals:
        running = gap(bodies[name][False], bodies[name][True])
        assert 0.00799 < running < 0.00801, (label, phase, name, running)
    # The free span must still meet its fixed heel when the lock lifts.
    heel = gap(bodies["lockSpring"][False], bodies["lockSpring"][True])
    assert heel <= 1e-6, (label, phase, "detached spring", heel)
    hook = gap(bodies["hourLock"][False], bodies["lockSpring"][False])
    assert .00499 < hook < .0053, (label, phase, hook)
    assert abs(hook - between("hourLock", "lockSpring")) < 1e-6
    shelf = between("hourLock", "hourBridge")
    assert shelf > .003
    seats = []
    for seat, boss in bosses.items():
        group = bodies[seat if seat in moving else "hourBridge"]
        distance = min(gap(boss, b) for b in group.values())
        # Both bridge sockets end 0.069 below the seat. Their receivers
        # start at 0.075. The three shoulders retain their 0.005 gap.
        expected = .006 if seat in ("wing", "foot") else .005
        assert abs(distance - expected) < .00001, (label, phase, seat, distance)
        seats.append(distance)
    writer.writerow([label, round(phase, 6), *[round(x, 9) for x in [
        rot["hourLock"], rot["lockSpring"], hook, shelf,
        between("hourLock", "hourSwitch"), between("hourLock", "hourHammer"), *seats
    ]]])
