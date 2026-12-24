"""Measure the lower lip of the broad train bridge above the balance.

Run from repo root with a DTK directory and the previous GLB. Compare
the projected union of the bearing face and the rest of the bridge at
fixed image columns. The gradient searches run independently of the
model. Subtracting the line through the two ends removes offset and
linear tilt, so keep both those residuals and the raw positions.
"""

import csv
import sys
from pathlib import Path

import numpy as np
import trimesh
from assembly import MODEL
from barrel_edge import read, rectify, verts
from bridge_service import AXES, homography, measured, project
from fork_service import section

# Left column and centre of a 29-row search in the original photograph.
WINDOWS = {23: (670, 477), 25: (680, 498), 28: (680, 491), 29: (650, 389)}


def camera(im, i, marks, level):
    _, _, _, _, rectified = rectify(im, i, marks, level, (0, 0))
    pixels = np.array([marks[k] for k in AXES])
    return homography(rectified(pixels), pixels)


def triangles(path):
    scene = trimesh.load_scene(path, process=False)
    return np.concatenate(
        [
            m.triangles[:, :, :2]
            for group in ("bridge", "centerBridge")
            for m in verts(scene, group)
            if m.extents[0] > 3
        ]
    )


def boundary(tri, cam, columns):
    uv = project(cam, tri.reshape(-1, 2)).reshape(-1, 3, 2)
    low, high = uv[:, :, 0].min(axis=1), uv[:, :, 0].max(axis=1)
    return np.array([section(uv[(low <= x) & (high > x)], 0, x).max() for x in columns])


def edge(im, i, x, y):
    # Outer edge of the bright bevel over a darker well, or the dark
    # edge against white for the detached part. Use three columns.
    strip = im[y - 14 : y + 15, x - 1 : x + 2].mean(axis=1)
    gradient = np.diff(strip) * (1 if i == 29 else -1)
    k = int(np.argmax(gradient))
    assert 0 < k < len(gradient) - 1 and gradient[k] > 25, (i, x, k, gradient[k])
    return k + y - 13.5, gradient[k]


def main():
    before, after = triangles(Path(sys.argv[2])), triangles(MODEL)
    marks = measured()[0]
    out = csv.writer(sys.stdout)
    out.writerow(
        [
            "photo",
            "rim_level",
            "x",
            "gradient",
            "photo_y",
            "prior_y",
            "current_y",
            "prior_error",
            "current_error",
            "photo_chord",
            "prior_chord",
            "current_chord",
        ]
    )
    for i, (start, y) in WINDOWS.items():
        photo = read(i, sys.argv[1])
        xs = np.arange(start, start + 101, 5)
        pick, strength = np.array([edge(photo, i, x, y) for x in xs]).T
        for level in (175, 205, 225):
            cam = camera(photo, i, marks[i], level)
            prior = boundary(before, cam, xs)
            current = boundary(after, cam, xs)
            yy = np.stack([pick, prior, current], axis=1)
            chord = yy - np.linspace(yy[0], yy[-1], len(xs))
            for j, x in enumerate(xs):
                out.writerow(
                    [
                        i,
                        level,
                        x,
                        *np.round(
                            [
                                strength[j],
                                *yy[j],
                                prior[j] - pick[j],
                                current[j] - pick[j],
                                *chord[j],
                            ],
                            3,
                        ),
                    ]
                )


if __name__ == "__main__":
    main()
