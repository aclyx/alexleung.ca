import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

src = Path(sys.argv[1])
ref = json.loads(Path(sys.argv[2]).read_text())
print("frame,threshold,pixels_per_unit,r05_px,r50_px,r95_px,shank_radius,tip_distance")
for i, sh, tip, center, fourth in [
    (31, [870, 134], [941, 75], [546, 382], [376, 527]),
    (34, [884, 153], [961, 93], [548, 403], [379, 538]),
    (36, [930, 191], [1023, 138], [541, 402], [357, 512]),
]:
    f = src / f"{i}.jpg"
    assert hashlib.sha256(f.read_bytes()).hexdigest() == ref[str(i)]["sha256"]
    im = np.asarray(Image.open(f).convert("L"), float)
    a, b = np.array(sh), np.array(tip)
    u = (b - a) / np.linalg.norm(b - a)
    v = np.array([-u[1], u[0]])
    scale = np.linalg.norm(np.subtract(fourth, center)) / 6.777
    for threshold in (165, 182, 200):
        pairs = []
        for t in np.arange(0.21, 0.841, 0.01):
            c = (1 - t) * a + t * b
            s = np.arange(-24, 24.01, 0.1)
            uv = c + s[:, None] * v
            z = map_coordinates(im, uv.T[::-1], order=1)
            inside = s[z < threshold]
            pairs.append([inside.min(), inside.max()])
        radii = np.diff(pairs, axis=1).ravel() / 2
        print(
            i,
            threshold,
            round(scale, 3),
            *np.round(np.quantile(radii, [0.05, 0.5, 0.95]), 3),
            round(np.median(radii) / scale, 4),
            round(np.linalg.norm(b - center) / scale, 3),
            sep=",",
        )
