"""Joint fit of the hammer pad and spring from the exported GLB.

Use with chronograph_fit.py, which compares the loose spring outline and
checks the actual free span and working end against the complete hammer.
Camera controls and pose selection are described in HAMMER-PAD.md.
"""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import trimesh
from shapely import area, polygons, union_all
from shapely.geometry import Point
from chrono_bridge import MODEL, POSES, axis, solids
from chronograph_fit import center, leaf, sweep

LOOSE = np.array([[-28.524345, 6.981589], [6.981589, 28.524345]])
VIEWS = {
    7: (
        [
            [399, 281],
            [263, 370],
            [531, 198],
            [297, 118],
            [336, 191],
            [452, 451],
            [350, 64],
        ],
        [376, 35],
        -0.243124365,
    ),
    9: (
        [
            [400, 280],
            [285, 392],
            [513, 176],
            [269, 142],
            [319, 204],
            [487, 440],
            [310, 76],
        ],
        [319, 43],
        -0.007750307,
    ),
}


def turn(angle):
    c, s = np.cos(angle), np.sin(angle)
    return np.array([[c, s], [-s, c]])


def camera(scene, i):
    xy = np.array(
        [
            axis(scene, name)
            for name in (
                "runner",
                "fourth",
                "counter",
                "cam",
                "brake",
                "balance",
                "hammer",
            )
        ]
    )
    model = np.c_[xy, np.ones(len(xy))]
    return np.linalg.lstsq(model, VIEWS[i][0], rcond=None)[0]


def measure(scene, check):
    parts = list(solids(scene, "hammer"))
    plate = max(parts, key=lambda m: m.extents[0])
    (seat,) = [
        m for m in parts if np.allclose(m.bounds[:, 2], [3.36, 3.41], atol=2e-6, rtol=0)
    ]
    (mark,) = [
        m
        for m in parts
        if np.allclose(m.bounds[:, 2], [3.455, 3.505], atol=2e-6, rtol=0)
    ]
    p = axis(scene, "hammer")
    offset = center(mark) - p
    web = polygons(plate.triangles[:, :, :2])
    support = union_all(web[area(web) > 1e-9], grid_size=1e-5)
    margin = support.boundary.distance(Point(center(mark))) - max(seat.extents[:2]) / 2
    toe = center(leaf(scene, "hammerSpring")[2])
    span = np.linalg.norm(toe - axis(scene, "hammerSpring"))
    residuals = [np.linalg.norm(offset @ LOOSE + [435, 117] - [469, 87])]
    for i, (_, feature, angle) in VIEWS.items():
        impact = np.r_[p + offset @ turn(angle), 1] @ camera(scene, i)
        residuals.append(np.linalg.norm(impact - feature))
    print("Pad reach, metal margin, spring reach", np.linalg.norm(offset), margin, span)
    print("Pixel errors DTK 10, 7, 9", np.round(residuals, 3))
    if check:
        assert support.contains(Point(center(mark))) and margin > 0
        assert np.linalg.norm(center(mark) - center(seat)) < 1e-5
        assert abs(plate.bounds[1, 2] - seat.bounds[0, 2]) < 2e-6
        assert 1.52 < np.linalg.norm(offset) < 1.62
        assert 13.95 < span < 14.02
        assert residuals[0] < 3 and max(residuals[1:]) < 8
    return span


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", type=Path)
    args = parser.parse_args()
    scene = trimesh.load_scene(MODEL, process=False)
    if args.before:
        previous = measure(trimesh.load_scene(args.before, process=False), False)
    measure(scene, True)
    samples = json.loads(subprocess.check_output(["node", POSES, "--mounts"]))
    poses = [p for k in ("frames", "controls", "clutch") for p in samples[k].values()]
    name = "hammerSpring"
    meshes = leaf(scene, name)
    sweep(scene, name, meshes, poses)
    if args.before:
        root = axis(scene, name)
        pin = axis(scene, "hammer")
        (seat,) = [
            m
            for m in solids(scene, "hammer")
            if np.allclose(m.bounds[:, 2], [3.36, 3.41], atol=2e-6, rtol=0)
        ]
        reach = max(
            np.linalg.norm(
                pin + (center(seat) - pin) @ turn(v["rotation"]["hammer"]) - root
            )
            for v in poses
        )
        # The former toe cannot reach the new pad even with unrestricted rotation.
        assert (
            previous - reach
            > max(seat.extents) / 2 + max(meshes[2].extents) / 2 + 0.006
        )
