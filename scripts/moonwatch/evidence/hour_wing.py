"""Measure the wing of the dial-side 3861 hour bridge, model mm and DTK pixels.

Run from the repository root. Optionally pass the path of another raw GLB.
DTK 37 and 38 are two views of one watch. The edge does not set the fit.
"""

import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import trimesh
from shapely import LineString, Point, Polygon, polygons, union_all

from chrono_bridge import MODEL, POSES, axis, body, distance, solids

# Two screws, recorder, barrel, hammer and wing post. Coordinates in the
# JPEGs embedded in the DTK print, then manually picked outer boundary.
VIEWS = {
    37: (
        [[225, 533], [565, 546], [331, 430], [402, 455], [516, 508], [532, 572]],
        [[575, 461], [610, 460], [633, 465], [650, 490], [650, 504], [635, 529]],
    ),
    38: (
        [[120, 276], [575, 363], [280, 161], [368, 203], [514, 296], [521, 387]],
        [[632, 252], [675, 251], [697, 258], [711, 277], [718, 300], [714, 319],
         [697, 345], [681, 352], [650, 370], [602, 394]],
    ),
}


def sheet(scene):
    (deck,) = (m for m in solids(scene, "hourBridge", "silver") if m.extents[0] > 12)
    return deck


def projection(mesh):
    tris = mesh.triangles[:, :, :2]
    return union_all(polygons(tris), grid_size=0.00001).buffer(0)


def landmarks(outline):
    centers = np.array([
        np.add(h.bounds[:2], h.bounds[2:]) / 2
        for h in outline.interiors if Polygon(h).area > 0.01
    ])
    assert len(centers) == 6
    expected = [[1.91, -12.12], [-10.46, -6.75], [0, -6.777],
                [-2.94, -6.24], [-8.45, -5.97], [-9.79, -8.20]]
    match = np.linalg.norm(centers[None, :] - np.asarray(expected)[:, None], axis=2)
    assert np.max(match.min(axis=1)) < 0.01
    return centers[np.argmin(match, axis=1)]


def registration(outline, view):
    targets, boundary = np.asarray(VIEWS[view][0]), np.asarray(VIEWS[view][1])
    design = np.c_[landmarks(outline), np.ones(6)]
    fit = np.linalg.lstsq(design, targets, rcond=None)[0]
    rms = np.sqrt(np.mean(np.sum((design @ fit - targets) ** 2, axis=1)))
    xy = np.asarray(outline.exterior.coords)
    curve = LineString(xy @ fit[:2] + fit[2])
    errors = np.array([curve.distance(Point(p)) for p in boundary])
    miss = np.max(boundary[:, 0]) - curve.bounds[2]
    print("DTK", view, "control RMS, signed right edge, mean, max px",
          np.round([rms, miss, errors.mean(), errors.max()], 3))
    return fit, miss, errors


def check(scene):
    wing = sheet(scene)
    outline = projection(wing)
    for view, mean_limit, max_limit in [(37, 7, 12), (38, 12, 18)]:
        _, miss, errors = registration(outline, view)
        assert abs(miss) < 12, (view, miss)
        assert errors.mean() < mean_limit and max(errors) < max_limit, (view, errors)
    # Nearest-edge scores alone admit a corner at the end of the lobe.
    # Inspect the change of tangent around the nose over 0.3 mm chords.
    edge = LineString(outline.exterior.coords)
    arc = edge.project(Point(outline.bounds[0], -3.63))
    profile = np.array([edge.interpolate((arc + i * 0.3) % edge.length).coords[0] for i in range(-3, 4)])
    steps = np.diff(profile, axis=0)
    turn = np.degrees(np.diff(np.unwrap(np.arctan2(steps[:, 1], steps[:, 0]))))
    print("Lobe turns in degrees", turn.round(2))
    assert np.all(np.abs(turn) < 27) and abs(turn.sum()) > 45
    bridge = body(wing)
    cover = body(trimesh.util.concatenate(list(solids(scene, "settingBridge"))))
    gap = distance(bridge, cover)
    print("Wing to setting plate", gap)
    assert gap > 0.12
    slide = trimesh.util.concatenate(list(solids(scene, "hourSlide")))
    obj = body(slide)
    origin = axis(scene, "hourSlide")
    poses = json.loads(subprocess.check_output(["node", str(POSES)]))
    moves = {tuple(p["translation"]["hourSlide"]) for key in ("frames", "controls")
             for p in poses[key].values()}
    assert len(moves) > 10
    gaps = []
    for xy in moves:
        obj.setTranslation(np.r_[xy - origin, 0.0])
        gaps.append(distance(bridge, obj))
    print("Slide positions, min and max gaps", len(moves), min(gaps), max(gaps))
    assert min(gaps) > 0.029


if __name__ == "__main__":
    check(trimesh.load_scene(Path(sys.argv[1]) if len(sys.argv) > 1 else MODEL, process=False))
