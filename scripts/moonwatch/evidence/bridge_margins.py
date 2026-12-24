"""Compare the strongest light edge with the modeled cylindrical wall.
A registration omits each measured mark. A reflection, screw or chamfer
can dominate the edge, so the result is an apparent radius only.
"""

import csv
import sys
from pathlib import Path

import numpy as np
from bridge_bores import BORES
from bridge_photos import source
from bridge_service import camera, measured, project
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares


def edges(gray, cam, xy, r):
    theta = np.arange(96) * (2 * np.pi / 96)
    radii = np.linspace(0.35 * r, 1.75 * r, 113)
    unit = np.c_[np.cos(theta), np.sin(theta)]
    center = project(np.linalg.inv(cam), [xy])[0]
    pts = unit[:, None, :] * radii[None, :, None] + center
    px = project(cam, pts.reshape(-1, 2))
    values = map_coordinates(gray, [px[:, 1], px[:, 0]], order=1).reshape(pts.shape[:2])
    # Measure the strongest dark-to-light transition. Ignore rays with no clear transition.
    edge = values[:, 8:] - values[:, :-8]
    idx = edge.argmax(1)
    valid = edge.max(1) > 22
    if valid.sum() < 50:
        return [valid.sum(), None, None, None]
    points = pts[np.arange(96), idx + 4][valid]

    def err(p):
        return np.linalg.norm(points - p[:2], axis=1) - p[2]

    fit = least_squares(err, [*center, r], loss="soft_l1", f_scale=0.018)
    return (
        valid.sum(),
        round(fit.x[2], 3),
        round(np.linalg.norm(fit.x[:2] - center), 3),
        round(np.median(abs(fit.fun)), 3),
    )


def main():
    marks, roles = measured()
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        ["photo", "feature", "model_radius", "valid_rays", "edge_radius", "center_shift", "median_residual"]
    )
    for i in [28, 23, 25, 29]:
        gray = gaussian_filter(
            np.asarray(Image.open(source(Path(sys.argv[1]), i)).convert("L"), float),
            0.55,
        )
        for letter, (_, _, r) in zip("abcdefg", BORES, strict=True):
            name = "drill " + letter
            c, _ = camera(
                marks, {i: {k: v for k, v in roles[i].items() if k != name}}, i
            )
            w.writerow([i, name, r, *edges(gray, c, marks[i][name], r)])


if __name__ == "__main__":
    main()
