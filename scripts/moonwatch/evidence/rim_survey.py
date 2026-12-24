"""Check closed tooth silhouettes in the original DTK 3861 teardown photographs.
Usage: python rim_survey.py DIRECTORY_WITH_NUMBERED_JPEGS bands.csv > rims.csv
Coordinates are pixels in 1080-wide photographs. No expected tooth count
enters the fit. A second face, where available, is the same physical part.
"""

import csv
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter1d, label
from scipy.signal import find_peaks

# Photo, part, approximate center, half spans, rotation
regions = [
    (5, "hour wheel", 695, 292, 250, 233, 0),
    (19, "transfer", 769, 499, 92, 84, 0),
    (26, "drive front", 261, 307, 224, 209, 0),
    (26, "drive back", 803, 302, 234, 215, 0),
    (27, "intermediate", 516, 244, 216, 204, -36),
    (32, "barrel", 807, 317, 235, 218, 14),
    (33, "ratchet", 250, 277, 196, 190, 0),
    (40, "hour recorder", 166, 332, 118, 112, 0),
    (43, "motion large", 189, 293, 167, 152, 0),
    (43, "idler A", 428, 455, 70, 68, 0),
    (43, "idler B", 742, 514, 69, 67, 0),
    (44, "winding pinion", 714, 259, 79, 72, 0),
    (18, "minute counter", 706, 249, 79, 73, 0),
]
index = json.loads(
    (
        Path(__file__).resolve().parent / "verified-sources.json"
    ).read_text()
)
out = csv.writer(sys.stdout)
out.writerow(
    [
        "photo",
        "rim",
        "cutoff_180",
        "cutoff_200",
        "cutoff_220",
        "looser",
        "stricter",
        "pitch_cv",
    ]
)
for photo, part, x, y, rx, ry, degrees in regions:
    f = Path(sys.argv[1]) / f"{photo}.jpg"
    assert hashlib.sha256(f.read_bytes()).hexdigest() == index[str(photo)]["sha256"]
    img = np.array(Image.open(f).convert("L"), float)
    n = 2160
    a = np.arange(n) * 2 * np.pi / n
    c, s = np.cos(np.deg2rad(degrees)), np.sin(np.deg2rad(degrees))
    u = rx * np.cos(a)
    v = ry * np.sin(a)
    r = np.linspace(0.64, 1.09, 210)[:, None]
    pixels = map_coordinates(
        img, [y + r * (s * u + c * v), x + r * (c * u - s * v)], order=1
    )
    counts = []
    for threshold, prom in [
        (180, 0.006),
        (200, 0.006),
        (220, 0.006),
        (200, 0.004),
        (200, 0.008),
    ]:
        # Isolated marks outside the rim can produce a false peak.
        # Use only the largest contiguous foreground component.
        regions_in_band,_ = label(pixels < threshold)
        main = np.argmax(np.bincount(regions_in_band.ravel())[1:])+1
        boundary = np.max((regions_in_band == main) * r, axis=0)
        edges = gaussian_filter1d(boundary, 1.65, mode="wrap")
        edges -= gaussian_filter1d(edges, 56, mode="wrap")
        peaks = find_peaks(np.tile(edges, 3), prominence=prom, distance=10)[0]
        peaks = peaks[(peaks >= n) & (peaks < 2 * n)]
        counts.append(len(peaks))
        if threshold == 200 and prom == 0.006:
            pitch = np.diff(np.r_[peaks, peaks[0] + n])
            cv = np.std(pitch) / np.mean(pitch)
    out.writerow([photo, part, *counts, round(cv, 3)])
# Second measurement, applicable to dark or partially covered rings.
# Search angular contrast across several neighboring radii. A peak is a
# candidate periodicity. Off-axis projections smear repetitive detail.
out = csv.writer(open(sys.argv[2], "w", newline=""))
out.writerow(
    [
        "photo",
        "part",
        "peak",
        "alternate",
        "plus_x",
        "minus_x",
        "plus_y",
        "minus_y",
        "outer",
        "inner",
    ]
)
for photo, part, x, y, rx, ry, degrees in regions + [
    (30, "winding wheel", 330, 369, 84, 83, 0),
    (43, "motion pinion", 189, 276, 47, 42, 0),
    (44, "clutch face", 714, 256, 53, 48, 0),
    (27, "escape pinion", 441, 571, 42, 37, 0),
    (27, "intermediate pinion", 501, 225, 58, 51, -33),
    (32, "hour driver", 294, 268, 45, 41, 0),
    (20, "coupling", 682, 295, 129, 111, 4),
]:
    f = Path(sys.argv[1]) / f"{photo}.jpg"
    assert hashlib.sha256(f.read_bytes()).hexdigest() == index[str(photo)]["sha256"]
    img = np.array(Image.open(f).convert("L"), float)
    n = 1080
    a = np.arange(n) * 2 * np.pi / n
    c, s = np.cos(np.deg2rad(degrees)), np.sin(np.deg2rad(degrees))
    u = rx * np.cos(a)
    v = ry * np.sin(a)

    def ranks(dx, dy, lo=0.84, hi=1.045):
        r = np.linspace(lo, hi, 32)[:, None]
        pixels = map_coordinates(
            img, [y + dy + r * (s * u + c * v), x + dx + r * (c * u - s * v)], order=1
        )
        energy = np.sum(abs(np.fft.rfft(pixels, axis=1)) ** 2, axis=0)
        start = max(7, int(min(rx, ry) / 7))
        return np.argsort(-energy[start : min(145, int(min(rx, ry)))])[:2] + start

    out.writerow(
        [
            photo,
            part,
            *ranks(0, 0),
            *[
                ranks(*p)[0]
                for p in (
                    (1, 0),
                    (-1, 0),
                    (0, 1),
                    (0, -1),
                    (0, 0, 0.94, 1.05),
                    (0, 0, 0.8, 0.98),
                )
            ],
        ]
    )
