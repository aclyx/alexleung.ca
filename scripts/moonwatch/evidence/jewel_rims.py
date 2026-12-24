"""Measure apparent through openings and colored rims in DTK 16, 17, 29 and 30.

Use the numbered originals. Comparing both faces tests sensitivity to camera,
bevel, reflection and lighting. The opening can include the far-side wall.
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

source = Path(sys.argv[1])
index = json.loads(Path(__file__).with_name("verified-sources.json").read_text())
# Center and counter distance for the two dismounted chronograph bridge
# views. On the train bridge use the center and transfer separation.
photos = {
    16: [
        ("runner", 561, 446, 38),
        ("counter", 817, 149, 36),
        ("transfer", 606, 223, 28),
    ],
    17: [
        ("runner", 535, 501, 38),
        ("counter", 145, 439, 36),
        ("transfer", 357, 367, 27),
    ],
    29: [("center", 544, 296, 21), ("transfer", 642, 284, 13), ("arbor", 506, 149, 18)],
    30: [("center", 498, 299, 24), ("transfer", 447, 367, 12), ("arbor", 381, 204, 16)],
}
out = csv.writer(sys.stdout)
out.writerow(
    [
        "photo",
        "seat",
        "x",
        "y",
        "scale",
        "outer_px",
        "bore_lo_px",
        "bore_px",
        "bore_hi_px",
        "outer_model",
        "bore_model",
        "rim_fraction",
    ]
)
for key, seats in photos.items():
    f = source / f"{key}.jpg"
    assert hashlib.sha256(f.read_bytes()).hexdigest() == index[str(key)]["sha256"]
    rgb = np.asarray(Image.open(f).convert("RGB"), dtype=float)
    scale = np.linalg.norm(np.subtract(seats[0][1:3], seats[1][1:3])) / (
        6.777 if key < 29 else np.hypot(3.468, 1.882)
    )
    for name, x, y, r in seats:
        angle = np.arange(360) * np.pi / 180
        radius = np.arange(0, 1.3 * r, 0.1)[:, None]
        grid = [y + radius * np.sin(angle), x + radius * np.cos(angle)]
        red, green, blue = [
            map_coordinates(channel, grid, order=1)
            for channel in rgb.transpose(2, 0, 1)
        ]
        intensity = np.minimum(np.minimum(red, green), blue)

        def hole(threshold, intensity=intensity):
            inside = intensity > threshold
            return (
                np.median(np.argmax(~inside, axis=0)) * 0.1
                if inside[0].any()
                else np.nan
            )

        # A light neutral background is a necessary condition for a hole
        # measurement. A dark blind center yields no estimate.
        inner = [hole(k) for k in (180, 150, 120)]
        if not all(np.isfinite(v) and v >= 2 for v in inner):
            inner = [np.nan] * 3
        slope = np.gradient((green + red + blue) / 3, axis=0)
        high = np.where((radius > 0.71 * r) & (radius < 1.25 * r), slope, -np.inf)
        edges = np.argmax(high, axis=0)
        strong = high[edges, np.arange(len(angle))] > 1.1
        outer = np.median(edges[strong]) * 0.1 if strong.mean() > 0.6 else np.nan
        out.writerow(
            [
                key,
                name,
                x,
                y,
                *[
                    round(float(z), 4) if np.isfinite(z) else ""
                    for z in (
                        scale,
                        outer,
                        *inner,
                        outer / scale,
                        inner[1] / scale,
                        strong.mean(),
                    )
                ],
            ]
        )
