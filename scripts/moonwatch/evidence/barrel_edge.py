"""Measure the train bridge edge above the barrel in DTK 23,25,28,29.

Pass the verified DTK directory. Register the circular periphery and its
physical centre, then use train axes for roll. Omit the test arc in the fit.
Check the projection independently against the exported movement. Distances
are model units. The camera assumes a planar circular edge.
"""

import csv
import json
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from bridge_service import AXES, measured
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares


def unit(degrees):
    a = np.deg2rad(degrees)
    return np.stack([np.cos(a), np.sin(a)], axis=-1)


def read(i, directory):
    path = Path(directory) / f"{i}.jpg"
    manifest = json.loads(Path(__file__).with_name("verified-sources.json").read_text())
    assert sha256(path.read_bytes()).hexdigest() == manifest[str(i)]["sha256"]
    return np.array(Image.open(path).convert("L"), float)


def rectify(photo, i, marks, threshold, shift):
    center = marks["center"] + np.array(shift)
    theta = np.arange(360)
    dist = np.arange(208, 392, 0.5) if i == 29 else np.arange(290, 485, 0.5)
    rays = unit(theta)
    samples = center + rays[:, None, :] * dist[None, :, None]
    pixels = map_coordinates(
        photo, samples.transpose(2, 0, 1)[::-1], order=1, mode="constant", cval=255
    )
    r = np.amax(np.where(pixels < threshold, dist, 0), axis=1)
    xy = center + rays * r[:, None]
    # Hold out the sector above the barrel. The detached bridge only has a
    # circular perimeter on its upper side. Reject screw holes and stem.
    test = (theta >= 237) & (theta <= 279)
    keep = (r > 0) & (r < dist[-1]) & ~test
    if i == 29:
        keep &= (theta >= 164) & (theta < 345)

    def radial(par):
        a, b, rx, ry, s = par
        u, v = (xy - [a, b]).T
        return np.hypot(u * ry / rx + s * v, v) - ry

    fit = [540, 334, 354, 300, 0] if i == 29 else [*center, 433, 416, 0]
    for cut in (50, 19, 7):
        fit = least_squares(
            lambda x, mask=keep: radial(x)[mask], fit, loss="soft_l1", f_scale=3
        ).x
        keep &= abs(radial(fit)) < cut
    a, b, rx, ry, s = fit
    # Whiten the ellipse. A projective transform preserving the unit
    # circle takes the observed bushing back to the centre. The remaining
    # reflection and rotation follow from the train axes.
    basis = np.array([[1 / rx, s / ry], [0, 1 / ry]])
    d = (center - [a, b]) @ basis.T
    gamma = 1 / np.sqrt(1 - d @ d)

    def corrected(points):
        q = (points - [a, b]) @ basis.T
        h = np.eye(2) + np.outer(d, d) * gamma**2 / (gamma + 1)
        return (q @ h - gamma * d) / (gamma * (1 - q @ d))[..., None]

    ref = np.array(list(AXES.values()))
    pix = np.array([marks[k] for k in AXES])
    raw = corrected(pix)
    u, _, v = np.linalg.svd(ref.T @ raw)
    # Scale on all non-central bearings instead of assuming a diameter.
    oriented = raw @ v.T @ u.T
    size = (ref * oriented).sum() / (oriented * oriented).sum()
    miss = np.linalg.norm(oriented * size - ref, axis=1)

    def project(points):
        return corrected(points) @ v.T @ u.T * size

    return keep.sum(), size, miss, project(xy[test]), project


def verts(scene, group):
    for n in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[n] != group:
            continue
        mat, key = scene.graph[n]
        yield scene.geometry[key].copy().apply_transform(mat)


def envelope(scene):
    axle = scene.graph["barrel"][0][:2, 3]
    teeth = np.vstack(
        [m.vertices for m in verts(scene, "barrel") if m.visual.material.name == "gold"]
    )
    tip = np.max(np.linalg.norm(teeth[:, :2] - axle, axis=1))
    plate = np.concatenate(
        [
            m.triangles
            for m in verts(scene, "bridge")
            if m.visual.material.name == "silver"
        ]
    )
    # Only the full-thickness lower bridge band. Ignore screws and fittings.
    tri = plate[(plate[:, :, 2].min(1) >= 1.045) & (plate[:, :, 2].max(1) <= 1.371)]
    assert len(tri) > 100
    return axle, tip, tri[:, :, :2]


def support(tri, d):
    # Intersect every projected triangle edge with the radial half-line.
    # Interval merges retain real bores and distinguish an isolated flange.
    perp = tri @ np.array([-d[1], d[0]])
    keep = (perp.min(1) <= 0) & (perp.max(1) >= 0)
    a = perp[keep]
    b = np.roll(a, 1, axis=1)
    p = tri[keep] @ d
    q = np.roll(p, 1, axis=1)
    ok = (a * b <= 0) & (abs(a - b) > 1e-10)
    t = np.divide(p * b - q * a, b - a, out=np.full_like(p, np.nan), where=ok)
    t = t[np.isfinite(t).any(1)]
    spans = np.c_[np.nanmin(t, axis=1), np.nanmax(t, axis=1)]
    far = -np.inf
    near = 0.0
    for lo, hi in sorted(spans.tolist()):
        if lo > far + 0.00001:
            near = lo
        far = max(far, hi)
    return near, far


if __name__ == "__main__":
    scene = trimesh.load_scene(MODEL, process=False)
    axle, tip, tri = envelope(scene)
    marks, _ = measured()
    writer = csv.writer(sys.stdout)
    writer.writerow(
        [
            "photo",
            "threshold",
            "shift_x",
            "shift_y",
            "controls",
            "fitted_radius",
            "train_max_error",
            "held_out_px",
            "sector_min",
            "sector_median",
            "sector_max",
            "model_median",
            "median_abs_miss",
        ]
    )
    for i in (23, 25, 28, 29):
        img = read(i, sys.argv[1])
        for level in (175, 205, 225):
            for shift in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2)):
                n, size, miss, arc, _ = rectify(img, i, marks[i], level, shift)
                observed = np.linalg.norm(arc, axis=1)
                model = np.array(
                    [support(tri, p / r)[1] for p, r in zip(arc, observed, strict=True)]
                )
                writer.writerow(
                    [
                        i,
                        level,
                        *shift,
                        n,
                        round(size, 4),
                        round(max(miss), 4),
                        len(arc),
                        *np.round(np.percentile(observed, [5, 50, 95]), 4),
                        round(np.median(model), 4),
                        round(np.median(abs(model - observed)), 4),
                    ]
                )
    # A radial envelope bounds any tooth phase. Test the outer 0.45 at
    # each station in the sector where the tip reaches past radius 12.40.
    angles = np.arange(-145, -84.99, 0.1)
    rows = []
    for angle in angles:
        d = unit(angle)
        projection = axle @ d
        far = projection + np.sqrt(projection**2 + tip**2 - axle @ axle)
        if far < 12.40:
            continue
        lo, hi = support(tri, d)
        rows.append([angle, far, lo, hi, hi - far, min(hi - far, far - lo - 0.45)])
    rows = np.array(rows)
    print(
        "Tip envelope, sampled rays, exposed, min outer margin, min continuous margin",
        round(tip, 5),
        len(rows),
        sum(rows[:, 4] < 0),
        np.round(rows[:, 4:].min(0), 5),
        file=sys.stderr,
    )
    if len(sys.argv) > 2:
        np.savetxt(
            sys.argv[2],
            rows,
            fmt="%.6f",
            delimiter=",",
            header="angle,tip,inner,outer,edge_margin,coverage_margin",
            comments="",
        )
