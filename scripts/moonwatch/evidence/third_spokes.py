"""Check 014 against the loose wheel in DTK 33, page 9 of the audit.

Run with no arguments for the archived cuts, or pass the extracted JPEG
to repeat the registration. The only scale is the projected tooth radius.
"""

from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from chrono_bridge import axis
from PIL import Image
from power_path import teeth
from scipy.ndimage import binary_erosion, binary_fill_holes, label, map_coordinates
from scipy.optimize import least_squares

# Full transverse widths in image pixels converted to half-widths as
# fractions of tip radius. First is the calibration spoke.
ARCHIVE = np.array([0.07750, 0.07489, 0.06585, 0.07460, 0.07764])
ANGLES = np.deg2rad(90 + 72 * np.arange(5))
RADIUS = 3.04661


def camera(gray, threshold, depth):
    # Extract the loose upper right wheel. Fit the support function of the
    # external tooth envelope, including the slab depth on the minor axis.
    # Mask 103 degrees around the projecting arbor on the left.
    regions, _ = label(gray[:326, 837:] < threshold)
    filled = binary_fill_holes(regions == regions[160, 940 - 837])
    y, x = np.where(filled & ~binary_erosion(filled))
    phi = np.arange(0, 2 * np.pi, 0.02)
    phi = phi[abs(np.angle(np.exp(1j * (phi - 2.57)))) > 0.9]
    normals = np.column_stack((np.cos(phi), np.sin(phi)))
    support = (normals @ np.vstack([x + 837, y])).max(axis=1)

    def error(params):
        cx, cy, a, b, tilt = params
        c, s = np.cos(phi - tilt), np.sin(phi - tilt)
        slab = depth / (2 * RADIUS) * np.sqrt(a * a - b * b) * abs(s)
        return normals @ [cx, cy] + np.hypot(a * c, b * s) + slab - support

    return least_squares(
        error,
        [950, 181, 133, 70, 0.96],
        bounds=([930, 170, 120, 50, 0.8], [970, 200, 150, 90, 1.1]),
        loss="soft_l1",
        f_scale=0.8,
    ).x


def cuts(gray, threshold, depth, angle_offset, registration):
    cx, cy, a, b, tilt = registration
    c, s = np.cos(tilt), np.sin(tilt)
    # Avoid the central pinion and the window corners. Search from each
    # spoke toward light on both sides, independent of its centre error.
    d = np.arange(0.51, 0.611, 0.01)[:, None]
    h = np.arange(-0.26, 0.261, 0.0005)
    results = []
    for angle in ANGLES + angle_offset:
        u = d * np.cos(angle) - h * np.sin(angle)
        v = d * np.sin(angle) + h * np.cos(angle)
        pixel = map_coordinates(
            gray, [cy + a * u * s + b * v * c, cx + a * u * c - b * v * s], order=1
        )
        # Follow the dark band between the two bright apertures. Allow
        # perspective to shift both edges in the same direction.
        start = np.argmin(np.where(pixel < threshold, abs(h), np.inf), axis=1)
        anchor = h[start, None]
        left = np.where((pixel > threshold) & (h < anchor), h, -np.inf).max(1)
        right = np.where((pixel > threshold) & (h > anchor), h, np.inf).min(1)
        assert np.isfinite(left + right).all()
        correction = depth / (2 * RADIUS) * np.sqrt((a / b) ** 2 - 1)
        results.append(0.5 * (right - left) - correction * abs(np.cos(angle)))
    return np.array(results)


def measure(path):
    assert sha256(path.read_bytes()).hexdigest() == (
        "b74c1378357ecedb0fae0e433694408b5d7c67ec7e629e756680c885a5f55c0c"
    )
    gray = np.array(Image.open(path).convert("L"), float)
    variants = []
    for threshold in (170, 190, 210):
        for depth in (0.12, 0.15, 0.18):
            registration = camera(gray, threshold, depth)
            for offset in (-1, 0, 1):
                widths = cuts(gray, threshold, depth, np.deg2rad(offset), registration)
                variants.append(widths)
                if (threshold, depth, offset) == (190, 0.15, 0):
                    sample = np.median(widths, axis=1)
                    print("Camera cx cy a b tilt", registration)
                    print("Primary medians", sample)
    medians = np.median(variants, axis=2)
    print("Sensitivity low", medians.min(0), "high", medians.max(0))
    print("Median by station", np.median(variants, axis=(0, 1)))
    previous = abs(medians[:, 1:] - 0.060).mean(1)
    revised = abs(medians[:, 1:] - 0.075).mean(1)
    print("Other spokes improve at", (revised < previous).sum(), "of", len(medians))
    return sample


def clearance(scene, wheel, tip):
    # A conservative annulus contains every added point through a full
    # turn. Allow both adjacent gears to spin freely about their staffs.
    # Other components are held at the exported assembly pose.
    xy = axis(scene, "third")
    low, high = wheel.bounds[:, 2]
    inner, outer = 0.35 * tip, 0.76 * tip
    margins = {"center": [], "fourth": []}
    for node in scene.graph.nodes_geometry:
        group = scene.graph.transforms.parents[node]
        if group == "third":
            continue
        matrix, key = scene.graph[node]
        mesh = scene.geometry[key]
        vertices = trimesh.transform_points(mesh.vertices, matrix)
        if vertices[:, 2].max() < low or vertices[:, 2].min() > high:
            continue
        tri = vertices[mesh.faces]
        use = (tri[:, :, 2].max(1) >= low) & (tri[:, :, 2].min(1) <= high)
        if not use.any():
            continue
        points = tri[use, :, :2]
        if group in margins:
            staff = axis(scene, group)
            radius = np.linalg.norm(points - staff, axis=2).max()
            margin = np.linalg.norm(staff - xy) - radius - outer
            margins[group].append(margin)
        else:
            points -= xy
            closest = np.clip(0, points.min(1), points.max(1))
            near = np.linalg.norm(closest, axis=1)
            far = np.linalg.norm(points, axis=2).max(1)
            assert np.all((near > outer) | (far < inner)), (group, node)
    for group, values in margins.items():
        assert values and min(values) > 0
        print(group, "full turn lower bound mm", min(values))


def check(path, observed):
    scene = trimesh.load_scene(path, process=False)
    wheel = teeth(scene, "third", 75)
    tip = np.linalg.norm(wheel.vertices[:, :2], axis=1).max()
    assert abs(tip - RADIUS) < 1e-5 and abs(wheel.extents[2] - 0.15) < 1e-5
    # Intersect the actual side walls at the midplane, on every arm.
    width = []
    for angle in 2 * np.pi * np.arange(5) / 5:
        along = np.array([np.cos(angle), np.sin(angle)])
        across = np.array([-along[1], along[0]])
        for radius in np.arange(0.51, 0.611, 0.01):
            origin = np.r_[tip * radius * along, wheel.bounds[:, 2].mean()]
            direction = np.r_[across, 0]
            points, _, _ = wheel.ray.intersects_location(
                [origin, origin], [direction, -direction], multiple_hits=False
            )
            assert len(points) == 2
            width.append(np.linalg.norm(points[0] - points[1]))
    ratio = np.median(width) / (2 * tip)
    assert np.ptp(width) < 1e-5
    residual = abs(observed - ratio)
    print(path, "width mm", np.median(width), "relative half-width", ratio)
    print("Calibration miss", residual[0], "four-spoke mean", residual[1:].mean())
    assert residual[0] < 0.006 and residual[1:].mean() < 0.006, "014 spoke fit"
    clearance(scene, wheel, tip)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("photo", nargs="?", type=Path)
    parser.add_argument("--model", type=Path, default=MODEL)
    args = parser.parse_args()
    observed = measure(args.photo) if args.photo else ARCHIVE
    np.testing.assert_allclose(observed, ARCHIVE, atol=0.001, rtol=0)
    check(args.model, observed)
