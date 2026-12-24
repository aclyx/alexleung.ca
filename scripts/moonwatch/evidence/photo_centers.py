"""Check the frozen Macro camera against remeasured centers on review photo 5.

Run from the repository root with the original 2100 square JPEG as the only
argument. The script reads the photograph locally and writes no image assets.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares

from perspective import project, rms


# Approximate center and semiaxes selected on the image alone. Coordinates
# use the 624 px upright crop at (208,240) after scaling to 1100 square.
# Measurement order follows verify.mjs --landmarks.
SEEDS = {
    "Minute counter": (206.5, 304, 9.4, 10),
    "Drive": (416.5, 301.5, 2.8, 3.2),
    "Balance cock screw": (229.6, 110.2, 13.1, 14),
    "Cam screw": (310.5, 456.4, 16.4, 17.3),
    "Runner": (314.3, 302.7, 9.4, 10.1),
    "Balance": (330, 183, 10.3, 11.4),
    "Coupling": (372.3, 373, 7.4, 7.7),
    "Cap screw": (402.2, 422, 8.4, 9.3),
    "Hammer": (258.3, 475, 5.5, 5.9),
    "Brake screw": (313.2, 393, 16, 17.6),
    "Chronograph bridge screw": (233.4, 216.3, 13, 14.5),
    "Lower left screw": (219.4, 449.8, 17, 18),
    "Lower right screw": (440.4, 443, 12.6, 13.7),
    "Lower lever screw": (463, 385, 15.6, 17),
    "Small bridge jewel": (260.4, 270.1, 6.4, 7.6),
    "Left bridge screw": (164, 225, 12, 14),
    "Upper right screw": (447.8, 197, 12.6, 13.6),
}

# Freeze the pose before looking at the second set of marks. The camera
# calibration and controls in perspective.py remain independently repeatable.
def macro_projection(model):
    from scipy.spatial.transform import Rotation

    axis = np.asarray([-.3881, -.096544, .916547])
    axis /= np.linalg.norm(axis)
    right = np.cross([0, 1, 0], axis)
    right /= np.linalg.norm(right)
    up = np.cross(axis, right)
    view = Rotation.from_euler("z", .0612225).as_matrix() @ np.stack([right, up, axis])
    distance = 114.727
    transform = np.stack([view[1], view[0], -view[2]]) @ np.diag([1, -1, -1])
    angles = Rotation.from_matrix(transform).as_euler("xyz")
    scale = 1.440266 * 624 / 52.8
    pose = [*angles, .054287 * scale, -2.21221 * scale, distance, scale]
    pixels = project(model, pose)
    return np.column_stack((pixels[:, 1] - 208, 860 - pixels[:, 0]))


def locate(image, seed):
    # Sample an annulus around the selected feature. No model projection
    # enters this step. Exclude rays whose strongest edge lies at a boundary.
    x, y, a, b = seed
    phi = np.arange(96) * 2 * np.pi / 96
    axes = np.column_stack((np.cos(phi), np.sin(phi)))
    span = min(a * .31, 2.8) / max(a, b)
    radii = np.linspace(1 - span, 1 + span, 81)
    points = [x, y] + axes[:, None, :] * radii[None, :, None] * [a, b]
    uv = ((points + [208, 240]) * 21 / 11 - .5).transpose(2, 0, 1)[::-1]
    samples = map_coordinates(image, uv, order=1)
    slopes = np.abs(np.gradient(samples, axis=1))
    peak = np.argmax(slopes, axis=1)
    valid = (peak > 1) & (peak < len(radii) - 2) & (slopes.max(axis=1) > .24)
    obs = points[np.arange(len(peak)), peak][valid]

    def residual(v):
        cx, cy, width, height, skew = v
        u, w = ((obs - [cx, cy]) / [width, height]).T
        return (np.sqrt(u*u + w*w + skew*u*w) - 1) * min(width, height)

    initial = np.array([*seed, 0.])
    limits = [1.75, 1.75, a * .25, b * .25, .32]
    fit = least_squares(residual, initial, loss="soft_l1", f_scale=.27,
                        bounds=(initial - limits, initial + limits))
    if valid.mean() <= .64 or np.max(np.abs(fit.x[:2] - initial[:2])) >= 1.48:
        return initial[:2], "manual"
    return fit.x[:2], "edge fit"


def check(file):
    digest = hashlib.sha256(file.read_bytes()).hexdigest()
    if digest != "01a0b3b4d691aa6f952c2570fead7838a7884e4f7106607eef770904c59b94d1":
        raise ValueError("Expected the original 2100 square review JPEG. See CONTROLS.md.")
    image = Image.open(file).transpose(Image.Transpose.ROTATE_90)
    grey = gaussian_filter(np.asarray(image, float) @ [.299, .587, .114], 1.3)
    report = subprocess.check_output(["node", "scripts/moonwatch/verify.mjs", "--landmarks"], text=True)
    records = json.loads(report.split("CAMERA ")[-1])
    if {r["name"] for r in records} != set(SEEDS):
        raise ValueError("Recheck landmark coverage")
    projected = macro_projection(np.array([r["xyz"] for r in records]))
    errors = []
    for row, q in zip(records, projected):
        name = row["name"]
        center, method = locate(grey, SEEDS[name])
        error = np.linalg.norm(center - q)
        errors.append(error)
        print(f"{name:27} {method:9} {center[0]:6.2f} {center[1]:6.2f}  "
              f"{q[0]:6.2f} {q[1]:6.2f}   {error:5.2f} px")
    print(f"Fixed lens, {len(records)} centers, RMS {rms(errors):.3f}, max {max(errors):.3f} px")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
