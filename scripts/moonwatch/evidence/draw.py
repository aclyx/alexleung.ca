"""Reconstruct the lock on the exported wheel. Run from the app root.

The live clock supplies angular travel, never the expected contact angle.
Positive gaps are clearances in model mm. A virtual additional turn checks
that each candidate is on a resisting face, rather than near a passing edge.
"""

import csv
import sys

import numpy as np
from lock import dist, load, raw, setpose, touch
from scipy.optimize import brentq

load("revised")


def seat(tag, fork, phase):
    # Binary search on the thick walls, including the bevel expansion.
    lo, hi = -0.0001, 0.0009
    assert touch(tag, phase, fork, lo) > 0
    assert touch(tag, phase, fork, hi) <= 0
    for _ in range(32):
        mid = (lo + hi) / 2
        if touch(tag, phase, fork, mid) > 0:
            lo = mid
        else:
            hi = mid
    return lo


def mismatch(bank):
    return seat("entry", -bank, 0) - seat("exit", bank, np.pi / 8)


bank = brentq(mismatch, 0.129, 0.13)
print("equal phase bank", bank, file=sys.stderr)
out = csv.writer(sys.stdout)
out.writerow(
    [
        "side",
        "tooth",
        "lift_samples",
        "bank_rad",
        "seat_rad",
        "linear",
        "quadratic",
        "max_fit_error_rad",
        "max_draw_gap_mm",
        "recoil_deg",
        "minimum_gap_mm",
        "return_gap_mm",
        "missing_recoil_intersections",
        "static_margin_rad",
    ]
)
for side, tag in enumerate(["entry", "exit"]):
    sign = 2 * side - 1
    start = bank * sign
    samples = np.asarray([p[1:] for p in raw["beats"] if p[0] == side])
    t, w, f, r = samples.T
    last = 0.010 if not side else 0.009
    held = (t >= 0) & (t <= last)
    first = np.flatnonzero(t == 0)[0]
    # Rigidly turning the escapement by five degrees before Float32
    # export moves the equal-phase root by 1.38e-8 rad. Allow one
    # Float32 angular step for that estimate. Check dwell and actual
    # tooth seating independently at full precision.
    dwell = f[t <= 0]
    assert np.ptp(dwell) < 1e-12
    assert abs(dwell[0] - start) < np.spacing(np.float32(bank))
    assert abs(mismatch(abs(dwell[0]))) < 1e-8
    assert np.all(np.diff(w[held]) < 0)
    assert np.all(np.diff(w[(t >= last + 0.002) & (t <= 1)]) > 0)
    assert abs(w[-1] - w[0] - np.pi / 8) < 1e-10
    for tooth in range(8):
        delta = tooth * np.pi / 4
        phase = delta + side * np.pi / 8
        x = np.linspace(0, 0.00258 if not side else 0.0022, 41)
        y = [seat(tag, start - sign * d, phase) for d in x]
        coeff = np.polynomial.polynomial.polyfit(x, y, 2)
        error = np.max(np.abs(y - np.polynomial.polynomial.polyval(x, coeff)))
        assert error < 1e-9
        extra = y[0] - (w[0] + delta - phase)
        assert 0 < extra < 2e-7
        setpose(w[first] + delta - 1e-6, f[first], r[first])
        _, wheel_arm, lever_arm, *_ = dist("long", tag, True)
        assert wheel_arm > 1.84 and lever_arm * sign > 0
        gaps = np.array(
            [touch(tag, a + delta, b, 0) for a, b in zip(w, f, strict=True)]
        )
        near = gaps[held]
        assert gaps.min() > 0 and near.max() < 3e-7
        assert all(
            touch(tag, a + delta, b, 3e-7) <= 0
            for a, b in zip(w[held], f[held], strict=True)
        )
        # Removing recoil while retaining the new seated phase jams both banks.
        blocked = sum(touch(tag, w[first] + delta, b, 0) <= 0 for b in f[held])
        assert blocked == len(near) - 1
        other = "entry" if side else "exit"
        returning = np.array(
            [
                touch(other, a + delta, b, 0)
                for a, b in zip(w[t >= 0.9], f[t >= 0.9], strict=True)
            ]
        )
        assert returning.min() > 0 and returning[-1] < 3e-7
        out.writerow(
            [
                tag,
                tooth + 1,
                len(near),
                bank,
                *coeff,
                error,
                max(near),
                np.degrees(w[first] - w.min()),
                gaps.min(),
                returning[-1],
                blocked,
                extra,
            ]
        )
