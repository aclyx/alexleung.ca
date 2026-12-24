"""Run train_bed.py DTK SECOND_SERVICE OUT after building the movement.

Read the native 3861 images, check the source hashes and compare with the
exported caseback face. The local six-point camera measures the lower setting.
The thirteen-mark plate camera measures the train recess, jewels and mouths.
The two camera scales are deliberately independent.
"""

import csv
import sys
from pathlib import Path

import numpy as np
import trimesh
from arch_service import PLATE as VIDEO
from assembly import MODEL
from balance_layers import sample
from barrel_edge import read, verts
from bridge_photos import source
from PIL import Image
from plate_registration import CONTROLS, FIXINGS, PLATE
from scipy.ndimage import gaussian_filter1d, map_coordinates
from well_registration import AXES

HERE = Path(__file__).resolve().parent


def locations():
    ref = np.array(
        [AXES[k] for k in ["balance", "escape", "fork", "intermediate"]]
        + CONTROLS[[8, 9]].tolist()
    )
    for row in csv.DictReader((HERE / "well-registration.csv").open()):
        yield (
            int(row["image"]),
            ref,
            np.array(
                [
                    np.fromstring(row[k], sep=" ")
                    for k in [
                        "balance",
                        "escape",
                        "fork",
                        "intermediate",
                        "inner",
                        "outer",
                    ]
                ]
            ),
        )
    for i in [34, 36]:
        yield i, ref, np.array(PLATE[i][:7] + FIXINGS[i])[[6, 4, 5, 3, 8, 9]]
    bearings = {
        344: [[393, 191], [430, 267], [264, 105]],
        346: [[394, 276], [430, 350], [267, 191]],
        354: [[395, 301], [437, 373], [263, 228]],
    }
    for n, marks in VIDEO.items():
        yield n, ref, np.array([marks[6], *bearings[n], *marks[7:]])


def edge(image, base, m, shift):
    a = np.arange(360) * np.pi / 180
    r = np.arange(0.03, 1.301, 0.005)
    samples = (
        (np.c_[np.cos(a), np.sin(a)] @ m)[:, None, :] * r[None, :, None] + base + shift
    )
    vals = map_coordinates(image, samples.transpose(2, 0, 1)[::-1], order=1)
    v = gaussian_filter1d(np.median(vals, axis=0), 3)
    return r, v


MOUTHS = {
    46: [
        [301, 401],
        [230, 511],
        [234, 225],
        [838, 504],
        [866, 417],
        [914, 397],
        [794, 405],
        [730, 145],
    ],
    36: [
        [298, 390],
        [224, 494],
        [247, 211],
        [823, 521],
        [855, 436],
        [904, 419],
        [785, 421],
        [738, 158],
    ],
    34: [
        [302, 420],
        [241, 537],
        [219, 245],
        [842, 481],
        [860, 397],
        [905, 375],
        [790, 391],
        [703, 133],
    ],
}


def axes(i):
    marks = np.array(PLATE[i][:7] + FIXINGS[i])
    return np.linalg.lstsq(np.c_[marks, np.ones(len(marks))], CONTROLS, rcond=None)[0]


# Measured along the two visible edges, separately in each source.
# 46 defines the cut. 34 and 36 show the same plate after fitting the stem.
CURVE = {
    46: [
        [341, 421],
        [356, 398],
        [378, 381],
        [401, 375],
        [432, 383],
        [455, 404],
        [459, 432],
        [455, 465],
        [463, 497],
        [484, 527],
        [501, 539],
        [527, 580],
        [480, 699],
        [452, 706],
        [420, 710],
        [382, 704],
        [349, 684],
        [318, 637],
        [311, 559],
        [306, 542],
        [303, 514],
        [313, 485],
        [329, 454],
    ],
    34: [
        [346, 438],
        [358, 412],
        [379, 394],
        [404, 388],
        [435, 395],
        [455, 416],
        [462, 444],
        [458, 470],
        [474, 505],
        [495, 532],
        [514, 540],
        [546, 582],
        [502, 702],
        [474, 714],
        [441, 721],
        [401, 714],
        [370, 694],
        [343, 648],
        [323, 570],
        [316, 552],
        [314, 524],
        [326, 494],
        [338, 465],
    ],
    36: [
        [336, 413],
        [348, 392],
        [371, 376],
        [396, 370],
        [425, 378],
        [447, 400],
        [450, 425],
        [446, 455],
        [453, 495],
        [474, 523],
        [487, 539],
        [509, 579],
        [456, 688],
        [428, 697],
        [400, 700],
        [359, 694],
        [330, 676],
        [303, 625],
        [300, 545],
        [295, 528],
        [293, 503],
        [304, 476],
        [321, 447],
    ],
}
ARC = {
    46: [
        [341, 421],
        [319, 427],
        [300, 439],
        [282, 459],
        [270, 485],
        [266, 509],
        [268, 533],
        [280, 562],
        [296, 579],
        [313, 588],
    ],
    34: [
        [346, 438],
        [325, 446],
        [306, 461],
        [290, 481],
        [281, 504],
        [278, 527],
        [282, 550],
        [295, 575],
        [311, 592],
        [330, 604],
    ],
    36: [
        [336, 413],
        [314, 419],
        [296, 429],
        [274, 448],
        [262, 472],
        [257, 497],
        [260, 522],
        [272, 548],
        [285, 566],
        [299, 581],
    ],
}

# Mounted fasteners share the two existing dial-side axes. Other bores
# have only their mouth and exposed shoulder established on this face.
SEATS = {
    0: (6.07, -4.2, 0.515),
    1: (10.3, -2.46, 0.65),
    3: (5.07, -10.39, 0.53),
    4: (-5.81, 7.97, 0.66),
    5: (-8.05, 6.06, 0.41),
    6: (-9.65, 6.36, 0.41),
    7: (-6.5, 4.48, 0.515),
    8: (-9.33, -3.89, 0.56),
}


def profiles(dtk, video, writer):
    writer.writerow(
        [
            "source",
            "axis_rms_px",
            "min_scale",
            "max_scale",
            "x",
            "y",
            "centre_edge",
            "inner_minimum",
            "outer_minimum",
            "outer_transition",
            "outer_lo",
            "outer_hi",
        ]
    )
    for i, ref, marks in locations():
        image = (
            read(i, dtk)
            if i < 100
            else np.array(Image.open(source(Path(video), i)).convert("L"), float)
        )
        x = np.c_[ref, np.ones(len(ref))]
        m = np.linalg.lstsq(x, marks, rcond=None)[0]
        rms = np.sqrt(np.mean(np.sum((x @ m - marks) ** 2, axis=1)))
        major, minor = np.linalg.svd(m[:2], compute_uv=False)
        limits = []
        for shift in [(1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)]:
            r, v = edge(image, marks[0], m[:2], shift)
            derivative = np.gradient(v)

            def pick(values, a, b, r=r):
                ix = (r >= a) & (r <= b)
                return r[ix][np.argmax(values[ix])]

            limits.append(pick(derivative, 0.935, 1.105))
        values = [
            rms,
            minor,
            major,
            *marks[0],
            pick(derivative, 0.215, 0.33),
            pick(-v, 0.54, 0.755),
            pick(-v, 0.86, 1.04),
            limits[-1],
            min(limits),
            max(limits),
        ]
        writer.writerow([i, *np.round(values, 4)])


def contours(mesh, i, cam, writer):
    for label, marks, z in [("train", CURVE[i], -1.081), ("crescent", ARC[i], -1.027)]:
        xy = np.array(marks, dtype=float)
        directions = np.gradient(xy, axis=0)
        normal = directions[:, ::-1] * [1, -1]
        normal /= np.linalg.norm(normal, axis=1)[:, None]
        t = np.arange(-15, 15.01, 0.25)
        line = xy[:, None, :] + normal[:, None, :] * t[None, :, None]
        points = line.reshape(-1, 2) @ cam[:2] + cam[2]
        # Compare the full assembly of the plate with its machined surface
        # before raised supports, pins and seats obscure the boundaries.
        levels = mesh[
            (mesh[:, :, 2].max(axis=1) <= -0.999)
            & (mesh[:, :, 2].max(axis=1) >= -1.101)
        ]
        h = sample(mesh, points)[1].reshape(len(xy), -1)
        skin = sample(levels, points)[1].reshape(len(xy), -1)
        for pos, mark in enumerate(marks):
            result = []
            for scan in (h[pos], skin[pos]):
                valid = (scan >= -1.101) & (scan <= -0.999)
                change = np.flatnonzero(np.diff(scan > z) & valid[1:] & valid[:-1])
                offsets = t[change] + 0.125
                result.append(offsets[np.argmin(abs(offsets))] if len(offsets) else "")
            writer.writerow([i, label, pos + 1, *mark, *result])


def radii(scene):
    result = []
    parts = list(verts(scene, "plate"))
    for name, finish in [
        ("center", "bushing"),
        ("third", "ruby"),
        ("fourth", "ruby"),
        ("intermediate", "ruby"),
    ]:
        pivot = scene.graph[name][0][:2, 3]
        v = np.vstack([m.vertices for m in parts if m.visual.material.name == finish])
        r = np.linalg.norm(v[:, :2] - pivot, axis=1)
        # The third jewel is recessed below the top of the plate.
        # Restrict the sample to its own bearing, away from the dial side.
        floor = -1.465 if name == "third" else -0.79
        result.append((name, pivot, r[(v[:, 2] > floor) & (r < 1.2)].max()))
    return result


def mouth_radii(mesh):
    # Search 36 spokes for the first return to the top face.
    a = np.arange(36) * np.pi / 18
    r = np.arange(0.24, 0.801, 0.005)
    pts = (
        np.array([v[:2] for v in SEATS.values()])[:, None, None, :]
        + np.c_[np.sin(a), np.cos(a)][None, :, None, :] * r[None, None, :, None]
    )
    level = sample(mesh, pts.reshape(-1, 2))[1].reshape(pts.shape[:-1])
    reached = level >= -1.006
    assert reached.any(axis=2).all()
    return np.median(r[reached.argmax(axis=2)], axis=1)


def measure(image, i, cam, mesh, bearings, bores, writer):
    scale = np.linalg.inv(cam[:2])
    for name, at, radius, xy in [(*b, PLATE[i][j]) for j, b in enumerate(bearings)] + [
        (f"mouth-{j + 1}", np.array([x, y]), bores[slot], MOUTHS[i][slot])
        for slot, (j, (x, y, r)) in enumerate(SEATS.items())
    ]:
        profile, signal = edge(image, xy, scale, (0, 0))
        ix = (profile > 0.29) & (profile < 1.08)
        boundary = profile[ix][np.argmax(np.gradient(signal)[ix])]
        miss = np.linalg.norm((at - cam[2]) @ scale - xy)
        depth = sample(mesh, at[None, :])[1][0] if name.startswith("mouth") else None
        writer.writerow(
            [
                i,
                name,
                *xy,
                *np.round(at, 4),
                round(miss, 3),
                round(boundary, 4),
                round(radius, 4),
                round(radius - boundary, 4),
                round(depth, 4) if depth is not None and np.isfinite(depth) else "",
            ]
        )


def main(dtk, video, out):
    scene = trimesh.load_scene(MODEL, process=False)
    mesh = np.concatenate([m.triangles for m in verts(scene, "plate")])
    bearings = radii(scene)
    bores = mouth_radii(mesh)
    with (out / "setting-profile.csv").open("w") as f:
        profiles(dtk, video, csv.writer(f))
    with (
        (out / "bed-edges.csv").open("w") as f,
        (out / "bed-features.csv").open("w") as g,
    ):
        edges, measurements = csv.writer(f), csv.writer(g)
        edges.writerow(["photo", "edge", "point", "x", "y", "offset_px", "skin_px"])
        measurements.writerow(
            [
                "photo",
                "feature",
                "x",
                "y",
                "model_x",
                "model_y",
                "position_px",
                "photo_r",
                "model_r",
                "delta_r",
                "floor_z",
            ]
        )
        for i in [46, 34, 36]:
            cam = axes(i)
            image = read(i, dtk)
            contours(mesh, i, cam, edges)
            measure(image, i, cam, mesh, bearings, bores, measurements)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], Path(sys.argv[3]))
