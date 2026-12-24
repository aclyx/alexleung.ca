"""Reproject held-out film features through the matching service plate.
Run at the repository root with Python, NumPy, trimesh and Node.
No source images required, coordinates from full DTK 39 and 42.
"""

import csv
import json
import subprocess
import sys

import numpy as np
import trimesh


def h(a):
    return np.column_stack([a, np.ones(len(a))])


def fit(src, dst, kind):
    if kind == "affine":
        return np.linalg.lstsq(h(src), dst, rcond=None)[0]
    U = src - src.mean(0)
    V = dst - dst.mean(0)
    l, e, r = np.linalg.svd(U.T @ V)
    if np.linalg.det(l @ r) < 0:
        l[:, -1] *= -1
        e[-1] *= -1
    A = l @ r * e.sum() / (U * U).sum()
    assert np.linalg.det(A) > 0
    return np.vstack((A, dst.mean(0) - src.mean(0) @ A))


def model_points():
    scene = trimesh.load_scene("public/assets/moonwatch/movement.glb", process=False)
    axes = np.array(
        [
            scene.graph[k][0][:2, 3]
            for k in (
                "center",
                "counter",
                "settingIdler",
                "motion",
                "yoke",
                "hourRecorder",
                "fourth",
            )
        ]
    )
    # Yoke origin and idler are positioned independently of the fold.
    data = json.loads(
        subprocess.check_output(
            [
                "node",
                "--input-type=module",
                "-e",
                'import {pivots,keyless,recorderMarks} from "./src/features/moonwatch/mechanism.ts"; console.log(JSON.stringify([pivots.barrel,recorderMarks.aperture]))',
            ]
        )
    )
    parts = []
    for n in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[n] == "hourSlide":
            M, k = scene.graph[n]
            parts.append(scene.geometry[k].copy().apply_transform(M).vertices[:, :2])
    return axes, np.vstack(parts), np.array(data)


a, slide, targets = model_points()
ref39 = np.array(
    [[541, 404], [732, 494], [732, 428], [645, 349], [906, 369], [426, 569], [357, 296]]
)
ref42 = np.array(
    [[538, 409], [724, 505], [725, 436], [641, 355], [900, 380], [420, 569], [357, 300]]
)
out = csv.writer(sys.stdout)
out.writerow(
    ["second", "group", "x", "y", "fit", "error_in_player_px", "axis_rms_in_source_px"]
)
for second, crop, points in [
    (271, [[295, 223], [232, 314]], [[432, 389], [411, 365]]),
    (272, [[293, 220], [230, 313]], [[390, 359], [413, 344], [451, 402], [431, 417]]),
    (291, [[294, 225], [395, 278]], []),
]:
    ref = ref42 if second == 291 else ref39
    idx = [0, 1 if second == 291 else 5]
    # Same-frame two-point transfer ties the original still to the traced crop.
    transfer = fit(ref[idx], np.array(crop), "similarity")
    for label, keys in [
        ("original", idx),
        ("registers", [0, 1, 5, 6]),
        ("setting", [0, 1, 2, 3, 4]),
        ("combined", list(range(7))),
    ]:
        for method in (
            ["similarity"] if label == "original" else ["similarity", "affine"]
        ):
            m = fit(a[keys], ref[keys], method)
            rms = np.sqrt(np.mean(np.sum((h(a[keys]) @ m - ref[keys]) ** 2, axis=1)))

            def project(X, m=m, transfer=transfer):
                return h(h(X) @ m) @ transfer

            def add(group, p, d, second=second, label=label, method=method, rms=rms):
                out.writerow(
                    [
                        second,
                        group,
                        *p,
                        label + "-" + method,
                        round(d, 3),
                        round(rms, 3),
                    ]
                )

            for pt in points:
                add("slide", pt, np.linalg.norm(project(slide) - pt, axis=1).min())
            if second != 272:
                pt = [295, 347] if second == 271 else [294, 349]
                for kind, p in zip(("arbor", "plate opening"), project(targets)):
                    add(kind, pt, np.linalg.norm(p - pt))
