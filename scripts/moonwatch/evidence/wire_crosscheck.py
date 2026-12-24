"""Register the exposed catch and the detached minute bridge independently.

Run with NumPy. Writes CSV to stdout. Coordinates refer to the unmodified
player sizes in the accompanying note. No rendered model enters these fits.
"""

import csv
import sys

import numpy as np

writer = csv.writer(sys.stdout)
writer.writerow(
    [
        "view",
        "fit",
        "feature",
        "predicted_x",
        "predicted_y",
        "observed_x",
        "observed_y",
        "error_px",
    ]
)


def compare(view, method, features, pred, obs):
    for label, estimated, observed in zip(features, pred, obs, strict=True):
        writer.writerow(
            [
                view,
                method,
                label,
                *np.round(estimated, 3),
                *observed,
                round(float(np.linalg.norm(estimated - observed)), 3),
            ]
        )


def fit(src, dst, points, kind):
    src, dst, points = (np.asarray(t, dtype=float) for t in (src, dst, points))
    if kind == "similarity":
        a, b, c = [q[:, 0] + 1j * q[:, 1] for q in (src, dst, points)]
        u, v = np.linalg.lstsq(np.c_[a, np.ones(len(a))], b, rcond=None)[0]
        z = u * c + v
        return np.c_[z.real, z.imag]
    matrix, _, rank, _ = np.linalg.lstsq(np.c_[src, np.ones(len(src))], dst, rcond=None)
    assert rank == 3 and np.linalg.det(matrix[:2]) > 0
    return np.c_[points, np.ones(len(points))] @ matrix


# DTK 1:50 is a centered 584 x 475 crop of the same full frame.
original = np.array([[400, 50], [348, 126], [390, 73]])
labels = ["slotted head", "outer return", "pin at shoulder"]
direct = np.array([[607, 56], [549, 143], [599, 85]])
measured = (direct - [483.5, 0]) * (475 / 544) + [292, 0]
compare("DTK 110", "center and scale", labels, measured, original)
# Five undisturbed marks in the matching frame at 111 seconds.
controls = ["outer guide", "short yoke", "hammer", "brake", "cam"]
reference = np.array([[444, 95], [301, 49], [255, 47], [244, 139], [216, 86]])
frames = [
    (
        "B127",
        [[513, 295], [228, 137], [124, 99], [50, 305]],
        [[446, 173], [295, 320], [419, 228]],
    ),
    (
        "B129",
        [[812, 217], [517, 58], [420, 24], [355, 220], [318, 98]],
        [[738, 96], [590, 244], [709, 150]],
    ),
]
for frame, src, marks in frames:
    src = np.array(src)
    dst = reference[: len(src)]
    for method in ("similarity", "affine"):
        pred = fit(src, dst, marks, method)
        compare(frame + " to 110", method, labels, pred, original)
        assert np.max(np.linalg.norm(pred - original, axis=1)) < 8
        # Test every control in turn. Never refit using a disputed mark.
        misses = []
        for j in range(len(src)):
            keep = np.arange(len(src)) != j
            misses.append(fit(src[keep], dst[keep], src[j : j + 1], method)[0])
        compare(frame + " withheld", method, controls[: len(src)], misses, dst)

# B127 and B340 share seven stationary landmarks. The first four are
# the same as above. Add inner guide seat, red jewel and clamp screw.
present = [
    [513, 295],
    [228, 137],
    [124, 99],
    [50, 305],
    [301, 247],
    [149, 245],
    [247, 357],
]
absent = [
    [565, 225],
    [264, 85],
    [160, 61],
    [126, 277],
    [352, 193],
    [204, 201],
    [315, 314],
]
for method in ("similarity", "affine"):
    projected = fit(present, absent, [[446, 173], [319, 317], [419, 228]], method)
    compare(
        "B127 to B340",
        method,
        ["slotted head", "rounded pocket", "empty slot"],
        projected,
        [[481, 104], [381, 261], [473, 168]],
    )

# The gold leaf root and bare jumper post are on the separate underside.
# Use the three jewels and two apertures as controls, never the post.
b442 = np.array([[185, 276], [358, 411], [313, 299], [257, 286], [422, 237]])
b451 = np.array([[293, 111], [507, 168], [381, 196], [338, 159], [402, 299]])
dtk14 = np.array([[543, 368], [723, 254], [668, 359], [612, 366], [771, 411]])
b442targets = np.array([[479, 391], [480, 213]])
names = ["jumper bearing", "leaf root"]
for method in ("similarity", "affine"):
    for count in (3, 5):
        for view, target, check in [
            ("B442 to B451", b451, [[559, 266], [395, 369]]),
            ("B442 to DTK14", dtk14, [[836, 282], [824, 461]]),
        ]:
            p = fit(
                b442[:count] * [1, -1], target[:count], b442targets * [1, -1], method
            )
            compare(view, method + str(count), names, p, check)
            if view.endswith("DTK14"):
                crop = (p - [540, 0]) * (475 / 864) + [292, 0]
                distances = np.linalg.norm(crop[:, None] - original[None, :], axis=2)
                assert np.min(distances) > 70
                compare(
                    "B442 nearest 110",
                    method + str(count),
                    names,
                    crop,
                    original[np.argmin(distances, axis=1)],
                )
