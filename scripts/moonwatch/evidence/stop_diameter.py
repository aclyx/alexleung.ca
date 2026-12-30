"""Measure a possible stop seat and the loose projection independently.

Pass the folder containing ref-005.jpg and ref-009.jpg from pdfimages -j
on the entire 26-page audit. Run with stop_joint.py's dependencies.
"""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image
from plate_registration import CONTROLS
from scipy.ndimage import label
from stop_blade import face_scales
from stop_joint import CHANNEL, FRAMES, cameras
from support_service import FIXINGS, PLATE


def read(folder, name, digest):
    path = folder / name
    assert sha256(path.read_bytes()).hexdigest() == digest
    with Image.open(path) as source:
        return np.asarray(source.convert("L"))


def loose(photo):
    # Under scaled orthography, the major axis of a circular end face
    # is normal to the projected cylinder axis. Neither its tilt magnitude
    # nor the length of the cylinder changes the width in this direction.
    crop = photo[140:190, 590:655]
    directions = []
    for cutoff, *_ in face_scales(photo):
        regions, _ = label(crop > cutoff)
        y, x = np.where(regions == regions[24, 31])
        _, vectors = np.linalg.eigh(np.cov([x, y], bias=True))
        directions.append(vectors[:, 1] * np.sign(vectors[0, 1]))
    assert len(directions) == 32
    axes = np.array(directions).T
    print("Major axis directions, min / max", axes.min(axis=1), axes.max(axis=1))
    # Windows on opposite exposed edges below the blade. Only dark
    # pixel centers count. Partial occlusion can shorten this span.
    for cutoff in (115, 130, 145, 160, 175, 190):
        left = np.argwhere(photo[221:227, 618:629] < cutoff)[:, ::-1] + [618, 221]
        right = np.argwhere(photo[207:214, 656:667] < cutoff)[:, ::-1] + [656, 207]
        span = (right @ axes).max(axis=0) - (left @ axes).min(axis=0)
        limits = np.array([span.min(), span.max()])
        print(cutoff, "span px, then at 66.58 px/mm", limits, limits / 66.58)


def transforms():
    # Fixed DTK 34 plate registration. The six local channel landmarks
    # transfer 172 s back into that photograph. Hold out the dark spot
    # and repeat with each local landmark removed.
    plate = np.array(PLATE[34][:7] + FIXINGS[34])
    marks = np.array(FRAMES[172][0])
    origin = np.array([486, 429])
    basis = origin + np.array([[0, 0], [1, 0], [0, 1]])
    for _, to_model in cameras(plate, CONTROLS, -1):
        for omit in range(-1, 6):
            keep = np.arange(6) != omit
            for _, to_plate in cameras(marks[keep], CHANNEL[:6][keep], 1):
                mapped = to_model(to_plate(basis))
                yield mapped[1:] - mapped[0]


def seat(photo):
    # Inner dark patch only. The outer ring has a different center
    # and its top edge is in shadow. A dark mouth need not measure
    # the working land at depth.
    maps = np.array(list(transforms()))
    minimum_scale = np.linalg.svd(maps, compute_uv=False)[:, 1]
    print("Least expansion, model mm/px", minimum_scale.min(), minimum_scale.max())
    crop = photo[410:452, 467:505]
    observed = []
    for cutoff in range(60, 171, 10):
        regions, _ = label(crop < cutoff)
        y, x = np.where(regions == regions[21, 19])
        assert x.min() > 0 and x.max() < 37 and y.min() > 0 and y.max() < 41
        # Filled ellipse diameter = four principal standard deviations.
        points = np.column_stack((x + 467, y + 410))
        sizes = 4 * np.sqrt(np.linalg.eigvalsh(np.cov(points.T, bias=True)))
        observed.append([*points.mean(axis=0), *sizes])
    rows = np.array(observed)
    print("Patch center, minor, major px min / max", rows.min(axis=0), rows.max(axis=0))
    # Give the longer image dimension the smallest local inverse scale
    # as for a circular opening. The opening is not assumed coplanar
    # with all fiducials, so this is a scale comparison only.
    apparent = np.outer(rows[:, 3], minimum_scale)
    print("Apparent diameter, model mm min / median / max",
          np.percentile(apparent, [0, 50, 100]))


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    seat(read(folder, "ref-005.jpg",
              "f4173b47beec8a1e89af4cc80d1ebdecb57f728a206130d48ba50be612e76a0b"))
    loose(read(folder, "ref-009.jpg",
               "811cbfe8fc4c547f1142ddc1b95ea7beb6c256916e74b5e7a10cae9aaaa8c7ad"))
