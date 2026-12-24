"""DTK 30 and the second 3861 service at 5:40, checked against the exported train bridge.

Run from the repo root with the verified DTK directory, frame-340.png and
an output directory. The pocket edge picks are manual. The depth and
running clearances used in the model are not measurements of the watch.
"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from balance_layers import sample
from barrel_edge import read, rectify, verts
from bridge_service import camera, measured, project
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares

# Measured on the unscaled 1080 x 607 underside photograph, y down.
CENTRES = {
    "center": (498, 299),
    "third": (558, 224),
    "fourth": (637, 236),
    "arbor": (381, 202),
    "transfer": (447, 367),
}
ARCS = {
    "center": [
        (403, 317),
        (401, 295),
        (406, 267),
        (415, 248),
        (435, 226),
        (454, 214),
        (480, 206),
        (500, 205),
        (519, 206),
    ],
    "third": [
        (527, 205),
        (538, 195),
        (553, 191),
        (570, 192),
        (581, 200),
        (591, 212),
        (593, 227),
        (586, 247),
    ],
}


def bridge_axes(scene):
    return {k: scene.graph[k][0][:2, 3] for k in CENTRES}


def underside(directory, out):
    assert read(30, directory).shape[:2] == (607, 1080)
    # This face has been turned over. Fit the five named axes with a
    # single affine camera. Leave each out in turn for the error estimate.
    scene = trimesh.load_scene(MODEL, process=False)
    design = np.c_[list(bridge_axes(scene).values()), np.ones(5)]
    xy = np.array(list(CENTRES.values()))

    def fit(use):
        return np.linalg.lstsq(design[use], xy[use], rcond=None)[0]

    camera30 = fit(np.arange(5))
    inv = np.linalg.inv(np.c_[camera30, [0, 0, 1]])
    with (out / "underside-centres.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(["axis", "x", "y", "fit_px", "held_out_px"])
        for i, (name, pt) in enumerate(CENTRES.items()):
            errors = [
                np.linalg.norm(design[i] @ cam - pt)
                for cam in (camera30, fit(np.arange(5) != i))
            ]
            w.writerow([name, *pt, *np.round(errors, 4)])
    # Locate the actual edge where the low face first returns. The scan
    # includes the eye and the through-hole adjacent to the runner spring.
    tri = np.concatenate(
        [mesh.triangles for g in ("bridge", "centerBridge") for mesh in verts(scene, g)]
    )
    with (out / "underside-profile.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "pocket",
                "photo_x",
                "photo_y",
                "angle_rad",
                "photo_r",
                "mesh_r",
                "difference",
                "inside_z",
                "outside_z",
            ]
        )
        for name, picks in ARCS.items():
            axis = scene.graph[name][0][:2, 3]
            v = project(inv, picks) - axis
            r = np.linalg.norm(v, axis=1)
            direction = v / r[:, None]
            scan = np.arange(np.median(r) - 0.45, np.median(r) + 0.45, 0.001)
            points = axis + direction[:, None, :] * scan[:, None]
            low = sample(tri, points.reshape(-1, 2))[0].reshape(len(r), -1)
            for i, row in enumerate(low):
                edge = np.flatnonzero(row < 1.1)[0]
                d = scan[edge]
                assert edge >= 50 and edge + 50 < len(row)
                roof, land = row[edge - 50], row[edge + 50]
                assert (
                    abs(land - 1.046) < 1e-5
                    and abs(roof - (1.363 if name == "center" and i == 1 else 2.066))
                    < 1e-5
                )
                w.writerow(
                    [
                        name,
                        *picks[i],
                        *np.round(
                            [np.arctan2(*v[i, ::-1]), r[i], d, d - r[i], roof, land], 5
                        ),
                    ]
                )


def crown(directory, out):
    """Hold out both pairs of ports. The wheel face is below the bridge plane."""
    gray = read(30, directory)
    scene = trimesh.load_scene(MODEL, process=False)
    wheel = scene.graph["windingWheel"][0][:2, 3]
    centre = np.append(wheel, 1)
    design = np.c_[list(bridge_axes(scene).values()), np.ones(5)]
    xy = np.array(list(CENTRES.values()))
    # Opposite port pairs measured separately on DTK 30.
    ports = np.array([[[306, 379], [354, 358]], [[319, 344], [339, 392]]])
    with (out / "underside-wheel.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "omitted",
                "port_pair",
                "observed_x",
                "observed_y",
                "projected_x",
                "projected_y",
                "miss_px",
            ]
        )
        for j, label in enumerate(["none", *CENTRES]):
            use = np.arange(5) != j - 1
            camera30 = np.linalg.lstsq(design[use], xy[use], rcond=None)[0]
            if not j:
                axes = camera30[:2]
            for pair, observed in zip(("large", "small"), ports.mean(1), strict=True):
                expected = centre @ camera30
                w.writerow(
                    [
                        label,
                        pair,
                        *observed,
                        *expected.round(3),
                        round(np.linalg.norm(expected - observed), 3),
                    ]
                )
    # Compare orientation frequencies in the less obscured sector. Check
    # sensitivity to centring and to the apparent shape of the rim.
    omega = np.arange(3600) * np.pi / 1800
    uv = np.stack([np.cos(omega), np.sin(omega)], axis=1)
    # Use the dark concentric boundary of the fixed disc to estimate
    # a local ellipse independently of the teeth and the five axes.
    radii = np.arange(47, 59, 0.1)
    scan = uv[:, None, :] * radii[None, :, None] + [330, 369]
    samples = map_coordinates(gray, scan.transpose(2, 0, 1)[::-1], order=1)
    edge = uv * radii[np.argmin(samples, axis=1)][:, None] + [330, 369]

    def residual(v):
        x, y, rx, ry, shear = v
        r = (edge - [x, y]) @ np.array([[1 / rx, shear / rx], [0, 1 / ry]])
        return (np.linalg.norm(r, axis=1) - 1) * rx

    x, y, rx, ry, shear = least_squares(
        residual, [330, 369, 53, 53, 0], loss="soft_l1", f_scale=0.55
    ).x
    local = np.array([[1, -shear * ry / rx], [0, ry / rx]])
    print(
        "Disc centre, semi-axes and shear",
        np.round([x, y, rx, ry, shear], 4),
        file=sys.stderr,
    )
    with (out / "underside-counts.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "centre_x",
                "centre_y",
                "camera",
                "inner_radius_px",
                "peak",
                *range(40, 46),
            ]
        )
        for name, transform in (
            ("five axes", axes / np.sqrt(abs(np.linalg.det(axes)))),
            ("circular", np.eye(2)),
            ("local disc", local),
        ):
            rays = uv @ transform
            angles = np.rad2deg(np.arctan2(rays[:, 1], rays[:, 0])) % 360
            keep = (angles > 265) | (angles < 119)
            for point in [*ports.mean(1), ports.mean((0, 1))]:
                for lo in [74, 76, 78]:
                    p = (
                        rays[:, None, :] * np.arange(lo, lo + 8, 0.4)[None, :, None]
                        + point
                    )
                    light = map_coordinates(
                        gray, p.transpose(2, 0, 1)[::-1], order=1
                    ).mean(axis=1)
                    band = gaussian_filter(light, 6, mode="wrap") - gaussian_filter(
                        light, 65, mode="wrap"
                    )
                    strength = np.abs(
                        np.mean(
                            band[keep]
                            * np.exp(1j * np.outer(np.arange(40, 46), omega[keep])),
                            axis=1,
                        )
                    )
                    w.writerow(
                        [*point, name, lo, 40 + np.argmax(strength), *strength.round(4)]
                    )


def stripes(directory, frame, out):
    with Path(__file__).with_name("bridge-source-hashes.csv").open() as f:
        expected = next(row for row in csv.DictReader(f) if row["source"] == "340")
    assert sha256(frame.read_bytes()).hexdigest() == expected["sha256"]
    marks, roles = measured()
    *_, correct = rectify(read(28, directory), 28, marks[28], 205, (0, 0))
    inverse = np.linalg.inv(camera(marks, roles, 340)[1])

    def back(q):
        return correct(project(inverse, q))

    gray = np.array(Image.open(frame).convert("L"), float)
    y, x = np.indices(gray.shape)
    # The transverse grain reverses its slope across a stripe. Estimate
    # the dominant period of that orientation in bridge coordinates.
    gy, gx = np.gradient(gaussian_filter(gray, 0.7) - gaussian_filter(gray, 2.4))
    with (out / "underside-stripes.csv").open("w") as f:
        w = csv.writer(f)
        w.writerow(["brightness", "samples", "cycles_per_unit", "period", "phase_pi"])
        for cut in (128, 138, 148):
            use = (
                (gaussian_filter((gray > cut).astype(float), 4) > 0.961)
                & (gray > 150)
                & (gray < 251)
                & (y > 10)
                & (x > 12)
                & (x < gray.shape[1] - 20)
                & (y < gray.shape[0] - 12)
            )
            p = np.c_[x[use], y[use]]
            q = back(p)
            u, v = q.T
            xx, xy = (back(p + [1, 0]) - q).T
            yx, yy = (back(p + [0, 1]) - q).T
            dx = (gx[use] * yy - gy[use] * xy) / (xx * yy - xy * yx)
            dy = (gy[use] * xx - gx[use] * yx) / (xx * yy - xy * yx)
            power = dx * dx + dy * dy
            keep = (
                ((dx * dx - dy * dy) / (power + 1e-6) < -0.20)
                & (abs(v) < 13)
                & (abs(u) < 13)
            )
            weight = (np.clip(power / 50000, 0, 1) * dx * dy / (power + 1e-6))[keep]
            freq = np.arange(0.22, 0.51, 0.002)
            spec = np.array(
                [np.sum(weight * np.exp(-2j * np.pi * t * u[keep])) for t in freq]
            )
            index = np.argmax(abs(spec))
            w.writerow(
                [
                    cut,
                    len(weight),
                    *np.round(
                        [freq[index], 1 / freq[index], np.angle(spec[index]) / np.pi], 5
                    ),
                ]
            )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    source, frame, output = map(Path, sys.argv[1:])
    output.mkdir(exist_ok=True)
    underside(source, output)
    crown(source, output)
    stripes(source, frame, output)
