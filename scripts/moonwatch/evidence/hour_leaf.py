"""DTK 3861. Compare full masks in the image plane, including a tip clearance sensitivity test.
Usage: python3 hour_leaf.py PHOTOS VERIFIED_SOURCES_JSON
Requires numpy, scipy, Pillow and return_evidence.py from the preceding comparison.
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from return_evidence import fit, marks, probes, xyz
from scipy.ndimage import (
    binary_fill_holes,
    distance_transform_edt,
    gaussian_filter,
    label,
)
from scipy.optimize import least_squares


def xy(t):
    p = np.asarray(t)
    return p[:, 0] + 1j * p[:, 1]


def photo(n):
    data = (folder / f"{n}.jpg").read_bytes()
    assert hashlib.sha256(data).hexdigest() == manifest[str(n)]["sha256"]
    return np.asarray(Image.open(folder / f"{n}.jpg").convert("L"))


def mask(a, x, y, level):
    tags, _ = label(a < level)
    assert tags[y, x]
    return binary_fill_holes(tags == tags[y, x])


def similarity(a, b, p):
    x = a - a.mean()
    return (p - a.mean()) * (x.conjugate() @ (b - b.mean())) / np.vdot(x, x) + b.mean()


def affine(a, b, p):
    rx, ry, d = np.linalg.lstsq(np.c_[a.real, a.imag, np.ones(len(a))], b, rcond=None)[
        0
    ]
    return rx * p.real + ry * p.imag + d


def raster(body, transform):
    # Invert the linear map and sample the original binary masks once.
    b, x, y = transform(np.array([0, 1, 1j]))
    u = np.array([x - b, y - b])
    t = np.linalg.inv(np.stack([u.real, u.imag]))
    q = grid - b
    ix = np.rint(t[0, 0] * q.real + t[0, 1] * q.imag).astype(int)
    iy = np.rint(t[1, 0] * q.real + t[1, 1] * q.imag).astype(int)
    valid = (ix >= 0) & (iy >= 0) & (ix < body.shape[1]) & (iy < body.shape[0])
    r = valid.copy()
    r[valid] = body[iy[valid], ix[valid]]
    return r


def signed(body):
    return distance_transform_edt(body) - distance_transform_edt(~body)


# Original 1080-wide coordinates. Top and bottom of a round eye may include
# a wall or bevel. Use the apparent compression as a trial, not calibration.
eye = 704 + 133j
screw = 774 + 257j
ear = 611 + 196j
tip = 1012 + 484j
upper = np.array(
    [
        [308, 738, 760],
        [316, 729, 751],
        [324, 722, 744],
        [332, 717, 737],
        [348, 706, 725],
        [356, 703, 720],
        [364, 699, 716],
        [372, 695, 712],
        [380, 692, 708],
        [388, 690, 705],
        [396, 687, 703],
        [404, 685, 701],
        [412, 684, 698],
        [420, 683, 697],
        [436, 680, 696],
    ]
)
lower = np.array(
    [
        [452, 681],
        [460, 681],
        [468, 682],
        [476, 683],
        [484, 685],
        [492, 687],
        [500, 689],
        [508, 691],
        [516, 695],
        [524, 696],
        [532, 700],
        [540, 704],
    ]
)


def transfer(z, p):
    scale, deg, src, dst = p
    w = z - eye
    v = (w.real + 1j * w.imag / src) * scale * np.exp(1j * np.deg2rad(deg))
    return v.real + 1j * v.imag * dst + screw


def residual(p):
    def predict(path, rows):
        q = transfer(path, p)
        return np.interp(rows, q.imag, q.real)

    hi = np.r_[
        predict(left, upper[:, 0]) - upper[:, 1],
        predict(right, upper[:, 0]) - upper[:, 2],
    ]
    lo = predict(left, lower[:, 0]) - lower[:, 1]
    return hi, lo


def estimate(src, dst, hold=False):
    def err(m):
        a, b = residual([*m, src, dst])
        return a if hold else np.r_[a, b]

    fits = [least_squares(err, [0.8, d]) for d in [42, 47, 50]]
    return [*min(fits, key=lambda v: v.cost).x, src, dst]


def rms(v):
    return np.sqrt(np.mean(np.abs(v) ** 2))


# 39 to 0 by fixed plate details. A separate map carries only the hammer.
base39 = xy(
    [
        [816, 275],
        [878, 293],
        [905, 370],
        [789, 367],
        [778, 609],
        [731, 431],
        [645, 349],
        [426, 569],
        [356, 297],
        [402, 389],
        [407, 208],
        [596, 188],
    ]
)
base0 = xy(
    [
        [774, 257],
        [832, 273],
        [867, 343],
        [758, 355],
        [777, 583],
        [711, 418],
        [623, 353],
        [445, 582],
        [342, 325],
        [396, 416],
        [382, 241],
        [556, 203],
    ]
)
fitted = xy([[675, 686], [550, 532], [531, 489]])
loose = xy([[551, 454], [474, 160], [477, 93]])
end39 = xy([[829, 745], [792, 774]])
end0 = xy([[855, 717], [823, 748]])
offset = (end0 - affine(base39, base0, end39)).mean()


def parts():
    k = xyz(marks)
    j = xyz(probes)
    states = [xy(fit(k[i], k[0], j[i, [0, 2, 3]], "affine")) for i in range(3)]
    original = photo(39)
    hammer = mask(original, 603, 595, 145)
    # The hour wheel obscures the left edge. Use the whole loose part too.
    hammer[:, :496] = False
    slide = mask(original, 775, 681, 66)
    whole = mask(photo(40), 522, 302, 175)
    separated = mask(photo(40), 861, 244, 175)
    s1 = xy([[786, 200], [762, 264], [919, 211], [900, 284], [1027, 275], [1009, 346]])
    s2 = xy([[753, 631], [719, 660], [804, 696], [765, 723], [825, 744], [790, 772]])
    i = states[0]
    candidates = {
        "heel39": raster(hammer, lambda x: similarity(fitted, i, x)),
        "heel40": raster(whole, lambda x: similarity(loose, i, x)),
        "heel40_affine": raster(whole, lambda x: affine(loose, i, x)),
        "arm40": raster(
            whole & (np.indices(whole.shape)[1] < 605),
            lambda x: similarity(loose, i, x),
        ),
        "slide39_plate": raster(slide, lambda x: affine(base39, base0, x)),
        "slide39_end": raster(slide, lambda x: affine(base39, base0, x) + offset),
        "slide40": raster(
            separated, lambda x: affine(base39, base0, similarity(s1, s2, x))
        ),
        "setting_screw": abs(grid - (777 + 583j)) < 24,
    }
    print(
        "Plate fit RMS, px",
        round(rms(affine(base39, base0, base39) - base0), 2),
        "fold offset",
        np.round(offset, 2),
        "loose slide RMS",
        round(rms(similarity(s1, s2, s1) - s2), 2),
        file=sys.stderr,
    )
    return candidates, states, hammer


def fold_direction(m):
    dy, dx = np.gradient(gaussian_filter(signed(m), 3))
    normal = (dx + 1j * dy) / (np.hypot(dx, dy) + 1e-6)
    # Direction parallel to the folded slide, seen from the outside.
    v = (
        end0.mean()
        - affine(base39, base0, xy([[718, 658], [754, 630]])).mean()
        - offset
    )
    return (normal.conjugate() * v / abs(v)).real


def lever(states, hammer, params, writer):
    # Displace the terminal pad as a rigid silhouette until it clears the
    # whole visible hammer. No claim of elastic deflection or common z.
    for n, state in zip([0, 2, 4], states, strict=True):
        m = raster(hammer, lambda x, s=state: similarity(fitted, s, x))
        dist = signed(m)
        dy, dx = np.gradient(gaussian_filter(dist, 3))
        g = dx + 1j * dy
        normal = g / (np.abs(g) + 1e-6)
        arm = ((grid - state[0]).conj() * normal).imag
        for name, p in params.items():
            if name in ("ear", "upper_only"):
                continue
            a = raster(pad, lambda x, v=p: transfer(x, v))
            pts = grid[a]
            for deg in (5, 20, 35, 45, 55, 70):
                v = np.exp(1j * np.deg2rad(deg))
                points = pts - np.arange(100)[:, None] * v
                ij = (
                    np.rint(points.imag - 200).astype(int),
                    np.rint(points.real - 425).astype(int),
                )
                d = dist[ij]
                ready = np.flatnonzero((d < 0).all(axis=1))
                if not len(ready):
                    writer.writerow([name, n, deg, "blocked", "", "", ""])
                    continue
                start = ready[0]
                hit = d[start] >= d[start].max() - 1
                values = arm[ij][start, hit]
                writer.writerow(
                    [
                        name,
                        n,
                        deg,
                        start,
                        *[
                            f"{x:.2f}"
                            for x in [values.min(), values.mean(), values.max()]
                        ],
                    ]
                )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    manifest = json.loads(Path(sys.argv[2]).read_text())
    for idx in (0, 2, 4):
        photo(idx)
    yy, xx = np.mgrid[200:787, 425:915]
    grid = xx + yy * 1j
    f = photo(1)
    leaf = mask(f, 730, 215, 175)
    y, x = np.indices(leaf.shape)
    pad = leaf & (x > 941) & (y > 440)
    tags, _ = label(f > 175)
    oy, ox = np.nonzero(tags == tags[133, 704])
    print("Clear opening y/x", round(oy.std() / ox.std(), 3), file=sys.stderr)
    left = []
    right = []
    for y in range(185, 442):
        row = np.flatnonzero(leaf[y, 705:]) + 705
        left.append(row.min() + 1j * y)
        right.append(row.max() + 1j * y)
    left = np.array(left)
    right = np.array(right)
    ratio = ((690 + 250j) - screw) / (ear - eye)
    params = {
        "ear": [abs(ratio), np.angle(ratio, deg=True), 1, 1],
        "upper_only": estimate(1, 1, True),
        "similarity": estimate(1, 1),
        "81_92": estimate(0.81, 0.92),
        "81_94": estimate(0.81, 0.94),
        "86_92": estimate(0.86, 0.92),
        "90_92": estimate(0.90, 0.92),
    }
    shapes, poses, h = parts()
    dist = {key: signed(v) for key, v in shapes.items()}
    bridge_y = (photo(0)[552:648, 695:795] > 176).argmax(axis=0) + 552
    out = fold_direction(shapes["slide39_plate"])
    table = csv.writer(sys.stdout)
    table.writerow(
        [
            "fit",
            "scale",
            "deg",
            "upper_rms",
            "lower_rms",
            "tip_x",
            "tip_y",
            "tip_below_bridge_edge",
            "slide_dot",
            *dist,
        ]
    )
    for name, v in params.items():
        a = raster(leaf, lambda x, p=v: transfer(x, p))
        delta = [s[a].max() for s in dist.values()]
        t = transfer(tip, v)
        crossing = (dist["slide39_plate"] == 1) & a
        dot = out[crossing].mean() if crossing.any() else np.nan
        below = t.imag - bridge_y[round(t.real) - 695]
        data = [*v[:2], *map(rms, residual(v)), t.real, t.imag, below, dot, *delta]
        table.writerow([name, *[f"{n:.2f}" for n in data]])
    with Path("leaf-lever.csv").open("w", newline="") as fp:
        pw = csv.writer(fp)
        pw.writerow(
            [
                "fit",
                "pose",
                "direction_deg",
                "tip_clearance_shift_px",
                "min_arm_px",
                "mean_arm_px",
                "max_arm_px",
            ]
        )
        lever(poses, h, params, pw)
