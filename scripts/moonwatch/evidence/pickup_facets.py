"""Compare the 026 backing with two edges in the large runner opening.

Run in the assembly environment from the repository root. Pass the 06.png
linked in CASEBACK-FIT.md and ref-040.jpg from pdfimages -j on the audit.
Optionally pass a different export or --before for a paired comparison.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, solids
from pickup_port import angle, cross, port, ray, runner, sample, transfer
from pickup_shoulder import landmarks, radius
from PIL import Image
from recorder_faces import section
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from shapely.affinity import rotate
from shapely.geometry import MultiPoint, Point
from shapely.ops import unary_union


def load(path, expected):
    assert sha256(path.read_bytes()).hexdigest() == expected, path
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"), float)


def upright(red):
    # Same angular contrast statistic as pickup_port.runner. Here the
    # caseback is almost face on. Keep its fitted skew for sensitivity.
    a = np.radians(np.arange(3600) / 10)
    p = [800, 978] + ray(a)[:, None, :] * np.arange(60, 90, 0.15)[:, None]
    v = sample(red, p)
    high = v - gaussian_filter1d(v, 9, axis=0, mode="wrap")
    rms = np.sqrt(gaussian_filter1d(high**2, 12, axis=0, mode="wrap"))
    idx = rms.argmax(axis=1)
    picks = p[np.arange(len(a)), idx][(idx > 70) & (idx < 130) & (rms.max(axis=1) > 9)]

    def residual(v):
        dx, dy, major, minor, skew = v
        x, y = (picks - [dx, dy]).T
        return np.hypot(x + y * skew, y * major / minor) - major

    fit = least_squares(residual, [800, 978, 75, 75, 0], loss="soft_l1", f_scale=0.35)
    x, y, a, b, skew = fit.x
    return np.array([x, y]), np.array([[1, skew], [0, a / b]]), a


def hole(chroma, level):
    directions = ray(np.radians(np.arange(360)))
    h = cross(-chroma, -level, [845, 968], directions, np.arange(10, 23, 0.1))
    valid = np.isfinite(h)
    assert valid.sum() >= 240
    p = [845, 968] + directions[valid] * h[valid, None]

    def residual(v):
        return np.linalg.norm(p - v[:2], axis=1) - v[2]

    return least_squares(residual, [845, 968, 19], loss="soft_l1", f_scale=0.5).x[:2]


def frame_transform(p, q):
    k = complex(*q) / complex(*p)
    return np.array([[k.real, k.imag], [-k.imag, k.real]])


def projection(parts):
    # Union the projected triangles to preserve flats and nonconvex blends.
    # Snap shared Float32 seams before taking the exterior silhouette.
    xy = np.vstack([m.triangles[:, :, :2] for m in parts])
    triangles = shapely.polygons(xy)
    masks = triangles[shapely.area(triangles) > 1e-12]
    result = shapely.union_all(masks, grid_size=1e-7)
    assert result.geom_type == "Polygon" and result.is_valid
    return result


def post_center(pad):
    # The turned pad has an odd number of sides. Its bounding box
    # is offset from its axis. Average the outer polygon instead.
    xy = pad.vertices[:, :2]
    perimeter = xy[ConvexHull(xy).vertices]
    p = perimeter.mean(axis=0)
    assert np.ptp(np.linalg.norm(perimeter - p, axis=1)) < 1e-6
    return p


def model(scene):
    web, rib = sorted(solids(scene, "runner", "brass"), key=radius, reverse=True)
    bearing, reach, *_ = landmarks(web, rib)
    pads = list(solids(scene, "runner", "dark"))
    caps = list(solids(scene, "runner", "polish"))
    caps = [m for m in caps if 2.5 < m.bounds[0, 2] < 2.56]
    (back,) = solids(scene, "runner", "silver")
    (rim,) = [m for m in solids(scene, "runner", "steel") if radius(m) > 1]
    # Two of the three posts appear in the crescent. Choose those with
    # the largest center radii, independently of their edge profiles.
    assert len(pads) == len(caps) == 3

    _, b, c = sorted(map(post_center, pads), key=np.linalg.norm)
    d = (c - b) / np.linalg.norm(c - b)
    n = np.array([-d[1], d[0]])
    assert b @ n > 0
    outlines = [
        projection([back]),
        projection([rim]),
        projection([back, rim, *pads, *caps, rib]),
    ]
    return ray(bearing) * reach, radius(web), b, n, outlines


def alternatives(scene, rgb, center, rect, ends):
    # In the upright caseback view the minute counter is due left of the
    # runner. Register the movie instead on the 20-tooth transfer.
    red, _, blue = rgb.transpose(2, 0, 1)
    tips, *_ = transfer(red, red - blue, 130, 50, 0.02)
    static = angle(rect @ (tips.mean(0) - center))
    nominal = angle(axis(scene, "transfer") * [1, -1])
    print("Approximate camera turn on fixed axes", (static - nominal + 180) % 360 - 180)

    def distances(mesh):
        return np.array([mesh.distance(Point(point)) for point in ends])

    for group in ("heart", "finger"):
        # Overestimate coverage by using convex outlines, with the full
        # web play and margin, at the nominal nose extension.
        geometry = unary_union(
            [MultiPoint(x.vertices[:, :2]).convex_hull for x in solids(scene, group)]
        )
        gaps = [
            distances(rotate(geometry, t, (0, 0))) for t in np.linspace(-2.5, 2.5, 51)
        ]
        print(group, "outer endpoint gaps", np.min(gaps, axis=0))
    web, rib = sorted(solids(scene, "runner", "brass"), key=radius, reverse=True)
    outer, holes = section(web, [0, 0], np.mean(web.bounds[:, 2]))
    print("Web section gaps", distances(outer.difference(unary_union(holes))))
    print("Rib gaps", distances(MultiPoint(rib.vertices[:, :2]).convex_hull))


def locate(frame, windows, hub, center, to_video, to_model, n, h, rho):
    # Each scan in the service frame spans both the fitted flat and the
    # best centered circle. Neither distance is adjusted using this frame.
    offsets = np.arange(-4, 4.01, 0.025)
    shifts, observed = [], []
    for window in windows:
        test = window[:, None, :] + np.stack([offsets * 0, offsets], axis=-1)
        ends = (test[:, [0, -1]] - hub) @ to_model
        for delta in (ends @ n - h, np.linalg.norm(ends, axis=2) - rho):
            assert np.all(np.prod(delta, axis=1) <= 0)
        scan = sample(frame, (test - hub) @ to_video + center)
        shifts.append(offsets[np.median(scan, axis=0).argmax()])
        observed.extend(test[np.arange(len(window)), scan.argmax(axis=1)])
    return shifts, np.asarray(observed)


def rms(values):
    return np.sqrt(np.mean(values**2))


def score(points, outlines):
    return [
        rms(shapely.distance(shapely.points(points), shape.exterior))
        for shape in outlines
    ]


def evaluate(scene, first, second, previous=None):
    red, _, blue = first.transpose(2, 0, 1)
    frame = second[:, :, 0]
    hub, tilt, r = upright(red)
    center, rect = runner(frame)
    native = [hole(red - blue, t) for t in (35, 45, 55)]
    video = [port(frame, t, rect) for t in (120, 100, 145, 165)]
    mark, rim_radius, b, n, outlines = model(scene)
    if previous is not None:
        pm, pr, pb, pn, old = model(previous)
        # Keep both profiles in the port frame, including earlier
        # exports with a different web-to-heart registration. Constrain
        # the radius and both post coordinates exactly as before.
        turn = 5.5 if angle(mark) - angle(pm) > 2 else 0
        rot = frame_transform(ray(0), ray(np.radians(turn)))
        pm, pb, pn = pm @ rot, pb @ rot, pn @ rot
        old = [rotate(shape, turn, (0, 0)) for shape in old]
        np.testing.assert_allclose(
            np.r_[pm, pr, pb, pn], np.r_[mark, rim_radius, b, n], atol=1e-6, rtol=0
        )
    # Pixel centers in the 1600 x 2000 upright photo. Each strip follows
    # the local maximum in red, one row clear of the neighboring highlights.
    windows = [
        np.column_stack((np.arange(772, 780), np.full(8, 1021))),
        np.column_stack((np.arange(827, 834), np.full(7, 1019))),
    ]
    picks = np.vstack(windows)
    scans = sample(red, picks[:, None, :] + [[0, -2], [0, -1], [0, 0], [0, 1], [0, 2]])
    assert np.all(scans.argmax(axis=1) == 2)
    print("Upright axis and port", hub, native[0])
    print("Service axis and port", center, video[0])
    rows, held = [], []
    current, prior, centered = [], [], []
    for correction in [np.eye(2), tilt]:
        for pick in native:
            d = correction @ (pick - hub)
            # Flip Y when moving from image to model coordinates.
            to_model = correction.T @ frame_transform(d, mark * [1, -1])
            to_model[:, 1] *= -1
            train = (picks - hub) @ to_model
            h = np.mean(train @ n)
            rho = np.mean(np.linalg.norm(train, axis=1))
            for slot in video:
                e = rect @ (slot - center)
                # The only common controls are the fitted rim and port.
                to_video = correction.T @ frame_transform(d, e) @ np.linalg.inv(rect).T
                shifts, observed = locate(
                    frame, windows, hub, center, to_video, to_model, n, h, rho
                )
                check = (observed - hub) @ to_model
                rows.append([angle(e) - angle(d), *shifts])
                held.append(
                    [
                        h - b @ n,
                        rms(check @ n - h),
                        rms(np.linalg.norm(check, axis=1) - rho),
                    ]
                )
                if len(rows) == 1:
                    alternatives(scene, second, center, rect, train[[0, -1]])
                # Use port distance for nominal scale, then the fine-tooth
                # contrast radius as a second, correlated scale estimate.
                for scale in (
                    1,
                    rim_radius * np.linalg.norm(d) / (r * np.linalg.norm(mark)),
                ):
                    both = (train * scale, check * scale)
                    current.append([score(q, outlines) for q in both])
                    if previous is not None:
                        prior.append([score(q, old) for q in both])
                    # Historical bounding radii for silver and steel.
                    centered.append(
                        [
                            [
                                rms(np.linalg.norm(q, axis=1) - radius)
                                for radius in (1.787, 1.791)
                            ]
                            for q in both
                        ]
                    )
    print("Rotation (deg), median peak shifts (upright px) by window")
    print(np.percentile(rows, [0, 50, 100], axis=0))
    print("Fitted offset from posts, held-out line and circle RMS (model mm)")
    print(np.percentile(held, [0, 50, 100], axis=0))
    assert np.all(np.asarray(held)[:, 1] < np.asarray(held)[:, 2])
    assert np.abs(np.asarray(rows)[:, 1:]).max() < 1
    # One 3-column row per image. Nominal is unskewed with port
    # thresholds 35 and 120. A repeated upright view has the same score.
    print("RMS in model mm, backing / steel rim / union, upright then service")
    for name, values in (("Previous", prior), ("Current", current)):
        if values:
            print(name, "nominal", np.asarray(values)[0])
            print(name, "minimum / median / maximum")
            print(np.percentile(values, [0, 50, 100], axis=0))
    errors = np.asarray(current)
    assert errors.shape == (48, 2, 3)
    assert np.all(errors[:, :, :2] < centered), "centered ring fits at least as well"
    if prior:
        assert np.all(errors < prior), "projected backing regression"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upright", type=Path)
    parser.add_argument("frame", type=Path)
    parser.add_argument("model", type=Path, nargs="?", default=MODEL)
    parser.add_argument("--before", type=Path)
    args = parser.parse_args()
    evaluate(
        trimesh.load_scene(args.model, process=False),
        load(
            args.upright,
            "508f663d11c3fde86b6c2eef3a42b6a0595cfd2555882d85c3bfcf8985e0954d",
        ),
        load(
            args.frame,
            "aeaed242fed94636f0589bac3ec7957006ecde25bb78744d9d85ba4589471364",
        ),
        trimesh.load_scene(args.before, process=False) if args.before else None,
    )
