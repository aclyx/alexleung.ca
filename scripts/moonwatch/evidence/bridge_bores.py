"""Check the visible aperture of each of seven bores in the actual GLB.
A mark on a fitting can be above the through hole. Report that separately.
For each bore exclude its own measurement from the plane fit.
"""

import csv
import sys

import numpy as np
import trimesh as t
from bridge_service import camera, measured, project


def bridge_triangles():
    scene = t.load_scene("public/assets/moonwatch/movement.glb", process=False)
    tris = []
    for key in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[key] in ("bridge", "centerBridge"):
            mat, k = scene.graph[key]
            tris.append(scene.geometry[k].copy().apply_transform(mat).triangles)
    return np.vstack(tris)


def det(a, b):
    return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]


def top(tri, q):
    origin = tri[:, 0]
    u = tri[:, 1] - origin
    v = tri[:, 2] - origin
    w = q - origin[:, :2]
    area = det(u, v)
    usable = area != 0
    x = np.divide(det(w, v), area, out=np.zeros_like(area), where=usable)
    y = np.divide(det(u, w), area, out=np.zeros_like(area), where=usable)
    hit = usable & (x >= -1e-7) & (y >= -1e-7) & (x + y <= 1 + 1e-7)
    if not hit.any():
        return -1
    return round(np.max(origin[hit, 2] + x[hit] * u[hit, 2] + y[hit] * v[hit, 2]), 4)


BORES = [
    (8.25, -8.25, 0.41),
    (7.94, -9.64, 0.27),
    (8.34, -6.66, 0.295),
    (-7.73, -1.17, 0.27),
    (-8.79, 0.036, 0.338),
    (-7.78, 1.196, 0.279),
    (-3.596, -3.145, 0.37),
]


def report():
    tri = bridge_triangles()
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "source",
            "feature",
            "controls",
            "x",
            "y",
            "radius",
            "wall_samples",
            "dx",
            "dy",
            "error_model",
            "error_px",
            "inside_radius",
            "bridge_z_at_pick",
        ]
    )
    pts = tri.reshape(-1, 3)[:, :2]
    marks, roles = measured()
    for letter, (x, y, r) in zip("abcdefg", BORES, strict=True):
        name = "drill " + letter
        # Use only centers and sizes whose full circular boundary is in the export.
        rad = pts - [x, y]
        edge = rad[np.abs(np.linalg.norm(rad, axis=1) - r) < 0.00001]
        angles = np.unique(
            np.round(np.arctan2(edge[:, 1], edge[:, 0]) * 40 / np.pi).astype(int) % 80
        )
        assert len(angles) == 80, (name, len(angles))
        for i, m in marks.items():
            if name not in m:
                continue
            subset = {k: v for k, v in roles[i].items() if k != name}
            c, _ = camera(marks, {i: subset}, i)
            q = project(np.linalg.inv(c), [m[name]])[0]
            delta = q - [x, y]
            d = np.linalg.norm(delta)
            gap = np.linalg.norm(project(c, [[x, y]])[0] - m[name])
            depth = top(tri, q)
            w.writerow(
                [
                    i,
                    name,
                    sum(v == "control" for v in subset.values()),
                    x,
                    y,
                    r,
                    len(angles),
                    *delta.round(4),
                    round(d, 4),
                    round(gap, 3),
                    int(d < r),
                    "" if depth < 0 else depth,
                ]
            )


if __name__ == "__main__":
    report()
