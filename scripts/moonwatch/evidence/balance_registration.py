"""Compare landmark motion between DTK 18, 21 and 23 without using the central shaft as an anchor."""

import csv
import sys
from pathlib import Path

import numpy as np


def main():
    with Path(__file__).with_name("balance-registration.csv").open() as data:
        picks = list(csv.DictReader(data))
    controls = np.array([p["role"] == "control" for p in picks])

    def coordinates(frame):
        return np.array([[float(p[f"x{frame}"]), float(p[f"y{frame}"])] for p in picks])

    writer = csv.writer(sys.stdout)
    writer.writerow(
        ["source", "target", "fit", "feature", "dx_px", "dy_px", "residual_px"]
    )
    for source, target in ((18, 21), (18, 23), (21, 23)):
        x, y = coordinates(source), coordinates(target)
        for fit in ("similarity", "affine"):
            if fit == "similarity":
                points = x[:, 0] + 1j * x[:, 1]
                reference = y[:, 0] + 1j * y[:, 1]
                design = np.column_stack((points, np.ones(len(points))))
            else:
                design = np.column_stack((x, np.ones(len(x))))
                reference = y
            coefficients = np.linalg.lstsq(
                design[controls], reference[controls], rcond=None
            )[0]
            error = reference - design @ coefficients
            if fit == "similarity":
                error = np.column_stack((error.real, error.imag))
            for p, (dx, dy) in zip(picks, error, strict=True):
                if p["role"] == "held out":
                    writer.writerow(
                        [
                            source,
                            target,
                            fit,
                            p["feature"],
                            round(dx, 2),
                            round(dy, 2),
                            round(np.hypot(dx, dy), 2),
                        ]
                    )


if __name__ == "__main__":
    main()
