"""Measure the actual split eye, shoulder and the clearance to the bridge.

Use --compare PATH to report an earlier GLB with the current swing law.
Only the new GLB is required to meet the reconstruction limits.
"""

import argparse
import csv
import json
import subprocess
import sys

import fcl
import numpy as np
import trimesh

from assembly import MODEL
from carrier import partition, solid


def load(scene, enforce):
    axis = scene.graph["arm"][0][:3, 3]
    bulk, tagged = partition(scene, enforce)
    parts = (bulk["arm"], tagged["carrierNose"],
             bulk["bridge"], tagged["bridgeEccentric"])
    for group in parts:
        for mesh in group:
            mesh.apply_translation(-axis)
    return parts


def witness(parts, face):
    # FCL reports triangle indices in the concatenated BVH.
    for mesh in parts:
        if face < len(mesh.faces):
            return mesh.metadata["feature"]
        face -= len(mesh.faces)
    raise AssertionError("Unknown witness triangle")


def sweep(parts, angles, enforce=True):
    arm, nose, bridge, post = parts
    # Historical --compare files can predate the tags. In that mode load()
    # keeps both full assemblies together and we report the original gap.
    name = "arm without nose vs bridge" if enforce else "arm vs bridge"
    pairs = [(name, arm, bridge + post, 0.005, 0.0109914)]
    if enforce:
        pairs.extend([
            ("nose vs other bridge", nose, bridge, 0.005, 0.3340001),
            ("nose vs eccentric", nose, post, 0, 0.00238197),
        ])
    checks = [(solid(a), solid(b)) for _, a, b, _, _ in pairs]
    minima = {}
    for x in angles:
        degrees = np.degrees(x)
        c, s = np.cos(x), np.sin(x)
        rotation = np.array([[c, -s, 0], [s, c, 0], [0.0, 0.0, 1.0]])
        gaps = []
        for (name, left, right, floor, _), (moving, stationary) in zip(pairs, checks):
            moving.setRotation(rotation)
            result = fcl.DistanceResult()
            d = fcl.distance(moving, stationary, fcl.DistanceRequest(), result)
            if enforce:
                assert d > floor, (name, degrees, d, floor)
            if name not in minima or d < minima[name][0]:
                minima[name] = (
                    d, degrees, witness(left, result.b1), witness(right, result.b2)
                )
            gaps.append(round(d, 8))
        row = ["swing", round(degrees, 7), "", "", min(gaps)]
        yield row + gaps if enforce else row
    for name, _, _, _, target in pairs:
        d, degrees, a, b = minima[name]
        print(f"{name}: {d:.8f} at {degrees:.7f} deg ({a} to {b})", file=sys.stderr)
        if enforce:
            assert abs(d - target) < 1e-5, (name, d, target)


def radii(mesh, z):
    segments = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])[:, :, :2]
    start = segments[:, 0]
    delta = segments[:, 1] - start
    u = np.clip(
        -(start * delta).sum(1) / np.maximum(1e-20, (delta * delta).sum(1)), 0, 1
    )
    low = np.linalg.norm(start + delta * u[:, None], axis=1)
    high = np.linalg.norm(segments, axis=2).max(axis=1)
    return low, high


def audit(file, enforce):
    parts = load(trimesh.load_scene(file, process=False), enforce)
    rest, nose, deck, post = parts
    arm = trimesh.util.concatenate(rest + nose)
    bridge = trimesh.util.concatenate(deck + post)
    # The shoulder fits inside the eye. The nearest bore chord and the
    # farthest point of the shoulder give a conservative gap at any angle.
    # Keep the cross section within the cylindrical length, clear of end bevels.
    for z in np.linspace(2.175, 2.357, 183):
        bore = radii(arm, z)[0].min()
        _, high = radii(bridge, z)
        outer = high[high < 0.9].max()
        yield [
            "section",
            round(z, 4),
            round(bore, 7),
            round(outer, 7),
            round(bore - outer, 7),
            *([""] * 3 if enforce else []),
        ]
        if enforce:
            assert 0.005 < bore - outer < 0.02, (z, bore, outer)
    angles = json.loads(
        subprocess.check_output(
            [
                "node",
                "--input-type=module",
                "-e",
                """
    import {yokeRotation} from './src/features/moonwatch/mechanism.ts';
    console.log(JSON.stringify(Array.from({length:401},(_,i)=>yokeRotation(i/400))));
    """,
            ]
        )
    )
    assert 0.019 < abs(angles[-1] - angles[0]) < 0.022
    yield from sweep(parts, np.linspace(angles[0], angles[-1], 401), enforce)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare")
    args = parser.parse_args()
    out = csv.writer(sys.stdout)
    columns = ["check", "height_or_degrees", "bore_min", "shoulder_max", "gap"]
    if not args.compare:
        columns.extend(["arm_without_nose", "nose_without_eccentric", "banking"])
    out.writerow(columns)
    out.writerows(audit(args.compare or MODEL, not args.compare))
