"""Validate the bearing triangle, seats and meshing in an exported 3861.

Run at repository root. With --photos, use the original 800-pixel embedded
JPEGs from the DTK service PDF. See TRAIN-BEARINGS.md for model assumptions,
holdouts and how to compare a previous GLB. No network or build step.
"""

import argparse
import json
import subprocess
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from shapely.geometry import Polygon
from shapely.ops import unary_union

from assembly import POSES
from barrel_edge import unit
from chrono_bridge import MODEL, axis, body, distance, solids
from power_path import check_mesh, radii, reject, teeth
from support_service import PLATE
from train_photo import sample

PHOTOS = {
    34: "7b130348dfac7377fe42edb575117702a99dd8b35b99b696d8efec0d1e0288ab",
    36: "7c769fc400e5b619ebd5c460491e1a6091ba560061fff1d71a63db15ff485036",
    45: "2a8d594ef1c1803aff022327772bc464d729aa4ef2af85e3cfc9674137c04282",
    46: "b41a7d5fa7b37bd9f8c23465c16913a4fa9e7286ebedecd83406f15b7d08889e",
}

# (along, perpendicular) from the fourth to the escape bearing.
# Frozen results of the central-seat camera at edge 140, perimeter 205.
REFERENCE = {
    34: (0.501839, 0.199564),
    36: (0.501528, 0.201770),
    45: (0.502881, 0.196959),
    46: (0.500880, 0.201076),
}


def norm(v):
    return np.linalg.norm(v, axis=-1)


def shape(p):
    a, b, c = p
    x = c - a
    # Signed perpendicular in the model's right-handed XY frame.
    y = np.array([x[1], -x[0]])
    return np.array([(b - a) @ x, (b - a) @ y]) / (x @ x)


def perim(im, t):
    x, y = 400, 320
    a = np.arange(0, 360, 0.5)
    r = np.arange(264, 355, 0.25)
    xy = [x, y] + unit(a)[:, None, :] * r[None, :, None]
    pixels = map_coordinates(
        np.asarray(im.convert("L"), float),
        xy.transpose(2, 0, 1)[::-1],
        order=1,
        cval=255,
    )
    dist = np.amax(np.where(pixels < t, r, 0), axis=1)
    pts = np.array([x, y]) + unit(a) * dist[:, None]
    keep = (dist > 275) & (dist < 347)

    def cost(z):
        dx, dy = pts.T - z[:2, None]
        return np.hypot(dx * z[3] / z[2] + z[4] * dy, dy) - z[3]

    z0 = np.r_[x, y, 320, 306, 0.0]
    for limit in (18, 9, 4, 2.5):
        z0 = least_squares(lambda p: cost(p)[keep], z0, loss="soft_l1", f_scale=1.0).x
        keep &= abs(cost(z0)) < limit
    _, _, rx, ry, k = z0
    return z0[:2], np.array([[1 / rx, 0], [k / ry, 1 / ry]]), keep.sum()


def refine(im, xy, seed, cut):
    # Automatic outer jewel edge in native image, initialized manually.
    # Exclude deep wall shadows or isolated highlights by fitting
    # the last dark edge to the light surrounding plate.
    g = np.array(im.convert("L"), float)
    u = unit(np.arange(0, 360, 1))
    r = np.arange(seed * 0.70, seed * 1.31, 0.1)
    v = sample(g, xy + u[:, None, :] * r[None, :, None])
    dist = np.max(np.where(v < cut, r, 0), axis=1)
    keep = (dist > r[0] + 0.1) & (dist < r[-1] - 0.1)
    pts = xy + dist[:, None] * u
    z0 = np.r_[xy, seed]
    for width in (2.5, 1.5):

        def err(p):
            return norm(pts - p[:2]) - p[2]

        z0 = least_squares(lambda p: err(p)[keep], z0, loss="soft_l1", f_scale=0.5).x
        keep &= abs(err(z0)) < width
    if keep.sum() < 180 or norm(z0[:2] - xy) > 2.5:
        raise ValueError((xy, cut, z0, keep.sum()))
    return z0[:2]


def reproject(cx, m, origin, xy):
    # Whiten the same perimeter ellipse, then vary which depth marks
    # the physical center. Using the ellipse origin gives affine-only.
    d = (origin - cx) @ m
    g = 1 / np.sqrt(1 - d @ d)
    h = np.eye(2) + g**2 * np.outer(d, d) / (g + 1)
    q = (xy - cx) @ m
    return (q @ h - g * d) / (g * (1 - q @ d))[..., None]


def corner(xy):
    a, b = np.diff(xy, axis=0)
    return np.rad2deg(np.arccos(a @ b / norm(a) / norm(b)))


def invproj(cx, m, origin, v):
    d = (origin - cx) @ m
    g = 1 / np.sqrt(1 - d @ d)
    h = np.eye(2) + g**2 * np.outer(d, d) / (g + 1)
    q = v
    return ((q @ h + g * d) / (g * (1 + q @ d))[..., None]) @ np.linalg.inv(m) + cx


def bend(p, param, s):
    a, c = p
    x = c - a
    y = np.array([-x[1], x[0]])
    return a + param[0] * x + s * param[1] * y


def observations(directory, i):
    path = directory / f"img-{i+17:03d}.jpg"
    assert sha256(path.read_bytes()).hexdigest() == PHOTOS[i]
    with Image.open(path) as im:
        marks = np.array(PLATE[i][:5]) * 800 / 1080
        rims = {t: perim(im, t) for t in (175, 205, 225)}
        for cut in (0, 120, 140, 160):
            pts = marks[2:].copy()
            if cut:
                pts = np.array(
                    [
                        refine(im, xy, seed, cut)
                        for xy, seed in zip(pts, (14, 11, 11), strict=True)
                    ]
                )
            for light, (c, m, count) in rims.items():
                assert count > 400
                for anchor, origin in (("ellipse", c), ("seat", marks[0])):
                    q = reproject(c, m, origin, pts)
                    assert np.max(abs(invproj(c, m, origin, q) - pts)) < 1e-7
                    yield (cut, light, anchor), (c, m, origin), pts, q


def photos(directory, triangle, previous):
    # Fit endpoints only. All native-image errors are measured at
    # the withheld intermediate seat. DTK 45 shows the opposite side.
    for i in REFERENCE:
        direction = -1 if i == 45 else 1
        errors = []
        turns = []
        for tag, camera, pts, q in observations(directory, i):
            turns.append(corner(q))
            if tag == (140, 205, "seat"):
                np.testing.assert_allclose(
                    shape(q) * [1, -direction], REFERENCE[i], atol=1e-6, rtol=0
                )
            estimates = [
                bend(q[[0, 2]], shape(t), direction) for t in [triangle, *previous]
            ]
            pixels = invproj(*camera, np.asarray(estimates))
            errors.append(norm(pixels - pts[1]))
        assert len(errors) == 24
        limits = np.round(np.percentile(errors, [0, 100], axis=0).T, 3)
        print(
            "DTK",
            i,
            "fit" if i == 34 else "holdout",
            "turn deg",
            np.round([min(turns), max(turns)], 3),
            "miss px current then previous",
            limits,
        )
        assert max(np.array(errors)[:, 0]) < 1.5


def centers(scene, support):
    axes = []
    for name in ("fourth", "intermediate", "escape"):
        xy = axis(scene, name)
        # Resolve the deep bearing separately from its shallow lip.
        stones = [
            m
            for m in solids(scene, support, "ruby")
            if m.extents[2] > 0.16 and norm(m.bounds.mean(0)[:2] - xy) < 0.002
        ]
        assert len(stones) == 1, (support, name, len(stones))
        axes.append(stones[0].bounds.mean(0)[:2])
    return np.array(axes)


def validate(p):
    # Independent reference error <0.5% of the span at the central cuts.
    assert all(
        norm(shape(p) - ref) < 0.005 for ref in REFERENCE.values()
    ), "bearing triangle"
    assert 42.3 < corner(p) < 45.1, "bearing turn"


def deck(scene, name, finish, z):
    faces = []
    for m in solids(scene, name, finish):
        flat = (abs(m.triangles[:, :, 2] - z) < 2e-6).all(axis=1)
        faces.extend(Polygon(t[:, :2]) for t in m.triangles[flat])
    return unary_union(faces)


def shoulders(scene):
    # A centered stone can still overhang its surrounding machined deck.
    # Fit an entire annulus, including the sectors nearest the bridge rim.
    for support, finish, z, axes, low, high in [
        ("intermediateBridge", "stripes", 2.393, ("intermediate",), 0.74, 0.80),
        ("escapeBridge", "silver", 1.421, ("fork", "escape"), 0.37, 0.40),
    ]:
        layer = deck(scene, support, finish, z)
        for name in axes:
            xy = axis(scene, name)
            rim = unit(np.arange(360))
            band = Polygon(xy + high * rim, [xy + low * rim])
            assert layer.covers(band), (
                name,
                "unsupported seat",
                band.difference(layer).area,
            )
            assert layer.disjoint(Polygon(xy + 0.22 * rim)), (name, "blocked opening")
            print(name, "surrounding shoulder", low, high)


def pilot_support(scene):
    # Resolve the carrier's supporting tube nearest the fork. Ray tests
    # on the tube itself cannot see a broken pilot wall behind it.
    tubes = [
        m
        for m in solids(scene, "dialPlate", "steel")
        if abs(m.bounds[0, 2] + 2.741) < 2e-6
    ]
    assert len(tubes) == 3
    xy = min(
        (m.bounds.mean(0)[:2] for m in tubes),
        key=lambda p: norm(p - axis(scene, "fork")),
    )
    rim = unit(np.arange(360))
    band = Polygon(xy + 0.49 * rim, [xy + 0.42 * rim])
    missing = []
    for support, finish, z in [
        ("dialPlate", "silver", -2.09),
        ("plate", "steel", -2.05),
        ("plate", "silver", -1.866),
    ]:
        layer = deck(scene, support, finish, z)
        missing.append(band.difference(layer).area / band.area)
        assert layer.disjoint(Polygon(xy + 0.37 * rim)), "blocked pilot"
    print("fork-side spacer pilot", xy, "unsupported fractions", np.round(missing, 4))
    return max(missing)


def unchanged_mesh(scene, before):
    # Move the old exported tooth solids to the new axes. Frozen profiles
    # and phases must interfere, even with unchanged counts and rates.
    angles = json.loads(subprocess.check_output(["node", POSES]))["frames"]["ready"][
        "rotation"
    ]
    for driver, pinion, na, nb in [
        ("fourth", "intermediate", 60, 16),
        ("intermediate", "escape", 78, 13),
    ]:
        span = axis(scene, pinion) - axis(scene, driver)
        args = (span, na, nb, angles[driver], angles[pinion])
        print(driver, pinion)
        check_mesh(teeth(scene, driver, na), teeth(scene, pinion, nb), *args)
        reject(
            "tooth interference",
            teeth(before, driver, na),
            teeth(before, pinion, nb),
            *args,
        )
    # Also reject changing the gears while leaving any bearing behind.
    for shaft, upper in [
        ("intermediate", "intermediateBridge"),
        ("escape", "escapeBridge"),
        ("fork", "escapeBridge"),
    ]:
        wheel = body(trimesh.util.concatenate(list(solids(scene, shaft))))
        for support in ("plate", upper):

            def gap(s):
                return distance(
                    wheel,
                    body(trimesh.util.concatenate(list(solids(s, support, "ruby")))),
                )

            old, new = gap(before), gap(scene)
            print(shaft, support, "prior and refitted clearance", old, new)
            assert old <= 0 < new


def check(scene, previous, images):
    p = centers(scene, "plate")
    np.testing.assert_allclose(p, centers(scene, "dialPlate"), rtol=0, atol=2e-6)
    spans = norm(np.diff(p, axis=0))
    print("bearing turn, along, normal", corner(p), shape(p), "mesh spans", spans)
    validate(p)
    # Driver rim radius divided by the *local* mesh span. Independent
    # DTK 31 / 25 ranges, not a scale read from the elevated center pipe.
    for (name, n, lo, hi), span in zip(
        (("fourth", 60, 0.800, 0.832), ("intermediate", 78, 0.855, 0.934)),
        spans,
        strict=True,
    ):
        ratio = max(radii(teeth(scene, name, n), np.zeros(2))) / span
        assert lo < ratio < hi, (name, ratio)
        print(name, "tip/span", ratio)
    shoulders(scene)
    assert pilot_support(scene) < 1e-8
    for before in previous:
        assert pilot_support(before) > 0.1
        unchanged_mesh(scene, before)
    old = [centers(s, "plate") for s in previous]
    if images:
        photos(images, p, old)
    # Reverse the bend while retaining both exact mesh spans. This
    # counterexample passes unsigned turn and distance checks.
    mirror = p.copy()
    mirror[1] = bend(p[[0, 2]], shape(p), 1)
    np.testing.assert_allclose(norm(np.diff(mirror, axis=0)), spans)
    for t in [mirror, *old]:
        try:
            validate(t)
        except AssertionError:
            print("rejected bearing layout", round(corner(t), 3), shape(t))
        else:
            raise AssertionError("accepted incorrect bearing layout")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--photos", type=Path)
    cli.add_argument("--before", type=Path, help="pre-fit GLB as a negative control")
    cli.add_argument("--model", type=Path, default=MODEL)
    args = cli.parse_args()
    previous = [trimesh.load_scene(args.before, process=False)] if args.before else []
    check(trimesh.load_scene(args.model, process=False), previous, args.photos)
