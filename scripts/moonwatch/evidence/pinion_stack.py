"""Test both loose pinion profiles and the assembled centre stack in the raw GLB.

Optional --photos points to the unmodified JPEGs from the DTK service
print. A projected aspect bound is one-sided. A value inside it proves
neither identity nor agreement with the camera.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist


def photos(folder):
    from PIL import Image
    from scipy.ndimage import label, map_coordinates

    for view, file, seed, axis, digest in [
        (5, 19, (125, 299), (239, 12),
         "e9cfeba48098632b1a40b5859614da84d83d58d7d7aab2ed2bad031b672fa13d"),
        (44, 61, (367, 356), (-57, 125),
         "404eeee215e20756dbeda09adfe129f6ca64d99a686810eed67e09e4869bb907"),
    ]:
        path = folder / f"img-{file:03}.jpg"
        assert sha256(path.read_bytes()).hexdigest() == digest
        grey = np.asarray(Image.open(path).convert("L"))
        ratios = []
        for cutoff in (154, 184, 210):
            marks, _ = label(grey < cutoff)
            target = marks[seed[1], seed[0]]
            assert target
            y, x = np.where(marks == target)
            if cutoff == 184:
                outline_x, outline_y = x, y
            for error in np.arange(-4, 4.01, 0.25):
                angle = np.arctan2(axis[1], axis[0]) + np.deg2rad(error)
                c, s = np.cos(angle), np.sin(angle)
                ratios.append(np.ptp(x * c + y * s) / np.ptp(y * c - x * s))
        print(f"DTK {view} aspect over {len(ratios)} picks", min(ratios), max(ratios))

        if view == 5:
            # The mouth is visible obliquely at the toothed end. Measure
            # across the axis, never along the foreshortened dimension.
            # Use the middle silhouette cutoff for the tooth tips.
            ratios = []
            for tilt in (1, 3, 5):
                c, s = np.cos(np.deg2rad(tilt)), np.sin(np.deg2rad(tilt))
                offset = np.arange(-45, 45.01, 0.05)
                width = np.ptp(outline_y * c - outline_x * s)
                for dx in (-1, 0, 1):
                    line = map_coordinates(grey.astype(float),
                                           [313 + offset * c, 293 + dx - offset * s],
                                           order=1)
                    for threshold in (30, 40, 50):
                        edge = offset[line > threshold]
                        assert line[len(line) // 2] < threshold
                        ratios.append((edge[edge > 0].min() - edge[edge < 0].max()) / width)
            print("DTK 5 apparent mouth / tooth width, 27 reads",
                  np.percentile(ratios, [0, 50, 100]))


def profile(mesh, axis):
    # Any projected span is bounded by a 3D chord. In the direction
    # perpendicular to the apparent axis, even a tilted view must span
    # at least the smallest width of the transverse hull.
    points = mesh.vertices
    length = np.ptp(points[:, axis])
    cross = np.delete(points, axis, axis=1)
    hull = cross[ConvexHull(cross).vertices]
    normals = np.diff(np.vstack([hull, hull[0]]), axis=0)[:, ::-1] * [1, -1]
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    least = np.ptp(hull @ normals.T, axis=0).min()
    chord = pdist(points[ConvexHull(points).vertices]).max()
    width = pdist(hull).max()
    print("length / diameter, side aspect, upper bound", length, width,
          length / width, chord / least)
    return length / width, chord / least


def radii(mesh, z):
    # Include the inside of every chord, not just the bore vertices.
    lines = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])
    a, b = lines[:, :, :2].transpose(1, 0, 2)
    d = b - a
    t = np.clip(-(a * d).sum(axis=1) / (d * d).sum(axis=1), 0, 1)
    inside = np.linalg.norm(a + t[:, None] * d, axis=1).min()
    return inside, np.linalg.norm(lines[:, :, :2], axis=2).max()


def check(scene):
    def group(name):
        return trimesh.util.concatenate(list(solids(scene, name)))

    slider = group("slidingPinion")
    aspect, bound = profile(slider, 0)
    assert 1.204 < aspect < 1.207 and 1.557 < bound < 1.560
    cannon = group("cannon")
    aspect, bound = profile(cannon, 2)
    assert 1.691 < aspect < 1.694 and 1.891 < bound < 1.894
    (teeth,) = (m for m in solids(scene, "cannon") if m.extents[0] > 2)
    np.testing.assert_allclose(teeth.bounds[:, 2], [-2.29, -1.884], atol=2e-6, rtol=0)

    # DTK 5 supports a wider entrance on the gear side. Bound the
    # exported 72-sided opening at its vertices and between them.
    # Preserve the inset sleeve, the joint and the smaller running bore.
    mouth = radii(teeth, -1.98)
    circle = np.linalg.norm(teeth.vertices[:, :2], axis=1)
    ratio = circle.min() / mouth[1]
    print("Entrance / tooth diameter, inscribed radius", ratio, mouth[0])
    assert 0.425 < ratio < 0.435 and 0.475 < mouth[0] < 0.476
    for z in (-2.135, -2.07, -1.89):
        assert 0.475 < radii(cannon, z)[0] < 0.476, z
    (tube,) = (m for m in solids(scene, "cannon") if m.extents[2] > 1.5)
    assert abs(tube.bounds[1, 2] + 2.14) < 2e-6
    assert abs(radii(cannon, -2.18)[0] - 0.384) < 0.00025
    assert radii(tube, -2.18)[1] - circle.min() > 0.018
    assert distance(body(teeth), body(tube)) <= 0, "detached counterbore"

    hour = group("hourWheel")
    minute = group("minute")
    for z, expected in [(-2.61, 0.658), (-3.50, 0.578), (-4.55, 0.650), (-5.58, 0.535)]:
        radius = radii(cannon, z)[1]
        assert abs(radius - expected) < 2e-6, (z, radius)
        sleeve = minute if z < -5.35 else hour
        play = radii(sleeve, z)[0] - radius
        print(f"Tube radius and radial play at {z}", radius, play)
        if sleeve is minute:
            assert 0.0004 < play < 0.0006
        else:
            assert play > 0.008

    # Test both plate skins and the intact floor. The shaft, friction
    # land and through hole remain narrower beyond the tooth pocket.
    moving = body(cannon)
    for name in ["dialPlate", "plate"]:
        sheet = trimesh.util.concatenate([
            m for m in solids(scene, name) if m.bounds[0, 2] < -1.85
        ])
        wall = radii(sheet, -2.07 if name == "dialPlate" else -1.97)[0]
        assert 1.120 < wall < 1.123, (name, wall)
        # A circular passage must admit even the longest tip through
        # a full revolution, including between the vertices of the rim.
        reach = np.linalg.norm(teeth.vertices[:, :2], axis=1).max()
        assert wall - reach > 0.014
        fixed = body(sheet)
        gap = distance(moving, fixed)
        print(name, "wall and gap", wall, gap)
        assert 0.014 < gap < 0.016
        if name == "plate":
            assert 0.413 < radii(sheet, -1.77)[0] < 0.417
            overrun = teeth.copy().apply_translation([0, 0, 0.025])
            assert distance(body(overrun), fixed) <= 0, "missing pocket floor"

    assert 0.008 < distance(moving, body(hour)) < 0.010
    assert 0.0004 < distance(moving, body(minute)) < 0.0006
    overrun = cannon.copy().apply_translation([0, 0, -0.012])
    assert distance(body(overrun), body(minute)) <= 0, "missing receiver ceiling"
    print("Rejected overtravel at both ends of the cannon")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--photos", type=Path)
    args = parser.parse_args()
    if args.photos:
        photos(args.photos)
    check(trimesh.load_scene(args.model, process=False))
