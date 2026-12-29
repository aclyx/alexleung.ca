"""Count 059 from its exported flanks and optionally three DTK photographs.

Use the assembly.py environment. For --photos supply a directory containing
the native JPEGs from the DTK 3861 service print. This also needs Pillow.
"""

import argparse
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, solids
from scipy.ndimage import gaussian_filter1d, map_coordinates

# View, print image, bore seed and tip semiaxes in native pixels.
VIEWS = [
    (4, 15, (476.2, 265.5), (18, 16.4),
     "299ee588570acc0498622f5e798be6ec2ea805eb420ba3c418a792bc013ba2c3"),
    (42, 59, (475, 264), (18, 16),
     "4fd736bf805eb2aa96083470d7b316620030d0224558733e51da7747c6cdfec1"),
    (43, 60, (140, 204.8), (35, 31.8),
     "d3812c6b6aca53a543669639e550b42decb272bcdfe500d540752fb952ff9207"),
]


def pinion(scene):
    (part,) = solids(scene, "motion", "steel")
    origin = axis(scene, "motion")
    for z, radius in product((-2.49, -2.43, -2.37), (0.76, 0.79, 0.83)):
        lines = trimesh.intersections.mesh_plane(part, [0, 0, 1], [0, 0, z])
        # Intersect each segment with a circle between the root and tip.
        # Half-open intervals count a vertex on the section just once.
        start, end = lines[:, :, :2].transpose(1, 0, 2) - origin
        delta = end - start
        a = np.sum(delta * delta, axis=1)
        b = np.sum(start * delta, axis=1)
        c = np.sum(start * start, axis=1) - radius**2
        discriminant = b**2 - a * c
        mask = (discriminant > 0) & (a > 0)
        t = (-b[mask, None] + np.sqrt(discriminant[mask, None]) * [-1, 1]) / a[mask, None]
        i, j = np.where((t >= 0) & (t < 1))
        xy = start[mask][i] + t[i, j, None] * delta[mask][i]
        theta = np.sort(np.arctan2(xy[:, 1], xy[:, 0]))
        assert len(theta) == 24, (z, radius, len(theta))
        # The left flanks and the right flanks each repeat once a pitch.
        pitch = np.diff(np.r_[theta, theta[:2] + 2 * np.pi], n=1)
        assert np.max(abs(pitch[:-1] + pitch[1:] - np.pi / 6)) < 1e-5
    print("059 pinion, 12 leaves at three heights and three radii")


def centre(grey, seed, axes, loose):
    # Use the hole or post alone. The number of leaves never enters the fit.
    r = np.linspace(0.30, 0.51, 150)
    u = np.arange(360) * np.pi / 180
    k = np.array([np.cos(u), np.sin(u)])
    xy = np.array(seed, float)
    for _ in range(5):
        points = xy[:, None, None] + (k * axes[:, None])[:, :, None] * r
        band = map_coordinates(grey, points[::-1], order=1)
        if loose:
            index = gaussian_filter1d(band, 4, axis=1, order=1).argmax(axis=1)
        else:
            index = band.argmin(axis=1)
        valid = (index > 3) & (index < 145)
        assert valid.sum() > 120
        fit = np.column_stack([np.ones(len(u)), k.T])
        shift = np.linalg.lstsq(fit[valid], r[index[valid]], rcond=None)[0][1:]
        xy += axes * shift
    return xy


def read_view(folder, view, file, seed, semiaxes, digest):
    from PIL import Image

    path = folder / f"img-{file:03}.jpg"
    assert sha256(path.read_bytes()).hexdigest() == digest
    red, green, blue = np.asarray(Image.open(path).convert("RGB"), float).transpose(2, 0, 1)
    grey = (red + green + blue) / 3
    axes = np.array(semiaxes)
    xy = centre(grey, seed, axes, view == 43)
    u = np.arange(720) * np.pi / 360
    k = np.stack([np.cos(u), np.sin(u)])
    winners = []
    bands = [(0.66, 1), (0.72, 0.92), (0.8, 1.04)]
    offsets = (-0.5, 0, 0.5)
    for dx, dy, scale, band in product(offsets, offsets, (0.965, 1, 1.035), bands):
        rays = k * (axes * [1, scale])[:, None]
        points = (xy + [dx, dy])[:, None, None] + rays[:, :, None] * np.linspace(*band, 22)
        r, g, b = (map_coordinates(channel, points[::-1], order=1)
                   for channel in (red, green, blue))
        # The gray steel tips lie on a yellow web. Compare plain intensity
        # with a score that downweights the red excess in the brass.
        signals = np.stack([(r + g + b) / 3, b - abs(r - b)]).mean(axis=-1)
        power = abs(np.fft.rfft(signals, axis=-1))
        winners.append(6 + np.argmax(power[:, 6:25], axis=1))
    votes = np.asarray(winners)
    print(f"DTK {view} center", xy.round(3))
    for label, column in zip(("intensity", "steel contrast"), votes.T):
        print(label, {int(k): int((column == k).sum()) for k in np.unique(column)})
    return votes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--photos", type=Path)
    args = parser.parse_args()
    if args.photos:
        for row in VIEWS:
            result = read_view(args.photos, *row)
            assert result.shape == (81, 2)
            assert (result[:, 1] == 12).sum() >= 75
            if row[0] != 43:
                assert (result[:, 0] == 12).sum() >= 75
    pinion(trimesh.load_scene(args.model, process=False))
