"""Can a single staff corner reseat the withdrawn minute 16 pickup?

Use the graded pressure, stationary fork and shear-free backing. Grant
positive staff rotation from the stopped reading to zero. The last
transfer tooth clears this whole range in pickup_depart.py.
"""

from math import degrees

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from gears import rotation
from pickup_chain import read
from pickup_drive import stop, wrench
from pickup_escape import check as escape
from pickup_escape import hull
from pickup_fork import axial_face
from pickup_lap import load_at
from pickup_retract import PROGRAM, turn
from pickup_seat import bore
from pickup_yaw import pressure
from runner_load import Pressure
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, root
from scipy.spatial import ConvexHull


def tipping(scene, m, staff, a, lead, c, F):
    # Is upper-jewel support alone enough at first contact? Close
    # the axial gaps as in runner_load and runner_thrust. Include the
    # applied torque AND the lateral force at the actual hammer edge.
    (hub,) = solids(scene, "heart", "steel")
    (plate,) = solids(scene, "heart", "brushed")
    (back,) = solids(scene, "runner", "silver")
    web = max(solids(scene, "runner", "brass"), key=lambda p: p.extents[0])
    foot = max(solids(scene, "hammerFeet", "brushed"), key=lambda p: p.bounds[1, 0])
    jewel = (
        staff.bounds[1, 2]
        - hub.bounds[0, 2]
        + web.bounds[1, 2]
        - back.bounds[0, 2]
        + m.h
    )
    shoulder = np.array(axial_face(staff, 1).exterior.coords) @ turn(lead).T @ m.frame
    planes = ConvexHull(shoulder).equations

    pivot = np.r_[axis(scene, "hammerFeet"), 0]
    hammer = body(foot)
    heart = body(plate)
    heart.setRotation(rotation(a + lead, False))

    def gap(t):
        R = rotation(t, False)
        hammer.setRotation(R)
        hammer.setTranslation(pivot - R @ pivot)
        return distance(heart, hammer)

    t = brentq(lambda t: gap(t) - 0.95e-7, np.radians(-13.93), 0, xtol=1e-14)
    gap(t)
    x, n, _ = load_at(heart, hammer)
    arm = wrench(x, n)[2]
    assert 0.50 < arm < 0.52 and F[2] < 0
    hammer_force = n @ turn(a) @ m.frame * (-F[2] / arm)
    # Fork plane is height zero. Let z be the height of a single
    # lateral resultant opposite the sum of both applied forces.
    # For hammer height H the required jewel center is
    # c + z F + (z-H) hammer_force. Test the whole contact height.
    assert (
        foot.bounds[0, 2] < plate.bounds[0, 2] + 0.04
        and plate.bounds[1, 2] + 0.04 < foot.bounds[1, 2]
    )
    heights = plate.bounds[:, 2] - staff.bounds[1, 2] + jewel
    normal = planes[:, :2]
    slope = normal @ (F[:2] + hammer_force)
    bounds = []
    miss = []
    assert np.min(abs(slope)) > 1e-8
    for H in np.linspace(*heights, 3):
        base = normal @ (c - H * hammer_force) + planes[:, 2]
        limits = -base / slope
        low = limits[slope < 0].max()
        high = limits[slope > 0].min()
        assert low < high
        bounds.append([low, high])
        miss.append(base + jewel * slope)
    print(
        "Hammer arm, bottom/middle/top support height intervals, worst jewel violation",
        arm,
        np.array(bounds),
        np.max(miss),
    )
    return np.array(bounds), np.array(miss)


def check(scene):
    m = Pressure(scene)
    rows = read(PROGRAM)[0]
    held, last = rows[0]["rotation"], rows[-1]["rotation"]
    alpha, s0, h0 = escape(scene, m, -1, held, last, graded_only=True)
    a0 = held["heart"] + alpha
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (ring,) = solids(scene, "finger", "silver")
    points = hull(staff, m.frame)
    lead = stop(ring, points, m.frame, 1)
    planes = bore(ring)
    normals = planes[:, :2] @ m.frame
    wall = -planes[normals[:, 1] < -0.99999, 2].item()

    # l is staff angle minus collar angle. The fork can hold a stopped
    # collar with zero shear until a staff corner reaches the lower flat.
    def corner(l):
        q = points @ turn(l).T
        p = q[q[:, 1].argmin()]
        return p, p[1] + wall

    def slack(l, s, h):
        q = points @ turn(l).T
        return -((q - [s, h]) @ normals.T + planes[:, 2])

    first = brentq(lambda l: corner(l)[1] - h0, 0, lead, xtol=1e-14)
    assert (
        0 < first < lead
        and min(slack(l, s0, h0).min() for l in np.linspace(-alpha, first, 257))
        > -1e-12
    )
    assert np.linalg.norm(m.field(a0, s0, h0)[0]) < m.support

    def branch(l, z, controls=False):
        a, s = z
        p, h = corner(l)
        gaps = slack(l, s, h)
        assert gaps.min() > -1e-12
        assert abs(gaps[:, normals[:, 1] > 0.99999].min() - 2 * h) < 1e-12
        drag = pressure(m, a, turn(a) @ m.frame, [s, h], 0, 0)

        # Normalize the collar angular speed to one. At the staff
        # contact dh = p.x dl, so j=-dh/da gives dl/da=-j/p.x.
        # Tangential slip has the sign of v+p.y dl/da.
        def balance(k, guess):
            def residual(u):
                v, j = u
                fx, fy, moment = drag(v, j)
                slip = v - p[1] * j / p[0]
                return (
                    fx + k * fy if k is not None else slip,
                    moment - p[0] * fy + p[1] * fx,
                )

            sol = root(residual, guess, tol=1e-10)
            assert sol.success and np.linalg.norm(sol.fun) < 1e-10
            v, j = sol.x
            F = drag(v, j)
            assert F[1] > 0
            return v, j, F, v - p[1] * j / p[0]

        if controls:
            # On the opposite kinetic ray the slip has the wrong sign.
            # Solving for zero slip instead needs excessive static shear.
            other = balance(-0.04, [0.03, 0.64])[3]
            stuck = balance(None, [0.46, 0.32])[2]
            print(
                "Opposite-ray slip and sticking friction", other, -stuck[0] / stuck[1]
            )
            assert other < 0 and abs(stuck[0] / stuck[1]) > 1

        v, j, F, slip = balance(0.04, [0.07, 0.62])
        rate = -j / p[0]
        force = F[1] * wrench(p, [0.04, -1])
        assert rate > 0 and slip < 0 and np.linalg.norm(F + force) < 1e-10
        # Input torque times staff speed supplies dissipation at both
        # contacts. Cross-check the line integral by area quadrature.
        power = force[2] * (1 + rate)
        loss = -F @ [v, -j, 1] - force[0] * slip
        assert power > 0 and abs(power - loss) < 1e-10
        c, field = m.field(a, s, h)
        assert np.linalg.norm(c - drag.center) < 1e-12
        mismatch = np.linalg.norm(0.2 * field(v, j) - F)
        assert mismatch < 1e-7, mismatch
        if controls:
            print(
                "One flat, normal, slip, staff rate, power, quadrature error",
                F[1],
                slip,
                1 + rate,
                power,
                mismatch,
            )
            return tipping(scene, m, staff, a, l, c, F)
        return np.array([1, v]) / rate

    def trial(n):
        m.order(n)
        m.quad(2 * n)
        before, miss = branch(first, [a0, s0], True)
        # One fixed shoulder plane excludes upper-jewel-only lateral
        # support across the entire hammer interval by linearity.
        if m.joined:
            assert 0.07559 < miss.min(0).max() < 0.07560
        else:
            assert miss.min(0).max() > 0.078

        path = solve_ivp(
            branch,
            (first, lead),
            [a0, s0],
            rtol=1e-10,
            atol=1e-12,
            max_step=(lead - first) * 4 / n,
        )
        assert path.success
        a, s = path.y[:, -1]
        assert np.count_nonzero(slack(lead, s, 0) < 1e-11) == 2
        assert s > s0 and a > a0
        print(
            "Staff turns to first and both contacts (deg), slide",
            degrees(first + alpha),
            degrees(a + lead - held["heart"]),
            s,
        )

        # At closure the sliding direction at the lower flat reverses.
        # Check both loaded faces and continue the ordinary forward branch.
        v = m.solve(a, s, 0.04, 0)
        c, field = m.field(a, s)
        F = 0.20 * field(v)
        after, miss = tipping(scene, m, staff, a, lead, c, F)
        # Test a common effective reaction height at these two states.
        # Only for a hammer load centered through the plate thickness.
        common = min(before[1, 1], after[1, 1]) - max(before[1, 0], after[1, 0])
        print("Overlap at centered hammer force", common)
        assert miss.max() < 0
        if m.joined:
            assert 0.02292 < common < 0.02293
        else:
            assert 0.002 < common < 0.003

        A = m.reaction(0.04)
        N = np.linalg.solve(A[1:], -F[1:])
        assert v > 0 and min(N) > 0.25 and np.linalg.norm(A @ N + F) < 1e-10
        post = solve_ivp(
            lambda t, u: [m.solve(t, u[0], 0.04, 0)],
            (a, -lead),
            [s],
            rtol=1e-9,
            atol=1e-11,
        )
        assert post.success and np.diff(post.y[0]).min() > 0
        final = post.y[0, -1]
        print("Post-closure speed, flat loads, slide at zero", v, N, final)
        if m.joined:
            assert -0.00544 < final < -0.00543
        else:
            assert -0.0057 < final < -0.0056
        return final

    coarse = trial(8)
    fine = trial(12)
    assert abs(coarse - fine) < 1e-9
    return fine


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
