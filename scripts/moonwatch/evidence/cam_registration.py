"""Measure projected landmarks in DTK 18 in a frame local to each cam."""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

file = Path(sys.argv[1])
manifest = json.loads(Path(__file__).with_name("verified-sources.json").read_text())
assert hashlib.sha256(file.read_bytes()).hexdigest() == manifest["18"]["sha256"]
rgb = np.array(Image.open(file).convert("RGB"), dtype=float)
scale = np.hypot(707 - 551, 237 - 361) / 6.777
out = csv.writer(sys.stdout)
out.writerow(
    ["cam", "cutoff", "first_x", "last_x", "px_per_unit", "slope_deg", "residual_px", "seat", "flat_span", "eye_u", "eye_v", "port_deg"]
)
for name, axis, eye, x0, x1, y0 in [
    ("seconds", (551, 361), (559, 395), 537, 565, 337),
    ("minutes", (707, 237), (732, 259), 687, 733, 198),
]:
    x = np.arange(x0, x1 + 1)
    red, _, blue = rgb[y0 : y0 + 40, x0 : x1 + 1].transpose(2, 0, 1)
    for threshold in (18, 30, 42):
        mask = (red - blue < threshold) & (red > 83)
        assert mask.any(axis=0).all()
        y = np.argmax(mask, axis=0) + y0
        slope, intercept = np.polyfit(x, y, 1)
        angle = np.arctan(-slope)
        u, v = np.sin(angle), np.cos(angle)
        frame = np.array([[u, -v], [v, u]])
        offset = frame @ (np.subtract(eye, axis) * [1, -1]) / scale
        projection = (slope * axis[0] + intercept - axis[1]) * (-v) / scale
        port = frame @ (np.subtract((595, 331), axis) * [1, -1])
        out.writerow(
            [
                name,
                threshold,
                x0,
                x1,
                *np.round(
                    [
                        scale,
                        np.degrees(angle),
                        np.std(y - slope * x),
                        projection,
                        (x1 - x0) / v / scale,
                        *offset,
                    ],
                    4,
                ),
                round(float(np.degrees(np.arctan2(port[1], port[0]))), 3)
                if name == "seconds"
                else "",
            ]
        )
