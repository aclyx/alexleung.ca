"""Check rim repeats against two watch services.

Run with the DTK directory (18.jpg and 26.jpg) and a second directory with
frame-364.png and frame-368.png from the 898 x 505 service player.
Use --unverified for alternate player captures. Always report the input hashes.
The supported frequencies on partial arcs are estimates, not tooth counts.
"""

import argparse
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.optimize import least_squares
from scipy.signal import find_peaks

ORIGINALS = {
    18: "be3dc92ed081df3bdbeebff91b96a50a7509f966d8dc93303cd3f1605091226d",
    26: "6979ab1cf28056545950927166704352df4f3b6aad76d686fba34db5c4719ae8",
    364: "0319b479daaebf6549a3601dadf2cf042acca270748849d959a6ea632cb409ba",
    368: "f141b2b884a8f31a7c6cb00a73e790805d2aafe160c33922d8f9aab66c150139",
}


def load(i, args):
    f = args.dtk / f"{i}.jpg" if i < 100 else args.video / f"frame-{i}.png"
    digest = hashlib.sha256(f.read_bytes()).hexdigest()
    print(f.name, digest, file=sys.stderr)
    if digest != ORIGINALS[i] and not args.unverified:
        raise ValueError("Different source. Check the crop before using --unverified.")
    a = np.asarray(Image.open(f).convert("RGB"), float)
    if i > 100 and a.shape != (505, 898, 3):
        raise ValueError("Check video dimensions")
    return a


def project(t, p):
    x, y, r, h, b = p
    return x + 1j * y + np.exp(1j * t) * r + (h + 1j * b) * np.exp(-1j * t)


def polar(im, pts):
    return np.array(
        [
            map_coordinates(ch, [pts.imag, pts.real], order=1)
            for ch in im.transpose(2, 0, 1)
        ]
    )


def fit(pts, init):
    def res(p):
        x, y, r, h, b = p
        z = pts - x - 1j * y
        return (
            abs(z * r - (h + 1j * b) * z.conjugate()) / (r * r - h * h - b * b) - 1
        ) * r

    q = least_squares(res, init, loss="soft_l1", f_scale=0.7)
    return q.x


def whole(im, p, face, w):
    """Follow unwrapped intensity phase around the entire loose drive wheel.
    Vary the trial frequency and color channel to check for filter bias.
    """
    t = np.arange(3600) * np.pi / 1800
    distances = np.arange(-16, 6, 0.5)
    q = project(t, p)
    c = polar(im, q[:, None] + np.exp(1j * t)[:, None] * distances)
    for tag, u in (("red", c[0]), ("green", c[1]), ("red-blue", c[0] - c[2])):
        energy = abs(np.fft.rfft(u, axis=0)) ** 2
        j = np.argmax(energy[60:101, :].sum(axis=0))
        v = u[:, j] - gaussian_filter1d(u[:, j], 26, mode="wrap")
        for trial in (74, 78, 80, 82, 86):
            amp = gaussian_filter1d(v * np.exp(-1j * trial * t), 36, mode="wrap")
            # Include the wraparound interval.
            cycles = trial + np.angle(np.roll(amp, -1) * np.conj(amp)).sum() / (
                2 * np.pi
            )
            w.writerow(
                [
                    26,
                    face,
                    tag,
                    trial,
                    distances[j],
                    360,
                    round(cycles),
                    round(abs(amp).min(), 2),
                    round(np.median(abs(amp)), 2),
                ]
            )


def radial(im, i, p, span, limit, arc, dist, high, w):
    """Find local peaks first, then fit the ellipse and score periodicity on visible arcs."""
    t = np.arange(7200) * np.pi / 3600
    z = project(t, p)
    rr = np.arange(-span, span, 0.25)
    c = polar(im, z[:, None] + np.exp(1j * t)[:, None] * rr)
    a = c[0]
    m = a > limit
    k = np.argmax(~m, axis=1)
    s = rr[k]
    smooth = gaussian_filter1d(s, 3, mode="wrap")
    peaks = (
        find_peaks(np.tile(smooth, 3), distance=7200 / dist * 0.63, prominence=high)[0]
        - 7200
    )
    peaks = peaks[(peaks >= 0) & (peaks < len(t))]
    use = np.zeros(len(t), bool)
    for a, b in arc:
        use |= (t >= np.deg2rad(a)) & (t < np.deg2rad(b))
    peaks = peaks[use[peaks]]
    pts = z[peaks] + np.exp(1j * t[peaks]) * smooth[peaks]
    q = fit(pts, p)
    u = pts - q[0] - 1j * q[1]
    theta = np.angle(u * q[2] - (q[3] + 1j * q[4]) * u.conjugate())
    n = np.arange(dist - 12, dist + 14)
    strength = abs(np.exp(1j * n[:, None] * theta).mean(1))
    j = np.argsort(-strength)[:3]
    w.writerow(
        [
            i,
            "coupling" if i > 100 else "runner",
            "red",
            limit,
            len(peaks),
            sum(b - a for a, b in arc),
            n[j[0]],
            round(strength[j[0]], 3),
            round(strength[j[1]], 3),
        ]
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dtk", type=Path)
    parser.add_argument("video", type=Path)
    parser.add_argument("--unverified", action="store_true")
    args = parser.parse_args()
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "source",
            "rim",
            "channel",
            "trial_cycles_per_turn_or_red_threshold",
            "radial_offset_or_peaks",
            "arc_deg",
            "estimated_repeats",
            "min_amplitude_or_peak_score",
            "median_amplitude_or_next_score",
        ]
    )
    im = load(26, args)
    whole(im, [260, 308, 218, 8, -3.5], "drive left", w)
    whole(im, [801, 301, 225, 10, 0.6], "drive right", w)
    for i, p, span, limits, arc, d, h in [
        (
            364,
            [383, 246, 78.5, 3.4, 0],
            11,
            [172, 187, 207, 220],
            [(0, 208), (338, 360)],
            60,
            1.5,
        ),
        (
            368,
            [361, 272, 76.5, 3.4, 0],
            10,
            [162, 187, 207, 220],
            [(0, 205), (342, 360)],
            60,
            1.5,
        ),
        (
            18,
            [550, 368, 94.5, 3, -0.4],
            5,
            [162, 176, 198, 207],
            [(0, 198), (320, 360)],
            160,
            0.4,
        ),
    ]:
        im = load(i, args)
        for lim in limits:
            radial(im, i, p, span, lim, arc, d, h, w)


if __name__ == "__main__":
    main()
