"""Project the GLB stops into two 3861 service sequences, without fitting to the stops.

Pass the DTK and second service frame directories as arguments. Points are
pixel coordinates of fork, escape, two fixing seats, balance and the two stops.
The four-point fit uses the local bridge controls. Repeat with the balance
included to expose sensitivity to registration. DTK 25 is obscured, 5:48 is
blurred, and after installation the bracket hides the full pin outlines.
"""

import csv
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from assembly import MODEL
from banking import PINS, surfaces
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import least_squares
from well_registration import SEATS, live_axes, read_seats


def view(i):
    return (
        Path(sys.argv[1]) / f"{i}.jpg"
        if i < 100
        else Path(sys.argv[2]) / f"frame-{i}.png"
    )


pts = {
    28: [
        [599, 701],
        [555, 649],
        [589, 555],
        [674, 753],
        [640, 619],
        [595, 745],
        [631, 733],
    ],
    31: [
        [608, 696],
        [561, 647],
        [594, 548],
        [687, 751],
        [647, 617],
        [607, 741],
        [642, 728],
    ],
    34: [
        [594, 700],
        [550, 645],
        [588, 553],
        [668, 756],
        [636, 620],
        [590, 744],
        [624, 735],
    ],
    36: [
        [543, 701],
        [509, 642],
        [557, 557],
        [605, 769],
        [598, 628],
        [530, 744],
        [568, 740],
    ],
    46: [
        [570, 702],
        [531, 645],
        [575, 553],
        [640, 763],
        [619, 626],
        [561, 745],
        [597, 738],
    ],
    344: [
        [432, 266],
        [393, 190],
        [463, 100],
        [502, 350],
        [505, 197],
        [411, 318],
        [457, 315],
    ],
    346: [
        [432, 353],
        [394, 276],
        [463, 189],
        [501, 430],
        [504, 282],
        [410, 401],
        [456, 399],
    ],
}


def affine(model, observed):
    return np.linalg.lstsq(np.c_[model, np.ones(len(model))], observed, rcond=None)[0]


def invert(screen, camera):
    return (np.asarray(screen) - camera[2]) @ np.linalg.inv(camera[:2])


def est(i, points):
    centers = []
    img = gaussian_filter(np.asarray(Image.open(view(i)).convert("L"), float), 0.7)
    for x, y in points[-2:]:
        a = np.arange(120) * np.pi / 60
        dirs = np.column_stack([np.cos(a), np.sin(a)])

        def cost(p, x=x, y=y, dirs=dirs):
            a, b, r0 = p
            centers = [x + a, y + b] + dirs * r0
            z = map_coordinates(
                img, (centers + dirs)[:, ::-1].T, order=1
            ) - map_coordinates(img, (centers - dirs)[:, ::-1].T, order=1)
            return 255 - z * (1 if i < 100 else -1)

        res = least_squares(cost, [0, 0, 9], bounds=([-3, -3, 6], [3, 3, 13]))
        centers.append([x + res.x[0], y + res.x[1], res.x[2]])
    return np.array(centers)


def bridge_controls():
    axes = live_axes(MODEL)
    seats = read_seats(MODEL)
    return np.array(
        [
            axes["fork"],
            axes["escape"],
            seats[SEATS["inner"]],
            seats[SEATS["outer"]],
            axes["balance"],
        ]
    )


def main():
    _, parts = surfaces()
    control = bridge_controls()
    measured = np.array([parts[tag].bounds.mean(0)[:2] for tag in PINS])
    radii = np.array([np.ptp(parts[tag].vertices[:, 0]) / 2 for tag in PINS])
    out = csv.writer(sys.stdout)
    out.writerow(
        [
            "frame",
            "sha256",
            "controls",
            "rms_px",
            "pair_mm",
            "pin",
            "x",
            "y",
            "radius_px",
            "equivalent_radius_mm",
            "fit_x_mm",
            "fit_y_mm",
            "glb_x_mm",
            "glb_y_mm",
            "glb_radius_mm",
            "projected_x",
            "projected_y",
            "miss_px",
        ]
    )
    for i, row in pts.items():
        digest = sha256(view(i).read_bytes()).hexdigest()
        fit = est(i, row)
        for count in (4, 5):
            cam = affine(control[:count], row[:count])
            projected = np.c_[measured, [1, 1]] @ cam
            rms = np.sqrt(
                np.mean(
                    np.sum(
                        (np.c_[control[:count], np.ones(count)] @ cam - row[:count])
                        ** 2,
                        axis=1,
                    )
                )
            )
            model = invert(fit[:, :2], cam)
            spacing = np.linalg.norm(model[0] - model[1])
            scale = np.sqrt(abs(np.linalg.det(cam[:2])))
            for j, pin in enumerate(PINS):
                gap = np.linalg.norm(projected[j] - fit[j, :2])
                out.writerow(
                    [
                        i,
                        digest,
                        count,
                        round(rms, 3),
                        round(spacing, 4),
                        pin,
                        *np.round(
                            [
                                *fit[j],
                                fit[j, 2] / scale,
                                *model[j],
                                *measured[j],
                                radii[j],
                                *projected[j],
                                gap,
                            ],
                            4,
                        ),
                    ]
                )


if __name__ == "__main__":
    main()
