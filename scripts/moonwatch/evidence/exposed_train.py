"""DTK 23 against the exported movement. Photo pixels and the matching
880px orthographic inspection camera are separate coordinate systems.
Do not confuse these marks with independent depth or diameter readings.
"""

import csv
import sys

import numpy as np
import trimesh
from assembly import MODEL
from bridge_service import homography, project

s = trimesh.load_scene(MODEL, process=False)


def axis(name):
    return s.graph[name][0][:2, 3]


def seat(group, name):
    f = s.graph.transforms.edge_data[s.graph.transforms.parents[group], group][
        "metadata"
    ]["fittings"]
    p = next(x for x in f if x["title"] == name)
    return np.array([p["x"], p["y"]])


# First five points register the plate. Each remaining mark is excluded
# from the camera. Some of these picks were used to design the part.
items = [
    ("Centre bushing", 528, 383, axis("center")),
    ("Third wheel jewel", 395, 415, axis("third")),
    ("Five-spoke drive", 361, 515, axis("drive")),
    ("Barrel arbor", 463, 190, axis("barrel")),
    ("Transfer jewel", 647, 357, axis("transfer")),
    ("Brake post", 417, 265, axis("brakePivot")),
    ("Spring screw", 580, 253, seat("levers", "Runner friction spring screw")),
    ("Train bridge rim screw", 201, 204, seat("bridge", "Train bridge rim screw")),
    ("Inner bridge screw", 820, 315, seat("bridge", "Inner bridge screw")),
    ("Outer ledge screw", 216, 630, seat("bridge", "Outer ledge fixing")),
    ("Intermediate jewel", 437, 612, axis("intermediate")),
    (
        "Intermediate bridge screw",
        428,
        748,
        seat("intermediateBridge", "Train bridge screw"),
    ),
    (
        "Pallet bridge screw by wheel",
        580,
        546,
        seat("escapeBridge", "Lower escapement bridge screw"),
    ),
    (
        "Pallet bridge screw at rim",
        680,
        741,
        seat("escapeBridge", "Upper escapement bridge screw"),
    ),
    ("Escape jewel", 551, 638, axis("escape")),
    ("Pallet pivot", 600, 689, axis("fork")),
    ("Lower balance bearing", 633, 612, axis("balance")),
]
model = np.array([p for *_, p in items])
photo = np.array([[x, y] for _, x, y, _ in items])
design = np.c_[model, np.ones(len(model))]
fit = np.linalg.lstsq(design[:5], photo[:5], rcond=None)[0]
projected = design @ fit
up = np.array([-130, -167]) / np.hypot(130, 167)
cam = 440 + (model - [0.25, 0.32]) @ np.array([[up[1], -up[0]], [-up[0], -up[1]]]) * (
    440 / 14.32
)
out = csv.writer(sys.stdout)
out.writerow(
    [
        "name",
        "role",
        "photo_x",
        "photo_y",
        "render_x",
        "render_y",
        "fitted_x",
        "fitted_y",
        "miss_px",
        "wide_x",
        "wide_y",
        "wide_miss_px",
        "wide_affine_px",
    ]
)
for i, (n, x, y, _) in enumerate(items):
    miss = np.linalg.norm(photo[i] - projected[i])
    # Sensitivity to the choice of camera. Exclude this point and fit
    # both an affine and a projective map across the whole movement.
    keep = np.arange(len(items)) != i
    wide = project(homography(model[keep], photo[keep]), [model[i]])[0]
    linear = design[i] @ np.linalg.lstsq(design[keep], photo[keep], rcond=None)[0]
    out.writerow(
        [
            n,
            "control" if i < 5 else "check",
            x,
            y,
            *cam[i].round(2),
            *projected[i].round(2),
            round(miss, 2),
            *wide.round(2),
            round(np.linalg.norm(wide - photo[i]), 2),
            round(np.linalg.norm(linear - photo[i]), 2),
        ]
    )
