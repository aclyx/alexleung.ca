"""Recheck runner port registration at 07:01, Bilibili BV1dUZ4B2EYr.

Pass the JPEG extracted from the geometry audit, then optionally a GLB.
The hammer fit and staff baseline share the fitted rim and aperture.
"""

import sys
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, solids
from pickup_crest import collar_bounds
from pickup_facets import post_center
from pickup_port import angle, cross, port, runner
from pickup_seat import slide_axis
from pickup_shoulder import landmarks, radius
from PIL import Image


def hammer_edge(red, correction, interval, threshold):
    # Left edge of the seconds hammer near the cam, before the bright
    # bevel ends. Locate the dark-to-bright transition from the left.
    y = np.arange(*interval)
    origins = np.c_[295.5 + 0.775 * (y - 166), y]
    steps = np.arange(-3.0, 3.01, 0.02)
    x = origins[:, 0] + cross(
        -red, -threshold, origins[:, None, :], np.tile([1, 0], (len(y), 1)), steps
    )
    assert np.isfinite(x).all()
    slope, intercept = np.polyfit(y, x, 1)
    return angle(correction @ [slope, 1]) + 90, np.std(x - slope * y - intercept)


def pad_check(scene):
    (collar,) = solids(scene, "finger", "silver")
    (bar,) = solids(scene, "finger", "chrome")
    (backing,) = solids(scene, "runner", "silver")
    pad = min(solids(scene, "runner", "dark"), key=radius)
    play, lag, _, delta, lateral = collar_bounds(scene, bar)
    along = slide_axis(collar, bar)
    transverse = np.array([-along[1], along[0]])
    center = post_center(pad)
    r = np.linalg.norm(center)
    off = np.arctan2(center @ transverse, center @ along)
    y = bar.vertices[:, :2] @ transverse
    half_width = np.max(abs(y))
    moved = r * np.sin(off + np.array([-1, 1]) * (play + lag))
    print("Pad bearing and offset from slot (degrees)", angle(center), np.degrees(off))
    print(
        "Transverse position, export and both limits (mm)", center @ transverse, moved
    )
    print(
        "Bar half-width and minimum transverse miss",
        half_width,
        min(abs(moved)) - lateral - half_width,
    )
    print(
        "Vertical gaps pad/bar, backing/bar, backing/collar",
        pad.bounds[0, 2] - bar.bounds[1, 2],
        backing.bounds[0, 2] - bar.bounds[1, 2],
        backing.bounds[0, 2] - collar.bounds[1, 2],
    )
    # Bound the entire pad by its farthest vertex. A radial separation
    # from the collar remains for any relative clocking and slide.
    outside = np.linalg.norm(pad.vertices[:, :2] - center, axis=1).max()
    clear = r - outside - radius(collar) - np.linalg.norm(delta) - lateral
    print("Pad/collar radial lower bound (mm)", clear)
    assert clear > 0.45
    assert pad.bounds[0, 2] - bar.bounds[1, 2] > 0.06899
    assert min(abs(moved)) - lateral - half_width > 0.008
    assert abs(center @ transverse) < half_width


def main(path, model):
    assert (
        sha256(path.read_bytes()).hexdigest()
        == "aeaed242fed94636f0589bac3ec7957006ecde25bb78744d9d85ba4589471364"
    )
    red = np.asarray(Image.open(path).convert("RGB"), float)[:, :, 0]
    center, corr = runner(red)
    ports = np.array(
        [angle(corr @ (port(red, t, corr) - center)) for t in (100, 120, 145, 165)]
    )
    fits = [
        hammer_edge(red, corr, window, t)
        for window, t in product(((166, 190), (168, 189), (169, 188)), (145, 150, 160))
    ]
    normals, errors = np.array(fits).T
    measured = normals[:, None] - ports
    print("Center", center, "rectifier", corr)
    print("Port", ports, "hammer normals", normals, "max RMS px", errors.max())
    print("Offset / hammer, degrees", np.percentile(measured, [0, 50, 100]))
    scene = trimesh.load(model, force="scene")
    web, rib = sorted(solids(scene, "runner", "brass"), key=radius, reverse=True)
    opening = np.degrees(landmarks(web, rib)[0])
    (heart,) = solids(scene, "heart", "brushed")
    xy = heart.vertices[:, :2]
    tip = angle(xy[np.argmax(np.linalg.norm(xy, axis=1))])
    offset = opening - tip
    # Separate sensitivity check. Seconds and minute staff ends share the
    # same model Z. At reset the heart peak should oppose the hammer.
    baseline = np.subtract([539, 222], [284, 184])
    axis = 180 + angle(corr @ baseline) - tip
    perturbed = np.array(
        [180 + angle(corr @ (baseline + d)) - tip for d in product((-2, 2), repeat=2)]
    )
    check = perturbed[:, None] - ports
    print(
        "Offset / reset baseline, degrees",
        axis - ports,
        "±1 px per center",
        check.min(),
        check.max(),
    )
    # Different source and image scale. Compare published picks only,
    # without estimating foreshortening from the other shot.
    old = angle(np.subtract([595, 331], [551, 361]))
    same_layer = angle(np.subtract([440, 245], [408, 272]))
    print(
        "DTK 18 change of origins, no tilt correction",
        np.array([111.0, 112.0]) + old - same_layer,
    )
    for label, value in (("GLB", offset), ("previous", 111.5), ("trial", 117)):
        print(
            label,
            value,
            "max abs hammer / baseline error",
            np.abs(measured - value).max(),
            np.abs(axis - ports - value).max(),
        )
    assert np.abs(measured - 111.5).min() > 4.5 and np.abs(check - 111.5).min() > 4
    assert np.abs(measured - offset).max() < 2 and np.abs(check - offset).max() < 2
    pad_check(scene)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else MODEL)
