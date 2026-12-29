"""Isolate each toothed solid and both bearings on the loaded 3861 GLB.

From repository root run python scripts/moonwatch/evidence/power_path.py.
Same dependencies as chrono_bridge.py. Complement gears.py (every recurring
tooth combination on the full groups) with bilateral backlash brackets on
only the working teeth. All dimensions and phases are model regressions.
"""

import json
import subprocess
from math import tau

import fcl
import numpy as np
import trimesh

from assembly import MODEL, POSES
from chrono_bridge import axis, body, distance, solids
from gears import PAIRS, rotation

# Five compound steps, no escapement or clutch masquerading as a gear pair.
TRAIN = ("barrel", "center", "third", "fourth", "intermediate", "escape")
# shaft, lower support, upper support, minimum common lengths, radial fits
JOURNALS = [
    ("arbor", "hourBridge", "bridge", 0.105, 0.32, 0.025, 0.025),
    ("center", "plate", "centerBridge", 0.19, 0.058, 0.016, 0.018),
    ("third", "plate", "centerBridge", 0.168, 0.065, 0.018, 0.018),
    ("fourth", "plate", "bridge", 0.19, 0.26, 0.016, 0.018),
    ("intermediate", "plate", "intermediateBridge", 0.168, 0.026, 0.018, 0.019),
    ("escape", "plate", "escapeBridge", 0.168, 0.031, 0.018, 0.018),
    ("fork", "plate", "escapeBridge", 0.168, 0.031, 0.018, 0.018),
    ("balance", "plate", "balanceCock", 1.08, 0.162, 0.018, 0.019),
]


def radii(mesh, xy):
    return np.linalg.norm(mesh.vertices[:, :2] - xy, axis=1)


def overlap(a, b):
    return min(a.bounds[1, 2], b.bounds[1, 2]) - max(a.bounds[0, 2], b.bounds[0, 2])


def angular_step(mesh, xy, radius):
    # Odd segment counts bias the bounding-box centre. Check the entire
    # cylindrical wall against the exported group axis instead.
    wall = mesh.vertices[abs(radii(mesh, xy) - radius) < 1e-5, :2] - xy
    theta = np.sort(np.arctan2(wall[:, 1], wall[:, 0]))
    return np.diff(np.r_[theta, theta[0] + tau]).max()


def bearings(scene):
    for shaft, lower, upper, low_z, high_z, low_r, high_r in JOURNALS:
        xy = axis(scene, shaft)
        moving = list(solids(scene, shaft))
        for support, length, expected in (
            (lower, low_z, low_r),
            (upper, high_z, high_r),
        ):
            # Reject mere end-to-end proximity, sleeves off the staff axis,
            # and narrow coincident edges. Require a full ring around the pivot.
            fits = []
            for seat in solids(
                scene, support, "bushing" if shaft == "center" else "ruby"
            ):
                if np.linalg.norm(seat.bounds.mean(0)[:2] - xy) > 0.01:
                    continue
                r = radii(seat, xy)
                bore = r.min()
                if bore < 0.05:
                    continue
                step = angular_step(seat, xy, bore)
                assert step < 0.33
                for pivot in moving:
                    z = overlap(pivot, seat)
                    if (
                        z < length
                        or np.linalg.norm(pivot.bounds.mean(0)[:2] - xy) > 0.01
                    ):
                        continue
                    radial = bore - radii(pivot, xy).max()
                    if abs(radial - expected) < 1e-5:
                        assert angular_step(pivot, xy, bore - radial) < 0.33
                        gap = distance(body(pivot), body(seat))
                        # Polygon chords and bevels change the surface gap
                        # slightly relative to the difference in vertex radii.
                        sag = bore * (1 - np.cos(step / 2))
                        assert radial - sag - 1e-5 < gap <= radial + 0.003, (
                            shaft,
                            support,
                            gap,
                        )
                        fits.append((z, radial, gap))
            assert fits, (shaft, support, "missing journal through bearing")
            print(shaft, support, "overlap, radial, surface", np.round(max(fits), 6))

    # DTK 45: paired dial-side marks must not turn into duplicate metal
    # pivots. Inspect the full section, including the centre of any cap.
    for shaft in ("third", "intermediate", "escape", "fork"):
        xy = axis(scene, shaft)
        hits = []
        for part in solids(scene, "dialPlate"):
            if part.bounds[0, 2] >= -2.091:
                continue
            triangles = part.triangles
            near = (
                (triangles[:, :, :2].min(1) <= xy) & (triangles[:, :, :2].max(1) >= xy)
            ).all(1)
            for triangle in triangles[near]:
                a, b, c = triangle
                mat = np.array([a[:2] - c[:2], b[:2] - c[:2]]).T
                if abs(np.linalg.det(mat)) < 1e-10:
                    continue
                u, v = np.linalg.solve(mat, xy - c[:2])
                if min(u, v, 1 - u - v) >= -1e-6:
                    hits.append((u * a + v * b + (1 - u - v) * c)[2])
        assert not hits or min(hits) >= -2.091, (shaft, "false dial pivot", hits[:2])


def teeth(scene, name, count):
    # Every mesh has two tip corners per tooth. Identify by actual angles
    # and spacing, ignoring simple circles, hubs and windows in the same batch.
    xy = axis(scene, name)
    found = []
    for mesh in solids(scene, name):
        r = radii(mesh, xy)
        v = mesh.vertices[r >= r.max() - 2e-6, :2] - xy
        angles = np.unique(np.round(np.arctan2(v[:, 1], v[:, 0]), 7))
        if len(angles) != count * 2:
            continue
        steps = np.diff(np.r_[angles, angles[0] + tau])
        if steps.min() < 0.45 * tau / count and np.allclose(
            steps + np.roll(steps, 1), tau / count, atol=1e-5
        ):
            found.append(mesh.apply_translation([-xy[0], -xy[1], 0]))
    assert len(found) == 1, (name, count, len(found))
    return found[0]


def check_mesh(driver, pinion, span, na, nb, a0, b0):
    z = overlap(driver, pinion)
    if z < 0.088:
        raise ValueError("insufficient axial overlap")
    a, b = body(driver), body(pinion)
    b.setTranslation(np.r_[span, 0.0])
    gaps, lash = [], []
    for t in np.linspace(0, 1, 65):
        a.setRotation(rotation(a0 + t * tau / na, False))
        angle = b0 - t * tau / nb
        b.setRotation(rotation(angle, False))
        gap = distance(a, b)
        if gap <= 0:
            raise ValueError("tooth interference")
        gaps.append(gap)
        for sign in (-1, 1):
            # Bisect the first contact bracket in fractions of a driven pitch.
            def touches(turn):
                b.setRotation(rotation(angle + turn * sign * tau / nb, False))
                return fcl.collide(a, b, fcl.CollisionRequest(), fcl.CollisionResult())

            lo, hi = 0.0, 0.06
            if not touches(hi):
                raise ValueError("disconnected flank")
            for _ in range(9):
                mid = (lo + hi) / 2
                if touches(mid):
                    hi = mid
                else:
                    lo = mid
            lash.append(hi)
    assert max(gaps) < 0.012
    print(
        "overlap, gap range, flank fractions",
        np.round([z, min(gaps), max(gaps), min(lash), max(lash)], 6),
    )


def reject(expected, *args):
    try:
        check_mesh(*args)
    except ValueError as exc:
        assert str(exc) == expected, (exc, expected)
        print("rejected", expected)
    else:
        raise AssertionError("accepted " + expected)


def power(scene):
    pose = json.loads(subprocess.check_output(["node", POSES]))["frames"]["ready"]
    angles = pose["rotation"]
    for a, b in zip(TRAIN, TRAIN[1:]):
        ((na, nb),) = [(n, m) for x, y, n, m, *_ in PAIRS if (x, y) == (a, b)]
        driver, pinion = teeth(scene, a, na), teeth(scene, b, nb)
        span = axis(scene, b) - axis(scene, a)
        args = (span, na, nb, angles[a], angles[b])
        print(f"{a} {na} -> {b} {nb}", end=" ")
        check_mesh(driver, pinion, *args)
        if a in ("fourth", "intermediate"):
            # Counterfactuals on copies. A smaller disc can look plausible
            # and escape all collision checks while failing to transmit.
            high = 2.73 if a == "fourth" else 2.92
            scale = high / radii(driver, np.zeros(2)).max()
            trial = driver.copy().apply_scale([scale, scale, 1.0])
            reject("disconnected flank", trial, pinion, *args)
            reject(
                "insufficient axial overlap",
                driver,
                pinion.copy().apply_translation([0, 0, 0.2]),
                *args,
            )
            reject(
                "tooth interference",
                driver,
                pinion,
                *args[:-1],
                args[-1] + 0.12 * tau / nb,
            )


if __name__ == "__main__":
    model = trimesh.load_scene(MODEL, process=False)
    power(model)
    bearings(model)
