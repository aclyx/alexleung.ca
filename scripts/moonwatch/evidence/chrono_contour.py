"""Compare the exported deck and both raised lands with DTK 16–17.

Use from the repository root, optionally with --before /path/to/previous.glb.
--photos DIR repeats the threshold checks on img-031.jpg and img-032.jpg
extracted unchanged from the DTK PDF. The tabulated picks below work offline
without those files. Both faces are from one service and informed the fit.
Only the camera landmarks are independent of the edge picks.
"""

import argparse
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon

from bridge_views import project
from chrono_bridge import MODEL, axis, flat_face, solids


# Manual edge picks in native 800 x 450 px coordinates. Top left is (0,0).
# Follow a single plane per series. The two arcs of the broad land are
# recorded separately to catch a wrong scallop hidden by a good outside fit.
PICKS = {
    17: {
        "outer land": [
            (165, 180), (174, 161), (180, 144), (188, 122), (210, 106),
            (238, 87), (261, 73), (287, 58), (311, 47), (315, 57),
            (325, 75), (345, 90), (364, 97), (381, 100),
        ],
        "transfer arc": [
            (191, 195), (207, 183), (227, 173), (251, 166), (273, 167),
            (293, 172), (309, 181), (324, 193), (337, 208), (345, 225),
            (350, 239),
        ],
        "counter arc": [
            (350, 239), (365, 235), (390, 232), (410, 233), (427, 235),
            (441, 239), (460, 247), (467, 244), (469, 237), (463, 224),
            (450, 200), (428, 164), (406, 133), (387, 99),
        ],
        "end": [
            (439, 28), (457, 26), (481, 27), (505, 26), (523, 33),
            (535, 45), (541, 60), (537, 81), (528, 91), (506, 109),
            (490, 123), (476, 131), (464, 111), (448, 89), (435, 70),
            (438, 43),
        ],
        "rear": [
            (317, 65), (337, 59), (356, 57), (400, 52), (421, 51),
            (436, 50),
        ],
        "left": [
            (50, 326), (55, 306), (65, 292), (79, 279), (95, 273),
            (119, 269), (132, 263), (145, 245), (156, 231), (165, 216),
            (174, 201),
        ],
        "diagonal": [
            (108, 382), (132, 375), (157, 364), (190, 349), (229, 332),
            (268, 314), (307, 296), (327, 297), (342, 306),
        ],
        "counter rim": [
            (351, 405), (380, 428), (404, 430), (429, 420), (445, 400),
            (457, 370), (467, 343), (488, 328), (501, 319),
        ],
    },
    16: {
        "right": [
            (550, 76), (565, 70), (580, 61), (604, 58), (624, 62),
            (644, 75), (657, 93), (662, 114), (658, 138), (644, 151),
            (620, 160), (605, 164),
        ],
        "top": [
            (105, 129), (126, 112), (148, 96), (174, 78), (206, 58),
            (240, 40), (266, 34), (300, 29), (341, 25), (380, 22),
            (416, 22), (447, 39), (480, 56), (508, 67), (539, 75),
        ],
        "diagonal": [
            (530, 184), (567, 175), (481, 197), (439, 208), (416, 225),
            (410, 242), (418, 262), (434, 273),
        ],
        "end": [
            (84, 158), (82, 173), (97, 190), (117, 196), (164, 198),
            (211, 201), (245, 213), (248, 262), (222, 330), (242, 352),
        ],
    },
}

LIMITS = {
    17: {
        "outer land": (3, 8),
        "transfer arc": (3, 6),
        "counter arc": (2, 5),
        "end": (4, 12),
        "rear": (11, 14),
        "left": (5, 15),
        "diagonal": (5, 8),
        "counter rim": (6, 10),
    },
    16: {
        "right": (4, 8),
        "top": (8, 14),
        "diagonal": (5, 10),
        "end": (6, 13),
    },
}


def components(path):
    scene = trimesh.load_scene(path, process=False)
    (plate,) = solids(scene, "works", "stripes")
    lands = [
        part
        for part in solids(scene, "works", "brushed")
        if part.extents[2] > 1 and part.extents[0] > 1
    ]
    broad, end = sorted(lands, key=lambda m: -m.extents[0])
    assert broad.extents[0] > 5 and 2 < end.extents[0] < 4
    return scene, (plate, broad, end)


def check_wheel_gaps(scene, parts):
    # Conservatively bound a full turn at either raised land. Count the
    # whole radius of every exported solid that overlaps its axial band.
    # Project each triangle, including bevels. Vertical faces can project
    # to line segments, hence the convex hull of each individual triangle.
    for label, land in zip(("broad", "end"), parts[1:]):
        low, high = land.bounds[:, 2]
        faces = [Polygon(t).convex_hull for t in land.triangles[:, :, :2]]
        for name in ("runner", "counter", "transfer"):
            center = axis(scene, name)
            point = Point(center)
            radius = max(
                np.linalg.norm(m.vertices[:, :2] - center, axis=1).max()
                for m in solids(scene, name)
                if m.bounds[0, 2] <= high and m.bounds[1, 2] >= low
            )
            gap = min(face.distance(point) for face in faces) - radius
            print(f"{label} land to {name}, full-turn lower bound {gap:.5f} mm")
            assert radius > 1.6 and gap > 0.18, (label, name, radius, gap)



def compare(parts, check):
    plate, broad, end = parts
    for view, mesh, keys in (
        (17, broad, ("outer land", "transfer arc", "counter arc")),
        (17, end, ("end",)),
        (17, plate, ("rear", "left", "diagonal", "counter rim")),
        (16, plate, ("right", "top", "diagonal", "end")),
    ):
        high = view == 16
        xy = np.asarray(flat_face(mesh, high).exterior.coords)
        assert len(xy) > 40
        z = mesh.bounds[int(high), 2]
        rim = LineString(project(view, np.c_[xy, np.full(len(xy), z)]))
        for name in keys:
            picks = PICKS[view][name]
            errors = np.array([rim.distance(Point(point)) for point in picks])
            print(
                f"DTK {view} {name:13s} n={len(picks):2d}, "
                f"mean {errors.mean():.2f}, max {errors.max():.2f} px"
            )
            if check:
                # Regression limits in native pixels. The underside land
                # edges are well lit. Rear and end silhouettes overlap the
                # clamp, step or spring in at least one view.
                mean, peak = LIMITS[view][name]
                assert errors.mean() < mean and errors.max() < peak, (view, name, errors)


def skyline(parts, view, columns):
    """Project every edge, intersect the requested columns and take the first hit."""
    shell = trimesh.util.concatenate(parts)
    a, b = project(view, shell.vertices)[shell.edges_unique].transpose(1, 0, 2)
    rows = []
    for x in columns:
        keep = (a[:, 0] <= x) != (b[:, 0] <= x)
        x0, y0 = a[keep].T
        x1, y1 = b[keep].T
        assert len(x0)
        rows.append(np.min(y0 + (x - x0) * (y1 - y0) / (x1 - x0)))
    return np.asarray(rows)


def scan(parts, folder, check):
    from PIL import Image

    for view, filename, ranges in (
        (17, "img-032.jpg", ((193, 303), (330, 349), (409, 433), (447, 519))),
        (16, "img-031.jpg", ((107, 642),)),
    ):
        # In 17, omit the clamp and steep end transitions. The
        # upper edge is separate from the controls. Scan both faces
        # at several luminance thresholds to show edge sensitivity.
        image = np.asarray(Image.open(folder / filename).convert("L"))
        assert image.shape == (450, 800)
        columns = np.concatenate([np.arange(lo, hi + 1) for lo, hi in ranges])
        y = skyline(parts, view, columns)
        for cutoff in (205, 220, 235):
            dark = image[:, columns] < cutoff
            assert np.all(dark.any(0))
            errors = abs(dark.argmax(0) - y)
            print(
                f"DTK {view} upper edge n={len(columns)}, L < {cutoff}, "
                f"mean {errors.mean():.2f}, max {errors.max():.2f} px"
            )
            if check:
                limit = 4 if view == 17 else 8
                assert errors.mean() < limit and errors.max() < 20, (view, cutoff)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--photos", type=Path)
    args = parser.parse_args()
    for path, check in ((args.before, False), (MODEL, True)):
        if path:
            print(path)
            scene, parts = components(path)
            if check:
                check_wheel_gaps(scene, parts)
            compare(parts, check)
            if args.photos:
                scan(parts, args.photos, check)
