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

from assembly import MODEL, shape


def load(file):
    scene = trimesh.load_scene(file, process=False)
    axis = scene.graph["arm"][0][:3, 3]
    groups = {"arm": [], "bridge": []}
    for node in scene.graph.nodes_geometry:
        parent = scene.graph.transforms.parents[node]
        if parent in groups:
            transform, key = scene.graph[node]
            mesh = scene.geometry[key].copy().apply_transform(transform)
            groups[parent].append(mesh.apply_translation(-axis))
    return [trimesh.util.concatenate(items) for items in groups.values()]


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
    arm, bridge = load(file)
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
        ]
        if enforce:
            assert 0.005 < bore - outer < 0.02, (z, bore, outer)
    # Measure the complete carrier against the entire bridge, including
    # the slit ends, ledge, counterbore and neighboring jewel.
    moving, stationary = [
        fcl.CollisionObject(shape(m.vertices, m.faces)) for m in (arm, bridge)
    ]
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
    for x in np.linspace(angles[0], angles[-1], 401):
        c, s = np.cos(x), np.sin(x)
        moving.setRotation(np.array([[c, -s, 0], [s, c, 0], [0.0, 0.0, 1.0]]))
        d = fcl.distance(
            moving, stationary, fcl.DistanceRequest(), fcl.DistanceResult()
        )
        yield ["swing", round(np.degrees(x), 7), "", "", round(d, 7)]
        if enforce:
            assert d > 0.005, (x, d)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare")
    args = parser.parse_args()
    out = csv.writer(sys.stdout)
    out.writerow(["check", "height_or_degrees", "bore_min", "shoulder_max", "gap"])
    out.writerows(audit(args.compare or MODEL, not args.compare))
