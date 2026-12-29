"""Compare the through-opening from both plate faces with DTK's 3861.

Run from the repo root. Optionally pass the pdfimages -j directory as
--photos and the earlier export as --before. All lengths are model mm.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image
from scipy.ndimage import label
from shapely import contains_xy, polygons, union_all
from shapely.geometry import Point, Polygon, box

from assembly import MODEL
from bridge_service import homography, project
from chrono_bridge import axis, body, distance, solids
from power_path import angular_step, radii, teeth
from train_bearings import PHOTOS
from train_fit import AXES, FIXINGS, PLATE, SCREWS


def opening(scene, group):
    # Collect the projection of all the triangles across the full thickness.
    # A blind engraving on either face, or one blocked by a second mesh,
    # must not pass as a window. Positive-Z normals suffice for closed solids.
    tri = np.concatenate([m.triangles[:, :, :2] for m in solids(scene, group)])
    near = (tri.max(1) > [-4, -4]).all(1) & (tri.min(1) < [3, -0.4]).all(1)
    a, b, c = tri[near].transpose(1, 0, 2)
    u, v = b - a, c - a
    keep = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0] > 1e-10
    metal = union_all(polygons(tri[near][keep]))
    empty = box(-4, -4, 3, -0.4).difference(metal)
    (lens,) = (p for p in empty.geoms if p.contains(Point(-0.85, -1.96)))
    assert lens.is_valid and not lens.interiors
    return lens


def inspect(scene, check=True):
    plate, skin = [opening(scene, g) for g in ("plate", "dialPlate")]
    lens = plate.intersection(skin)
    print("Plate, skin, clear areas", plate.area, skin.area, lens.area)
    print(
        "Centroid",
        lens.centroid.coords[0],
        "lip difference",
        plate.symmetric_difference(skin).area,
    )
    center = axis(scene, "barrel")
    (cover,) = (
        m
        for m in solids(scene, "barrel", "brass")
        if m.extents[0] > 10 and m.bounds[0, 2] < -1.3
    )
    outer = radii(cover, center).max()
    wheel = teeth(scene, "barrel", 86)
    ratio = outer / radii(wheel, np.zeros(2)).max()
    # Stay inside the continuous part of the circular cover in every
    # rotational phase. The two screw bores are well inside the inner lip.
    inscribed = outer * np.cos(angular_step(cover, center, outer) / 2)
    backed = (
        lens.intersection(Point(center).buffer(inscribed, quad_segs=96)).area
        / lens.area
    )
    print("Cover fraction", backed)
    wall = np.array(lens.exterior.coords) - center
    radial = np.linalg.norm(wall, axis=1)
    print("Min/max lip radius", radial.min(), radial.max(), "cover/tips", ratio)
    if check:
        assert plate.symmetric_difference(skin).area < 0.001
        assert 6.09 < lens.area < 6.25
        assert lens.centroid.distance(Point(-0.89, -1.74)) < 0.03
        assert 4.20 < radial.min() < 4.22 and 5.72 < radial.max() < 5.74
        assert lens.distance(Point(0, 0)) > 1.16
        assert 0.894 < ratio < 0.898 and 0.78 < backed < 0.85
    for g in ("plate", "dialPlate"):
        base = body(trimesh.util.concatenate(list(solids(scene, g))))
        gap = distance(body(cover), base)
        print(g, "cover gap", gap)
        assert gap > 0.29
        # A larger cover can hide the outer slot while striking the recess.
        if check and g == "plate":
            trial = cover.copy().apply_translation(-np.r_[center, 0])
            trial.apply_scale([1.07, 1.07, 1])
            trial.apply_translation(np.r_[center, 0])
            assert distance(body(trial), base) <= 0, "missed pocket wall"
    return lens


def photos(scene, lens, directory, check=True):
    marks = {
        item["title"]: [item["x"], item["y"]]
        for edge in scene.graph.transforms.edge_data.values()
        for item in edge.get("metadata", {}).get("fittings", [])
    }
    xy = np.array([axis(scene, n) for n in AXES] + [marks[k] for k in SCREWS])
    for i, seed in [
        (34, (396, 256)),
        (36, (400, 257)),
        (45, (395, 347)),
        (46, (400, 257)),
    ]:
        path = directory / f"img-{i + 17:03d}.jpg"
        assert sha256(path.read_bytes()).hexdigest() == PHOTOS[i]
        gray = np.asarray(Image.open(path).convert("L"))
        px = np.array(PLATE[i][:7] + FIXINGS[i]) * 800 / 1080
        cam = homography(xy, px)
        outline = Polygon(project(cam, np.array(lens.exterior.coords)))
        yy, xx = np.indices(gray.shape)
        span = contains_xy(outline, xx, yy)
        for t in (215, 220, 230):
            regions, _ = label(gray > t)
            k = regions[seed[::-1]]
            ref = regions == k
            assert k > 0 and 3000 < ref.sum() < 4500
            overlap = np.sum(ref & span) / np.sum(ref | span)
            observed = np.argwhere(ref).mean(0)[::-1]
            miss = np.linalg.norm(observed - outline.centroid.coords[0])
            ratio = outline.area / ref.sum()
            print(
                i,
                t,
                "overlap / ratio / center miss (px)",
                np.round([overlap, ratio, miss], 4),
            )
            if check:
                assert overlap > 0.70 and 0.82 < ratio < 1.02
                assert miss < (7 if i == 45 else 5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--photos", type=Path)
    parser.add_argument("--before", type=Path)
    args = parser.parse_args()
    for path in (args.before, MODEL):
        if path is None:
            continue
        print(path)
        scene = trimesh.load_scene(path, process=False)
        lens = inspect(scene, path == MODEL)
        if args.photos:
            photos(scene, lens, args.photos, path == MODEL)
