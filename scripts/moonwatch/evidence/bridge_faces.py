"""Register service images 23, 28, 29 and check the actual holes in the train bridge.

Pass the directory of verified stills and optionally a GLB. Pixel measurements are
manual picks on three views of one bridge. The 24 rays measure the narrowest
visible contour through every bridge layer, excluding the removable head.
"""

import csv
import sys

import numpy as np
import trimesh
from assembly import MODEL
from balance_layers import sample
from barrel_edge import read
from bridge_service import AXES, homography, measured, project

# Each row lists the marks on the mounted plate, the bare plate and the
# detached bridge, then the approximate search point on the finished model.
MARKS = {
    "click post": ((153, 294), (178, 283), (248, 196), (6.65, -10.13)),
    "outer": ((132, 503), (144, 489), (200, 358), (11.57, -5.43)),
    "lower": ((154, 530), (166, 516), (217, 381), (11.759, -4.355)),
    "inner": ((190, 528), (199, 515), (247, 382), (10.925, -3.705)),
    "crown wheel": ((787, 190), (816, 202), (760, 170), (-10.561, 0.723)),
    "recorder": ((683, 250), (707, 258), (676, 206), (-6.777, 0)),
    "ledge screw": ((124, 450), (142, 437), (202, 319), (10.62, -6.76)),
    "outer screw": ((927, 336), (949, 354), (867, 289), (-10.37, 7.318)),
}


def deck(scene):
    faces = []
    for node in scene.graph.nodes_geometry:
        group = scene.graph.transforms.parents[node]
        if group not in ("bridge", "centerBridge"):
            continue
        tag = scene.graph.transforms.edge_data[group, node]["metadata"]
        if tag.get("contact") in ("outerBridgeFastener", "bridgeRecess", "trainScrew"):
            continue
        transform, key = scene.graph[node]
        faces.append(scene.geometry[key].copy().apply_transform(transform).triangles)
    return np.concatenate(faces)


def aperture(tri, seed):
    a = np.arange(24) * np.pi / 12
    unit = np.column_stack([np.cos(a), np.sin(a)])
    radii = np.arange(0, 1.001, 0.005)
    pts = seed + unit[:, None, :] * radii[None, :, None]
    near = (tri[:, :, :2].min(1) <= np.add(seed, 1)) & (
        tri[:, :, :2].max(1) >= np.subtract(seed, 1)
    )
    low, _ = sample(tri[near.all(1)], pts.reshape(-1, 2))
    occupied = np.isfinite(low.reshape(24, -1))
    valid = occupied.any(1) & ~occupied[:, 0]
    if not valid.all():
        return None, int(valid.sum())
    r = radii[occupied.argmax(1)] - 0.0025
    edge = seed + unit * r[:, None]
    m = np.column_stack((2 * edge, np.ones(len(edge))))
    x, y, c = np.linalg.lstsq(m, (edge**2).sum(1), rcond=None)[0]
    return (x, y, np.sqrt(c + x * x + y * y)), 24


def audit(folder, model):
    scene = trimesh.load_scene(model, process=False)
    tri = deck(scene)
    picks, _ = measured()
    # Keep the earlier working plane to reproduce train-bridge.csv. Its
    # nominal third axis is a registration input, not the export position.
    frame = np.linalg.lstsq(
        np.c_[list(AXES.values()), np.ones(5)],
        np.c_[[picks[28][n] for n in AXES], np.ones(5)],
        rcond=None,
    )[0]
    axes = [*AXES, "left screw", "right screw", "side screw"]

    def controls(i):
        return [picks[i][n] for n in axes]

    w = csv.writer(sys.stdout)
    w.writerow(
        [
            "source",
            "opening",
            "observed_x",
            "observed_y",
            "model_x",
            "model_y",
            "radius",
            "bounded_rays",
            "gap_px",
        ]
    )
    results = {n: aperture(tri, v[-1]) for n, v in MARKS.items()}
    for j, i in enumerate([23, 28, 29]):
        read(i, folder)
        cam = frame @ homography(controls(28), controls(i))
        for name, marks in MARKS.items():
            shape, n = results[name]
            if shape is None:
                w.writerow([i, name, *marks[j], "", "", "", n, ""])
                continue
            gap = np.linalg.norm(project(cam, [shape[:2]])[0] - marks[j])
            w.writerow([i, name, *marks[j], *np.round(shape, 4), n, round(gap, 3)])


if __name__ == "__main__":
    audit(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else MODEL)
