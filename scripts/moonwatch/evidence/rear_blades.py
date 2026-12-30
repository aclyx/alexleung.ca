"""Check both clamped rear leaves through upper and lower pusher strokes.

Pass the earlier GLB as --model to try bending its original cap triangles.
Use --rigid to rotate the free leaf as a whole, as in #457. Both controls
should fail. From the repository root, use assembly.py's dependencies and
Shapely 2.
"""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import shapely as sh
import trimesh
from assembly import MODEL
from chronograph_fit import axis, leaf
from yoke_leaf import REAR_LEAVES, leaf_shapes

EVENTS = """
import {initialClock, push, advance, pose} from "./src/features/moonwatch/mechanism.ts";
const clock = initialClock(), frames = [];
for(const ms of [0,17100,18100,59920,60650,61000]) {
  const reset = ms >= 60650;
  push(clock, reset ? "reset" : "toggle", ms);
  for(let i=0; i <= (reset ? 240 : 580); ++i) {
    advance(clock,ms + i);
    const {camJumper,hammerSpring} = pose(clock).rotation;
    frames.push({rotation:{camJumper,hammerSpring}});
  }
}
console.log(JSON.stringify(frames));
"""


def check(scene, name, poses, rigid):
    foot, bar, shoe = leaf(scene, name)
    origin = np.r_[axis(scene, name), 0]
    rest = bar.vertices - origin
    faces = bar.faces

    def det(points):
        triangles = points[faces, :2]
        return np.linalg.det(triangles[:, 1:] - triangles[:, :1])

    # Clip every cap triangle to the stationary foot. Displacement
    # interpolates linearly within each face, so its magnitude reaches
    # its maximum over the clipped triangle at a polygon vertex.
    welded = bar.copy()
    welded.merge_vertices(merge_tex=True, merge_norm=True)
    assert welded.is_volume, "Open strip or inconsistent rest winding"
    area = det(rest)
    caps = abs(area) > 1e-10
    deck = sh.polygons(foot.triangles[:, :, :2])
    clamp = sh.union_all(deck[sh.area(deck) > 1e-9])
    triangles = sh.polygons(bar.triangles[caps, :, :2])
    regions = sh.intersection(triangles, clamp)
    overlap = sh.area(regions)
    active = overlap > 1e-10
    xy, index = sh.get_coordinates(regions[active], return_index=True)
    xy -= origin[:2]
    lap = faces[caps][active][index]
    points = rest[lap, :2]
    homogeneous = np.concatenate((points, np.ones((*points.shape[:2], 1))), axis=2)
    weights = np.linalg.solve(
        homogeneous.transpose(0, 2, 1), np.c_[xy, np.ones(len(xy))][:, :, None]
    )
    assert len(xy) > 6 and overlap.sum() / 2 > 0.10
    edges = np.vstack([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])

    def length(points):
        return np.linalg.norm(points[edges[:, 0]] - points[edges[:, 1]], axis=1)

    initial = length(rest)
    assert min(initial) > 1e-5
    # The circular toe is separate in the GLB for rendering. Witness
    # its support at the edge of the strip by fitting the rigid motion
    # of the circle to both the toe and the adjoining material.
    tip = shoe.vertices - origin
    center = (tip[:, :2].min(0) + tip[:, :2].max(0)) / 2
    head = np.linalg.norm(rest[:, :2] - center, axis=1) < 0.14
    assert head.sum() >= 4
    reference = np.vstack([tip, rest[head]])
    design = np.c_[reference[:, :2] - center, np.ones(len(reference))]
    fit = np.linalg.pinv(design)
    bends = leaf_shapes(bar, origin, poses, driver=name)
    toes = leaf_shapes(shoe, origin, poses, driver=name)
    metrics = []
    for angle, xyz in bends.items():
        if rigid:
            xyz = rest
        c, s = np.cos(angle), np.sin(angle)
        rotated = xyz[:, :2] @ np.array([[c, s], [-s, c]])
        slip = np.linalg.norm((rotated[lap] * weights).sum(axis=1) - xy, axis=1)
        ratio = det(xyz)[caps] / area[caps]
        strain = np.abs(length(xyz) / initial - 1)
        moved = np.vstack([tip if rigid else toes[angle], xyz[head]])[:, :2]
        matrix = fit @ moved
        metrics.append(
            [
                max(slip),
                min(ratio),
                max(ratio),
                max(strain),
                np.max(np.abs(design @ matrix - moved)),
                np.max(np.abs(matrix[2] - center)),
                np.max(np.abs(matrix[:2].T @ matrix[:2] - np.eye(2))),
            ]
        )
    values = np.array(metrics)
    peaks = values.max(axis=0)
    print(
        name,
        len(bends),
        "angles, lap area",
        overlap.sum() / 2,
        "motion",
        peaks[0],
        "cap area ratios",
        values[:, 1].min(),
        peaks[2],
        "edge strain",
        peaks[3],
        "toe residuals",
        peaks[4:],
    )
    return peaks, values[:, 1].min()


def validate(result):
    peaks, smallest = result
    assert peaks[0] < 1e-6, "Blade slipped in the clamp"
    assert smallest > 0.95 and peaks[2] < 1.05, "Distorted cap"
    assert peaks[3] < 0.007 and peaks[4] < 2e-6
    assert peaks[5] < 1e-6 and peaks[6] < 2e-6


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=MODEL)
    parser.add_argument("--rigid", action="store_true")
    args = parser.parse_args()
    scene = trimesh.load_scene(args.model, process=False)
    poses = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", EVENTS])
    )
    print(len(poses), "poses")
    results = [check(scene, name, poses, args.rigid) for name in REAR_LEAVES]
    for result in results:
        validate(result)
