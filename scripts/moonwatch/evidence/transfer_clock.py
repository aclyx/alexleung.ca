"""Estimate the registration of the transfer and minute teeth at 07:01.

Use ref-040.jpg from the geometry audit. Keep centers, scales and phases
independent for the two wheels. No time or torque observations enter the fit.
"""

import sys
from hashlib import sha256
from itertools import product
from math import tau
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import PROGRAM, read, seat
from pickup_crest import collar_bounds, register
from pickup_lap import extension, load_at
from pickup_nine import CAPTURE
from pickup_port import angle, port, ray, runner, sample, transfer
from pickup_seat import slide_axis
from pickup_shoulder import landmarks, radius
from PIL import Image
from scipy.optimize import brentq, least_squares


def phase(scene, name, material, n):
    (mesh,) = solids(scene, name, material)
    xy = mesh.vertices[:, :2] - axis(scene, name)
    r = np.linalg.norm(xy, axis=1)
    a = np.arctan2(xy[:, 1], xy[:, 0])
    return np.degrees(np.angle(np.exp(1j * n * a[r > r.max() - 0.00001]).mean())) / n


def counter(rgb, corr):
    # Sweep the exposed tips. The dark projection of the plate interferes
    # near the bottom, the web on the left, the hammer at top right.
    ids = np.array([0, 1, 2, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 26, 27, 28, 29])
    theta = np.deg2rad(ids[:, None] * 12 + 9.5 + np.arange(-5.5, 5.51, 0.05))
    direction = ray(theta) @ np.linalg.inv(corr.T)
    r = np.arange(0.84, 1.12, 0.002)
    points = [537, 240] + 95 * r[:, None] * direction[:, :, None, :]
    red, green, blue = [sample(z, points) for z in rgb.transpose(2, 0, 1)]
    yellow = (np.minimum(red, green) - blue) * np.minimum(green / 100, 1)
    for cut in (30, 36, 42):
        h = r[(yellow < cut).argmax(axis=-1)]
        for band in (0.015, 0.02, 0.025):
            maximum = h.max(axis=-1)
            assert maximum.min() > 0.96
            mid = np.array(
                [
                    a[x > y - band].mean()
                    for a, x, y in zip(theta, h, maximum, strict=True)
                ]
            )
            yield (
                ids,
                [537, 240] + (95 * maximum[:, None] * ray(mid)) @ np.linalg.inv(corr.T),
            )


def fit(obs, n, corr, idx):
    # In the rectified plane fit a rotated circle. Tooth indices increase
    # clockwise in the image. No height shared between the two gears.
    y = obs @ corr.T
    x = ray(np.arange(n) * 2 * np.pi / n)
    design = np.stack([x, x @ np.array([[0, 1], [-1, 0]])], axis=-1)

    def residual(v):
        return (design[idx] @ v[:2] + v[2:] - y).ravel()

    v = least_squares(
        residual, [3.25 * n, 0, *y.mean(axis=0)], loss="soft_l1", f_scale=0.5
    ).x
    return v[:2], v[2:], np.median(np.linalg.norm(residual(v).reshape(-1, 2), axis=1))


def radial_reach(scene, red, center, corr, held):
    """Reinstate actual wheel centers and depths after the phase-only fit."""
    web, rib = sorted(solids(scene, "runner", "brass"), key=radius, reverse=True)
    (wheel,) = solids(scene, "transfer", "brass")
    axle = axis(scene, "transfer")
    limit = np.max(np.linalg.norm(wheel.vertices[:, :2] - axle, axis=1))
    baseline = corr @ np.array([255, 38])
    x = -baseline / np.linalg.norm(baseline)
    y = np.array([x[1], -x[0]])
    xy = axle @ np.stack([x, y])
    slope = np.sqrt(corr[1, 1] ** 2 - 1)
    marks = np.array([port(red, level, corr) for level in (100, 120, 145, 165)])
    scales = np.linalg.norm((marks - center) @ corr.T, axis=1) / landmarks(web, rib)[1]
    staff = np.linalg.norm(baseline) / np.linalg.norm(axis(scene, "counter"))
    print("Port and staff scales", scales, staff)
    top = web.bounds[1, 2] - wheel.bounds[1, 2]
    # Place the fitted center on the top or bottom of the toothed web.
    # In the last trial give the two gears their opposed installed play.
    # Both upper jewels are absent in the photo. These are sensitivities
    # around the installed geometry, not bounds on the lifted parts.
    for depth in (top, top - web.extents[2], top - web.extents[2] - 0.040836 - 0.040):
        for scale in (scales.min(), scales.max(), staff):
            points = (held - center) @ corr.T / scale
            dz = points - xy - [0, slope * depth]
            # Every point of the gear below this cut projects still
            # farther down. Fill the disk to include every tooth angle.
            assert dz[:, :, 1].max() < 0
            miss = np.linalg.norm(dz, axis=2) - limit
            print(
                "Depth, scale, two closest radial misses",
                depth,
                scale,
                miss.min(axis=0),
            )
            if depth == top:
                assert miss.min() > 0.065


def registration(path, scene):
    assert (
        sha256(path.read_bytes()).hexdigest()
        == "aeaed242fed94636f0589bac3ec7957006ecde25bb78744d9d85ba4589471364"
    )
    rgb = np.array(Image.open(path).convert("RGB"), float)
    red, _, blue = rgb.transpose(2, 0, 1)
    center, corr = runner(red)
    a = angle(corr @ np.array([539 - 284, 222 - 184]))
    tip = phase(scene, "transfer", "brass", 20) % 18
    tooth = phase(scene, "counter", "gold", 30) % 12
    print("Axis bearing, measured GLB phases", a, tip, tooth)
    marks = []
    tt = []
    cc = []
    for cut, gold, band in product(
        (110, 130, 150, 170), (35, 50, 65), (0.015, 0.02, 0.025)
    ):
        _, o, _, u = transfer(red, red - blue, cut, gold, band)
        marks.append(o[12:14])
        p, c, res = fit(o[u], 20, corr, np.where(u)[0])
        error = []
        for offset in (0, 2):
            predicted = c + np.linalg.norm(p) * ray(
                np.deg2rad([216 + a - tip - offset, 234 + a - tip - offset])
            )
            error.extend(
                np.linalg.norm(predicted @ np.linalg.inv(corr.T) - o[12:14], axis=1)
            )
        tt.append([a - angle(p) - tip, res, *c, *error])
    for idx, o in counter(rgb, corr):
        p, c, res = fit(o, 30, corr, idx)
        cc.append([a - angle(p) - tooth, res, *c])
    t = np.array(tt)
    m = np.array(cc)

    def report(label, x):
        print(label, np.percentile(x, [0, 50, 100], axis=0))

    report("Transfer offset and median residual", t[:, :2])
    report("Counter offset and median residual", m[:, :2])
    report("Held-out tooth errors in px, current then +2 deg", t[:, 4:])
    report(
        "Transfer phase correction inferred through ideal gear ratio", -1.5 * m[:, 0]
    )
    line = angle(axis(scene, "transfer") - axis(scene, "counter"))
    delta = np.array([angle(y[2:] - x[2:4]) + line - a for x, y in product(t, m)])
    report("Change of baseline using fitted centers", delta)
    # The paired shift is a rounded trial at the overlap of the two
    # estimates. Require that the sign survives changing the camera axis.
    assert t[:, 0].min() + delta.min() > 1.0 and m[:, 0].max() + delta.max() < 0
    assert np.all(np.median(t[:, 6:], axis=0) < np.median(t[:, 4:6], axis=0))
    radial_reach(scene, red, center, corr, np.array(marks))


def check(scene):
    drive = Surface(scene, "drive", "brass", 80)
    coupling = Surface(scene, "coupling", "gold", 60)
    rim = Surface(scene, "runner", "brass", 160)
    tr = Surface(scene, "transfer", "brass", 20)
    co = Surface(scene, "counter", "gold", 30)
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    along = slide_axis(collar, bar)
    play, lag, *_ = collar_bounds(scene, bar)
    slide = extension(scene, collar, along, lag)
    probes = [
        body(bar.copy().apply_translation(np.r_[along * slide * i, 0.0]))
        for i in [0, 1]
    ]
    rows = []
    for p in read(PROGRAM):
        drive.place(p)
        roll = seat(drive, coupling, p, 1)
        mid = -roll * 2 * rim.pitch / coupling.pitch
        bias = seat(coupling, rim, p, -1, mid)
        sweep = p["rotation"]["runner"] + bias - play - lag
        for nose in probes:
            nose.setRotation(rotation(sweep, False))
        rot = p["rotation"]
        # Do not turn the hand, heart or finger with the transfer. Let the
        # counter shift by the conjugate angle about the same mounting axis.
        for d in [0, 2, 3]:
            off = np.deg2rad(d)
            point = {
                "rotation": {
                    "transfer": rot["transfer"] + off,
                    "counter": rot["counter"] - off / 1.5,
                },
                "translation": {},
            }
            co.place(point)
            seat(co, tr, point, -1)
            rows.append([d, *[distance(n, tr.mesh) for n in probes]])

    def summary(x):
        return [
            x.min(),
            x.max(),
            np.count_nonzero(x <= 0),
            np.count_nonzero((x > 0) & (x <= 0.0006)),
        ]

    for trial in [0, 2, 3]:
        entries = np.array(rows)
        data = entries[entries[:, 0] == trial, 1:]
        assert data.shape == (63, 2)
        if trial == 3:
            assert ((data <= 0).sum(0) > 12).all()
        else:
            assert np.all((data <= 0).sum(0) == ([0, 0] if trial == 0 else [1, 12]))
            assert not ((data > 0) & (data <= 0.0006)).any()
        print(
            "Trial, centered and extended [min,max,jam,near]",
            trial,
            *[summary(x) for x in data.T],
            flush=True,
        )
    leads = register(scene)[0]
    loaded = np.degrees(tau + leads - play - lag)
    print("Nose at drive lap", loaded)
    # The real rocker would have to be relocated for its valley to
    # follow the new phase. Grant that condition in this trial only.
    # Use actual captured spaces instead of advancing all starts a tooth.
    # One pitch is 2.25 degrees. A full drive turn is the time budget,
    # not a full turn of an initially trailing shaft.
    lap = loaded[None, :] + CAPTURE * np.degrees(rim.pitch)
    print("Captured nose angles at one drive turn", lap)
    counts = []
    seats = []
    for d in (0, 2, 3):
        for f in (0.503599, 0.522482):
            frac = f - d / 18
            p = {
                "rotation": {"transfer": -frac * tr.pitch, "counter": frac * co.pitch},
                "translation": {},
            }
            co.place(p)
            seat(co, tr, p, -1)
            for i, nose in enumerate(probes):

                def gap(t, nose=nose):
                    nose.setRotation(rotation(np.deg2rad(t), False))
                    return distance(nose, tr.mesh)

                lo = 354.0
                assert gap(lo) > 0.0000001
                while gap(lo) > 0.0000001 and lo < 361:
                    lo += 0.025
                if lo >= 361:
                    # Sampling can miss a narrow contact interval. Do not interpret
                    # an absent bracket as an exclusion over the continuous arc.
                    assert d == 0 and f > 0.52 and i == 0
                    print("No contact bracket in scan", d, f, i)
                    continue
                a = brentq(lambda x: gap(x) - 0.0000001, lo - 0.025, lo)
                assert gap(a + np.degrees(1e-5)) <= 0
                gap(a)
                # Check that the torque on the transfer is negative.
                _, n, b = load_at(nose, tr.mesh)
                r = b - tr.center[:2]
                assert r[0] * n[1] - r[1] * n[0] > 0
                if i == 1:
                    row = (lap >= a).sum(axis=1)
                    seats.append(row)
                    print(
                        "Reached by reset seat",
                        d,
                        f,
                        row,
                        "margins",
                        lap.min(axis=1) - a,
                    )
                counts.append((loaded >= a).sum())
                print(
                    "rotation, crest, extended, nose, counts, worst margin",
                    d,
                    f,
                    i,
                    a,
                    (loaded >= a).sum(),
                    loaded.min() - a,
                    flush=True,
                )
    assert counts[:7] == [0, 1, 0, 5, 7, 4, 6] and counts[8::2] == [9, 9]
    assert len(seats) == 6
    assert seats[2][1] == seats[3][1] == 9
    assert seats[2][0] == seats[3][0] == 0
    assert seats[-1][0] < 9
    # At the slowest start find the phase change that just reaches each
    # resisting crest at full extension. Stay on the local driven branch.
    probes[-1].setRotation(rotation(np.radians(loaded.min()), False))

    def threshold(change):
        p = {
            "rotation": {
                "transfer": np.radians(-change),
                "counter": np.radians(change / 1.5),
            },
            "translation": {},
        }
        co.place(p)
        seat(co, tr, p, -1)
        return distance(probes[-1], tr.mesh) - 1e-7

    change = brentq(threshold, 6, 7.4, xtol=1e-7)
    needed = 18 * np.array([0.503599, 0.522482]) - change
    print("Extra clocking needed on slowest start (deg)", needed)
    assert 2.45 < needed[0] < 2.60 and 2.80 < needed[1] < 2.95


if __name__ == "__main__":
    scene = trimesh.load_scene(MODEL, process=False)
    registration(Path(sys.argv[1]), scene)
    check(scene)
