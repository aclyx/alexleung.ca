"""Compare the loose cannon and centre arbor, optionally against DTK JPEGs.

Run from the repository root. The two independent calibrations use the
1080-pixel copies of DTK 5 and 33. See CENTER-REVIEW.md for extraction.
"""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from pinion_stack import profile, radii
from power_path import teeth
from scipy.ndimage import label, map_coordinates


def read(path, hashes):
    from PIL import Image

    assert sha256(path.read_bytes()).hexdigest() in hashes, path
    return np.array(Image.open(path).convert("L"), float)


def cannon_photo(grey, cutoff):
    # Fit just the axis of symmetry of the body between end fillets
    # and gear. Use both edges, leaving the diameters unconstrained.
    marks, _ = label(grey < cutoff)
    assert marks[400, 120]
    y, x = np.where(marks == marks[400, 120])
    columns = np.arange(101, 340)
    mid = [(y[x == i].min() + y[x == i].max()) / 2 for i in columns]
    slope, intercept = np.polyfit(columns, mid, 1)
    angle = np.arctan(slope)
    c, s = np.cos(angle), np.sin(angle)
    u = x * c + (y - intercept) * s
    v = (y - intercept) * c - x * s
    tips = np.ptp(v)

    def sample(along, across):
        return map_coordinates(
            grey,
            [intercept + s * along + c * across, c * along - s * across],
            order=1,
        )

    def width(i):
        cross = np.arange(-65, 65, 0.1)
        return np.ptp(cross[sample(i, cross) < cutoff])

    span = np.array([width(i) for i in range(100, 341)])
    # Avoid the inclined shoulders. The lip is a separate control.
    widths = [
        np.median(span[i - 100 : j - 100])
        for i, j in ((101, 116), (145, 215), (242, 290), (310, 340))
    ]
    shoulders = []
    for i, (a, b) in enumerate(((117, 137), (220, 240), (292, 307))):
        half = np.mean(widths[i : i + 2])
        shoulders.append(a + np.argmin(abs(span[a - 100 : b - 100] - half)))

    # Estimate tilt from the dark opening, separately from its scale.
    # Use the near and far edges within the lip, away from the teeth.
    along = np.arange(386, 408, 0.1)
    eye = along[sample(along, 0) < 25]
    center = (eye.min() + eye.max()) / 2
    cross = np.arange(-46, 46, 0.1)
    edges = cross[sample(center, cross) > 40]
    opening = edges[edges > 0].min() - edges[edges < 0].max()
    sine = np.ptp(eye) / opening
    # Estimate the working face independently at both transverse tips.
    # The central band hides this plane near the axis. Extrapolate the
    # midpoints of the two end walls back to the axis.
    midpoints = []
    for side in (-1, 1):
        across = side * (tips / 2 - 2.5)
        scan = np.arange(340, 411, 0.1)
        line = scan[sample(scan, across) < cutoff]
        midpoints.append((line.min() + line.max()) / 2)
    root = 2 * np.mean(midpoints) - center
    lip = u.min() + widths[0] * sine / 2
    fractions = (np.array(shoulders) - lip) / (root - lip)
    print(
        "DTK 5",
        cutoff,
        "axis, side tilt (deg), tips px, aspect, mouth/tips",
        np.round(
            [
                np.degrees(angle),
                np.degrees(np.arcsin(sine)),
                tips,
                np.ptp(u) / tips,
                opening / tips,
            ],
            4,
        ),
    )
    print(
        "lip, front, waist, rear / tips",
        np.round(widths / tips, 4),
        "shoulders in available span",
        fractions.round(4),
    )
    return np.r_[widths / tips, fractions], (angle, intercept, center, tips, sine)


def silhouette(scene, grey, camera):
    """Hold the tooth tips and mouth fixed. Use no length adjustment."""
    from train_photo import raster

    angle, intercept, center, tips, sine = camera
    c, s = np.cos(angle), np.sin(angle)
    marks, _ = label(grey < 184)
    observed = marks == marks[400, 120]
    mesh = trimesh.util.concatenate(list(solids(scene, "cannon")))
    gear = teeth(scene, "cannon", 12)
    scale = tips / (2 * radii(gear, -2.24)[1])
    x, y, z = mesh.vertices.T
    scores = []
    for tilt in (np.deg2rad(8), np.arcsin(sine), np.deg2rad(16)):
        series = []
        for roll in np.deg2rad(np.arange(0, 30, 2.5)):
            a, b = np.cos(roll), np.sin(roll)
            u = center + scale * (
                np.cos(tilt) * (z - gear.bounds[1, 2]) + np.sin(tilt) * (a * x - b * y)
            )
            v = scale * (b * x + a * y)
            points = np.c_[c * u - s * v, intercept + s * u + c * v]
            predicted = raster(grey, points[mesh.faces])
            series.append(np.sum(predicted & observed) / np.sum(predicted | observed))
        print(
            "DTK 5 tilt and silhouette IoU (min, mean, max)",
            np.round([np.degrees(tilt), min(series), np.mean(series), max(series)], 5),
        )
        scores.append(series)
    return np.array(scores)


def installed(path):
    # Bilibili 03:04, independent service. Look only at the small
    # pinion of 059. The installed hour wheel masks most of 058.
    grey = read(
        path,
        {
            "36f97dbcfe68cdda8a0bfb6bef3004aad13227e62ef6fa70ed431e76a76203f7",
        },
    )
    theta = np.arange(720) * np.pi / 360
    votes = Counter()
    for x, y, ratio, inner in product(
        (282, 283, 284), (285, 286, 287), (0.90, 0.94, 0.98), (18, 20, 22)
    ):
        r = np.linspace(inner, 31, 32)
        signal = map_coordinates(
            grey,
            [y + ratio * np.outer(r, np.sin(theta)), x + np.outer(r, np.cos(theta))],
            order=1,
        )
        strength = abs(np.fft.rfft(signal.mean(axis=0)))
        votes[int(np.argmax(strength[6:25])) + 6] += 1
    print("03:04 059 leaves from 81 annuli", votes)


def arbor_photo(scene, grey):
    from shaft_registration import project_rim
    from train_photo import basis

    wheel = teeth(scene, "center", 80)
    parts = trimesh.util.concatenate(list(solids(scene, "center")))
    for cut in (150, 185, 220):
        # Seed the shaft-independent rim fit on the 1080-pixel image.
        p, scale, tilt, axial = project_rim(wheel, grey, [679, 154, 168, 35, 41], cut)
        marks, _ = label(grey < cut)
        y, x = np.where(marks == marks[154, 679])
        photo = (np.c_[x, y] - p[:2]) @ basis(p[4]).T
        # Lower reach and broad pinion. Bind the roll to the spoked
        # wheel and project every vertex, including the chamfers.
        camera = np.vstack([basis(52).T @ np.diag([scale, scale * tilt]), [0, -axial]])
        model = (parts.vertices - [0, 0, wheel.bounds[:, 2].mean()]) @ camera
        print("DTK 33", cut, "px/mm, rim tilt cosine", np.round([scale, tilt], 4))
        for inner, outer in ((0, 16), (26, 34)):

            def reach(points, inner=inner, outer=outer):
                t, z = points.T
                return z[(abs(t) >= inner) & (abs(t) < outer)].max()

            print(
                "  lane",
                inner,
                outer,
                "photo, GLB px",
                np.round([reach(photo), reach(model)], 2),
            )


def measure(scene):
    cannon = trimesh.util.concatenate(list(solids(scene, "cannon")))
    _, bound = profile(cannon, 2)
    gear = teeth(scene, "cannon", 12)
    radius = radii(gear, -2.24)[1]
    front, rear = sorted(
        [m for m in solids(scene, "cannon") if 1.20 < m.extents[0] < 1.4],
        key=lambda m: m.bounds[0, 2],
    )
    lip = cannon.bounds[0, 2]
    shoulders = np.r_[front.bounds[:, 2], rear.bounds[0, 2]]
    fractions = (shoulders - lip) / (gear.bounds[0, 2] - lip)
    # The same stations on either loose part, measured from the lip.
    stations = lip + np.array([0.03, 0.29, 0.64, 0.85]) * (gear.bounds[0, 2] - lip)
    widths = [radii(cannon, z)[1] / radius for z in stations]
    print(
        "GLB lip, front, waist, rear / tips",
        np.round(widths, 4),
        "shoulders in available span",
        fractions.round(4),
    )
    return np.r_[widths, fractions], bound


def compare(scene, before):
    # Keep the corrected body and fit each previous receiver around it.
    moving = body(trimesh.util.concatenate(list(solids(scene, "cannon"))))
    for name in ("hourWheel", "hour"):
        old = body(trimesh.util.concatenate(list(solids(before, name))))
        assert distance(moving, old) <= 0, ("unexpected clearance", name)
        print("Rejected revised 058 inside previous", name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--dtk5", type=Path)
    parser.add_argument("--dtk33", type=Path)
    parser.add_argument("--installed", type=Path)
    args = parser.parse_args()
    scene = trimesh.load_scene(args.model, process=False)
    if args.installed:
        installed(args.installed)
    if args.dtk33:
        arbor_photo(
            scene,
            read(
                args.dtk33,
                {
                    "b74c1378357ecedb0fae0e433694408b5d7c67ec7e629e756680c885a5f55c0c",
                    "4495521ca52306d7472458b8f7ca7a930c26f28c821a1cdb4ea253d032226eec",
                },
            ),
        )
    if args.dtk5:
        grey = read(
            args.dtk5,
            {
                "700d3fb4bc95391e7bab9473e18ccd40eaf816a2a91e29fa7fd210324ce46bba",
                "d24f9de450eff9415b0da59d1af19471b0e9ebfd5e6faf2f729f6c54e2fdeddd",
            },
        )
        picks, cameras = zip(*(cannon_photo(grey, cut) for cut in (154, 184, 210)))
        reference = np.median(picks, axis=0)
        print("DTK 5 medians", reference.round(4))
        scores = silhouette(scene, grey, cameras[1])
    else:
        # Independent of model data. Archive the 1080-pixel reads so a
        # regression remains detectable without distributing the photos.
        reference = np.array([0.4928, 0.5928, 0.5238, 0.5998, 0.1184, 0.506, 0.7654])

    def residual(values):
        delta = (values - reference)[1:].reshape(2, 3)
        result = np.sqrt(np.mean(delta**2, axis=1))
        print("Three diameter ratios and three shoulder fractions, RMS", result)
        return result

    if args.before:
        before = trimesh.load_scene(args.before, process=False)
        previous, _ = measure(before)
        residual(previous)
        compare(scene, before)
        if args.dtk5:
            assert np.all(scores > silhouette(before, grey, cameras[1]))
    result, bound = measure(scene)
    if bound < 1.84:
        print("UNRESOLVED: even the longest projected chord fails DTK 5")
    # About two tip pixels and six shoulder pixels respectively.
    assert np.all(residual(result) < [0.012, 0.022])
