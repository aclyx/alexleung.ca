"""Measure visible stones and light paths in the detached bridge.

Run with --photos <pdfimages -j output folder, prefix img> for DTK 16/17.
--before accepts the previous raw GLB to report the same measurements.
This measures the exported geometry, ignoring reflections and refraction.
"""

import argparse
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image
from scipy.ndimage import map_coordinates

from bridge_views import camera, project
from chrono_bridge import MODEL, axis

# Manual picks in the 800 px frames, in runner/counter/transfer order.
PICKS = {
    16: [(605, 109), (416, 331), (449, 164)],
    17: [(107, 325), (396, 371), (264, 272)],
}


def radius(mask):
    # Fit each visible disc independently of the camera center residual.
    # Mean of its two projected half-widths, in original image pixels.
    y, x = np.nonzero(mask)
    return float(np.ptp(x) + np.ptp(y) + 2) / 4 if len(x) else 0


def photo(path, view):
    rgb = np.asarray(Image.open(path / f"img-{view + 15:03}.jpg"), float)
    assert rgb.shape == (450, 800, 3)
    for i, (x, y) in enumerate(PICKS[view]):
        y0, x0 = np.mgrid[-33:34, -33:34]
        r, g, b = [map_coordinates(c, [y0 + y, x0 + x], order=1) for c in rgb.transpose(2, 0, 1)]
        near = np.hypot(x0, y0) < (25 if i == 2 else 33)
        radii = [radius(near & (r - g > t) & (b - g > t)) for t in (8, 15, 25)]
        print(f"DTK {view} at {x},{y}, photo radii at 8/15/25", radii)


def render(scene, view):
    # Depth-test every projected triangle on the two local faces. A ruby
    # hidden by the bridge, or a solid plug behind a hole, must not count.
    z = np.full((450, 800), np.inf)
    stone = np.zeros_like(z, dtype=bool)
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != "works":
            continue
        transform, key = scene.graph[node]
        mesh = scene.geometry[key].copy().apply_transform(transform)
        xyz = mesh.vertices
        uv = project(view, xyz)
        depth = xyz @ camera(view)[0][2]
        ruby = mesh.visual.material.name == "ruby"
        for abc in mesh.faces:
            a, b, c = uv[abc]
            lo = np.maximum(np.ceil(np.minimum(np.minimum(a, b), c)), 0).astype(int)
            hi = np.minimum(np.maximum(np.maximum(a, b), c), [799, 449]).astype(int)
            if (hi < lo).any():
                continue
            u, v = b - a, c - a
            d = u[0] * v[1] - u[1] * v[0]
            if abs(d) < 1e-9:
                continue
            y, x = np.mgrid[lo[1]:hi[1]+1, lo[0]:hi[0]+1]
            dx, dy = x - a[0], y - a[1]
            i = (dx * v[1] - dy * v[0]) / d
            j = (u[0] * dy - u[1] * dx) / d
            h, k, l = depth[abc]
            q = h + i * (k - h) + j * (l - h)
            hit = (i >= 0) & (j >= 0) & (i + j <= 1) & (q < z[y, x])
            z[y[hit], x[hit]] = q[hit]
            stone[y[hit], x[hit]] = ruby
    return stone, np.isinf(z)


def measure(path, check):
    scene = trimesh.load_scene(path, process=False)
    for view in PICKS:
        stone, light = render(scene, view)
        for n, name in enumerate(("runner", "counter", "transfer")):
            x, y = project(view, [*axis(scene, name), 3.97 if view == 16 else 3.42])
            y0, x0 = np.indices(stone.shape)
            r = np.hypot(x0 - x, y0 - y)
            face = stone & (r < 34)
            size = radius(face)
            open_px = (light & (r < 12)).sum()
            print(f"{path.name}, DTK {view}, {name}, visible radius {size:.2f} px, "
                  f"stone {face.sum()} px, light {open_px} px")
            if check:
                nominal = 20 if n == 2 else 27
                assert abs(size - nominal) < 2
                assert 0.77 < face.sum() / (np.pi * nominal**2) < 1.1
                assert 4 <= open_px <= 65


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--photos", type=Path)
    parser.add_argument("--before", type=Path)
    args = parser.parse_args()
    if args.photos:
        for number in PICKS:
            photo(args.photos, number)
    if args.before:
        measure(args.before, False)
    measure(Path(MODEL), True)
