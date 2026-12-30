"""Read tooth phase from the periodic color of exposed flanks.

Pass two files from CASEBACK-FIT.md (06.png and 04.jpg) and then
ref-040.jpg from pdfimages -j on the geometry audit. All angles in
degrees are in the same right-handed coordinates as the export.
"""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from pickup_port import angle, ray, runner, sample
from PIL import Image
from scipy.optimize import least_squares


def load(path, digest, crop=None):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with Image.open(path) as photo:
        return np.asarray(photo.convert("RGB").crop(crop), float)


def affine(span, dx, dy):
    # Two large jewels and north fixing, minute_jumper.py. Their
    # depths are assumed equal here. Keep horizontal lengths.
    k = span / 6.777
    return np.array([[1, (dx - 1.431 * k) / dy], [0, 7.263 * k / dy]])


def estimate(im, mid, radius, matrix, ids, count, roll, phase):
    # Fit the first harmonic of the exposed tooth faces, not maxima
    # on their tip circle. Sector centres use the old tooth phase.
    t = roll - phase + ids[:, None] * 360 / count
    u = np.arange(-60, 60) / 120
    rays = ray(np.radians(t + 360 * u / count)) @ np.linalg.inv(matrix.T)
    rows = []
    for inner, outer in ((0.88, 0.95), (0.90, 0.97), (0.92, 0.98)):
        xy = mid + radius * rays[:, :, None, :] * np.linspace(inner, outer, 9)[:, None]
        r, g, b = [sample(channel, xy) for channel in im.transpose(2, 0, 1)]
        chroma = np.minimum(r, g) - b
        for channel in (chroma, r - b, np.clip(chroma, 0, 45)):
            sector = channel.mean(axis=2)
            moment = (sector * np.exp(2j * np.pi * u)).mean(axis=1)
            # Omit sectors with weak tooth/gap contrast.
            good = np.abs(moment) > 0.10 * np.max(abs(moment))
            observed = t[:, 0] + np.degrees(np.angle(moment)) / count
            points = ray(np.radians(observed)) * radius * (inner + outer) / 2

            def error(p, points=points):
                x, y = (points - p[:2]).T
                d = np.degrees(np.arctan2(y, x))
                return (t[:, 0] - d - p[2] + 180) % 360 - 180

            def solve(mask, preset=None):
                # Give each phase hypothesis its own center estimate.
                def packed(p):
                    return p if preset is None else np.r_[p, preset]

                fit = least_squares(
                    lambda p: error(packed(p))[mask],
                    np.zeros(3 if preset is None else 2),
                    loss="soft_l1",
                    f_scale=0.25,
                )
                return packed(fit.x)

            params = solve(good)
            held = []
            for parity in (0, 1):
                train = ids % 2 == parity
                ratio = 1 if count == 20 else -2 / 3
                held.append(
                    np.array(
                        [
                            np.abs(error(solve(train & good, k))[~train & good])
                            for k in (0, 2 * ratio, 3 * ratio, None)
                        ]
                    )
                )
            rows.append(
                [
                    params[2],
                    *np.median(np.hstack(held), axis=1),
                    *params[:2],
                    good.sum(),
                ]
            )
    return np.array(rows)


def report(label, rows):
    print(label, np.round(np.percentile(rows, [0, 50, 100], axis=0), 4))


def main(upright, uncased, video):
    u = load(
        upright,
        "508f663d11c3fde86b6c2eef3a42b6a0595cfd2555882d85c3bfcf8985e0954d",
        (490, 850, 930, 1145),
    )
    w = load(
        uncased,
        "b7d603118cb453fc05b3baf2e5c5f4ecffd3779d85874ec3c372eeac632d665c",
        (429, 450, 684, 623),
    )
    v = load(video, "aeaed242fed94636f0589bac3ec7957006ecde25bb78744d9d85ba4589471364")
    _, matrix = runner(v[:, :, 0])
    baseline = angle(matrix @ [255, 38])
    print(
        "Min/median/max. Wheel shift, held-out median absolute errors for T = 0/2/3/free (deg), center dx/dy (px), sectors"
    )
    # Exclude sectors covered by the web, hammer, bridge or adjacent wheel.
    tc = np.r_[0:10, 15:18]
    cc = np.r_[0:12, 15:23, 24:30]
    installed = np.r_[0:18, 29]
    # Freeze sector windows at the measured GLB phases in a104c9f
    # (see transfer_clock.phase). Candidate angles never recrop a sector.
    transfer = estimate(v, [400.1, 281.3], 64.2, matrix, tc, 20, baseline, 8.887482)
    counter = estimate(v, [537, 237], 96, matrix, cc, 30, baseline, 1.456906)
    report("07:01 transfer", transfer)
    report("07:01 counter", counter)
    assert (transfer[:, 0] > 0).all() and (counter[:, 0] < 0).all()
    for scores in (transfer, counter):
        current, two, three = np.median(scores[:, 1:4], axis=0)
        assert two < min(current, three)
    # For a linked trial δT = -1.5 δC. Taking the difference cancels
    # any shared error of the zero reference angle in the same frame.
    report(
        "07:01 implied transfer", 0.6 * (transfer[:, 0, None] - counter[:, 0]).ravel()
    )
    for label, im, center, r, mat, jewel in [
        ("06.png", u, [138.5, 132.4], 63, affine(172, 37, 181), [87, -47]),
        ("04.jpg", w, [60.1, 99.3], 44, affine(119, 27, 114), [61, -31]),
    ]:
        for correction in (mat, np.diag(np.diag(mat))):
            rows = estimate(im, center, r, correction, installed, 30, 0, 1.456906)
            print("Rectifier", correction)
            report(label, rows)
            assert (rows[:, 0] < 0).all()
            current, two, three = np.median(rows[:, 1:4], axis=0)
            assert three < two < current
            report("Implied transfer if seated and linked", -1.5 * rows[:, 0])
            # Use the small jewel as a held-out estimate of the line of
            # centers. The two differences are the native picks in
            # CHRONOGRAPH-AUDIT.md minus the counter in each image.
            da = -angle(correction @ jewel) - angle([3.309, 1.882])
            print("Center line change, degrees", da)
            # ΔT−Δa = −1.5(ΔC−Δa) in the line-of-centers frame.
            report(
                "Implied transfer using the third jewel", 2.5 * da - 1.5 * rows[:, 0]
            )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
