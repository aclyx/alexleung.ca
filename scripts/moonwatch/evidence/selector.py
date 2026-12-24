"""Check the square drive over the complete crown stroke on the exported GLB.

Use the outer flat corners, excluding the end bevels. The axial and radial
checks are independent of the mesh surface distance test in assembly.py.
"""

import csv
import json
import subprocess
import sys

import numpy as np
import trimesh

from assembly import MODEL, POSES


def local_points(scene, part):
    values = []
    center = scene.graph[part][0][:3, 3]
    for k in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[k] == part:
            transform, ident = scene.graph[k]
            values.append(
                trimesh.transform_points(scene.geometry[ident].vertices, transform)
            )
    return np.vstack(values) - center


def corners(mesh, start, end):
    # Locate the bevel shoulders in the sliding sleeve and on the shaft.
    section = mesh[(mesh[:, 0] > start) & (mesh[:, 0] < end)]
    radial = np.abs(section[:, 1:])
    flat = section[
        (np.abs(radial[:, 0] - radial[:, 1]) < 1e-6)
        & (radial[:, 0] > 0.2)
        & (radial[:, 0] < 0.24)
    ]
    land = np.unique(np.round(flat[:, 0], 5))
    assert len(land) == 4, land
    points = flat[np.isin(np.round(flat[:, 0], 5), land[1:3])]
    for x in land[1:3]:
        ring = points[np.round(points[:, 0], 5) == x, 1:]
        assert len(np.unique(np.sign(ring), axis=0)) == 4
    half = np.abs(points[:, 1:])
    assert np.ptp(half) < 1e-6
    return land[1:3], np.mean(half)


def run():
    scene = trimesh.load_scene(MODEL, process=False)
    stem, male = corners(local_points(scene, "stem"), 11, 15)
    socket, female = corners(local_points(scene, "slidingPinion"), -1, 1)
    # The flats clear in phase. At 45 degrees the corners cannot slip past.
    assert 0 < female - male < 0.01 and male * np.sqrt(2) > female
    controls = json.loads(subprocess.check_output(["node", POSES]))["controls"]
    writer = csv.writer(sys.stdout)
    writer.writerow(["pose", "shaft_left", "shaft_right", "socket_left",
                     "socket_right", "overlap", "flat_gap", "corner_interference_at_45deg"])
    overlaps = []
    for label, sample in controls.items():
        axial = sample["axial"]
        assert axial["stem"] == axial["slidingPinion"] == axial["crown"]
        a, b = stem + sample["translation"]["stem"][0]
        c, d = socket + sample["translation"]["slidingPinion"][0]
        length = min(b, d) - max(a, c)
        assert length > 0.42 and a < c, (label, length)
        overlaps.append(length)
        writer.writerow([label, *np.round([a, b, c, d, length, female - male,
                                           male * np.sqrt(2) - female], 7)])
    assert len(overlaps) == 360 and max(overlaps) > 0.76


if __name__ == "__main__":
    run()
