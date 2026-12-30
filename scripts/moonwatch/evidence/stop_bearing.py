"""Does the existing bridge intercept 083 before its journal leaves 001?

Uses the exported static bridge only. A rotating spoke can intercept the
tip earlier. Neither the proof nor the photo fit relies on its phase.
"""

import argparse
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from keyless_contact import pieces
from shapely import contains, distance, points, polygons, union_all
from shapely.geometry import Point
from shapely.ops import polygonize


def horizontal(mesh, z):
    faces = mesh.triangles
    return union_all(polygons(faces[(faces[:, :, 2] == z).all(axis=1), :, :2]))


def bore(plate, pivot, z):
    rings = []
    for mesh in plate:
        if not mesh.bounds[0, 2] < z < mesh.bounds[1, 2]:
            continue
        cut = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])
        for poly in polygonize((cut[:, :, :2] - pivot).round(6).tolist()):
            if poly.contains(Point(0, 0)):
                rings.append(poly.exterior)
    (ring,) = rings
    return ring.distance(Point(0, 0)), np.linalg.norm(ring.coords, axis=1).max()


def check(model):
    scene = trimesh.load_scene(model, process=False)
    pivot = scene.graph["balanceStop"][0][:2, 3]
    plate = list(pieces(scene, "plate"))
    stop = list(pieces(scene, "balanceStop"))
    (tip,) = [m for m in stop if m.bounds[1, 2] > 1]
    (post,) = [m for m in stop if m.bounds[0, 2] < -1]
    cap = max((m for m in stop if m.extents[0] < 0.7), key=lambda m: m.bounds[1, 2])
    bridge = max(pieces(scene, "centerBridge"), key=lambda m: m.extents[0])
    ceiling = bridge.bounds[0, 2]
    skin = horizontal(bridge, ceiling)
    assert skin.is_valid
    low = post.bounds[0, 2]
    z = tip.bounds[1, 2]
    lip = max(m.bounds[1, 2] for m in plate
              if np.linalg.norm(m.vertices[:, :2] - pivot, axis=1).min() < 0.4)
    depth = lip - low
    rise = ceiling - z
    print("Journal length, engagement, lift to bridge", cap.bounds[1, 2] - low, depth, rise)
    assert 0 < rise < depth, "Stop clears the seat before the bridge can intercept it"
    # Use actual tip vertices. Bound the arc between samples by speed
    # times half a bin, including more than the operating yaw range.
    angles = np.linspace(-0.03, 0.24, 541)
    top = np.unique(tip.vertices[tip.vertices[:, 2] == z, :2], axis=0)
    lean = np.radians(2.1)
    play = 0.011
    level = -1.03
    # At the first crossing, an inclined post section at 'level' may
    # shift to either side. Bound the entire approach up to that lift.
    top_height = z - level
    sine, shrink = np.sin(lean), 1 - np.cos(lean)
    bounds = []
    for x, y in top - pivot:
        r = np.hypot(x, y)
        c, s = np.cos(angles), np.sin(angles)
        sweep = points(pivot[0] + x * c - y * s, pivot[1] + x * s + y * c)
        if not contains(skin, sweep).all():
            continue
        cover = distance(skin.boundary, sweep).min() - r * np.diff(angles).max() / 2
        # Parametrize tilt about the journal's material point at the
        # section. At upward travel h its distance to the top is H-h.
        drift = play + r * shrink + top_height * sine
        lift = rise + r * sine + top_height * shrink
        bounds.append((cover - drift, cover, lift))
    margin, cover, travel = max(bounds)
    assert margin > 0 and travel < top_height
    shaft = np.unique(post.vertices[:, 2])
    outer = np.linalg.norm(post.vertices[:, :2] - pivot, axis=1).max()
    end_margin = min(level - travel - shaft[1], shaft[-2] - level)
    assert end_margin > outer * np.tan(lean)
    # A tilted cut around this axis contains the post's incircle.
    cut = trimesh.intersections.mesh_plane(post, [0, 0, 1], [0, 0, level])
    (section,) = polygonize((cut[:, :, :2] - pivot).round(6).tolist())
    inner = section.exterior.distance(Point(0, 0))
    print("Bridge cover, remaining cover at 2.1 degrees, latest interception", cover, margin, travel)
    for section_z in (level, -1.08, -1.15, -1.45, -1.83):
        minimum, maximum = bore(plate, pivot, section_z)
        assert minimum - outer > 2e-6 and maximum - inner + 2e-6 < play
    floor = max(m.bounds[1, 2] for m in plate if m.bounds[1, 2] < low
                and horizontal(m, m.bounds[1, 2]).contains(Point(pivot).buffer(outer + play)))
    print("Remaining straight journal at section, floor gap", end_margin, low - floor)
    assert abs(low - floor - 0.007) < 2e-6
    assert abs(post.bounds[1, 2] - cap.bounds[0, 2]) < 2e-6
    assert outer > 0.33


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, nargs="?", default=MODEL)
    check(parser.parse_args().model)
