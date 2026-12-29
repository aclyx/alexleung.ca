"""Reproject archived 3861 landmark picks without the source photographs.

Run from the app root. Errors are in original image pixels. Holding out
points from these camera fits does not make them independent design data.
No colour or silhouette measurements are possible from picks alone.
"""

import csv
from pathlib import Path

import numpy as np
from assembly import MODEL
from bank_registration import affine, pts
from fork_service import PICKS, controls, fork, landmarks, project
from pinion_profile import fit, star, tips
from well_registration import SEATS, live_axes, read_seats


def bearings():
    axes = live_axes(MODEL)
    seats = read_seats(MODEL)
    axes.update({k: seats[name] for k, name in SEATS.items()})
    targets = ("escape", "fork")
    with Path(__file__).with_name("well-registration.csv").open() as stream:
        for row in csv.DictReader(stream):
            # Withhold both pivots at once. Repeat without the bridge seats
            # to expose sensitivity to a different plane of registration.
            marks = {k: np.fromstring(row[k], sep=" ") for k in axes}
            names = ("center", "fourth", "intermediate", "balance")
            for keys in (names, (*names, *SEATS)):
                cam = affine([axes[k] for k in keys], [marks[k] for k in keys])
                errors = [
                    np.linalg.norm(np.r_[axes[k], 1] @ cam - marks[k]) for k in targets
                ]
                print("DTK", row["image"], len(keys), *np.round(errors, 3))


def installed():
    axes = controls(MODEL)
    pieces = fork(MODEL)
    for frame in PICKS:
        for n in (4, 5):
            cam = affine(axes[:n], pts[frame][:n])
            for angle in (-0.13, 0, 0.13):
                projected = list(project(pieces, cam, axes[0], angle))
                pivot = axes[0] @ cam[:2] + cam[2]
                errors = [
                    np.linalg.norm(np.subtract(pred, obs))
                    for _, obs, pred in landmarks(frame, projected, pivot)
                ]
                print("service", frame, n, angle, *np.round(errors, 3))


if __name__ == "__main__":
    print("DTK image controls escape_px fork_px")
    bearings()
    print("service frame controls rad guard_px right_px left_px entryArm_px exitArm_px")
    installed()
    print("DTK 27, leave-one-out RMS, max, centre XY, major and minor radii (px)")
    for label, marks in (("pinion", tips), ("long", star)):
        print(label, *np.round(fit(marks, len(marks), np.arange(len(marks))), 3))
