"""Check the external coupling setting and wheel in the 06:18 frame.

Pass ref-036.jpg from pdfimages -j on the whole audit. The optional
second argument selects another full movement GLB.
"""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, solids
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.signal import find_peaks


def scan(channel, center, angle, radii):
    # Slightly elliptical windows only select candidates for the fit.
    t = np.radians(angle)
    directions = np.column_stack((np.cos(t), 0.91 * np.sin(t)))
    xy = center + directions[:, None, :] * radii[:, None]
    return directions, map_coordinates(channel, xy.transpose(2, 0, 1)[::-1], order=1)


def ellipse(points, start):
    def residual(v):
        dx, dy, a, b, k = v
        x, y = (points - [dx, dy]).T
        return np.hypot(x + y * k, y * a / b) - a

    fit = least_squares(residual, start, loss="soft_l1", f_scale=0.45)
    x, y, a, b, k = fit.x
    _, s, vt = np.linalg.svd([[1, k], [0, a / b]])
    # The minor-axis direction measures the projection of axial height.
    return (
        np.array([x, y]),
        a / s[1],
        s[1] / s[0],
        vt[0] * np.sign(vt[0, 1]),
        np.percentile(abs(fit.fun), 90),
    )


def wheel(chroma):
    # Exclude the cap, oiler and neighboring drive. Sample the outer
    # edge of each gold tip without assuming a full-turn tooth count.
    center = np.array([416, 252])
    angle = np.arange(-180, 180, 0.1)
    radii = np.arange(78, 95, 0.1)
    u, values = scan(chroma, center, angle, radii)
    arc = np.zeros(len(angle), bool)
    for lo, hi in ((-96, -57), (-31, 16), (25, 99), (133, 175)):
        arc |= (angle >= lo) & (angle <= hi)
    for cutoff in (55, 70, 85):
        dist = radii[-1 - (values[:, ::-1] > cutoff).argmax(axis=1)]
        visible = arc & (dist > 81) & (dist < 94.5)
        peaks, _ = find_peaks(np.where(visible, dist, -1), distance=43, prominence=1)
        points = center + u[peaks] * dist[peaks, None]
        yield len(points), ellipse(points, [416, 252, 89, 81, 0])


def eye(gray):
    center = np.array([416, 242])
    angle = np.arange(-180, 180, 0.2)
    radii = np.arange(19, 29, 0.1)
    u, values = scan(gray, center, angle, radii)
    for cutoff in (135, 160, 185, 210):
        # Follow the change from dark to light outside the jewel.
        # Leave out the sector covered by the oiler.
        dist = radii[(values > cutoff).argmax(axis=1)]
        visible = (dist > 19.1) & (dist < 25) & ((angle < -70) | (angle > -10))
        points = center + u[visible] * dist[visible, None]
        yield ellipse(points, [416, 242, 22, 20, 0])


def check(path, scene):
    digest = "2bd1b02e587597422f8648dee273fff19fbfdb8a2a79d288222bd0c1f488085c"
    assert sha256(path.read_bytes()).hexdigest() == digest
    with Image.open(path) as image:
        rgb = np.asarray(image.convert("RGB"), float)

    shaft = axis(scene, "coupling")

    def radius(mesh):
        return np.linalg.norm(mesh.vertices[:, :2] - shaft, axis=1).max()

    (gear,) = solids(scene, "coupling", "gold")
    (ring,) = [m for m in solids(scene, "arm", "chrome") if radius(m) < 0.65]
    stones = list(solids(scene, "arm", "ruby"))
    # Deliberately allow every axial station across the tooth plate
    # and from the setting's upper face to the top of the stone.
    top = ring.bounds[1, 2]
    highest = max(m.bounds[1, 2] for m in stones)
    limits = [top - gear.bounds[1, 2], highest - gear.bounds[0, 2]]
    print(
        "Model setting and largest stone radii", radius(ring), max(map(radius, stones))
    )
    print("Model top surfaces to wheel Z range", limits)
    dark = list(eye(rgb.mean(axis=2)))
    print(
        "Dark surround center min/max",
        np.min([s[0] for s in dark], axis=0),
        np.max([s[0] for s in dark], axis=0),
    )
    results = []
    for count, (center, r, q, down, error) in wheel(rgb[:, :, 0] - rgb[:, :, 2]):
        print(
            "Peaks, wheel center, radius, tilt cosine, p90 px",
            count,
            center,
            r,
            q,
            error,
        )
        scale = r / radius(gear)
        for point, outer, *_ in dark:
            along = (center - point) @ down
            height = along / (scale * np.sqrt(1 - q * q))
            results.append([along, outer / scale, height])
    assert len(results) == 12
    print("Axial offset (px), apparent setting radius and height (mm)")
    print(np.percentile(results, [0, 50, 100], axis=0))


if __name__ == "__main__":
    check(
        Path(sys.argv[1]),
        trimesh.load_scene(sys.argv[2] if len(sys.argv) > 2 else MODEL, process=False),
    )
