"""Measure which parts cross three circular tracks on the exported balance rim.

Run at the repository root. The +Z direction points toward the caseback.
An assembled ray can cross several layers. Record all of them.
"""

import csv
import json
import subprocess
import sys

import numpy as np
import trimesh
from assembly import MODEL, POSES

GROUPS = (
    "balance",
    "center",
    "runner",
    "drive",
    "intermediate",
    "fourth",
    "third",
    "escape",
    "bridge",
    "works",
    "balanceCock",
    "centerBridge",
    "escapeBridge",
    "intermediateBridge",
)


def sample(tri, points):
    low = np.full(len(points), np.inf)
    high = -low.copy()
    a, b, c = tri.transpose(1, 0, 2)
    u, v = b - a, c - a
    det = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]
    # Sort by x so the test visits only the rays in each triangle's bounds.
    order = np.argsort(points[:, 0])
    xs = points[order, 0]
    left = xs.searchsorted(tri[:, :, 0].min(axis=1))
    right = xs.searchsorted(tri[:, :, 0].max(axis=1), side="right")
    for i in np.flatnonzero((right > left) & (abs(det) > 1e-12)):
        ids = order[left[i] : right[i]]
        x, y = (points[ids] - a[i, :2]).T
        s = (x * v[i, 1] - y * v[i, 0]) / det[i]
        t = (u[i, 0] * y - u[i, 1] * x) / det[i]
        take = (s >= 0) & (t >= 0) & (s + t <= 1)
        inds = ids[take]
        z = a[i, 2] + s[take] * u[i, 2] + t[take] * v[i, 2]
        low[inds] = np.minimum(low[inds], z)
        high[inds] = np.maximum(high[inds], z)
    return low, high


def main():
    scene = trimesh.load_scene(MODEL, process=False)
    ready = json.loads(subprocess.check_output(["node", POSES]))["frames"]["ready"]
    pivot = scene.graph["balance"][0][:2, 3]
    # Clockwise from twelve o'clock on the registered rear camera.
    theta = np.deg2rad(np.tile(np.arange(360), 3)) + np.arctan2(3, 191)
    radii = np.repeat([5.32, 5.40, 5.48], 360)
    points = pivot + radii[:, None] * np.column_stack([-np.sin(theta), -np.cos(theta)])
    out = csv.writer(sys.stdout)
    out.writerow(
        ["group", "rays", "above", "below", "straddling", "min_gap", "degrees_at_r5.40"]
    )
    for group in GROUPS:
        rot = trimesh.transformations.rotation_matrix(
            ready["rotation"].get(group, 0), [0, 0, 1], scene.graph[group][0][:3, 3]
        )
        triangles = []
        for n in scene.graph.nodes_geometry:
            if scene.graph.transforms.parents[n] != group:
                continue
            mat, g = scene.graph[n]
            triangles.extend(
                scene.geometry[g].copy().apply_transform(rot @ mat).triangles
            )
        low, high = sample(np.array(triangles), points)
        hit = np.isfinite(low)
        if group == "balance":
            assert hit.all(), hit.sum()
            bottom, top = low, high
            continue
        above = hit & (low > top)
        below = hit & (high < bottom)
        other = hit & ~(above | below)
        gap = np.r_[low[above] - top[above], bottom[below] - high[below]]
        out.writerow(
            [
                group,
                sum(hit),
                sum(above),
                sum(below),
                sum(other),
                round(gap.min(), 5) if len(gap) else "",
                " ".join(map(str, np.flatnonzero(hit[360:720]))),
            ]
        )
        if group in ("center", "runner", "works", "balanceCock"):
            assert hit.any() and np.all(above == hit), group
        if group == "intermediate":
            assert hit.any() and np.all(below == hit), group


if __name__ == "__main__":
    main()
