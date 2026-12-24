"""Measure the exposed end of the lower pusher on the dial side.

python3 lower_width.py /path/to/dtk /path/to/verified-sources.json
Supply original 0.jpg, 4.jpg, 6.jpg from one DTK 3861 service.
Widths are envelopes across the local shank direction. A single tilted view
does not establish an exact diameter, length or shape under the plate.
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

files = Path(sys.argv[1])
refs = json.loads(Path(sys.argv[2]).read_text())
out = csv.writer(sys.stdout)
out.writerow(
    [
        "photo",
        "threshold",
        "tilt_delta_deg",
        "px_per_unit",
        "width05_px",
        "width50_px",
        "width95_px",
        "diameter",
    ]
)
for key, c, u, origin, register in [
    (0, [844, 746], [0.67, 0.74], [529, 400], [341, 323]),
    (4, [819, 765], [0.61, 0.79], [541, 405], [366, 315]),
    (6, [808, 761], [0.615, 0.788], [542, 411], [364, 312]),
]:
    f = files / (str(key) + ".jpg")
    assert hashlib.sha256(f.read_bytes()).hexdigest() == refs[str(key)]["sha256"]
    img = np.asarray(Image.open(f).convert("L"), float)
    scale = np.linalg.norm(np.subtract(origin, register)) / 6.777
    for delta in (-3, 0, 3):
        a = np.arctan2(u[1], u[0]) + np.deg2rad(delta)
        along = np.array([np.cos(a), np.sin(a)])
        across = np.array([-along[1], along[0]])
        for threshold in (157, 185, 214):
            widths = []
            for t in np.arange(-6, 6.01, 0.5):
                radial = np.arange(-42, 42, 0.25)
                line = c + t * along + np.outer(radial, across)
                gray = map_coordinates(img, line.T[::-1], order=1)
                occupied = radial[gray < threshold]
                assert occupied.min() > -41 and occupied.max() < 41
                widths.append(np.ptp(occupied))
            lo, med, hi = np.quantile(widths, [0.05, 0.5, 0.95])
            out.writerow(
                [key, threshold, delta, *np.round([scale, lo, med, hi, med / scale], 5)]
            )
