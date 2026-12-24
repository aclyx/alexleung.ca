"""Measure outlines in DTK originals 23, 28, 29 and optionally service frame 140.

Supply an image directory with the numbered JPGs. The optional fourth
image is the 898 x 505 player view at 2:20, named frame-140.png.
"""

import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from bridge_service import HERE, SCREWS, camera, measured, project
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.signal import detrend


def source(folder, i):
    with (HERE / "bridge-source-hashes.csv").open() as f:
        expected = next(r["sha256"] for r in csv.DictReader(f) if int(r["source"]) == i)
    path = folder / (f"{i}.jpg" if i < 100 else f"frame-{i}.png")
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Expected original image {i}")
    return path


def head(gray, c, xy):
    uv = project(np.linalg.inv(c), [xy])[0]
    angles = np.arange(180) * np.pi / 90
    r = np.arange(0.54, 1.21, 0.01)
    pt = np.c_[np.cos(angles), np.sin(angles)][:, None, :] * r[None, :, None] + uv
    px = project(c, pt.reshape(-1, 2))
    a = map_coordinates(gray, [px[:, 1], px[:, 0]], order=1).reshape(pt.shape[:2])
    valid = np.min(a, axis=1) < np.mean(a[:, 0:6], axis=1) - 25
    peaks = a.argmin(axis=1)
    points = pt[np.arange(len(angles)), peaks][valid]

    def res(params):
        x, y, r0 = params
        return np.linalg.norm(points - [x, y], axis=1) - r0

    f = least_squares(res, [*uv, 0.85], loss="soft_l1", f_scale=0.035)
    return len(points), *f.x, *np.quantile(abs(f.fun), [0.5, 0.9])


def trace(im, base, tip, thresh):
    u = (tip - base) / abs(tip - base)
    x = np.arange(-22, 88, 0.25)
    r = np.arange(-30, 30.125, 0.125)
    p = base + u * (x[:, None] + 1j * r)
    mask = map_coordinates(im, [p.imag, p.real], order=1) < thresh
    good = mask.sum(1) > 10
    w = np.where(
        good, r[np.argmax(mask[:, ::-1], axis=1)] * -1 - r[np.argmax(mask, axis=1)], 0
    )
    return x, w


LOOSE = [(555 + 449j, 621 + 468j), (661 + 499j, 721 + 535j), (502 + 514j, 567 + 538j)]


def fit(path, center, radius, exclude, cutoff):
    im = np.asarray(Image.open(path).convert("RGB"), float)
    t = np.arange(3600) / 10
    rr = np.arange(-15, 14, 0.2) + radius
    p = center + rr[None, :] * np.exp(1j * np.deg2rad(t[:, None]))
    red, green, blue = [
        map_coordinates(c, [p.imag, p.real], order=1) for c in im.transpose(2, 0, 1)
    ]
    mask = (red - blue > cutoff) & (red > 120) & (green - blue > 10)
    drop = ~mask[:, :-4] & ~mask[:, 2:-2] & ~mask[:, 4:]
    valid = mask[:, :5].all(axis=1) & drop.any(axis=1)
    for a, b in exclude:
        valid &= ~((t >= a) & (t <= b))
    edge = rr[drop.argmax(axis=1)]
    pts = []
    for deg in range(0, 360, 9):
        j = np.flatnonzero(valid & (t >= deg) & (t < deg + 9))
        if len(j) < 30:
            continue
        index = j[edge[j].argsort()[int(0.93 * len(j))]]
        pts.append(center + edge[index] * np.exp(1j * np.deg2rad(t[index])))
    z = np.array(pts)

    def res(p):
        x, y, m, a, b = p
        h = z - x - 1j * y
        return abs(h) - m - a * np.cos(2 * np.angle(h)) - b * np.sin(2 * np.angle(h))

    f = least_squares(
        res, [center.real, center.imag, radius, 0, 0], loss="soft_l1", f_scale=0.6
    )
    return len(pts), f.x, np.percentile(abs(f.fun), [50, 90])


def screws(im, w):
    w.writerow(
        ["screw", "threshold", "head_width_px", "head_length_px", "shank_length_px", "shank_p90_px", "pitch_px"]
    )
    for i, (a, b) in enumerate(LOOSE, 1):
        u = (b - a) / abs(b - a)
        x = np.arange(13, 66, 0.2)
        y = np.arange(-10, 11)
        p = a + u * (x[None, :] + 1j * y[:, None])
        values = map_coordinates(im, [p.imag, p.real], order=1)
        pitches = np.arange(5.5, 8, 0.01)
        spectrum = detrend(values, axis=1) @ np.exp(-2j * np.pi * x[:, None] / pitches)
        pitch = pitches[abs(spectrum).mean(0).argmax()]
        for th in [140, 185, 208]:
            t, g = trace(im, a, b, th)
            hd = t[g > 34].max()
            tip = t[g > 9].max()
            w.writerow(
                [
                    i,
                    th,
                    g.max(),
                    hd - t[g > 34].min(),
                    tip - hd,
                    np.percentile(g[(t > 18) & (t < 62)], 90),
                    round(pitch, 3),
                ]
            )


def wheels(path, w):
    """Compare common pitch hypotheses with gold color thresholds in frame 140."""
    w.writerow(
        ["threshold", "wheel", "sectors", "x", "y", "radius", "cosine", "sine", "residual50", "residual90", "spacing", "pitch_tip_bias_pct"]
    )
    for cut in [22, 30, 38, 46]:
        rows = [
            fit(path, 357 + 316j, 126, [(41, 139), (287, 348)], cut),
            fit(path, 495 + 165j, 91, [(115, 167), (182, 272)], cut),
        ]
        diff = complex(*(rows[1][1][:2] - rows[0][1][:2]))
        theta = np.angle(diff)
        for name, teeth, (sectors, p, err) in zip(
            ["drive", "coupling"], [80, 60], rows, strict=True
        ):
            radius = p[2] + p[3] * np.cos(2 * theta) + p[4] * np.sin(2 * theta)
            # Tip heights in half teeth, matching the modeled drive and coupling.
            tip = 5.56 / 2 if name == "drive" else 2.7 / 2
            delta = abs(diff) * (teeth + tip) / 140 / radius - 1
            w.writerow(
                [
                    cut,
                    name,
                    sectors,
                    *np.round(p, 3),
                    *np.round(err, 3),
                    round(abs(diff), 3),
                    round(100 * delta, 3),
                ]
            )


def main():
    folder = Path(sys.argv[1])
    w = csv.writer(sys.stdout, lineterminator="\n")
    mode = sys.argv[2]
    if mode == "wheels":
        wheels(source(folder, 140), w)
    elif mode == "loose":
        screws(np.asarray(Image.open(source(folder, 29)).convert("L"), float), w)
    elif mode == "heads":
        marks, roles = measured()
        w.writerow(["source", "feature", "sectors", "x", "y", "boundary_radius", "median", "p90"])
        for i in (23, 28):
            gray = np.array(Image.open(source(folder, i)).convert("L"), float)
            c, _ = camera(marks, roles, i)
            for n in SCREWS:
                count, *rest = head(gray, c, marks[i][n])
                w.writerow([i, n, count, *np.round(rest, 4)])
    else:
        raise ValueError("Select heads, loose or wheels")


if __name__ == "__main__":
    main()
