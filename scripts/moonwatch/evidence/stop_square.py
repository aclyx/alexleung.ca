"""Can the loaded square hold the slider without external axial tension?

Run from the checkout root. Drive the stem by a pure torque. Use ideal
lever and yoke bearings and ideal *radial* support of the stem. No load
from the hand-setting teeth or elastic preload is assumed. This tests
local equilibrium after taking up play, not how pressure develops.
"""

from copy import deepcopy

import numpy as np
import trimesh
from keyless_contact import gap, pieces
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from stop_bend import rays
from stop_feed import arm, normal
from stop_float import body
from stop_lifted import Lifted
from stop_support import inputs, seat, torque, work

X = np.array([1.0, 0.0, 0.0])
MU = 0.45
DRAG = 0.35


def roll(a):
    return Rotation.from_rotvec(X * a).as_matrix()


def rail(m, axis, socket=False):
    # Interior square faces of the sleeve and four outer corners of
    # the stem. Exclude both bevels when selecting straight support.
    x = m.vertices - axis
    if socket:
        x = x[np.linalg.norm(x[:, 1:], axis=1) < 0.33]
    widths = np.max(abs(x[:, 1:]), axis=1)
    limit = widths.min() if socket else widths.max()
    y = x[abs(widths - limit) < 1e-6]
    ends = np.array([y[:, 0].min(), y[:, 0].max()])
    expected = np.array(
        [[u, i * limit, j * limit] for u in ends for i in (-1, 1) for j in (-1, 1)]
    )
    assert np.max(np.min(np.linalg.norm(expected[:, None] - y, axis=2), axis=1)) < 1e-6
    return limit, ends


def reactions(r, n, target, count=128):
    # At two points on each flat, maximize the least pressure in a
    # polygon inscribed in the Coulomb cone. Check the circular cones
    # and all six pinion equations directly using the resulting forces.
    forces = rays(n, count, MU)
    wrench = (
        np.concatenate([forces, np.cross(r[:, None], forces)], axis=2).reshape(-1, 6).T
    )
    pressure = np.repeat(np.eye(len(n)), count, axis=1)
    result = linprog(
        np.r_[np.zeros(wrench.shape[1]), -1],
        A_eq=np.c_[wrench, np.zeros(6)],
        b_eq=target,
        A_ub=np.c_[-pressure, np.ones(len(n))],
        b_ub=np.zeros(len(n)),
    )
    if result.status == 2:
        # Infeasibility of this polygon alone does not exclude a solution
        # on the circular cone. The caller must prove separation.
        return None
    assert result.success
    f = (forces * result.x[:-1].reshape(len(n), count, 1)).sum(1)
    p = (f * n).sum(1)
    assert p.min() > 1e-6
    assert max(np.linalg.norm(f - p[:, None] * n, axis=1) - MU * p) < 1e-8
    total = np.r_[f.sum(0), np.cross(r, f).sum(0)]
    assert np.max(abs(total - target)) < 1e-8
    return p.min()


def exclude(r, n, target):
    # Every reaction does positive work on this twist, but the required
    # wrench does negative work. Search with circumscribed polygons and
    # verify directly on the circular cones. For any fixed force, work
    # varies linearly along a straight corner. Both ends suffice.
    count = 256
    forces = rays(n, count, MU / np.cos(np.pi / count))
    w = np.concatenate([forces, np.cross(r[:, None], forces)], axis=2)
    rows = np.vstack([w.reshape(-1, 6), -target])
    result = linprog(
        np.zeros(6), A_ub=-rows, b_ub=-np.ones(len(rows)), bounds=(None, None)
    )
    assert result.success
    v = result.x / np.linalg.norm(result.x)
    positive = work(r, n, v[:3], v[3:], MU).min()
    negative = v @ target
    print("Separated square, minimum contact work and target work", positive, negative)
    assert positive > 1e-8 and negative < -1e-8


def check():
    scene, models, c, poses = inputs()
    stems = list(pieces(scene, "stem"))
    pinions = list(pieces(scene, "slidingPinion"))
    (square,) = [m for m in stems if m.extents[0] > 2 and m.extents[1] < 0.5]
    (sleeve,) = [
        m for m in pinions if 0.71 < m.extents[1] < 0.73 and m.extents[0] > 0.7
    ]
    shaft = body(square, c["stem"])
    socket = body(sleeve, c["slidingPinion"])
    whole = body(trimesh.util.concatenate(stems), c["stem"])
    half, flats = rail(square, c["stem"])
    width, lands = rail(sleeve, c["slidingPinion"], True)
    # First corner to touch the bore at either sign of drive torque.
    assert half < width < np.sqrt(2) * half
    delta = np.pi / 4 - np.arccos(width / (np.sqrt(2) * half))
    lever = np.sqrt(2 * half**2 - width**2)
    print(
        "Half-widths, backlash each way in degrees, torque arm",
        half,
        width,
        np.degrees(delta),
        lever,
    )
    assert 0.00599 < width - half < 0.00601 and 1.59 < np.degrees(delta) < 1.60

    # Can static friction at the stud alone oppose the square torque?
    # At each rail, the least torque a*N - b*f_t is at least
    # sqrt((a/mu)^2-b^2) * |f_x| by Cauchy, with b the half bore.
    # This survives summation over all four contacts of one sign.
    collars = [m for m in stems if m.extents[1] > 1.2]
    radius = max(
        np.linalg.norm((m.vertices - c["stem"])[:, 1:], axis=1).max() for m in collars
    )
    cost = np.sqrt((lever / MU) ** 2 - width**2)
    print(
        "Minimum square torque and maximum stud resistance per axial force",
        cost,
        MU * radius,
    )
    assert cost > MU * radius
    L, Y = c["settingLever"], c["yoke"]

    exclusions = []
    accepted = []

    def trial(p, sign, index):
        phase = p["axial"]["slidingPinion"]
        assert abs(p["axial"]["stem"] - phase) < 1e-10
        center = np.r_[p["translation"]["stem"], c["stem"][2]]
        for obj in shaft, whole:
            obj.setTranslation(center)
        socket.setRotation(roll(phase))
        socket.setTranslation(
            np.r_[p["translation"]["slidingPinion"], c["slidingPinion"][2]]
        )

        def shift(d):
            for obj in shaft, whole:
                obj.setRotation(roll(phase + sign * d))

        shift(0)
        assert abs(gap(shaft, socket) - (width - half)) < 1e-6
        hit = seat({"stem": shaft, "socket": socket}, "stem", "socket", 0, 0.06, shift)
        assert abs(hit - delta) < 1e-6
        # Hold the original pinion and watch phase. Rotate the stem to
        # numerical clearance at the active bank and reseat its lower stud.
        shift(hit - 1e-6)
        q = deepcopy(p)
        q["axial"]["stem"] = phase + sign * (hit - 1e-6)
        case = Lifted(models, c, q)
        _, r, n = case.seat()
        b = case.bodies
        assert 0 < gap(b["slider"], whole) < 1e-6
        assert min(gap(whole, b[k]) for k in ("windingPinion", "balanceStop")) > 0
        stud, ns = normal(b, "stud", "inner", -1e-7)
        follower, nf = normal(b, "follower", "flank", 1e-7)
        toe, nt = normal(b, "setting", "toe", 2e-7)
        np.testing.assert_allclose([ns, nt], [-X, X], atol=1e-7)

        def tangent(radial, axis):
            v = np.cross(sign * X, radial)
            v -= axis * (v @ axis)
            return v / np.linalg.norm(v)

        # Horn and stud feel friction with the rotating part. The toe
        # exerts friction against the pinion's surface motion.
        h = r[2] + case.center - case.slider
        drag = DRAG * tangent(h, n[2])
        torque(r, n, case.axis - case.center, MU, drag=drag, strict=True)
        H = n[2] + drag
        toe_force = nt - DRAG * tangent(toe - case.slider, nt)
        stud_force = ns + DRAG * tangent(stud - center, ns)
        A = arm(follower, nf, Y)
        C = arm(follower, -nf, L)
        E = arm(toe, toe_force, Y)
        S = -arm(stud, stud_force, L)
        assert min(A, C, E, S) > 0
        # Build the four straight contact lines in the pinion frame.
        edges = flats + center[0] - case.slider[0]
        assert edges[0] < lands[0] < lands[1] < edges[1]
        rot = Rotation.from_rotvec(
            np.outer(phase + np.arange(4) * np.pi / 2, X)
        ).as_matrix()
        corner = roll(sign * delta) @ np.array([0, half, sign * half])
        np.testing.assert_allclose(corner, [0, lever, sign * width], atol=1e-8)
        points = np.tile(rot @ corner, (2, 1))
        points[:, 0] = np.repeat(lands + [0.002, -0.002], 4)
        ends = points.copy()
        ends[:, 0] = np.repeat(lands, 4)
        normals = np.tile(rot @ np.array([0.0, 0.0, sign]), (2, 1))
        rows = []
        # Zero and unit added opposing yoke torque per unit horn force.
        # This variation tests sensitivity, without assuming a spring rate.
        for m in (0, 1):
            # T toe normal, P stud normal, F follower normal. A freely
            # translating stem requires square thrust P toward +X on
            # the pinion and -X on the stem.
            T = (H[0] - m * C / (A * S)) / (
                toe_force[0] + E * C / (A * S) * (-stud_force[0])
            )
            F = (E * T + m) / A
            P = C * F / S
            assert min(T, F, P) > 0
            residual = H - toe_force * T
            assert abs(residual[0] + P * stud_force[0]) < 1e-8
            assert abs(A * F - E * T - m) < 1e-8 and abs(F * C - P * S) < 1e-8
            moment = np.cross(h, H) - np.cross(toe - case.slider, toe_force * T)
            target = np.r_[residual, moment]
            pressure = reactions(points, normals, target)
            if pressure is None:
                exclude(points, normals, target)
                exclusions.append((sign, index, m))
                # A distinct sensitivity check after proving exclusion
                # at the original stations. Bracket the greatest equal
                # inset admitting any distribution on all four rails.
                outer = ends.copy()
                inner = ends.copy()
                outer[:, 0] += np.repeat([0.0017, -0.0017], 4)
                inner[:, 0] += np.repeat([0.0018, -0.0018], 4)
                limit = reactions(outer, normals, target, count=256)
                assert limit is not None
                print("0.0017 inset, least pressure", limit)
                print("0.0018 inset")
                exclude(inner, normals, target)
            else:
                accepted.append(pressure)
            # A separate check of all four complete exported straight
            # lands. This cannot substitute for the inset test above.
            full = reactions(ends, normals, target)
            assert full is not None
            applied = sign * (moment + np.cross(stud - center, stud_force * P))[0]
            assert applied > 0
            rows.append([P, T, F, sign * moment[0], applied, full])
        return rows

    assert len(poses) == 16
    print("Stud, toe, follower, square torque, applied torque, least end load")
    for sign in (-1, 1):
        z = np.array([trial(p, sign, i) for i, p in enumerate(poses)])
        print(sign, "min", z.min(0), "max", z.max(0))
    print("0.002 inset, seated trials, least load", len(accepted), min(accepted))
    print("0.002 inset, excluded (sign, roll index, yoke torque)", exclusions)
    assert len(accepted) == 63 and exclusions == [(1, 12, 1)]


if __name__ == "__main__":
    check()
