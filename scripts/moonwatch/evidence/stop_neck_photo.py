"""Check the exposed 069 neck against two installed views.

Run from the repo root. Pass --model PATH to replay the old GLB and
--frames DIR to resample original JPEGs extracted by pdfimages -all
with prefix ref from the 3861 geometry audit. The default uses archived
measurements. The video is independently lit and lower-resolution.
"""

import argparse
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from keyless_contact import pieces
from keyless_registration import blade_cuts
from shapely.geometry import Point, Polygon

# Local affine registration. Upper screw, lower screw and yoke post
# only. Withhold the lever pivot. Assume the same plane as the spring.
CONTROLS = np.array([[-6.50, 4.48], [-9.85, -2.32], [-9.73, 6.19], [-12.43, 2.12]])
# Each archived row contains a cut level, angle in degrees from
# horizontal, median normal width, and median centre height in px.
VIEWS = [
    (
        "049",
        "eb824d165247176893e6564563fd97f2d5de14c86b0831a93512c98c8b6e337b",
        [[788, 367], [779, 608], [906, 369], [923, 531]],
        np.arange(837, 859),
        445,
        0.078,
        [
            (60, 5.2931, 10.2488, 445.9361),
            (85, 5.3949, 9.1453, 445.9450),
            (105, 5.7064, 8.1699, 445.8981),
        ],
    ),
    (
        "032",
        "c664cdc19c62be4ff9849d35c807dd4fb71b538fb22776a24b3afc596e9a7ca5",
        [[606, 198], [683, 318], [664, 165], [725, 237]],
        np.arange(660, 673),
        222,
        -0.370,
        [
            (130, -25.8312, 3.3905, 218.4645),
            (155, -25.9563, 2.8046, 218.5256),
            (180, -26.1133, 2.2001, 218.6001),
        ],
    ),
]
# DTK contour picks near both root corners and both lip blends. These
# are design checks. The unloaded profile and active faces are hidden.
CONTOURS = [
    [
        [780, 396],
        [773, 400],
        [769, 408],
        [769, 412],
        [771, 419],
        [773, 424],
        [778, 429],
        [786, 434],
        [793, 436],
    ],
    [
        [791, 447],
        [782, 447],
        [777, 449],
        [774, 453],
        [773, 458],
        [775, 466],
        [778, 471],
        [787, 475],
    ],
    [
        [891, 445],
        [896, 442],
        [900, 440],
        [907, 437],
        [914, 435],
        [922, 435],
        [930, 436],
    ],
    [[889, 453], [894, 455], [897, 458], [900, 462], [904, 464], [907, 462]],
]


def crossings(image, x, seed, cutoff):
    # Bright face on dark surroundings. The seed selects the search
    # neighbourhood. No endpoints or blade direction enter the fit.
    col = image[:, x]
    i = round(seed)
    q = i - 3 + np.argmax(col[i - 3 : i + 3])
    assert col[q] > cutoff

    def side(sign):
        j = q
        while col[j] >= cutoff:
            j += sign
        assert abs(j - q) <= 12
        return j - sign * (cutoff - col[j]) / (col[j - sign] - col[j])

    return side(-1), side(1)


def stats(xs, lohi):
    a, _ = np.polyfit(xs, lohi.mean(axis=1), 1)
    width = np.median(np.diff(lohi, axis=1)) / np.hypot(a, 1)
    return np.array([np.degrees(np.arctan(a)), width, np.median(lohi.mean(axis=1))])


def contour_error(plate, neck, cam):
    def profile(m):
        section = m.section(plane_origin=[0, 0, -3.14], plane_normal=[0, 0, 1])
        return max(
            (Polygon(cam(ring)) for ring in section.discrete), key=lambda p: p.area
        )

    edge = profile(plate).union(profile(neck)).boundary
    return np.array(
        [np.mean([edge.distance(Point(p)) for p in group]) for group in CONTOURS]
    )


def check(path, frames):
    scene = trimesh.load_scene(path, process=False)
    parts = list(pieces(scene, "settingBridge"))
    (neck,) = [m for m in parts if 4 < m.extents[0] < 8]
    (plate,) = [m for m in parts if m.extents[0] > 10]
    for num, digest, xy, xs, center, slope, observed in VIEWS:
        if frames:
            from PIL import Image

            frame = frames / f"ref-{num}.jpg"
            assert sha256(frame.read_bytes()).hexdigest() == digest
            image = np.asarray(Image.open(frame).convert("L")).astype(float)
            for t, *expected in observed:
                values = np.array(
                    [crossings(image, x, center + slope * (x - xs[0]), t) for x in xs]
                )
                np.testing.assert_allclose(
                    stats(xs, values), expected, atol=0.000051, rtol=0
                )
        affine = np.linalg.solve(np.c_[CONTROLS[:3], np.ones(3)], xy[:3])

        def project(x, mat=affine):
            return np.c_[x[:, :2], np.ones(len(x))] @ mat

        held = np.linalg.norm(project(CONTROLS)[3] - xy[3])
        model = stats(
            xs, np.array([[u.min(), u.max()] for u in blade_cuts(neck, project, xs)])
        )
        residual = abs(model - np.array(observed)[:, 1:]).max(axis=0)
        print(
            num,
            "direction, apparent width and median Y",
            model,
            "max error",
            residual,
            "held-out pivot error",
            held,
        )
        # Test the direction at all three cut levels. Reflections in the
        # service frame isolate its highlight, so only DTK constrains width.
        assert residual[0] < 1.0 and residual[2] < 2
        if num == "049":
            assert residual[1] < 2
            errors = contour_error(plate, neck, project)
            print("DTK mean absolute contour errors", errors)
            assert errors.mean() < 4


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames", type=Path)
    parser.add_argument("--model", type=Path, default=MODEL)
    opts = parser.parse_args()
    check(opts.model, opts.frames)
