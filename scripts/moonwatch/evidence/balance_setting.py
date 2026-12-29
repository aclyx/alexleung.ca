"""Check the 3861 cock and lower bearing. Supply DTK, film frames, output directory.

Measurements are tied to service images and a scale from neighbouring parts.
For the loose foot, compare every ordered triplet from five possible bores,
using a single length scale from the balance. Report mismatches in both
directions. Bore centres and edge picks are manual. Each source is reused.
"""

import csv
import sys
from hashlib import sha256
from itertools import permutations
from pathlib import Path

import numpy as np
from bank_registration import affine, bridge_controls, pts
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.signal import find_peaks

# Order is adjacent opening, stepped bore, screw, near pin, far pin.
CANDIDATES = {
    23: [[794, 597], [836, 532], [872, 567], [862, 622], [914, 469]],
    46: [[784, 637], [834, 579], [868, 618], [847, 673], [931, 527]],
}
BRIDGE = {
    23: [[600, 689], [551, 639], [581, 546], [679, 741]],
    25: [[592, 697], [548, 641], [584, 556], [665, 755]],
    354: [[437, 373], [395, 301], [458, 207], [514, 456]],
}
DIAL = {
    39: ([541, 404], [357, 296]),
    42: ([538, 409], [358, 301]),
    45: ([543, 411], [372, 282]),
}
# Bearing centre and selected radial intensity transitions, inside out.
SPOTS = {
    23: (632, 612, [8, 22, 31]),
    25: (634, 623, [9, 22, 31]),
    28: (640, 619, [9, 22, 31]),
    34: (636, 620, [9, 22, 31]),
    36: (598, 628, [9, 22, 31]),
    46: (619, 626, [9, 22, 31]),
    344: (505, 197, [11, 26, 40]),
    346: (504, 282, [11, 24, 39]),
    354: (505, 305, [11, 25, 39]),
    39: (596, 188, [18, 29]),
    42: (595, 192, [18, 28]),
    45: (624, 198, [18, 29]),
}


def distances(arr):
    return np.array(
        [np.linalg.norm(arr[i] - arr[j]) for i, j in [(0, 1), (1, 2), (0, 2)]]
    )


def foot():
    control = bridge_controls()
    # Preserve aspect under the estimated tilt of the loose wheel in 22.
    detached = np.array([[566, 52], [643, 74], [801, 95]]) * [1, 275 / 251]
    for i, points in CANDIDATES.items():
        for calibration in ("local", "uniform"):
            if calibration == "local":
                cam = affine(control[:4], np.array(BRIDGE.get(i) or pts[i][:4]))
                p = np.array(points) @ np.linalg.inv(cam[:2])
            else:
                p = np.array(points) / 31.5
            for scale in [0.96, 1, 1.04]:
                sizes = distances(detached) * scale * 5.56 / 275
                trials = []
                for triplet in permutations(range(5), 3):
                    delta = distances(p[list(triplet)]) - sizes
                    trials.append((np.linalg.norm(delta), triplet, delta))
                for rank, (err, idx, diff) in enumerate(sorted(trials), 1):
                    yield [
                        i,
                        calibration,
                        scale,
                        rank,
                        *idx,
                        *diff.round(5),
                        round(err, 5),
                    ]


def screw():
    with Path(__file__).with_name("balance-registration.csv").open() as data:
        marks = list(csv.DictReader(data))
    for frame, head in [(21, [875, 588]), (18, [898, 562])]:
        for use_all in [False, True]:

            def coords(i, use_all=use_all):
                return np.array(
                    [
                        [float(row[f"x{i}"]), float(row[f"y{i}"])]
                        for row in marks
                        if use_all or row["role"] == "control"
                    ]
                )

            x, y = coords(frame), coords(23)
            point = np.r_[head, 1] @ affine(x, y)
            err = np.linalg.norm(np.array(CANDIDATES[23]) - point, axis=1)
            yield [frame, len(x), *point.round(3), int(err.argmin()), *err.round(3)]


def bearing(stills, film):
    control = bridge_controls()
    for i, (u, v, edges) in SPOTS.items():
        if i in DIAL:
            c, r = DIAL[i]
            scale = np.linalg.norm(np.subtract(c, r)) / 6.777
            tag = ["cap edge", "dial rim"]
        else:
            cam = affine(control[:4], np.array(BRIDGE.get(i) or pts[i][:4]))
            scale = np.sqrt(abs(np.linalg.det(cam[:2])))
            tag = ["jewel", "step", "socket"]
        path = stills / f"{i}.jpg" if i < 100 else film / f"frame-{i}.png"
        source = sha256(path.read_bytes()).hexdigest()
        image = np.asarray(Image.open(path).convert("RGB"), float).mean(2)
        a = np.arange(360) * np.pi / 180
        r = np.arange(48)
        disk = map_coordinates(
            image, [v + np.outer(np.sin(a), r), u + np.outer(np.cos(a), r)], order=1
        )
        peaks = find_peaks(abs(np.gradient(np.median(disk, axis=0))), prominence=2.5)[0]
        for name, edge in zip(tag, edges, strict=True):
            assert edge in peaks, (i, edge, peaks)
            yield [
                i,
                u,
                v,
                name,
                edge,
                round(scale, 4),
                round(edge / scale, 4),
                " ".join(map(str, peaks)),
                source,
            ]


def main(stills, film, out):
    out.mkdir(exist_ok=True)
    for filename, heading, rows in [
        (
            "cock-choice",
            "frame fit scale rank near screw far near_delta far_delta span_delta error",
            list(foot()),
        ),
        (
            "cock-projection",
            "frame marks x y closest adjacent stepped screw near far",
            list(screw()),
        ),
        (
            "lower-setting",
            "frame x y feature radius_px scale_px_per_unit radius_model peaks_px sha256",
            list(bearing(stills, film)),
        ),
    ]:
        with (out / (filename + ".csv")).open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(heading.split())
            writer.writerows(rows)
        print(filename, len(rows))
        if filename == "cock-choice":
            print("Winners", sorted({tuple(r[4:7]) for r in rows if r[3] == 1}))
        if filename == "cock-projection":
            for row in rows:
                print(*row[:5], row[7])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
