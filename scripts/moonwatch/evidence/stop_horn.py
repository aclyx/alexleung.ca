"""Check the exported stop neck, flare and required radial reach.

Pass --photo /path/to/img-052.jpg to resample DTK 35 from the PDF.
The camera is oblique. Ratio comparisons use parallel image sections.
This is a profile regression, not an independent fit of the whole part.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh

from assembly import MODEL
from keyless_contact import groove_surfaces, pieces


def photographic_ratios(path):
    from PIL import Image
    from scipy.ndimage import map_coordinates

    assert sha256(path.read_bytes()).hexdigest() == (
        "dcf8f69a2e2be36a5a729afc7fe0bd251b3f7c4242a11a1b099ddd12a262fda1"
    )
    image = np.array(Image.open(path).convert("L"), dtype=float)
    assert image.shape == (450, 800)
    tip = np.array([389, 95])
    for pivot in ([463, 127], [460, 124], [466, 130]):
        axis = tip - pivot
        axis = axis / np.linalg.norm(axis)
        normal = np.array([-axis[1], axis[0]])
        for cutoff in (150, 170, 190):
            widths = []
            for distance in (20, 25, 30, 35, 4, 2, 0, -2):
                v = np.arange(-26, 26, 0.1)
                points = tip - distance * axis + v[:, None] * normal
                values = map_coordinates(image, points.T[::-1], order=1)
                widths.append(np.ptp(v[values < cutoff]))
            yield np.median(widths[:4]) / max(widths[4:])


def check(path):
    scene = trimesh.load_scene(path, process=False)
    stop = list(pieces(scene, "balanceStop"))
    (blank,) = [m for m in stop if m.extents[0] > 5]
    (terminal,) = [m for m in stop if m.bounds[1, 2] > 1]
    pivot = scene.graph["balanceStop"][0][:2, 3]
    reach = np.linalg.norm(terminal.bounds.mean(axis=0)[:2] - pivot)
    stem = scene.graph["slidingPinion"][0][:2, 3]
    wind, _, _ = groove_surfaces(pieces(scene, "slidingPinion"))
    minimum = pivot[1] - wind.bounds[1, 1]
    # Even an ideal, zero-width tip must reach as far as the winding
    # flange in projection. The loose-view ratio is a negative control.
    assert abs(stem[1]) < 1e-6
    assert 0.22 * reach < minimum < pivot[1] - blank.bounds[0, 1]
    print("Minimum reach, 22% trial, miss", minimum, 0.22 * reach, minimum - 0.22 * reach)

    # Widths are measured on the outline of the exported flat, including
    # its edge bevel. Stay inside the straight neck and beyond the flare.
    a = blank.triangles[:, :, :2].reshape(-1, 2)
    b = np.roll(blank.triangles[:, :, :2], 1, axis=1).reshape(-1, 2)

    tip = blank.vertices[blank.vertices[:, 1] == blank.bounds[0, 1], 0]
    axis = (tip.min() + tip.max()) / 2

    def width(offset):
        y = blank.bounds[0, 1] + offset
        mask = (a[:, 1] < y) != (b[:, 1] < y)
        u, v = a[mask], b[mask]
        x = u[:, 0] + (v[:, 0] - u[:, 0]) * (y - u[:, 1]) / (v[:, 1] - u[:, 1])
        # A transverse cut can also cross the long arm. Join the
        # projected intervals of incident triangles and keep only
        # the continuous section through the centre of the horn.
        intervals = np.sort(x.reshape(-1, 2), axis=1)
        spans = []
        for lo, hi in sorted(map(tuple, intervals)):
            if not spans or lo > spans[-1][1] + 1e-9:
                spans.append([lo, hi])
            else:
                spans[-1][1] = max(spans[-1][1], hi)
        (width,) = [hi - lo for lo, hi in spans if lo < axis < hi]
        return width

    neck = [width(d) for d in (0.42, 0.55, 0.70, 0.82)]
    flare = max(width(d) for d in (0.002, 0.005, 0.009))
    ratio = np.median(neck) / flare
    print("Neck, flare, ratio", np.round(neck, 5), flare, ratio)
    # Allow image-edge and bevel uncertainty beyond the nine photo picks.
    assert 0.77 < ratio < 0.85 and np.ptp(neck) < 0.004


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", nargs="?", default=MODEL)
    parser.add_argument("--photo", type=Path)
    args = parser.parse_args()
    if args.photo:
        ratios = list(photographic_ratios(args.photo))
        print("DTK 35 neck/flare", np.round(ratios, 3))
    check(args.model)
