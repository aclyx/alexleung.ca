"""DTK 1 loose screw. Fit the head alone and test the projecting end.

Without --photo, replay the nominal measurements from img-010.jpg.
Use the original service-print JPEG to repeat the full sensitivity run.
Run dial_blade.py separately for the installed blade and blind seat.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh

from chrono_bridge import MODEL, solids

# Six widely spaced chords of the head, clear of the narrower shank.
ROWS = np.array([-0.41, -0.38, -0.35, 0.35, 0.38, 0.41])


def observe(image, cutoff, angle):
    from scipy.ndimage import label, map_coordinates

    patch = image[139:233, 576:665]
    marks, _ = label(patch < cutoff, np.ones((3, 3)))
    y, x = np.where(marks == np.argmax(np.bincount(marks.ravel())[1:]) + 1)
    s, c = np.sin(np.deg2rad(angle)), np.cos(np.deg2rad(angle))
    u, v = np.array([[c, s], [-s, c]]) @ [x - 43, y - 43]
    width = np.ptp(v) + 1
    offsets = (v.min() + v.max()) / 2 + ROWS[:, None] * width
    lines = np.arange(-0.6 * width, 0.6 * width, 0.05)
    hit = map_coordinates(
        patch,
        [43 + s * lines + c * offsets, 43 + c * lines - s * offsets],
        order=1,
        cval=255,
    ) < cutoff
    assert hit.any(axis=1).all()
    edges = np.c_[lines[hit.argmax(1)], lines[-1 - hit[:, ::-1].argmax(1)]]
    # Pick the outside edges even where glare separates the dark bands.
    station = edges.mean() - 34
    line = (v.min() + v.max()) / 2 + np.arange(-16, 16, 0.05)
    pilot = map_coordinates(
        patch,
        [43 + s * station + c * line, 43 + c * station - s * line],
        order=1,
        cval=255,
    ) < cutoff
    return (width, edges.ravel(), u.min() - 0.5), np.ptp(line[pilot])


def section(triangles, a):
    # Intersect all triangle edges with each transverse pick before
    # projecting. Sampling the nearest vertex biases the slot edges.
    b = np.roll(a, -1, axis=1)
    cut = (a > 0) != (b > 0)
    t = (a[cut] / (a[cut] - b[cut]))[:, None]
    return triangles[cut] * (1 - t) + np.roll(triangles, -1, axis=1)[cut] * t


def projections(scene):
    # Exclude the curved blade by finish. Include the thread, pilot,
    # both flats and the full underlying head, in assembly coordinates.
    screw = np.concatenate([
        m.triangles for finish in ("steel", "dark", "polish")
        for m in solids(scene, "dialBlade", finish)
    ])
    screw -= (screw.max((0, 1)) + screw.min((0, 1))) / 2
    up = np.array([0, 0, -1])
    tilt = np.deg2rad(np.arange(61))
    models, cameras = [], []
    for roll in np.deg2rad(np.arange(0, 360, 30)):
        c, s = np.cos(roll), np.sin(roll)
        side = np.array([-s, c, 0])
        y = screw @ side
        width = np.ptp(y)
        centre = (y.min() + y.max()) / 2
        axes = np.outer(np.cos(tilt), up) - np.outer(np.sin(tilt), [c, s, 0])
        edges = []
        for row in ROWS:
            x = section(screw, y - centre - row * width) @ axes.T
            edges.extend([x.min(axis=0), x.max(axis=0)])
        for view, pencil in zip(axes, np.array(edges).T, strict=True):
            models.append((pencil - pencil.mean()) / width)
            cameras.append((np.c_[view, side], [pencil.mean(), centre], width))
    return screw, np.array(models), cameras


def fit(models, width, edges, tip):
    screw, predictions, cameras = models
    observed = edges - edges.mean()
    error = np.sqrt(np.mean((width * predictions - observed) ** 2, axis=1))
    best = error.argmin()
    axes, centre, diameter = cameras[best]
    shape = (screw @ axes - centre) * (width / diameter)
    residual = shape[:, :, 0].min() - (tip - edges.mean())
    return shape, error[best], residual


def check(scene, photo):
    models = projections(scene)

    if photo:
        from PIL import Image

        assert sha256(photo.read_bytes()).hexdigest() == (
            "88381ab4ae73eb1d0af790bcb539d606a10d6019c16a4940af4ab109384e3e1d"
        )
        grey = np.asarray(Image.open(photo).convert("L"), float)
        # Repeat the original axis pick and the independent best head
        # direction. No shank samples enter the camera search.
        scores = []
        for angle in np.arange(195.7, 207, 0.3):
            observations, _ = observe(grey, 155, angle)
            scores.append((fit(models, *observations)[1], angle))
        best = min(scores)[1]
        for centre in [197.7, best]:
            trials = []
            for cutoff in range(115, 196, 20):
                for delta in range(-2, 3):
                    observations, width = observe(grey, cutoff, centre + delta)
                    _, rms, residual = fit(models, *observations)
                    trials.append([rms, residual, width])
            print(
                f"DTK 1 at {centre:.1f}°, 25 head RMS, tip miss and width picks in px",
                np.percentile(trials, [0, 50, 100], axis=0),
            )
            assert np.max(np.abs(trials), axis=0)[1] < 2

    # Archived DTK 1 edges at 203.8° and grayscale cutoff 155.
    edges = np.array([
        -12.4174, 12.0826, -13.5674, 13.1326, -14.5174, 14.0326,
        -13.7674, 14.4826, -12.7674, 12.7826, -11.7174, 10.6326,
    ])
    shape, rms, residual = fit(models, 62.94566, edges, -41.32165)
    print("DTK 1 nominal head RMS and pilot residual, px", rms, residual)
    assert rms < 0.8 and abs(residual) < 1.5
    # At 34 px along the shank the photographed end is 14–17 px wide.
    # An extension at full thread or root diameter fails this test.
    cut = section(shape, shape[:, :, 0] + 34)
    width = np.ptp(cut[:, 1])
    print("Projected pilot width at 34 px", width)
    assert 14 < width < 17


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--photo", type=Path)
    args = parser.parse_args()
    check(trimesh.load_scene(args.model, process=False), args.photo)
