"""Trace an extended pickup backwards from 63 counter readings to the drive.

Keep the displayed engagement space. Let the input move until the real flanks
take load. This is an inverse quasistatic test with ideal bearing axes, not a
replacement for the input clock. Run from the checkout root with the GLB.
"""

import numpy as np
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from chrono_states import Surface
from counter_load import Jumper, arm
from gears import rotation
from pickup_chain import PROGRAM, read, seat
from pickup_crest import collar_bounds
from pickup_drive import wrench
from pickup_extended import seat as collar
from pickup_lap import load_at
from pickup_seat import bore
from runner_load import Pressure
from scipy.optimize import brentq
from scipy.spatial import ConvexHull


def rot(a):
    return rotation(a, False)[:2, :2]


def staff_matrix(web, shaft, frame, play):
    # Contacts on the inside of the rotating web, in its frame.
    points = shaft.vertices[:, :2] @ rot(-play).T @ frame
    points = points[ConvexHull(points).vertices]
    planes = bore(web)
    dirs = planes[:, :2] @ frame
    slack = -(points @ dirs.T + planes[:, 2])
    i, k = np.where(slack < 1e-8)
    assert slack.min() > -1e-9 and len(i) == 2
    assert dirs[k, 1].prod() < -0.99999
    # At opposite corners take equal shear forces in the same spatial
    # direction. Check the required friction on BOTH pushing faces.
    normal = np.array([wrench(pt, n) for pt, n in zip(points[i], dirs[k], strict=True)])
    tangent = np.array(
        [wrench(pt, [-n[1], n[0]]) for pt, n in zip(points[i], dirs[k], strict=True)]
    )
    return np.column_stack((normal.T, tangent[0] - tangent[1]))


def inverse(p, model, rocker, tip, counter, transfer, rim, coupling, drive, play, lag):
    r = p["rotation"].copy()
    p = {**p, "rotation": r}
    fraction = r["counter"] / counter.pitch
    counter.place(p)
    bias = seat(counter, transfer, p, -1)
    transfer.place(p, bias + 4e-8)
    x, n, y = load_at(counter.mesh, transfer.mesh)
    rc = arm(x - counter.center[:2], n)
    rt = arm(y - transfer.center[:2], -n)
    transfer.place(p, bias)

    def gap(a):
        tip.setRotation(rotation(a, False))
        return distance(tip, transfer.mesh)

    # The displayed angle now clashes at full extension with the transfer
    # seated. Rewind to the incoming contact in this same tooth space.
    start = r["finger"]
    assert gap(start) <= 0 and gap(start - 0.05) > 0
    a = brentq(lambda a: gap(a) - 9.5e-8, start - 0.05, start, xtol=1e-14)
    assert gap(a + 1e-5) <= 0 and gap(a - 1e-5) > 0
    gap(a)
    x, n, y = load_at(tip, transfer.mesh)
    axes = rot(a) @ model.frame
    load = wrench(x @ axes, n @ axes)
    tn = arm(y - transfer.center[:2], -n)
    _, shoe, opposing, _, lever, *_ = rocker.measure(fraction)
    assert opposing < 0 and shoe < 0 and lever > 0
    # Unit counter spring force, propagated to the nose as in counter_load.
    tooth = (-lever / shoe) * (-opposing / rc) * (-rt / tn)
    assert tooth > 0

    # Take up the two sets of flats. Advance the upstream wheels at the
    # nominal ratio only to pick the continued gap. Solve each flank anew.
    # The actual loaded leads are measured from those nominal angles.
    phase = a + lag + play
    dw = phase - r["runner"]
    r["runner"] = phase
    r["coupling"] -= 4 * dw / 3
    r["drive"] += dw
    rim.place(p)
    rim.mesh.setTranslation(np.array([0.0, 0.0, 0.043]))
    u = seat(rim, coupling, p, -1)
    coupling.place(p, u + 2e-8)
    x, n, y = load_at(rim.mesh, coupling.mesh)
    web_in = wrench(x @ axes, n @ axes)
    hub = np.array(p["coupling"])
    out_arm = arm(y - hub, -n)
    coupling.place(p, u)
    d = seat(coupling, drive, p, 1)
    drive.place(p, d - 2e-8)
    x, n, y = load_at(coupling.mesh, drive.mesh)
    in_arm = arm(x - hub, n)
    drive_arm = arm(y - drive.center[:2], -n)
    assert min(rc, rt, -tn, -load[2], web_in[2], out_arm, -in_arm, -drive_arm) > 1
    return a, tooth * load, web_in, out_arm * drive_arm / in_arm, dw + d


def forward(p, lead, drive, coupling, rim, play, lag):
    # Re-seat from the solved input only, reversing the order of solution.
    # Use the nominal tooth heights to check the parallel-wall assumption.
    r = p["rotation"].copy()
    p = {**p, "rotation": r}
    r["drive"] += lead
    r["coupling"] -= 4 * lead / 3
    r["runner"] += lead
    drive.place(p)
    u = seat(drive, coupling, p, 1)
    mid = -u * 2 * rim.pitch / coupling.pitch
    delta = seat(coupling, rim, p, -1, mid)
    return r["runner"] + delta - play - lag


def check(scene):
    model = Pressure(scene)
    rocker = Jumper(scene)
    rim = Surface(scene, "runner", "brass", 160)
    coupling = Surface(scene, "coupling", "gold", 60)
    drive = Surface(scene, "drive", "brass", 80)
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    (bar,) = solids(scene, "finger", "chrome")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (back,) = solids(scene, "runner", "silver")
    (stone,) = [
        o
        for o in solids(scene, "works", "ruby")
        if np.linalg.norm(o.centroid[:2]) < 0.01
    ]
    web = max(solids(scene, "runner", "brass"), key=lambda p: p.extents[0])
    play, lag, *_ = collar_bounds(scene, bar)
    web_support = staff_matrix(web, staff, model.frame, play)
    top = staff.vertices[abs(staff.vertices[:, 2] - staff.bounds[1, 2]) < 1e-6, :2]
    jewel = ConvexHull(top @ rot(lag).T @ model.frame).equations
    S, lag2 = collar(scene, model)
    assert abs(lag - lag2) < 1e-10
    cols = np.column_stack((model.reaction(-0.04), S[:, 2]))
    tip = body(
        bar.copy().apply_translation(np.r_[model.frame[:, 0] * model.end, 0.046])
    )

    # Use the thrust stack from runner_thrust. Translating the parallel
    # vertical tooth faces preserves the in-plane normals. A common band
    # permits the same height for the coupling force and both web flats.
    z0 = back.bounds[0, 2] - model.h + 0.043
    overlap = (
        np.array(
            [
                max(rim.z[0] + 0.043, coupling.z[0] + 0.04),
                min(rim.z[1] + 0.043, coupling.z[1] - 0.04),
            ]
        )
        - z0
    )
    assert np.diff(overlap)[0] > 0.00899
    height = stone.vertices
    inner = np.linalg.norm(height[:, :2], axis=1)
    upper = np.unique(height[inner < inner.min() + 1e-6, 2]) - z0
    assert len(upper) == 2 and np.diff(upper)[0] > 0.1869
    lower = 1.0 - z0
    zn = model.h / 2
    assert bar.bounds[0, 2] + 0.046 < z0 + zn < bar.bounds[1, 2] + 0.046
    assert transfer.z[0] < z0 + zn < transfer.z[1]
    print(
        "Fork Z, drive and upper journal heights relative to fork", z0, overlap, upper
    )

    results = []
    caps = []

    def measure(p):
        a, nose, gear, ratio, lead = inverse(
            p, model, rocker, tip, counter, transfer, rim, coupling, drive, play, lag
        )
        error = abs(forward(p, lead, drive, coupling, rim, play, lag) - a)
        assert error < 3e-9
        target = -np.r_[rot(-lag - play) @ gear[:2], gear[2]]
        pressures = np.linalg.solve(web_support, target)
        assert pressures[:2].min() > 0
        assert np.linalg.norm(web_support @ pressures - target) < 1e-9
        web_mu = abs(pressures[2]) / pressures[:2].min()

        center, field = model.field(a, model.end)
        fork = 0.2 * field(0)
        back_center = center + zn * fork[:2]
        # Both thrust faces can transmit this center by the common
        # annular support in runner_load. No shear at the backing.
        radius = np.linalg.norm(back_center)
        if model.joined:
            # Unit-gradient pressure on the U moves toward the heel.
            # Check the whole range as well as the inner 0.33 mm
            # quadrant construction of runner_load.
            assert 0.18528 < radius < 0.18540 < 0.33 * np.sinc(0.25)
        else:
            assert radius < 0.18

        # Unit axial compression. Scale a trial leaf force by L.
        # With tooth normals fixed, all resultants are affine in L.
        def trial(L):
            N = nose * L
            finger = np.linalg.solve(cols, -N - fork)
            drive_force = -(fork[2] + N[2]) / gear[2]
            G = drive_force * gear
            R = -(fork + N + G)
            assert abs(R[2]) < 1e-9 and drive_force > 0 and min(finger) > 0
            tests = []
            for zg in overlap:
                for h in upper:
                    # Opposite load R borne entirely at the upper journal.
                    cop = center - zn * N[:2] - zg * G[:2] - h * R[:2]
                    # Alternative with two ideal radial supports. Center
                    # the thrust at the jewel. Solve both tipping moments.
                    low = cop / (lower - h)
                    high = R[:2] - low
                    balance = center - zn * N[:2] - zg * G[:2] - lower * low - h * high
                    assert np.linalg.norm(balance) < 1e-8
                    tests.append([*cop, np.linalg.norm(low), np.linalg.norm(high)])
            tests = np.array(tests)
            miss = tests[:, :2] @ jewel[:, :2].T + jewel[:, 2]
            return miss, [
                min(finger),
                drive_force,
                ratio * drive_force,
                miss.max(),
                *tests[:, 2:].max(0),
            ]

        base, _ = trial(0)
        one, small = trial(1)
        three, large = trial(3)
        np.testing.assert_allclose(three, base + 3 * (one - base), atol=1e-9, rtol=0)
        assert base.max() < 0
        rise = one - base
        # Convex pressure region. Each half-plane inequality is linear
        # in both heights, so the four corners cover the full rectangle.
        cap = min(-base[rise > 0] / rise[rise > 0], default=np.inf)
        # A common violated half-plane rejects every height combination.
        excluded = three.min(axis=0).max()
        return cap, [np.degrees(lead), web_mu, *small, *large, excluded, error]

    for p in read(PROGRAM):
        cap, loads = measure(p)
        results.append(loads)
        caps.append(cap)
    assert len(results) == 63
    rows = np.array(results)
    print("Drive lead (deg) by start and beat")
    print(rows[:, 0].reshape(9, 7))
    print(
        "Lead, web friction, then for each leaf force (1, 3): least collar normal, rim normal, drive torque, upper margin outside shoulder, lower and upper reactions. Final columns: common exclusion at 3 and forward angular error (rad)"
    )
    print(rows.min(0), rows.max(0))
    print(
        "First limiting leaf ratio for upper bearing alone, index, misses at 3",
        min(caps),
        np.argmin(caps),
        sum(rows[:, 11] > 0),
    )
    print(
        "At ratio 3, common exclusion and every corner feasible",
        sum(rows[:, 14] > 0),
        sum(rows[:, 11] <= 0),
    )
    print("Worst forward error (rad)", rows[:, 15].max())
    assert 0.90 < rows[:, 0].min() < 0.92 and 3.30 < rows[:, 0].max() < 3.31
    leads = rows[:, 0].reshape(9, 7)
    assert np.all(np.diff(leads, axis=1) < 0)
    assert np.all(np.ptp(leads, axis=1) > 0.39)
    print("Within-start drop (deg)", np.ptp(leads, axis=1))
    assert rows[:, 1].max() < 0.009
    if model.joined:
        assert -0.04824 < rows[:, 5].max() < -0.04823
        assert 0.31645 < rows[:, 11].max() < 0.31646
        assert 1.32101 < min(caps) < 1.32102 and np.argmin(caps) == 14
    else:
        assert rows[:, 5].max() < -0.065 and rows[:, 11].max() > 0.30
    assert 1 < min(caps) < 3
    assert np.count_nonzero(rows[:, 14] > 0) == 27
    assert np.count_nonzero(rows[:, 11] <= 0) == 36


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
