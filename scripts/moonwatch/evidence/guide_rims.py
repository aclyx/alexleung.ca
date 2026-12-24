"""Measure the paired yoke guide faces in two registered service photographs."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.optimize import least_squares


def measure(im, cx, cy, start, end, offset):
    a = np.arange(0, 360, 2) * np.pi / 180
    r = np.arange(start, end, 0.125)
    x = np.cos(a)[:, None]
    y = np.sin(a)[:, None]
    vals = map_coordinates(im, [cy + y * r + offset, cx + x * r - offset], order=1)
    grad = -gaussian_filter1d(vals, 5, axis=1, order=1) * 8
    j = grad.argmax(axis=1)
    use = (grad.max(axis=1) > 14) & (j > 0) & (j < len(r) - 1)
    points = np.stack((cx + x[:, 0] * r[j] - offset, cy + y[:, 0] * r[j] + offset), 1)

    def residual(z):
        u, v = points.T - z[:2, None]
        return (
            np.sqrt(
                (u / z[2]) ** 2 + (v / z[3]) ** 2 + 2 * z[4] * u * v / (z[2] * z[3])
            )
            - 1
        ) * 30

    p = least_squares(
        lambda z: residual(z)[use],
        [cx, cy, 31, 28, 0],
        loss="soft_l1",
        f_scale=0.6,
        bounds=([cx - 4, cy - 4, 26, 24, -0.25], [cx + 4, cy + 4, 36, 34, 0.25]),
    ).x
    good = (np.abs(residual(p)) < 1.5) & use
    return list(p[:4]) + [np.sum(good)]


photos = Path(sys.argv[1])
manifest = json.loads(Path(sys.argv[2]).read_text())
print(
    "frame,min_px,max_px,seed_delta,outer_x,outer_y,outer_rx,outer_ry,outer_inliers,inner_x,inner_y,inner_rx,inner_ry,inner_inliers,ratio_x,ratio_y"
)
for frame, outer, inner in [(11, (796, 166), (616, 169)), (12, (820, 191), (641, 174))]:
    f = photos / f"{frame}.jpg"
    assert hashlib.sha256(f.read_bytes()).hexdigest() == manifest[str(frame)]["sha256"]
    im = np.array(Image.open(f).convert("L"), float)
    for start, end in [(24, 36), (26, 35), (25, 37)]:
        for offset in (0, -1, 1):
            u, v = (measure(im, *c, start, end, offset) for c in (outer, inner))
            print(
                frame,
                start,
                end,
                offset,
                *np.round(u + v, 2),
                round(v[2] / u[2], 4),
                round(v[3] / u[3], 4),
                sep=",",
            )
            assert min(u[-1], v[-1]) >= 90, "Need at least half the rays on each rim"
            assert all(0.94 < v[j] / u[j] < 1.06 for j in (2, 3)), "Check head widths"
