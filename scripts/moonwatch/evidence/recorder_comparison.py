"""Reproduce the 3861 face comparison on the two embedded DTK JPEGs.

Usage from repo root: python scripts/moonwatch/evidence/recorder_comparison.py
  path/to/extracted/jpegs [path/to/movement.glb]
The photos and controls come from one service. These are fit statistics.
"""

import hashlib
import itertools
import sys
from pathlib import Path

import numpy as np
import shapely
import trimesh
from PIL import Image
from scipy.ndimage import map_coordinates
from shapely.geometry import Point, Polygon

from chrono_bridge import MODEL, axis, solids
from recorder_faces import section


def image(folder, number, sha):
    path = folder / f"img-{number:03d}.jpg"
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Unexpected DTK print JPEG {path}")
    return np.asarray(Image.open(path), float)


def color(im, label, x, y):
    v, u = np.indices(im.shape[:2]) + 0.5
    delta = im[:, :, 0] - im[:, :, 2]
    values = [np.median(delta[np.hypot(u - x, v - y) < r]) for r in (2, 3, 4)]
    print(label, "median R-B within 2, 3, 4 px", np.round(values, 2))


def counter(im, scene):
    # Lock rotation to the shaft and mark, excluding all apertures from
    # registration. Use the full hammer profile for occlusion on both GLBs.
    center = axis(scene, "counter")
    (cam,) = solids(scene, "minuteHeart", "brushed")
    (deck,) = solids(scene, "counter", "brass")
    profile, eyes = section(cam, center, 3.095)
    (mark,) = [p for p in eyes if not p.contains(Point(0, 0))]
    _, holes = section(deck, center, 2.59)
    theta = np.arctan2(16, 19) + np.arctan2(mark.centroid.y, mark.centroid.x)
    c, s = np.cos(theta), np.sin(theta)
    camera = np.array([[c, s], [s, -c]])

    def project(poly):
        return Polygon(np.array(poly.exterior.coords) @ camera)

    polygons = [project(p) for p in holes if not p.contains(Point(0, 0))]
    az = np.radians(np.arange(360))
    r = np.arange(1.04, 1.871, 0.02)[:, None]
    xy = r[:, :, None] * np.stack([np.cos(az), np.sin(az)], axis=1)
    coords = xy.transpose(2, 0, 1)
    exposed = ~shapely.contains_xy(project(profile).buffer(0.062), *coords)
    openings = exposed & shapely.contains_xy(shapely.union_all(polygons), *coords)
    assert openings.any(), "No visible counter opening"
    scores = []
    area = np.sum(r * openings)
    for x, y, roll, scale, aspect in itertools.product(
        (522, 524, 526), (174, 176, 178, 180), (-4, 0, 4),
        (22.99, 23.7, 24.41), (1, 0.96)
    ):
        c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll))
        px = xy @ [[c, s], [-s, c]] * scale * [1, aspect] + [x - 0.5, y - 0.5]
        green = map_coordinates(im[:, :, 1], px.transpose(2, 0, 1)[::-1], order=1)
        for threshold in (65, 90, 115):
            dark = (green < threshold) & exposed
            overlap = np.sum((openings & dark) * r)
            scores.append(overlap / (area + np.sum(dark * r) - overlap))
    print("counter exposed opening area (model mm²)", round(area * np.pi / 9000, 5))
    print(len(scores), "dark overlap IoU, percentiles 10, 50, 90",
          np.round(np.percentile(scores, [10, 50, 90]), 5))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    dt18 = image(folder, 33, "f9043b74501e3ad3a53caa8ed1892ede20f666256e4158979973f41cdfbb5049")
    dt19 = image(folder, 35, "2c7b05155adea143ae4999692a68948ef06859579733a63aa34d8fe266b36151")
    # Pick the tooth envelope and inner lip near the ends of the
    # counter's apparent major axis. Vary each span by two pixels.
    assert dt19.shape[:2] == (450, 800)
    tips = np.hypot(255 - 105, 104 - 240)
    inset = np.hypot(235 - 134, 131 - 221)
    print("DTK 19 inset/tip, ±2 px on each span", np.round(
        [(inset - 2) / (tips + 2), inset / tips, (inset + 2) / (tips - 2)], 3
    ))
    color(dt18, "seconds mark", 415, 292)
    color(dt18, "minute mark", 543, 192)
    color(dt18, "seconds wheel", 391, 233)
    color(dt18, "minute wheel", 516, 152)
    counter(dt18, trimesh.load_scene(sys.argv[2] if len(sys.argv) > 2 else MODEL, process=False))
