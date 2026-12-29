"""Compare the installed and detached intermediate pinion and open center pipe.

Usage from the checkout: python scripts/moonwatch/evidence/train_stack.py DTK
The source photos are checked against the project's service manifest. The
mounted pinion arc is deliberately short. It cannot establish a tooth count.
"""

import csv
import sys
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from barrel_edge import read, unit, verts
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.signal import find_peaks
from train_wheels import EXTRA, RIMS, profile

# Consecutive picks on the STEEL face, excluding dark bevels and gold tips.
# Coordinates on the 5x and 4x service crops, converted to source pixels.
tips = {
    25: np.array(
        [
            [531, 263],
            [531, 310],
            [515, 359],
            [484, 396],
            [443, 415],
            [395, 418],
            [349, 407],
            [314, 378],
        ]
    )
    / 5
    + [355, 565],
    27: None,
}


def loose(image, threshold):
    # Trace the ten clear tips on the right and lower arcs by colour.
    # Use the same arc and centre for every candidate tooth count.
    red, green, blue = np.asarray(image, float).transpose(2, 0, 1)
    contrast = np.minimum(green - 89, 29 - (red - blue))
    origin = [498, 225]
    angles = np.arange(-100, 230, 0.25)
    r = np.arange(37, 77, 0.1)
    xy = origin + unit(angles)[:, None, :] * r[None, :, None]
    # Report in the original pick grid, sampling the JPEG at its native
    # pixel centres. The reduced PDF object is 800 px wide.
    sample = (xy + 0.5) * (image.width / 1080) - 0.5
    scan = map_coordinates(contrast, sample.transpose(2, 0, 1)[::-1], order=1)
    edge = np.max(np.where(scan > threshold, r, 0), axis=1)
    peaks = find_peaks(gaussian_filter1d(edge, 3), prominence=2, distance=56)[0]
    peaks = peaks[(angles[peaks] > -64) & (angles[peaks] < 165)]
    assert len(peaks) == 10
    detected = origin + unit(angles[peaks]) * edge[peaks, None]
    # Metal against gold on the upper and left edges has little contrast.
    # Mark four additional tips by hand. Leave the staff sector unused.
    manual = np.array([[518, 187], [604, 197], [277, 420], [303, 341]]) / 4 + [373, 123]
    return detected, np.vstack([manual[:2], detected, manual[2:]])


centers = {25: [542.6, 387], 28: [542.8, 386.4], 31: [546.5, 378.8]}


def pinion(points, n):
    design = np.c_[np.ones(len(points)), unit(np.arange(len(points)) * 360 / n)]
    pred = []
    for j in range(len(points)):
        keep = np.arange(len(points)) != j
        pred.append(
            design[j] @ np.linalg.lstsq(design[keep], points[keep], rcond=None)[0]
        )
    center, *basis = np.linalg.lstsq(design, points, rcond=None)[0]
    radii = np.linalg.svd(basis, compute_uv=False)
    return center, radii, np.sqrt(np.mean(np.sum((pred - points) ** 2, axis=1)))


def pipe(photo, center):
    # Median profile suppresses local reflections. The first upslope
    # locates the bore. The next downslope bounds the bright lip.
    r = np.arange(0, 17, 0.05)
    xy = center + unit(np.arange(360))[:, None, :] * r[None, :, None]
    light = map_coordinates(photo, xy.transpose(2, 0, 1)[::-1], order=1)
    trace = np.median(light, axis=0)
    dark = trace[:80].mean()
    peak = trace[(r >= 10) & (r < 13)].max()
    trough = trace[(r >= 13) & (r < 16.5)].min()
    assert peak - dark > 70 and peak - trough > 20
    for t in [0.35, 0.5, 0.65]:
        inner = r[trace >= dark + (peak - dark) * t][0]
        outer = r[(r > 12) & (trace <= trough + (peak - trough) * t)][0]
        yield t, inner, outer


def main(directory):
    scene = trimesh.load_scene(MODEL, process=False)
    out = csv.writer(sys.stdout)
    out.writerow(
        [
            "feature",
            "source",
            "variant",
            "cx",
            "cy",
            "r1",
            "r2",
            "reference_r",
            "ratio1",
            "ratio2",
            "prediction_rms",
        ]
    )

    def emit(feature, source, variant, center, radii, ref, error=""):
        out.writerow(
            [
                feature,
                source,
                variant,
                *np.round([*center, *radii, ref, *np.divide(radii, ref)], 5),
                error,
            ]
        )

    for i, points in tips.items():
        read(i, directory)
        spec = RIMS["intermediate"] if i == 25 else EXTRA["detached"]
        image = Image.open(directory / f"{i}.jpg").convert("RGB")
        _, basis, *_ = profile(image, spec, 18)
        ref = np.linalg.svd(basis, compute_uv=False)[0]
        trials = [("pinion", points)] if i == 25 else []
        if i == 27:
            for t in range(6):
                arc, full = loose(image, t)
                trials.extend([(f"arc-{t}", arc), (f"extended-{t}", full)])
        for label, marks in trials:
            for n in [14, 15, 16, 17, 18]:
                center, radii, error = pinion(marks, n)
                emit(label, i, n, center, radii, ref, round(error, 4))
    # Normalize the three pipe observations to their local bushing
    # outer radius at 25 and 28, and the wheel's major radius at 31.
    for i, center in centers.items():
        photo = read(i, directory)
        if i == 31:
            _, basis, *_ = profile(
                Image.open(directory / "31.jpg").convert("RGB"), RIMS["center"], 18
            )
            ref = np.linalg.svd(basis, compute_uv=False)[0]
        else:
            ref = 26
        for shift in [[0, 0], [-0.5, 0], [0.5, 0], [0, -0.5], [0, 0.5]]:
            c = np.add(center, shift)
            for t, a, b in pipe(photo, c):
                emit("pipe", i, t, c, [a, b], ref)

    def section(group, z):
        xy = scene.graph[group][0][:2, 3]
        pts = np.concatenate([m.vertices for m in verts(scene, group)])
        r = np.linalg.norm(pts[abs(pts[:, 2] - z) < 1e-5, :2] - xy, axis=1)
        return np.array([r.min(), r.max()])

    # Read actual exposed faces, including both edges of the steel pipe.
    pipe_r = section("center", 2.145)
    emit("pipe", "model", "wheel", [0, 0], pipe_r, section("center", 1.888)[1])
    emit("pipe", "model", "bushing", [0, 0], pipe_r, section("centerBridge", 2.126)[1])
    # Read the two faces from the actual solids, independent of
    # which level the viewer uses as a label anchor.
    axis = scene.graph["intermediate"][0][:2, 3]

    def radius(finish):
        points = np.vstack(
            [
                m.vertices
                for m in verts(scene, "intermediate")
                if m.visual.material.name == finish
            ]
        )
        return np.linalg.norm(points[:, :2] - axis, axis=1).max()

    outer = radius("steel")
    emit(
        "pinion",
        "model",
        16,
        scene.graph["intermediate"][0][:2, 3],
        [outer, outer],
        radius("brass"),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
