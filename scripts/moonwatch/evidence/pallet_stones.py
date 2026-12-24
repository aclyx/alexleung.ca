"""Measure visible ruby spans and angle in the loose fork photograph.

Arguments: DTK 27, previous GLB, optional candidate GLB. Both models use
the same flat camera derived from the previous staff and stone tips.
The colour masks omit dark settings and include some reflected light.
They measure apparent spans rather than the dimensions of unmounted stones.
"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from assembly import MODEL
from fork_service import fork
from PIL import Image, ImageDraw
from well_registration import live_axes

CENTRES = {"entry": (766, 430), "middle": (870, 416), "exit": (945, 472)}


def local(model):
    axes = live_axes(model)
    x = np.subtract(axes["escape"], axes["fork"])
    x /= np.linalg.norm(x)
    basis = np.array([x, [-x[1], x[0]]]).T
    return {
        key: (xy @ basis, faces) for key, xy, faces in fork(model) if key in CENTRES
    }


def camera(parts):
    tips = [[0.0, 0.0]]
    for tag in CENTRES:
        v = parts[tag][0]
        tips.append(v[np.argmax(v[:, 0])])
    screen = [[838, 477], [774, 404], [875, 393], [933, 450]]
    return np.linalg.lstsq(np.c_[tips, np.ones(4)], screen, rcond=None)[0]


def projected(part, cam):
    v, faces = part
    im = Image.new("1", (1080, 747))
    draw = ImageDraw.Draw(im)
    for tri in np.rint((v @ cam[:2] + cam[2])[faces]).astype(int):
        draw.polygon([tuple(p) for p in tri], fill=1)
    return np.asarray(im)


def measure(mask):
    y, x = np.nonzero(mask)
    points = np.c_[x, y]
    centre = points.mean(0)
    _, _, axes = np.linalg.svd(points - centre, full_matrices=False)
    axis = axes[0] * np.sign(-axes[0, 1])
    bounds = np.percentile((points - centre) @ axes.T, [1, 99], axis=0)
    return np.array(
        [
            *centre,
            *np.subtract(bounds[1], bounds[0]),
            np.degrees(np.arctan2(axis[0], -axis[1])),
        ]
    )


def main():
    photo = Path(sys.argv[1])
    rgb = np.array(Image.open(photo).convert("RGB"), float)
    assert rgb.shape == (747, 1080, 3)
    digest = sha256(photo.read_bytes()).hexdigest()
    y, x = np.indices(rgb.shape[:2])
    ruby = np.minimum(rgb[:, :, 0], rgb[:, :, 2]) - rgb[:, :, 1]
    old = local(Path(sys.argv[2]))
    new = local(Path(sys.argv[3]) if len(sys.argv) > 3 else MODEL)
    cam = camera(old)
    out = csv.writer(sys.stdout)
    out.writerow(
        [
            "sha256",
            "stone",
            "threshold",
            "source",
            "x",
            "y",
            "length_px",
            "width_px",
            "angle_deg",
            "offset_px",
            "angle_error_deg",
            "iou",
        ]
    )
    for key, (u, v) in CENTRES.items():
        models = [projected(parts[key], cam) for parts in [old, new]]
        for limit in [10, 14, 16, 18, 20]:
            actual = (np.hypot(x - u, y - v) < 34) & (ruby > limit)
            ref = measure(actual)
            for name, mask in zip(
                ["photo", "prior", "current"], [actual, *models], strict=True
            ):
                m = measure(mask)
                angle = abs((m[-1] - ref[-1] + 90) % 180 - 90)
                out.writerow(
                    [
                        digest,
                        key,
                        limit,
                        name,
                        *np.round(
                            [
                                *m,
                                np.linalg.norm(m[:2] - ref[:2]),
                                angle,
                                np.sum(mask & actual) / np.sum(mask | actual),
                            ],
                            4,
                        ),
                    ]
                )


if __name__ == "__main__":
    main()
