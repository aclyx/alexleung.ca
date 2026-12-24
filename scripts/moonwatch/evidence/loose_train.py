"""DTK 27 and 33, loose-wheel projections independent of the in-app cameras.

Run from the project root. Supply a verified DTK folder, the corresponding
train-reach CSV from tools/train-reach.py, and a new JSON path.
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from barrel_edge import read, unit, verts
from PIL import Image
from scipy.ndimage import map_coordinates
from train_stack import loose, pinion
from train_wheels import EXTRA, profile


def phase(image, center, a, b, angle):
    # Choose a spoke orientation using the outer halves of all five
    # openings. Keep the tip picks out of this fit. The pressed position
    # of each web relative to its pinion is unknown.
    r, _g, blue = np.asarray(image, dtype=float).transpose(2, 0, 1)
    d = np.arange(0, 360, 0.25)
    dirs = unit(d) @ np.diag([a, b]) @ unit(np.array([angle, angle - 90]))
    p = center + dirs[:, None, :] * np.arange(0.50, 0.701, 0.025)[None, :, None]
    c = map_coordinates(r - blue, p.transpose(2, 0, 1)[::-1], order=1)
    k = np.mean(np.clip((c - 12) / 50, 0, 1), axis=1)
    score = k @ np.exp(5j * np.deg2rad(d))
    return float(np.angle(score) / 5)


def intermediate(scene, image):
    axis = scene.graph["intermediate"][0][:2, 3]
    full = list(verts(scene, "intermediate"))

    def face(mat):
        points = np.vstack([m.vertices for m in full if m.visual.material.name == mat])
        radius = np.linalg.norm(points[:, :2] - axis, axis=1)
        tip = points[radius > radius.max() - 1e-5, 2]
        return float(radius.max()), float(tip.min()), float(tip.max())

    radius, low, high = face("brass")
    mid = (low + high) / 2
    rear = max(m.vertices[:, 2].max() for m in full)
    end = face("steel")[2]
    readings = []
    for cut in [13, 18, 23]:
        xy, m, *_ = profile(image, EXTRA["detached"], cut)
        _, (a, b), axes = np.linalg.svd(m)
        direction = axes[1] if axes[1, 0] < 0 else -axes[1]
        major = np.array([-direction[1], direction[0]])
        angle = np.rad2deg(np.arctan2(*major[::-1]))
        scale = np.sqrt(a**2 - b**2)
        for case in range(6):
            point = pinion(loose(image, case)[1], 16)[0]
            # Centre and two neighbouring plausible end marks. DTK 27
            # does not show the end of the staff behind the larger rim.
            for idx, q in enumerate([[446, 166], [448, 166], [445, 169]]):
                readings.append(
                    [
                        cut,
                        case,
                        idx,
                        *[(p - xy) @ direction / scale for p in (q, point)],
                        *[(p - xy) @ major for p in (q, point)],
                    ]
                )
                if (cut, case, idx) == (18, 2, 0):
                    frame = {
                        "cx": xy[0],
                        "cy": xy[1],
                        "a": a,
                        "b": b,
                        "degrees": angle,
                        "wheel_z": mid,
                        "model_radius": radius,
                    }
                    marks = {"rear": q, "pinion": point.tolist()}
    return (
        frame,
        marks,
        {"rear": (rear - mid) / radius, "pinion": (end - mid) / radius},
        readings,
    )


def main(directory, source, path):
    scene = trimesh.load_scene(MODEL, process=False)
    frames = {}
    for i in [27, 33]:
        read(i, directory)
    im = Image.open(directory / "27.jpg").convert("RGB")
    p, marks, measures, estimates = intermediate(scene, im)
    frames["intermediate"] = {
        **p,
        "tip": marks,
        "ratios": measures,
        "photo": 27,
        "trials": estimates,
    }
    with source.open() as f:
        for row in csv.DictReader(f):
            if row["cut"] != "185":
                continue
            name = row["wheel"]
            item = frames.setdefault(
                name,
                {
                    **{
                        x: float(row[x])
                        for x in (
                            "cx",
                            "cy",
                            "a",
                            "b",
                            "degrees",
                            "model_radius",
                            "wheel_z",
                        )
                    },
                    "tip": {},
                    "ratios": {},
                    "photo": 33,
                },
            )
            item["tip"][row["face"]] = [float(row[k]) for k in ("tip_x", "tip_y")]
            item["ratios"][row["face"]] = float(row["model_ratio"])
    for name, r in frames.items():
        c = np.array([r["cx"], r["cy"]])
        img = Image.open(
            directory / ("27.jpg" if name == "intermediate" else "33.jpg")
        ).convert("RGB")
        r["phase"] = phase(img, c, r["a"], r["b"], r["degrees"])
        d = unit(r["degrees"] - 90)
        height = np.sqrt(r["a"] ** 2 - r["b"] ** 2)
        r["projected"] = {
            k: (c + d * height * v).tolist() for k, v in r["ratios"].items()
        }
        r["observed"] = {k: float((v - c) @ d / height) for k, v in r["tip"].items()}
        r["error"] = {
            k: float(np.linalg.norm(np.array(r["projected"][k]) - v))
            for k, v in r["tip"].items()
        }
        print(
            name,
            round(r["phase"], 3),
            *[f"{k} {v:.3f}/{r['observed'][k]:.3f}" for k, v in r["ratios"].items()],
        )
    path.write_text(json.dumps(frames, indent=2) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:4]))
