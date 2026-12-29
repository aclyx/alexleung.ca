"""Compare the loose pink assembly with the lower balance setting.

Run from the repository root. Optionally give the directory containing
DTK PDF extractions img-059, img-061 and img-062 (JPEG). All three are
one service. Geometry checks are independent of the photo hypothesis.
"""

import sys
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist
from shapely.geometry import Point

from assembly import MODEL
from chrono_bridge import axis, body, distance, flat_face, solids

# Native pixels in DTK 42 and 45, x right and y down. Center, three
# purple bearings, then fixed screw seats and openings. Hold out the
# retainer. No movable keyless elements or outside-rim silhouette.
MARKS = np.array(
    [
        [398, 303, 402, 303],
        [265, 223, 276, 208],
        [297, 292, 301, 280],
        [304, 158, 322, 147],
        [171, 226, 181, 202],
        [151, 344, 150, 318],
        [529, 84, 556, 98],
        [284, 77, 307, 63],
        [243, 78, 268, 62],
        [338, 45, 366, 37],
        [603, 209, 616, 228],
        [644, 226, 661, 244],
        [317, 562, 295, 550],
        [159, 440, 149, 415],
        [404, 97, 428, 95],
        [378, 136, 399, 132],
        [555, 128, 577, 142],
        [216, 303, 219, 284],
        [196, 420, 187, 398],
    ]
)
SEAT = [(442, 143), (461, 146)]
LOOSE = (566, 352)


def register(marks):
    a = np.c_[marks[:, :2], np.ones(len(marks))]
    b = marks[:, 2:]
    fit, _, rank, _ = np.linalg.lstsq(a, b, rcond=None)
    assert rank == 3
    target = np.r_[SEAT[0], 1] @ fit
    miss = np.linalg.norm(target - SEAT[1])
    rms = np.sqrt(np.mean(np.sum((a @ fit - b) ** 2, axis=1)))
    return miss, rms


def model(scene):
    p = axis(scene, "balance")

    def radii(m):
        return np.linalg.norm(m.vertices[:, :2] - p, axis=1)

    def local(metal):
        return [m for m in solids(scene, "plate", metal) if radii(m).max() < 1]

    # Extract the lower, dial-facing components with their actual openings.
    cap, jewel = sorted(local("ruby"), key=lambda m: m.bounds[0, 2])
    (sleeve,) = local("steel")
    keepers = local("polish")
    (collar,) = [m for m in local("brass") if m.bounds[0, 2] < -2]
    assert len(keepers) == 2
    (tip,) = [m for m in solids(scene, "balance", "polish") if m.bounds[0, 2] < -1.8]
    assert flat_face(cap, False).contains(Point(p))
    assert radii(jewel).min() > radii(tip).max()
    assert abs(distance(body(tip), body(cap)) - 0.019) < 1e-6
    assert min(radii(k).min() for k in keepers) > 0.24
    tips = [k.vertices[radii(k).argmin(), :2] - p for k in keepers]
    assert np.linalg.norm(np.sum(tips, axis=0)) < 0.001
    assert all(radii(k).min() < radii(cap).max() < radii(k).max() for k in keepers)
    assert radii(cap).max() < radii(collar).max() < radii(sleeve).min()
    print(
        "Model diameters, cap / collar / sleeve / keeper span",
        np.round([2 * radii(m).max() for m in (cap, collar, sleeve, keepers[0])], 4),
    )
    tip_gap = np.linalg.norm(tips[0] - tips[1])
    print("Keeper tip gap", round(tip_gap, 4))

    def diameter(name):
        center = scene.graph[name][0][1:3, 3]
        return 2 * max(
            np.linalg.norm(m.vertices[:, 1:3] - center, axis=1).max()
            for m in solids(scene, name)
        )

    pilot = max(
        solids(scene, "stem"),
        key=lambda m: m.bounds[1, 0] if m.extents[0] > 1 else -np.inf,
    )
    return (
        np.linalg.norm(axis(scene, "fourth") - axis(scene, "center")),
        2 * radii(sleeve).max(),
        tip_gap,
        np.array(
            [diameter("windingPinion"), pilot.extents[1], diameter("slidingPinion")]
        ),
    )


def pink(img, center, radius=6):
    x, y = center
    block = img[y - 8 : y + 9, x - 8 : x + 9]
    r, g, b = block.transpose(2, 0, 1)
    d = np.arange(-8, 9)
    return np.median(((r + b) / 2 - g)[np.hypot(d, d[:, None]) < radius])


def transition(img, center, low, high, sign):
    # Median brightness across directions reduces the effect of tongues.
    a = np.deg2rad(np.arange(360))
    r = np.arange(36)
    disk = map_coordinates(
        img.mean(axis=2),
        [center[1] + np.outer(np.sin(a), r), center[0] + np.outer(np.cos(a), r)],
        order=1,
    )
    grad = sign * np.gradient(np.median(disk, axis=0))
    k = low + grad[low:high].argmax()
    assert grad[k] > 12
    return k


def widths(gray, box, threshold):
    x, y, w, h = box
    pts = np.argwhere(gray[y : y + h, x : x + w] < threshold)
    assert np.all(pts.min(0) > 0) and np.all(pts.max(0) < [h - 1, w - 1])
    hull = pts[ConvexHull(pts).vertices]
    a = np.deg2rad(np.arange(180))
    return (
        pdist(hull).max(),
        np.ptp(hull @ np.stack([np.cos(a), np.sin(a)]), axis=0).min(),
    )


def tongue_light(img, p):
    # First bright edge on each side of the central shadow. Reflections
    # and the setting underneath can move both of these apparent edges.
    widths = []
    x, y = p
    for offset in (-1, 0):
        row = img[y + offset, x - 10 : x + 11].mean(axis=1)
        for level in (60, 70, 80):
            edges = []
            for half in (row[10::-1], row[10:]):
                i = np.flatnonzero(half >= level)[0]
                assert i > 0
                edges.append(i - 1 + (level - half[i - 1]) / (half[i] - half[i - 1]))
            widths.append(sum(edges))
    return np.round([min(widths), max(widths)], 2)


def compare(folder, span, sleeve, tip_gap, references):
    a, c, b = [
        np.asarray(Image.open(folder / f"img-{n:03}.jpg").convert("RGB"), float)
        for n in (59, 61, 62)
    ]
    assert a.shape == b.shape == (640, 800, 3) and c.shape == (450, 800, 3)
    centers = [*SEAT, LOOSE]
    ranges = []
    for img, p in zip((a, b, c), centers):
        hues = [
            pink(img, np.add(p, d), r)
            for d in [(0, 0), (-1, 0), (1, 0), (0, 1), (0, -1)]
            for r in (4, 6, 8)
        ]
        ranges.append((min(hues), max(hues)))
    print(
        "Pink index 42 / 45 / 44",
        [float(pink(i, p)) for i, p in zip((a, b, c), centers)],
        "sensitivity",
        np.array(ranges),
    )
    controls = np.array([[pink(a, row[:2]), pink(b, row[2:])] for row in MARKS[1:4]])
    print("Purple controls", controls)
    assert ranges[0][0] > ranges[1][1] + 20 and ranges[2][0] > 30
    assert np.all(controls[:, 1] > controls[:, 0])
    for j, (img, p) in enumerate(zip((a, b), SEAT)):
        scale = np.linalg.norm((MARKS[0] - MARKS[1])[2 * j : 2 * j + 2]) / span
        outer = transition(img, p, 18, 25, 1)
        print(
            "Retainer center",
            p,
            "outer radius",
            outer,
            "model sleeve",
            round(scale * sleeve / 2, 2),
        )
        assert abs(outer - scale * sleeve / 2) < 3
        print(
            "Apparent inner gap px",
            tongue_light(img, p),
            "model",
            round(scale * tip_gap, 2),
        )

    face = transition(c, LOOSE, 16, 26, -1)
    gray = c.mean(axis=2)
    angle = np.deg2rad(-43)
    u = np.array([np.cos(angle), np.sin(angle)])
    base = [168, 284] + np.outer(np.arange(11, 42, 6), u)
    v = np.arange(-23, 23.01, 0.1)
    pts = base[:, None, :] + np.outer(v, [-u[1], u[0]])
    stem = map_coordinates(gray, pts.transpose(2, 0, 1)[::-1], order=1)
    print(
        "Loose pink radius",
        face,
        "reference diameters, winding / pilot / sliding",
        references.round(4),
    )
    # Alternative model-based scales. Keep their disagreement visible.
    for threshold in (165, 185, 205):
        rim = widths(gray, (523, 308, 84, 84), threshold)[0]
        pinion = widths(gray, (458, 127, 149, 135), threshold)[0]
        shaft = np.median([np.ptp(v[s < threshold]) for s in stem])
        slider = widths(gray, (301, 260, 175, 176), threshold)[1]
        scale = np.array([pinion, shaft, slider]) / references
        print(
            threshold,
            "rim px",
            round(rim, 2),
            "outer diameters",
            (rim / scale).round(3),
            "pink diameters",
            (2 * face / scale).round(3),
        )


if __name__ == "__main__":
    for marks in (MARKS, MARKS[:4], MARKS[4:]):
        miss, rms = register(marks)
        print(
            len(marks), "controls, held-out error and RMS px", np.round([miss, rms], 2)
        )
        assert miss < 4 and rms < 3
    errors = [register(np.delete(MARKS, i, axis=0))[0] for i in range(len(MARKS))]
    print("Leave-one-out px range", np.round([min(errors), max(errors)], 2))
    data = model(trimesh.load_scene(MODEL, process=False))
    if len(sys.argv) > 1:
        compare(Path(sys.argv[1]), *data)
