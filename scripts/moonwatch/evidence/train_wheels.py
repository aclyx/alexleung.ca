"""Reproduce the train photographs from the source root.

Pass the DTK directory and a results directory. Every color image is read
only after the corresponding grayscale source has passed its digest check.
A semi-axis of a detached wheel is in pixels only. Its scale is unknown.
"""

import csv
import sys
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from barrel_edge import read, unit, verts
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares


def rectify(photo, center, threshold, scale=1):
    # As in barrel_edge.rectify, without the upper sector and with the
    # scale and roll deferred until after the measured landmark is removed.
    theta = np.arange(360)
    r = np.arange(290, 485, 0.5) * scale
    xy = center + unit(theta)[:, None, :] * r[None, :, None]
    pixels = map_coordinates(
        photo, xy.transpose(2, 0, 1)[::-1], order=1, mode="constant", cval=255
    )
    radii = np.amax(np.where(pixels < threshold, r, 0), axis=1)
    xy = center + unit(theta) * radii[:, None]
    keep = (radii > 0) & (radii < r[-1]) & ((theta < 237) | (theta > 279))

    def radial(par):
        a, b, rx, ry, s = par
        u, v = (xy - [a, b]).T
        return np.hypot(u * ry / rx + s * v, v) - ry

    fit = [*center, 433 * scale, 416 * scale, 0]
    for cut in (50, 19, 7):
        fit = least_squares(
            lambda x, mask=keep: radial(x)[mask], fit, loss="soft_l1", f_scale=3 * scale
        ).x
        keep &= abs(radial(fit)) < cut * scale
    a, b, rx, ry, s = fit
    basis = np.array([[1 / rx, s / ry], [0, 1 / ry]])
    d = (center - [a, b]) @ basis.T
    gamma = 1 / np.sqrt(1 - d @ d)
    h = np.eye(2) + np.outer(d, d) * gamma**2 / (gamma + 1)

    def corrected(points):
        q = (points - [a, b]) @ basis.T
        return (q @ h - gamma * d) / (gamma * (1 - q @ d))[..., None]

    return corrected, keep.sum()


# station, tooth count, approximate body center, projected semiaxes, unobstructed sectors
RIMS = {
    "fourth": (31, 60, 380, 536, 92, 88, [(-5, 228)]),
    "third": (31, 75, 407, 423, 102, 97, [(68, 151), (158, 273)]),
    "center": (31, 80, 547, 388, 126, 122, [(-22, 103), (156, 240)]),
    "intermediate": (25, 78, 438, 630, 98, 92, [(-57, -15), (21, 126)]),
    "drive": (25, 80, 364, 511, 102, 97, [(15, 69), (87, 272), (287, 367)]),
}
EXTRA = {
    "detached": (27, 78, 516, 244, 216, 204, [(0, 360)]),
    "loose drive": (26, 80, 803, 302, 234, 215, [(0, 360)]),
}


def profile(image, spec, threshold):
    i, _count, x0, y0, rx, ry, intervals = spec
    center = np.array([x0, y0])
    image = np.array(image, float)
    gold = image[:, :, 0] - image[:, :, 2]
    if i == 27:
        a = np.deg2rad(-36)
        rot = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        axes = rot @ np.diag([rx, ry]) @ rot.T
    else:
        axes = np.diag([rx, ry])
    theta = np.arange(0, 360, 0.2)
    rays = unit(theta) @ axes
    take = np.zeros(len(theta), bool)
    for a, b in intervals:
        take |= ((theta - a) % 360) < (b - a)
    t = np.arange(0.2, 1.161, 0.002)

    def samples(xy, axis):
        pts = xy + unit(theta)[:, None, :] @ axis * t[None, :, None]
        return map_coordinates(gold, pts.transpose(2, 0, 1)[::-1], order=1)

    scan = samples(center, axes)
    # thresholded outer edge with insufficient coverage and clutter masked
    valid = (
        take
        & (scan[:, -1] < threshold)
        & ((scan[:, 310:390] > threshold).mean(axis=1) > 0.38)
    )
    r = t[len(t) - 1 - np.argmax((scan > threshold)[:, ::-1], axis=1)]
    xy = center + rays * r[:, None]

    def errors(p):
        x, y, a, b, h = p
        m = axes @ np.array([[a, h], [h, b]])
        return np.linalg.norm((xy - [x, y]) @ np.linalg.inv(m), axis=1) - 1

    p = [*center, 1, 1, 0.0]
    for width in (0.12, 0.07, 0.05):
        valid &= abs(errors(p)) < width

        def objective(trial, valid=valid):
            return np.r_[
                errors(trial)[valid],
                (trial[:2] - center) * 0.02,
                (trial[2:] - [1, 1, 0]) * 2,
            ]

        p = least_squares(objective, p, loss="soft_l1", f_scale=0.017).x
    _x, _y, a, b, h = p
    m = axes @ np.array([[a, h], [h, b]])
    factor = 1 + np.percentile(errors(p)[valid], 94)
    m *= factor
    scan = samples(p[:2], m)
    # median inner boundary in the visible gaps
    start = np.argmin(abs(t - 0.68))
    end = np.argmin(abs(t - 0.90))
    inside = valid & (scan[:, start] < threshold) & (scan[:, end] > threshold)
    inner = t[start + np.argmax(scan[:, start:end] > threshold, axis=1)][inside]
    vals = np.percentile(inner, [25, 50, 75]) if len(inner) else np.zeros(3)
    return p[:2], m, valid.sum(), inside.sum(), vals


def widths(image, center, m):
    # Measure angular widths on four rings. Only spans comparable to the
    # exposed spokes are candidates. Other wheels can occlude some spans.
    theta = np.arange(0, 360, 0.25)
    color = np.asarray(image, float)
    signal = color[:, :, 0] - color[:, :, 2]
    directions = unit(theta) @ m

    def gold_at(t):
        xy = center + directions[:, None, :] * t[None, :, None]
        return map_coordinates(signal, xy.transpose(2, 0, 1)[::-1], order=1) > 35

    rad = np.array([0.48, 0.55, 0.62, 0.69])
    mask = gold_at(rad)
    spokes = []
    for j, r in enumerate(rad):
        inside = mask[:, j]
        starts = np.where(inside & ~np.roll(inside, 1))[0]
        ends = np.where(~inside & np.roll(inside, 1))[0]
        for start in starts:
            width = np.sin(np.pi * min((ends - start) % len(theta)) / len(theta)) * r
            if 0.025 < width < 0.14:
                spokes.append(width)
    t = np.arange(0.18, 0.54, 0.002)
    z = gold_at(t)
    ok = ~mask[:, 0] & z.any(axis=1)
    edges = t[len(t) - 1 - np.argmax(z[:, ::-1], axis=1)][ok]
    return np.round([np.median(spokes), np.median(edges)], 4)


def mounted(src, out):
    study = Path(__file__).with_name("balance-screw-study.csv")
    with study.open() as f, (out / "mounted-train.csv").open("w") as fp:
        w = csv.writer(fp)
        w.writerow(["image", "threshold", "rays", "x", "y", "fourth_intermediate"])
        for r in csv.DictReader(f):
            if r["status"] != "installed" or not r["source"].isdecimal():
                continue
            xy = np.array(
                [
                    [float(r[t + "_x"]), float(r[t + "_y"])]
                    for t in ["center", "drive", "jewel"]
                ]
            )
            im = read(int(r["source"]), src)
            for threshold in [175, 205, 225]:
                fix, n = rectify(im, xy[0], threshold)
                u = fix(xy[1:])
                a, b = u[0] / np.linalg.norm(u[0])
                v = u[1] @ np.array([[a, b], [b, -a]]) * 6.777 / np.linalg.norm(u[0])
                w.writerow(
                    [
                        r["source"],
                        threshold,
                        n,
                        *v.round(6),
                        round(np.linalg.norm(v - [6.777, 0]), 6),
                    ]
                )


def measure(src, out):
    out.mkdir(exist_ok=True, parents=True)
    mounted(src, out)
    scene = trimesh.load_scene(MODEL, process=False)
    with (out / "wheel-profiles.csv").open("w") as fp:
        w = csv.writer(fp)
        w.writerow(
            [
                "wheel",
                "dtk",
                "threshold",
                "x",
                "y",
                "major_px",
                "minor_px",
                "rays",
                "gap_rays",
                "inner_q25",
                "inner_median",
                "inner_q75",
                "half_spoke",
                "hub",
                "optical_tip",
                "model_tip",
                "model_minus_optical",
            ]
        )
        for name, spec in {**RIMS, **EXTRA}.items():
            i = spec[0]
            gray = read(i, src)
            if i in (31, 25):
                cam, _ = rectify(
                    gray, np.array([547, 381] if i == 31 else [543, 388]), 205
                )
                axis = scene.graph[name][0][:2, 3]
                radius = max(
                    np.linalg.norm(mesh.vertices[:, :2] - axis, axis=1).max()
                    for mesh in verts(scene, name)
                )
            image = Image.open(src / f"{i}.jpg").convert("RGB")
            for threshold in [13, 18, 23]:
                center, m, v, n, q = profile(image, spec, threshold)
                scale = ["", "", ""]
                if i in (31, 25):
                    uv = cam(center + unit(np.arange(360)) @ m)
                    tip = np.median(np.linalg.norm(uv - uv.mean(0), axis=1)) * 13.48
                    scale = np.round([tip, radius, radius - tip], 5)
                w.writerow(
                    [
                        name,
                        i,
                        threshold,
                        *center.round(2),
                        *np.linalg.svd(m, compute_uv=False).round(2),
                        v,
                        n,
                        *q.round(4),
                        *widths(image, center, m),
                        *scale,
                    ]
                )


if __name__ == "__main__":
    measure(*map(Path, sys.argv[1:]))
