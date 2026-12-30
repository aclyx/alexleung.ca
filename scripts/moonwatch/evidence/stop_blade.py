"""Check both edges of the loose stop and the legacy installed landmarks.

Run from the repo root. See KEYLESS-REVIEW.md for optional JPEG inputs.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from keyless_contact import pieces
from keyless_registration import blade_cuts, blade_edge, edge_samples, fit
from PIL import Image
from plate_registration import CONTROLS
from stop_joint import current_controls
from support_service import FIXINGS, PLATE

# DTK 34 (800 px), then DTK 35 (1080 px). Columns 320,340,...,560
# informed the fit. Interleaved sections check interpolation.
INSTALLED = np.array(
    [
        [247.1324, 246.7885, 246.4038],
        [242.1176, 241.7647, 241.3725],
        [237.0282, 236.6538, 236.2692],
        [228.2182, 227.8431, 227.4510],
    ]
)
COLUMNS = np.arange(310, 571, 10)
LOOSE = np.array(
    [
        [435, 469],
        [425, 459],
        [417, 450],
        [408, 441],
        [399, 432],
        [390, 423],
        [381, 414],
        [372, 409],
        [363, 417],
        [353, 419],
        [344, 411],
        [336, 402],
        [328, 359],
        [320, 351],
        [312, 343],
        [304, 335],
        [296, 327],
        [288, 319],
        [280, 311],
        [272, 303],
        [264, 295],
        [256, 287],
        [248, 279],
        [238, 271],
        [229, 262],
        [219, 253],
        [209, 243],
    ]
)


def read(installed, loose):
    if installed:
        assert (
            sha256(installed.read_bytes()).hexdigest()
            == "a7ae98f1b7789d284365cb95868de8e2f23d2727a2487ca4c7dd6a12adacf69e"
        )
        image = (
            Image.open(installed)
            .convert("L")
            .resize((800, 640), Image.Resampling.BICUBIC)
        )
        np.testing.assert_allclose(
            edge_samples(np.asarray(image, float), 34), INSTALLED, atol=0.0001, rtol=0
        )
    if loose:
        assert (
            sha256(loose.read_bytes()).hexdigest()
            == "811cbfe8fc4c547f1142ddc1b95ea7beb6c256916e74b5e7a10cae9aaaa8c7ad"
        )
        image = np.asarray(Image.open(loose).convert("L"))
        for x, row in zip(COLUMNS, LOOSE, strict=True):
            ys = np.flatnonzero(image[185:, x] < 155) + 185
            np.testing.assert_array_equal(ys[[0, -1]], row)


def check(path):
    scene = trimesh.load_scene(path, process=False)
    (blank,) = [m for m in pieces(scene, "balanceStop") if m.extents[0] > 5]
    plate = np.array(PLATE[34][:7] + FIXINGS[34])
    errors = []
    camera = fit(current_controls(scene, path), plate, -1)
    for label, view in (("frozen", fit(CONTROLS, plate, -1)), ("current", camera)):
        upper = blade_edge(blank, view, 34)
        errors.append(np.abs(upper - INSTALLED).mean(axis=0))
        print(label, "DTK 34 mean absolute edge error", errors[-1].round(3))
    # Use the current plate fit from here on. Tie only the post
    # and the bend, leaving both long edges and the tab free to disagree.
    transfer = fit(
        np.array([[837, 295], [635, 391]]), np.array([[625, 170], [280, 500]]), 1
    )

    def loose_camera(points):
        return transfer(camera(points))

    sections = []
    for cuts in blade_cuts(blank, loose_camera, COLUMNS):
        # Take both extremes, including the tab even if it is separated
        # in this column. Exclude the short horn above the crop.
        blade = cuts[cuts.max(axis=1) >= 185]
        sections.append([max(185, blade.min()), blade.max()])
    residual = np.abs(sections - LOOSE)
    for label, rows in (("fit", residual[1::2]), ("interleaved", residual[::2])):
        print(
            label,
            "DTK 35 mean absolute edge errors and max",
            rows.mean(axis=0).round(3),
            round(rows.max(), 3),
        )
    # Regression bands at the two different image scales. Guard against
    # an isolated tab miss even when the whole-blade mean improves.
    assert np.max(errors) < 6, "installed upper edge"
    for rows in (residual[1::2], residual[::2]):
        assert np.all(rows.mean(axis=0) < 6) and rows.max() < 12, "loose blade or tab"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, nargs="?", default=MODEL)
    parser.add_argument("--dtk34", type=Path)
    parser.add_argument("--dtk35", type=Path)
    args = parser.parse_args()
    read(args.dtk34, args.dtk35)
    check(args.model)
