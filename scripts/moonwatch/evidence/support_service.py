"""Compare the 3861 supports across service stages, with held-out test marks.

Run support_service.py DTK_DIRECTORY SECOND_SERVICE_DIRECTORY OUTPUT_DIRECTORY.
Use the numbered original DTK JPEGs and frame-340.png through frame-354.png
from the second service. See REVISION-39.md for provenance and limitations.
Pixel coordinates start at the upper left. One frame is not a new movement.
"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from bridge_service import homography, project
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
from scipy.signal import find_peaks

# Seven common bearings, three openings and two more landmarks. The
# six evaluated screw locations never enter the fit. DTK 45 is flipped.
PLATE = {
    34: [
        [548, 402],
        [415, 435],
        [379, 537],
        [443, 625],
        [550, 645],
        [594, 700],
        [636, 620],
        [374, 631],
        [208, 380],
        [267, 664],
        [510, 797],
        [362, 758],
    ],
    46: [
        [548, 402],
        [414, 426],
        [369, 525],
        [424, 617],
        [531, 645],
        [570, 702],
        [619, 626],
        [354, 619],
        [213, 352],
        [241, 631],
        [472, 789],
        [327, 736],
    ],
    45: [
        [543, 411],
        [405, 378],
        [372, 282],
        [435, 199],
        [538, 179],
        [577, 129],
        [625, 201],
        [368, 194],
        [201, 428],
        [272, 165],
        [496, 58],
        [363, 87],
    ],
    36: [
        [541, 402],
        [407, 418],
        [360, 513],
        [407, 607],
        [509, 642],
        [543, 701],
        [598, 628],
        [338, 605],
        [216, 340],
        [225, 621],
        [438, 785],
        [301, 721],
    ],
}
# Eight right-hand landmarks include three smaller holes, three
# larger openings, the hole by the stem relief and the winding bearing.
# Keep each fixing out of the fit. Re-run without these landmarks too.
CROWN = {
    34: [
        [791, 390],
        [861, 397],
        [905, 374],
        [947, 381],
        [819, 423],
        [899, 456],
        [843, 483],
        [712, 276],
    ],
    36: [
        [784, 420],
        [855, 436],
        [903, 419],
        [944, 432],
        [808, 457],
        [886, 503],
        [823, 521],
        [723, 296],
    ],
    46: [
        [795, 407],
        [866, 418],
        [912, 398],
        [950, 410],
        [819, 441],
        [899, 480],
        [840, 506],
        [725, 286],
    ],
    45: [
        [788, 407],
        [858, 399],
        [907, 419],
        [945, 415],
        [813, 373],
        [890, 339],
        [833, 307],
        [719, 526],
    ],
}
FIXINGS = {
    34: [[420, 755], [588, 553], [668, 756], [234, 186], [844, 356], [225, 619]],
    46: [[388, 737], [575, 553], [640, 763], [257, 170], [850, 375], [204, 594]],
    36: [[360, 730], [557, 557], [605, 769], [271, 158], [842, 395], [194, 571]],
    45: [[417, 89], [576, 257], [644, 75], [214, 630], [844, 446], [231, 206]],
}
# First eleven shared train details plus eight alternative edge/plate picks.
TRAIN = {
    23: [
        [528, 383],
        [395, 415],
        [463, 190],
        [647, 357],
        [201, 204],
        [820, 315],
        [216, 630],
        [371, 670],
        [670, 61],
        [184, 456],
        [580, 252],
        [832, 539],
        [797, 596],
        [780, 673],
        [574, 772],
        [630, 733],
        [913, 470],
        [862, 623],
        [264, 675],
    ],
    25: [
        [543, 388],
        [406, 411],
        [495, 192],
        [663, 368],
        [235, 187],
        [844, 339],
        [217, 610],
        [363, 658],
        [711, 74],
        [196, 435],
        [603, 261],
        [841, 555],
        [797, 620],
        [774, 693],
        [561, 779],
        [622, 736],
        [928, 500],
        [860, 648],
        [257, 653],
    ],
    28: [
        [543, 387],
        [407, 417],
        [490, 190],
        [663, 365],
        [229, 194],
        [842, 331],
        [219, 618],
        [369, 666],
        [704, 68],
        [194, 445],
        [599, 256],
        [845, 555],
        [804, 617],
        [779, 688],
        [571, 778],
        [630, 733],
        [933, 491],
        [867, 644],
        [260, 661],
    ],
}
# Three screws (23) or empty holes (25,28), then the intermediate axis.
MARKS = {
    23: [[426, 751], [581, 546], [679, 741], [437, 612]],
    25: [[417, 753], [584, 556], [665, 755], [437, 624]],
    28: [[426, 757], [589, 555], [674, 753], [449, 633]],
}
# Approximate image scale, pivot opening and support head, in image pixels.
OPEN = {
    21: [32, 367, 673, 418, 756],
    23: [32, 371, 670, 427, 751],
    344: [42, 166, 142, 200, 248],
    346: [42, 171, 222, 201, 329],
    348: [40, 201, 239, 230, 340],
    350: [42, 137, 181, 175, 285],
    352: [42, 158, 126, 199, 234],
    354: [42, 172, 270, 211, 380],
}
# Root, fork midpoint, centre seat. The last view is a separate movement.
SPRING = {
    21: ((597, 265), (449, 236), (538, 395)),
    23: ((580, 252), (439, 276), (528, 383)),
    28: ((599, 256), (456, 287), (543, 387)),
    29: ((592, 201), (518, 116), (544, 295)),
    340: ((315, 313), (220, 440), (218, 450)),
}
NAMES = ("intermediate", "inner", "outer", "rim", "counter candidate", "drive")


def transform(source, dest, points, count):
    src, dst = np.asarray(source[:count]), np.asarray(dest[:count])
    cam = homography(src, dst)
    error = np.linalg.norm(project(cam, src) - dst, axis=1)
    return project(cam, points), float(np.sqrt(np.mean(error**2)))


def matches():
    for i in [34, 36, 46]:
        for count in [20, 12, 7, 8]:
            a, b = (CROWN[j] if count == 8 else PLATE[j] + CROWN[j] for j in [i, 45])
            p, rms = transform(a, b, FIXINGS[i], count)
            if count == 8:
                # This local fit cannot predict other areas of the plate.
                yield (
                    i,
                    count,
                    rms,
                    NAMES[4],
                    *p[4],
                    *FIXINGS[45][4],
                    np.linalg.norm(p[4] - FIXINGS[45][4]),
                )
                continue
            for name, xy, mark in zip(NAMES, p, FIXINGS[45], strict=True):
                yield i, count, rms, name, *xy, *mark, np.linalg.norm(xy - mark)


def shift():
    for a, b in [(23, 25), (23, 28), (25, 28)]:
        for count in [11, 19]:
            p, rms = transform(TRAIN[a], TRAIN[b], MARKS[a], count)
            delta = p - np.asarray(MARKS[b])
            for k, (name, d) in enumerate(
                zip([*NAMES[:3], "intermediate axis"], delta, strict=True)
            ):
                alt = None
                # Approximate parallax from the same arbor. These heights
                # are model dimensions. 25 shows a pinion, not a lower jewel.
                if a == 23 and b == 28 and k < 3:
                    factor = (2.574 - 1.415 if k == 0 else 1.417 - 1.125) / (
                        2.508 + 0.595
                    )
                    alt = np.linalg.norm(d - factor * delta[3])
                yield a, b, count, rms, name, *d, np.linalg.norm(d), alt


def read(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("L"), dtype=float)


def opening(im, xy, scale, start, end):
    theta = np.arange(192) * np.pi / 96
    normal = np.column_stack([np.cos(theta), np.sin(theta)])
    radii = np.arange(0.25, 1.20, 0.01)
    points = xy + scale * radii[:, None, None] * normal
    samples = map_coordinates(im, points[:, :, ::-1].transpose(2, 0, 1), order=1)
    edges = np.mean(np.abs(samples[5:] - samples[:-5]), axis=1)
    midpoints = radii[:-5] + 0.025
    band = np.flatnonzero((midpoints > start) & (midpoints < end))
    return midpoints[band[np.argmax(edges[band])]]


def dimensions(paths):
    for i, (scale, x, y, u, v) in OPEN.items():
        im = gaussian_filter(read(paths[i]), 0.9)
        r = opening(im, [x, y], scale, 0.30, 0.5)
        outer = opening(im, [u, v], scale, 0.86, 1.05)
        yield i, scale, x, y, r * scale, r, outer, r / outer


def threads(path):
    image = read(path)
    for x, y, u, v in [(470, 455, 514, 530), (595, 385, 675, 408)]:
        axis = complex(u - x, v - y)
        t = np.arange(-23, 98, 0.2)
        radius = np.arange(-76, 76, 0.2)
        p = complex(x, y) + (t[:, None] + 1j * radius) * axis / abs(axis)
        brightness = map_coordinates(image, [p.imag, p.real], order=1)
        for edge in [132, 171, 200]:
            width = gaussian_filter1d(np.sum(brightness < edge, axis=1) * 0.2, 3)
            peaks = find_peaks(width, prominence=2, distance=33)[0]
            crests = t[peaks[t[peaks] > 20]]
            spacing = np.mean(np.diff(crests)) if len(crests) > 1 else None
            estimate = spacing * 1.532 / width.max() if spacing is not None else None
            yield (
                x,
                y,
                edge,
                width.max(),
                len(crests),
                " ".join(f"{p:.1f}" for p in crests),
                spacing,
                estimate,
            )


def spring():
    for i, (anchor, fork, seat) in SPRING.items():
        # Image-plane angle. Differing obliquity makes this a descriptive measure.
        a = np.array(fork) - anchor
        b = np.array(seat) - anchor
        angle = np.degrees(np.arctan2(a[0] * b[1] - a[1] * b[0], a @ b))
        yield (
            i,
            *anchor,
            *fork,
            *seat,
            abs(angle),
            np.linalg.norm(a) / np.linalg.norm(b),
        )


def write(folder, name, header, rows):
    with (folder / (name + ".csv")).open("w", newline="") as f:
        out = csv.writer(f)
        out.writerow(header.split())
        for row in rows:
            out.writerow(
                [
                    round(float(q), 4) if isinstance(q, (float, np.floating)) else q
                    for q in row
                ]
            )


if __name__ == "__main__":
    dtk, service, folder = map(Path, sys.argv[1:])
    folder.mkdir(exist_ok=True, parents=True)
    numbers = sorted(set(PLATE) | set(TRAIN) | set(OPEN) | set(SPRING) | {24})
    paths = {
        i: dtk / f"{i}.jpg" if i < 100 else service / f"frame-{i}.png" for i in numbers
    }
    write(
        folder,
        "support-inputs",
        "frame width height sha256",
        (
            (i, *read(path).shape[::-1], sha256(path.read_bytes()).hexdigest())
            for i, path in paths.items()
        ),
    )
    write(
        folder,
        "reverse-fixings",
        "source controls rms_px fixing predicted_x predicted_y marked_x marked_y miss_px",
        matches(),
    )
    write(
        folder,
        "support-depth",
        "source target controls rms_px feature dx dy miss_px estimated_residual_px",
        shift(),
    )
    write(
        folder,
        "pivot-edges",
        "source scale_px_per_mm x y radius_px radius_model_mm surround_model_mm ratio",
        dimensions(paths),
    )
    write(
        folder,
        "screw-crests",
        "root_x root_y threshold head_px count crests_px interval_px estimate_model_mm",
        threads(paths[24]),
    )
    write(
        folder,
        "runner-spring",
        "source x y fork_x fork_y center_x center_y angle_deg length_ratio",
        spring(),
    )
