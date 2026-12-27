"""Measure take-up on two canonical GLBs from repository root.

Example: python fourth.py before.glb public/assets/moonwatch/movement.glb result.csv
The two files can include other independent changes. Use --isolated if the fourth
pinion is the only intentional change. Dependencies match evidence/gears.py.
"""
import argparse
import csv
import json
import math
import sys
import subprocess
from collections import defaultdict
from pathlib import Path

import fcl
import numpy as np
import trimesh

sys.path.insert(0, "scripts/moonwatch/evidence")
from assembly import shape
from gears import rotation


def exported(path):
    scene = trimesh.load_scene(path, process=False)
    groups = defaultdict(list)
    pinions = []
    for node in scene.graph.nodes_geometry:
        group = scene.graph.transforms.parents[node]
        if group not in ('third', 'fourth', 'intermediate'):
            continue
        if scene.graph.transforms.edge_data[group, node]['metadata'].get('fixed'):
            continue
        matrix, name = scene.graph[node]
        mesh = scene.geometry[name].copy().apply_transform(matrix)
        groups[group].append(mesh)
        if group == 'fourth' and mesh.visual.material.name == 'silver':
            pinions.append(mesh)
    pinion, = pinions
    objects = {}
    for group, pieces in groups.items():
        center = scene.graph[group][0][:3, 3]
        mesh = trimesh.util.concatenate(pieces)
        obj = fcl.CollisionObject(shape(mesh.vertices - center, mesh.faces))
        obj.setTranslation(center)
        objects[group] = obj
    return scene, pinion, objects


def rotate(obj, angle):
    obj.setRotation(rotation(angle, False))


def clearance(driver, mate):
    d = fcl.distance(driver, mate, fcl.DistanceRequest(), fcl.DistanceResult())
    assert d > 0
    return d


def takeup(driver, mate, angle, signed_pitch, precision):
    # The driver is frozen. Turn the mate back towards the driven side or
    # forwards towards the free side, until its first interference.
    def hit(part):
        rotate(mate, angle + part * signed_pitch)
        return bool(fcl.collide(driver, mate, fcl.CollisionRequest(), fcl.CollisionResult()))

    lo, hi = 0, 0.06
    assert hit(hi)
    for _ in range(precision):
        mid = (lo + hi) / 2
        if hit(mid):
            hi = mid
        else:
            lo = mid
    return math.degrees(abs(signed_pitch) * lo)


def sample(objects, angles, label, writer):
    driver, mate = objects['third'], objects['fourth']
    # The third wheel turns clockwise in the model's positive-Z view.
    phases = 512
    data = []
    for j in range(phases):
        turn = -math.tau * j / phases
        rotate(driver, angles['third'] + turn / 75)
        angle = angles['fourth'] - turn / 10
        rotate(mate, angle)
        d = clearance(driver, mate)
        lag, lead = (takeup(driver, mate, angle, sign * math.tau / 10, 22)
                     for sign in (-1, 1))
        writer.writerow([label, j / phases, d, lag, lead])
        data.append((d, lag, lead))
    gaps, lag, lead = np.array(data).T
    print(label, '512 phases, gap mm', min(gaps), max(gaps), 'driving flank deg',
          min(lag), max(lag), 'variation', np.ptp(lag),
          'other flank deg', min(lead), max(lead), flush=True)
    for a, b, na, nb in [('third', 'fourth', 75, 10), ('fourth', 'intermediate', 60, 16)]:
        driver, mate = objects[a], objects[b]
        envelope = []
        for j in range(math.lcm(na, nb) * 16):
            turn = math.tau * j / 16
            rotate(driver, angles[a] + turn / na)
            angle = angles[b] - turn / nb
            rotate(mate, angle)
            envelope.append(clearance(driver, mate))
            for sign in (-1, 1):
                takeup(driver, mate, angle, sign * math.tau / nb, 0)
        print(label, a, b, len(envelope), 'poses, gap mm', min(envelope),
              max(envelope), 'both imposed flank probes hit at each pose', flush=True)
    return np.ptp(lag)


def geometry(old, new, isolated):
    (scene0, p0, _), (scene1, p1, _) = old, new
    assert scene0.graph.nodes == scene1.graph.nodes
    for node in scene0.graph.nodes:
        np.testing.assert_array_equal(scene0.graph[node][0], scene1.graph[node][0])
    if isolated:
        for node in scene0.graph.nodes_geometry:
            a = scene0.geometry[scene0.graph[node][1]]
            b = scene1.geometry[scene1.graph[node][1]]
            group = scene0.graph.transforms.parents[node]
            assert a.visual.material.name == b.visual.material.name
            if (group, a.visual.material.name) != ('fourth', 'silver'):
                np.testing.assert_array_equal(a.vertices, b.vertices)
                np.testing.assert_array_equal(a.faces, b.faces)
    xy0, xy1 = (set(map(tuple, p.vertices[:, :2])) for p in (p0, p1))
    # Every old sample remains an actual vertex. The new points lie on the
    # existing involute between pairs of the old samples.
    assert xy0 < xy1 and len(xy0) == 180 and len(xy1) == 320
    np.testing.assert_array_equal(p0.bounds, p1.bounds)
    print('All transforms and pinion bounds retained. Existing and refined outline',
          len(xy0), len(xy1), 'triangles', len(p0.faces), len(p1.faces), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output')
    parser.add_argument('--isolated', action='store_true')
    args = parser.parse_args()
    angles = json.loads(subprocess.check_output([
        'node', '--input-type=module', '-e',
        "import {initialClock,pose} from './src/features/moonwatch/mechanism.ts';"
        "console.log(JSON.stringify(pose(initialClock()).rotation));"
    ]))
    old, new = map(exported, (args.before, args.after))
    geometry(old, new, args.isolated)
    with open(args.output, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['version', 'driver_pitches', 'gap_mm', 'lag_deg', 'lead_deg'])
        lo = sample(old[2], angles, 'before', writer)
        hi = sample(new[2], angles, 'after', writer)
        print('Variation reduction percent', 100 * (1 - hi / lo))
        assert hi < lo * 0.4


if __name__ == '__main__':
    main()
