"""Measure approximate seat openings on two DTK photographs and a separate 3861 service.

No image files are required for the manual caliper replay. Optional arguments
are paths to DTK 14.jpg, 18.jpg and the 898 by 505 Bilibili player image at 340 s.
"""

import csv
import sys

import numpy as np

# Each row gives screen centre, scanline and observed dark left / right walls.
# Nominal projected model centres refer to the bridge, x right and y up.
axes = ("cam", "brake", "outer", "inner", "reset")
xy = np.array(
    [
        [-0.297, -8.667],
        [0.162, -4.86],
        [-11.394, -1.08],
        [-6.777, -4.347],
        [-5.724, -7.965],
    ]
)
model = [0.430, 0.358, 0.329, 0.294, 0.322]
views = {
    "DTK14": [
        (402, 152, 391, 412),
        (453, 250, 442, 463),
        (815, 176, 804, 825),
        (636, 168, 624, 645),
        (555, 86, 545, 566),
    ],
    "DTK18": [
        (375, 171, 365, 386),
        (439, 260, 429, 449),
        (785, 147, 774, 793),
        (606, 156, 598, 615),
        (517, 88, 507, 528),
    ],
    "Bili340": [
        (65, 151, 46, 81),
        (124, 275, 111, 139),
        (563, 225, 550, 576),
        (351, 195, 337, 366),
        (263, 85, 250, 278),
    ],
}
writer = csv.writer(sys.stdout, lineterminator="\n")
writer.writerow(
    ["source", "axis", "x", "y", "left", "right", "span_px", "scale_px_per_unit", "apparent_radius", "model_radius", "diameter_residual_px"]
)
for j, (key, pts) in enumerate(views.items()):
    points = np.array(pts)
    # Local orthographic approximation from all five centres. This tests
    # relative opening widths only. It cannot independently locate each axis.
    m = np.linalg.lstsq(
        np.column_stack([xy, np.ones(len(xy))]), points[:, :2], rcond=None
    )[0][:2]
    scale = 1 / np.linalg.norm(np.linalg.inv(m)[0])
    if len(sys.argv) == 4:
        from PIL import Image

        im = np.array(Image.open(sys.argv[j + 1]).convert("L"), float)
        assert im.shape == ((505, 898) if key == "Bili340" else (864, 1080))
    for (x, y, a, b), k, r in zip(pts, axes, model, strict=True):
        if len(sys.argv) == 4:
            profile = im[y - 1 : y + 2].mean(axis=0)
            # The bright bevel may be asymmetric. Confirm that the dark centre
            # has at least one lighter pixel within 5 pixels beyond each wall.
            middle = profile[x - 3 : x + 4].mean()
            assert (
                min(profile[a - 5 : a + 1].max(), profile[b : b + 6].max())
                > middle + 20
            ), (key, k)
        writer.writerow(
            [
                key,
                k,
                x,
                y,
                a,
                b,
                b - a,
                round(scale, 3),
                round((b - a) / (2 * scale), 3),
                r,
                round(2 * r * scale - (b - a), 2),
            ]
        )
