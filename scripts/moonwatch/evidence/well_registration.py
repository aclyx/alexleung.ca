"""Measure the three screws against service images, independently of their use as seats.

Usage: python scripts/moonwatch/evidence/well_registration.py [path/to/movement.glb]
The command uses the current six exported axes. The original reference
positions remain available to reproduce the earlier camera. The two later photographs are held out of the fit.
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

AXES = {
    "center": (0, 0),
    "fourth": (6.777, 0),
    "intermediate": (7.29, 3.888),
    "balance": (2.2156954, 7.5314602),
    "escape": (4.8527471, 6.540376),
    "fork": (4.7281236, 8.8576557),
}
SEATS = {
    "inner": "Lower escapement bridge screw",
    "outer": "Upper escapement bridge screw",
    "small_support": "Train bridge screw",
}


def movement_nodes(path):
    with path.open("rb") as stream:
        header = stream.read(20)
        assert header[:4] == b"glTF" and header[16:] == b"JSON"
        nodes = json.loads(stream.read(int.from_bytes(header[12:16], "little")))[
            "nodes"
        ]
    return nodes


def live_axes(path):
    # Use the named local origins on the exported train. AXES remains
    # available as a fixed, historical calibration for earlier studies.
    nodes = {n.get("name"): n for n in movement_nodes(path)}

    def origin(node):
        if "matrix" in node:
            return node["matrix"][12:14]
        return node.get("translation", [0, 0, 0])[:2]

    return {key: origin(nodes[key]) for key in AXES}


def read_seats(path):
    nodes = movement_nodes(path)
    result = {}
    for group in nodes:
        if group.get("name") not in ("escapeBridge", "intermediateBridge"):
            continue
        for item in group["extras"]["fittings"]:
            if item["title"] in SEATS.values():
                assert item["title"] not in result
                result[item["title"]] = np.array([item["x"], item["y"]])
    assert len(result) == len(SEATS)
    return result


def registration(row, axes=AXES):
    def mark(key):
        return [float(n) for n in row[key].split()]

    design = np.array([mark(key) + [1.0] for key in axes])
    xy = np.array(list(axes.values()))
    fit = np.linalg.lstsq(design, xy, rcond=None)[0]
    reverse = np.linalg.inv(fit[:2])
    residuals = (design @ fit - xy) @ reverse
    rms = np.sqrt(np.mean(np.sum(residuals**2, axis=1)))
    for key in SEATS:
        yield key, np.array(mark(key) + [1.0]) @ fit, reverse, rms


def main():
    model = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path("public/assets/moonwatch/movement.glb")
    )
    seats = read_seats(model)
    axes = live_axes(model)
    with Path(__file__).with_name("well-registration.csv").open() as stream:
        images = list(csv.DictReader(stream))
    writer = csv.writer(sys.stdout)
    writer.writerow(
        (
            "image",
            "role",
            "seat",
            "x_estimate",
            "y_estimate",
            "x_export",
            "y_export",
            "axis_rms_px",
            "seat_error_px",
        )
    )
    for row in images:
        for key, measurement, reverse, rms in registration(row, axes):
            actual = seats[SEATS[key]]
            error = np.linalg.norm((actual - measurement) @ reverse)
            writer.writerow(
                [
                    row["image"],
                    row["role"],
                    key,
                    *np.round(measurement, 5),
                    *actual,
                    round(rms, 2),
                    round(error, 2),
                ]
            )


if __name__ == "__main__":
    main()
