"""Compare three positions during DTK disassembly. No inference of time or force."""

import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

# Original pixels, top left origin. Measured by eye, fixed centers only.
# Each row contains x,y in DTK 0, then 2, then 4.
marks = {
    "small bridge aperture": [445, 582, 457, 583, 437, 568],
    "large bridge jewel": [539, 609, 550, 607, 529, 603],
    "lower right bridge screw": [755, 712, 765, 703, 741, 730],
    "lower left bridge screw": [318, 724, 336, 724, 290, 694],
    "outer recess": [832, 273, 830, 264, 865, 303],
    "cover eye": [867, 343, 866, 333, 895, 375],
    "lower cover screw": [777, 583, 781, 575, 777, 604],
    "upper cover screw": [758, 355, 758, 348, 781, 376],
    "outer lever pin": [900, 491, 903, 482, 916, 528],
    "minute wheel": [623, 353, 625, 346, 644, 360],
    "cover post": [711, 418, 715, 412, 726, 436],
}
probes = {
    "pivot": [690, 667, 700, 662, 677, 679],
    "seat": [774, 257, 772, 254, 806, 285],
    "pin": [617, 498, 603, 505, 554, 534],
    "tab": [611, 454, 591, 464, 535, 494],
}


def xyz(data):
    return (
        np.array(list(data.values()), dtype=float)
        .reshape((-1, 3, 2))
        .transpose(1, 0, 2)
    )


def fit(src, dst, pts, kind):
    def homogeneous(t):
        return np.c_[t, np.ones(len(t))]

    if kind == "affine":
        return homogeneous(pts) @ np.linalg.lstsq(homogeneous(src), dst, rcond=None)[0]
    u = src - src.mean(0)
    v = dst - dst.mean(0)
    l, d, r = np.linalg.svd(u.T @ v)
    g = l @ r * d.sum() / (u * u).sum()
    assert np.linalg.det(g) > 0
    return (pts - src.mean(0)) @ g + dst.mean(0)


def angles(pts):
    pivot, _seat, pin, tab = pts
    return np.degrees(np.arctan2(*((np.stack([pin, tab]) - pivot).T[::-1])))


def show():
    a = xyz(marks)
    z = xyz(probes)
    print(
        "frame,method,fit_rms_px,pivot_px,seat_px,pin_px,tab_px,pin_deg,tab_deg,pin_omit2_min,pin_omit2_max,tab_omit2_min,tab_omit2_max"
    )
    for k in (1, 2):
        i = list(range(len(marks)))
        for kind in ("similarity", "affine"):

            def transform(pts, omit=(), i=i, k=k, kind=kind):
                j = [n for n in i if n not in omit]
                return fit(a[k, j], a[0, j], pts, kind)

            err = np.sqrt(np.mean(np.sum((transform(a[k]) - a[0]) ** 2, axis=1)))
            p = transform(z[k])
            shift = np.linalg.norm(p - z[0], axis=1)
            angle = angles(p) - angles(z[0])
            stripped = np.array(
                [angles(transform(z[k], o)) - angles(z[0]) for o in combinations(i, 2)]
            )
            row = [
                err,
                *shift,
                *angle,
                *[q for v in stripped.T for q in (v.min(), v.max())],
            ]
            print(k * 2, kind, *(f"{x:.2f}" for x in row), sep=",")
            assert err < 6 and shift[0] < 5
            assert min(shift[2:]) > 4 * max(shift[:2])
            assert np.ptp(angle) < 2 and np.ptp(stripped) < 3
            assert angle.max() < -4


def project():
    # An unloaded shape test only. The photographs do not resolve preload, and
    # projecting a separate loose part cannot determine the installed contact.
    source = 704 + 133j
    target = 774 + 257j
    source_ear = 611 + 196j
    target_ear = 690 + 250j
    scale = (target_ear - target) / (source_ear - source)

    # A 3 px shift at each of two ear centers is a sensitivity test.
    def offsets():
        return [dx + dy * 1j for dx in (-3, 0, 3) for dy in (-3, 0, 3)]

    def tips(mirror):
        for a in offsets():
            for b in offsets():
                q = (1012 + 484j - source) / (source_ear + a - source)
                if mirror:
                    q = q.conjugate()
                yield target + (target_ear + b - target) * q

    p = target + scale * (1012 + 484j - source)
    for mirror in (False, True):
        values = np.array(list(tips(mirror)))
        print(
            f"Loose strip with reflection={mirror} gives a free tip inside x {values.real.min():.1f} to {values.real.max():.1f}, y {values.imag.min():.1f} to {values.imag.max():.1f}.",
            file=sys.stderr,
        )
        print(
            f"Minimum projected distance to tab {np.abs(values - (611 + 454j)).min():.1f} px",
            file=sys.stderr,
        )
    print(f"Direct estimate {p.real:.1f}, {p.imag:.1f}", file=sys.stderr)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    sources = json.loads(Path(sys.argv[2]).read_text())
    for i in (0, 1, 2, 3, 4, 37, 38, 39, 40):
        photo = (root / f"{i}.jpg").read_bytes()
        assert hashlib.sha256(photo).hexdigest() == sources[str(i)]["sha256"]
    show()
    project()
