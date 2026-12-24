"""Check the effect of camera angle on the .004 rear-view residuals.

From the repository root run python scripts/moonwatch/evidence/perspective.py
with NumPy, SciPy and the project's Node. The inputs are the exported solids
and the same 17 manual position picks as the affine test in verify.mjs.
"""
import json
import subprocess

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation


def project(model, params):
    # Pinhole, square pixels, principal point at the center of the 1100px
    # image. Keep the watch rigid and vary only camera pose and scale.
    a, b, c, x, y, distance, scale = params
    points = Rotation.from_euler("xyz", [a, b, c]).apply(model)
    depth = distance / (distance + points[:, 2:])
    return (points[:, :2] * scale + [x, y]) * depth + 550


def estimate(model, image, use):
    def residual(v):
        return (project(model, v)[use] - image[use]).ravel()

    # Start on either side of both tilt axes. These wide bounds describe
    # the framing of this crop. They are not a measured lens calibration.
    fits = [
        least_squares(
            residual, [a, b, np.pi / 2, 0, -30, 140, 15.6],
            bounds=([-1, -1, 1, -60, -90, 35, 12], [1, 1, 2, 60, 60, 500, 20]),
        )
        for a in [-0.35, 0.35] for b in [-0.32, 0.32]
    ]
    best = min(fits, key=lambda fit: fit.cost)
    if not best.success:
        raise ValueError(best.message)
    return best.x


def rms(values):
    return np.sqrt(np.mean(np.square(values)))


def macro_lens(model, image):
    """Fit the in-app lens to the 17 movement centers and six caseback notches."""
    theta = np.deg2rad(np.arange(30, 360, 60) - 5.6)
    # The datum halfway across the radial cut is above the recessed floor.
    rim = np.column_stack((16.8 * np.sin(theta), -16.8 * np.cos(theta), np.full(6, -2.5)))
    slots = [[823, 617], [593, 778], [330, 679], [274, 420], [519, 248], [794, 352]]
    points = np.vstack((model, rim))
    picks = np.vstack((image, slots))
    ids = np.arange(len(points))
    pose = estimate(points, picks, ids)
    offsets = np.linalg.norm(project(points, pose) - picks, axis=1)
    print(f"Macro lens RMS at 1100 square, mechanism {rms(offsets[:17]):.3f}, "
          f"slots {rms(offsets[17:]):.3f}, max {max(offsets):.3f}")
    held = []
    for i in ids:
        partial = estimate(points, picks, ids[ids != i])
        held.append(np.linalg.norm(project(points, partial)[i] - picks[i]))
    print(f"Macro leave-one-out RMS {rms(held):.3f}, max {max(held):.3f}")
    a, b, c, x, y, distance, scale = pose
    # Rotate the full image counterclockwise and crop 624 square at (208,240).
    # Camera coordinates are right-handed, with +Z looking out of the dial back.
    rotation = Rotation.from_euler("xyz", [a, b, c]).as_matrix() @ np.diag([1, -1, -1])
    axis = -rotation[2]
    roll = np.arcsin(rotation[1, 1] / np.sqrt(1 - axis[1]**2))
    print("Macro axis", np.round(axis, 6), f"roll {roll:.7f}")
    print(f"Offset {-y / scale:.6f}, {-x / scale:.6f}, {distance:.3f}. "
          f"Zoom {52.8 * scale / 624:.6f}")
    return pose


def measure():
    report = subprocess.check_output(
        ["node", "scripts/moonwatch/verify.mjs", "--landmarks"], text=True
    )
    records = json.loads(report.split("CAMERA ")[-1])
    if len(records) != 17:
        raise ValueError("Check the four anchors and thirteen comparison points")
    model = np.array([row["xyz"] for row in records])
    image = np.array([row["pixel"] for row in records])
    macro_lens(model, image)
    indices = np.arange(len(records))
    params = estimate(model, image, indices[:4])
    error = np.linalg.norm(project(model, params) - image, axis=1)
    print(f"Four anchors, RMS {rms(error[:4]):.3f} px")
    print(f"Thirteen other points, RMS {rms(error[4:]):.3f} px")
    print(f"Camera distance {params[5]:.3f} model units (upper bound 500)")
    # Leave each point out of its own camera fit. This is a sensitivity
    # check on this one image, not a second set of photographs.
    held = []
    for i, record in enumerate(records):
        params = estimate(model, image, indices[indices != i])
        delta = project(model, params)[i] - image[i]
        held.append(np.linalg.norm(delta))
        print(f"{record['name']:27} {record['solid']:14} {held[-1]:.3f} px")
    print(f"Leave-one-out RMS {rms(held):.3f} px at 1100 x 1100")


if __name__ == "__main__":
    measure()
