"""Check the transfer face. Optional DTK JPEG directory and alternate GLB."""

import sys
from math import cos, sin
from pathlib import Path

import numpy as np
import trimesh
from scipy.ndimage import map_coordinates

from recorder_comparison import image
from chrono_bridge import MODEL, axis, solids
from recorder_faces import depth, mounted, staff_at


def transfer(scene):
    center = axis(scene, "transfer")
    staff = staff_at(scene, "transfer", 3.2)
    (gear,) = solids(scene, "transfer", "brass")
    mounted(gear, staff, center, 2.37, 0)
    for mesh in solids(scene, "transfer"):
        above = mesh.vertices[mesh.vertices[:, 2] > 2.460002, :2] - center
        assert not len(above) or np.max(np.linalg.norm(above, axis=1)) < 0.250002
    for a in np.arange(24) * np.pi / 12:
        for r in (0.32, 0.85, 1.19):
            z = depth(gear, center, r * np.array([cos(a), sin(a)]))
            assert max(abs(z[0] - 2.28), abs(z[1] - 2.46)) < 2e-6
    print("transfer wheel fitted, 72 face probes at 2.280–2.460")


def compare(im, center, radius, tilt, azimuth, loose=False):
    # Tip ellipse and arbor endpoint fit. Withhold the two bands across
    # the old annulus boundary. Avoid the adjacent wheel and staff shadow.
    angle = np.radians(np.arange(-50, 51))
    if loose:
        angle = np.r_[angle, np.radians(np.arange(130, 181))]
    normal = np.array([np.cos(angle), np.sin(angle)]).T
    a = np.radians(azimuth)
    v = [np.cos(a), np.sin(a)]
    normal -= (normal @ v)[:, None] * v * (1 - np.cos(np.radians(tilt)))
    r = np.arange(0.36, 0.781, 0.002)
    xy = center + normal[:, None, :] * r[None, :, None] * radius
    samples = map_coordinates(
        im[:, :, 0] - im[:, :, 2], (xy - 0.5).transpose(2, 0, 1)[::-1], order=1
    )

    def band(low, high):
        return np.median(samples[:, (r >= low) & (r <= high)], axis=1)

    inside = np.median(band(0.41, 0.60))
    change = np.median(band(0.57, 0.624) - band(0.70, 0.754))
    print("DTK", 19 if loose else 18, "transfer R-B and boundary change",
          np.round([inside, change], 1))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        folder = Path(sys.argv[1])
        dt18 = image(folder, 33, "f9043b74501e3ad3a53caa8ed1892ede20f666256e4158979973f41cdfbb5049")
        dt19 = image(folder, 35, "2c7b05155adea143ae4999692a68948ef06859579733a63aa34d8fe266b36151")
        compare(dt18, [494.015, 264.834], 40.705, 15.884, -83.788)
        compare(dt19, [569.273, 369.924], 68.601, 22.905, -111.304, True)
    transfer(trimesh.load_scene(sys.argv[2] if len(sys.argv) > 2 else MODEL, process=False))
