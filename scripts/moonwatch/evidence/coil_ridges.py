"""Compare opposed diameters of the live 011 strip with the open 3861 barrel.

Run from the repository root with ribbon.py's dependencies. See
REVISION-27.md for the archived second-service measurements and limits.
DTK 32 shows the closed barrel. No absolute scale is assumed here.
"""

import numpy as np
from ribbon import ribbons

LEVELS = np.linspace(0, 1, 201).tolist()
HEADINGS = np.arange(180) / 360  # in turns clockwise from the terminal
REFERENCE = (0.7286, 0.7340)


def radii(path):
    # Work inward from the terminal on both sides of each diameter.
    # Use ray/chord intersections on the Float32 strip, not the formula
    # for a smooth spring. Take one extra ridge past the twelve in view.
    p = path[::-1]
    phase = -np.unwrap(np.arctan2(p[:, 1], p[:, 0]))
    phase = (phase - phase[0]) / (2 * np.pi)
    assert np.all(np.diff(phase) > 0)
    turns = HEADINGS[:, None, None] + np.arange(13) + np.array([[0.0], [0.5]])
    assert turns.max() < phase[-1]
    i = np.maximum(1, np.searchsorted(phase, turns))
    a = p[i - 1]
    d = p[i] - a
    angle = 2 * np.pi * turns
    return (a[..., 0] * d[..., 1] - a[..., 1] * d[..., 0]) / (
        d[..., 1] * np.cos(angle) + d[..., 0] * np.sin(angle)
    )


def survey(strips, n):
    peaks = []
    lengths = []
    for i, strip in enumerate(strips):
        inner = strip[:n:4, :2].astype(float)
        outer = strip[1:n:4, :2].astype(float)
        center = (inner + outer) / 2
        lengths.append(np.linalg.norm(np.diff(center, axis=0), axis=1).sum())
        paths = [radii(path) for path in (inner, center, outer)]
        diameters = np.array(paths).sum(axis=2)
        ratios = diameters[:, :, 11] / diameters[:, :, 0]
        peaks.append(ratios.max(axis=1))
        if i == 0:
            reference = paths[1]
            print(
                "Outer 12 ridges, opposite last spacings mm",
                np.round(reference[0, :, 10] - reference[0, :, 11], 6),
            )
            print(
                "Terminal ratio, inner edge / center / outer edge",
                np.round(ratios[:, 0], 6),
            )
    print("Maxima across reserves and angles", np.round(np.max(peaks, axis=0), 6))
    return reference, np.array(peaks), np.array(lengths)


def main():
    old, _, n = ribbons(LEVELS, trial_span=3.25)
    live, _, count = ribbons(LEVELS)
    assert count == n and old.shape == live.shape
    # Neither the outer nor inner eight segments nor either eye moves
    # relative to its earlier position at the same reserve.
    assert np.array_equal(old[:, :36], live[:, :36])
    assert np.array_equal(old[:, n - 36 :], live[:, n - 36 :])
    print("Prior free span")
    earlier, maxima, before = survey(old, n)
    # The old terminal radius passed even though no sampled opposing
    # diameter reached the photographic range on either strip boundary.
    lo, hi = REFERENCE
    assert lo <= earlier[0, 0, 11] / earlier[0, 0, 0] <= hi
    assert maxima.max() < lo
    print("Live strip")
    observed, _, lengths = survey(live, n)
    for series in (before, lengths):
        assert np.max(abs(series / (55.5 * 2 * np.pi) - 1)) < 0.001
    print(
        "Centerline length range and largest change mm",
        lengths.min(),
        lengths.max(),
        np.max(abs(lengths - before)),
    )

    # The terminal reference and neighbouring diameters through 36°.
    # The service orientation and state of wind remain unknown.
    selected = observed[HEADINGS <= 0.1]
    diameters = selected.sum(axis=1)
    ratio = diameters[:, 11] / diameters[:, 0]
    print("Opposed ratios over 0–36°", ratio.min(), ratio.max())
    assert lo <= ratio.min() <= ratio.max() <= hi
    intervals = -np.diff(selected, axis=2)
    # Chord sag at ~100 samples/turn is below .0025 at the outer rim.
    np.testing.assert_allclose(intervals[:, :, :11], 0.1225, atol=0.003)
    assert np.min(intervals[:, :, 11]) > 0.25


if __name__ == "__main__":
    main()
