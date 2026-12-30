"""Resolve the reset cusp on the exported nose and crest polygons.

Use the stationary sweep, alternate counter entry and granted axial
compression of pickup_retract. No forces are added to the simulation.
"""

from math import asin, degrees, pi, radians, sqrt

import numpy as np
import trimesh
from backing_support import backing_loads
from chrono_bridge import MODEL, solids
from chrono_states import Surface
from pickup_chain import read
from pickup_drive import drive_faces, stop, wrench
from pickup_retract import PROGRAM, turn
from pickup_seat import bore
from pickup_yaw import pressure
from recorder_faces import section
from runner_load import Pressure
from scipy.optimize import brentq, root
from scipy.spatial import ConvexHull
from shapely import Polygon


def hull(mesh, frame):
    xy = mesh.vertices[:, :2] @ frame
    return xy[ConvexHull(xy).vertices]


def check(scene, m, side, held, last, *, graded_only=False):
    # Mirror the slot into the positive direction of transfer travel.
    (ring,) = solids(scene, "finger", "silver")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (gear,) = solids(scene, "transfer", "brass")
    (bar,) = solids(scene, "finger", "chrome")
    mirror = np.diag([1, side])
    frame = m.frame @ mirror
    points = hull(staff, frame)
    lag = stop(ring, points, frame, 1)
    planes = bore(ring)
    normals = planes[:, :2] @ frame
    wall = -planes[normals[:, 1] > 0.99999, 2].item()
    faces = drive_faces(scene, frame)
    rays = np.array([wrench(p, n + [0.04, 0]) for p, n in zip(*faces, strict=True)]).T
    angle = held["heart"] - side * lag
    axes = turn(angle) @ frame
    origin = held["transfer"] - radians(6)
    center = Surface(scene, "transfer", "brass", 20).center[:2]
    C = center @ axes
    ends = normals[:, 0] < -1e-6
    limit = points @ turn(lag).T @ normals.T + planes[:, 2]
    end = min(m.end, (limit[:, ends] / normals[ends, 0]).min())
    assert 0 <= m.end - end < 1e-8
    # The full nose projection is present in the common section. The
    # transfer is extruded with straight walls across that section.
    z = ring.bounds[:, 2].mean()
    disk, _ = section(bar, [0, 0], z)
    teeth, _ = section(gear, center, z)
    nose = hull(bar, frame)
    assert abs(disk.area - Polygon(nose).area) < 1e-12
    assert len(np.unique(gear.vertices[:, 2])) == 2
    rim = np.array(teeth.exterior.coords) @ turn(origin).T @ axes
    # The two lateral extremes delimit the convex leading edge.
    edge = [nose[:, 1].argmax(), nose[:, 1].argmin()]
    b = nose[nose[:, 0] >= nose[edge, 0].min()]
    b = b[np.argsort(b[:, 1])]
    # Transfer angles of the tips' crossings of the negative local
    # x axis. Retain each newly largest radius, even Float32 differences.
    all_points = np.unique(gear.vertices[:, :2], axis=0) - center
    initial = all_points @ turn(origin).T @ axes
    radii = np.linalg.norm(all_points, axis=1)
    tips = np.flatnonzero(radii > radii.max() - 1e-5)
    crossing = (pi - np.arctan2(*initial.T[::-1])) % (2 * pi)
    tips = tips[np.argsort(crossing[tips])]
    arc = side * (last["transfer"] - origin)
    assert max(abs(row["heart"] - radians(-5)) for row in (held, last)) < 1e-9
    assert 0 < arc < 2 * pi
    tips = tips[crossing[tips] < arc]
    records = tips[np.r_[True, np.diff(np.maximum.accumulate(radii[tips])) > 1e-14]]
    first = initial[records[0]]
    assert abs(radii[records[-1]] - radii.max()) < 1e-14
    print("Stationary transfer arc from origin (deg)", degrees(arc))
    inside = initial[radii < radii.max() - 1e-5]
    flank = inside[np.linalg.norm(inside - first, axis=1).argmin()] - first
    print(
        "Side, record tip angles and radii",
        side,
        np.column_stack([np.degrees(crossing[records]), radii[records]]),
    )

    def bracket(t, yaw, h, s, eps):
        # Independent signed test on actual sections, no distance probe.
        gear_shape = Polygon((rim @ turn(t).T + C) @ turn(yaw))
        assert gear_shape.disjoint(Polygon(nose + [s - eps, h]))
        assert gear_shape.intersects(Polygon(nose + [s + eps, h]))

    def approach(t):
        # Leading flank against nose vertex, until the crest arrives.
        dx, dy = flank @ turn(t).T
        k = dx / dy
        q = C + first @ turn(t).T
        i = (b[:, 1] * k - b[:, 0]).argmin()
        s = q[0] + k * (b[i, 1] - q[1]) - b[i, 0]
        n = np.array([-1, k]) / np.hypot(1, k)
        return s, i, q[1] - b[i, 1], wrench(b[i] + [s, 0], n)

    entry = brentq(lambda t: approach(t)[0] - end, radians(5), radians(6), xtol=1e-14)
    change = brentq(lambda t: approach(t)[2], entry, radians(6.5), xtol=1e-14)
    i0 = approach(change)[1]
    print("Entry and first crest contact from origin", np.degrees([entry, change]))

    def both(s, load, back):
        cp = m.field(angle, s)[0] @ mirror
        assert min(backing_loads(cp + [m.h / 2 * (0.2 - back), 0], m.support)) > 0
        return np.linalg.solve(
            np.column_stack([rays, load]), -wrench(cp, [0.2 + back, 0])
        )

    def trial(back, steps, eps):
        # Check the rotating pressure integral against the independent
        # area quadrature in runner_load.py, including the reflection.
        field = pressure(m, angle, axes, [end, 0], 0, 0)
        cp, force = m.field(angle, end)
        assert np.linalg.norm(field.center - cp @ mirror) < 1e-12
        assert (
            np.linalg.norm(field(-0.1) - 0.2 * force(-0.1 * side) * [side, 1, 1]) < 1e-9
        )
        ratios = []
        for t in np.linspace(entry, change, 17):
            s, i, height, load = approach(t)
            assert -1e-10 < height < -float((flank @ turn(t).T)[1])
            bracket(t, 0, 0, s, eps)
            N, M, Q = both(s, load, back)
            assert min(N, M, Q) > 0 and wrench(b[i] + [s, 0] - C, -load[:2])[2] < 0
            ratios.append(Q)
        # On the single bearing the uniform-pressure minute 16 trial
        # unloads the first corner a facet earlier. Its slide per unit
        # yaw is larger at that facet.
        early = m.joined and side < 0 and m.strength == 0
        fast = []
        state = np.zeros(2)
        active = 2
        switches = []

        # Use y, the crest height relative to the bar, as the
        # independent coordinate. No timestep can skip a facet.
        def position(y, state, tip):
            r = radii[tip]
            delta, h = state
            c = C @ turn(delta)
            dy = y + h - c[1]
            q = np.array([c[0] - sqrt(r * r - dy * dy), y + h])
            t = crossing[tip] + delta - asin(dy / r)
            return q, c, t

        def slope(i):
            dx, dy = b[i] - b[i - 1]
            return dx / dy

        def motion(y, state, tip, i, active):
            k = slope(i)
            delta, h = state
            q, c, t = position(y, state, tip)
            s = q[0] - b[i, 0] - k * (y - b[i, 1])
            bracket(t, delta, h, s, eps)
            n = np.array([-1, k]) / np.hypot(1, k)
            load = wrench(q, n)
            arm = wrench(q - c, -n)[2]
            assert arm < 0 and -end < s <= end
            corners = points @ turn(lag - delta).T
            p = corners[corners[:, 1].argmax()]
            slack = -np.max((corners - [s, h]) @ normals.T + planes[:, 2])
            assert slack > -1e-10
            if active == 2:
                N, M, Q = both(s, load, back)
                if min(N, M, Q) > 0:
                    ratios.append(Q)
                    return 2, np.zeros(2)
                assert N < 0 and Q > 0
            a = angle + side * delta
            drag = pressure(m, a, turn(a) @ frame, [s, h], p[0], back)
            if active:
                assert abs(h - (p[1] - wall)) < 1e-10
                ray = wrench(p, [0.04, 1])

                def one(v, full=False):
                    F = drag(v)
                    N, Q = np.linalg.solve(np.column_stack((ray, load))[:2], -F[:2])
                    return (N, Q) if full else (F + N * ray + Q * load)[2]

                if early and one(-12) * one(0) > 0:
                    # Keep the same moment tolerance and verify this
                    # higher slip rate independently by area quadrature.
                    v = brentq(one, -24, -12)
                    fast.append(v)
                    assert v < p[1] and abs(one(v)) < 1e-10
                    assert min(one(v, True)) > 0
                    plain = pressure(m, a, turn(a) @ frame, [s, h], p[0], 0)
                    _, area = m.field(a, s, h * side)
                    expected = 0.2 * area(v * side, p[0]) * [side, 1, 1]
                    assert np.linalg.norm(plain(v) - expected) < 1e-9
                else:
                    v = brentq(one, -12, 0)
                N, Q = one(v, True)
                j = p[0]
            if not active or N < 0:

                def residual(u):
                    F = drag(*u)
                    return (F - load * F[0] / load[0])[1:]

                sol = root(residual, [-1, 0.1], tol=1e-10)
                assert sol.success and np.linalg.norm(sol.fun) < 1e-10
                v, j = sol.x
                Q = -drag(v, j)[0] / load[0]
                assert -p[0] < j < p[0]
                mode = 0
            else:
                mode = 1
            # Slide and transverse speeds per radian of yaw are v
            # and -j. Recover dt/ddelta from equal normal velocities.
            rate = -(load[2] - j * load[1] + load[0] * v) / arm
            assert v < 0 and rate > 0 and Q > 0
            ratios.append(Q)
            return mode, np.array([1, -j]) / ((q[0] - c[0]) * rate + j - q[0])

        for tip in records:
            r = radii[tip]

            if tip == records[0]:
                i = i0
                y = b[i, 1]
            else:
                # A larger crest reaches the stationary nose on the
                # final facet just before the previous tangent vertex.
                y = brentq(
                    lambda y, tip=tip, state=state, i=i, s=s: (
                        position(y, state, tip)[0][0]
                        - b[i, 0]
                        - slope(i) * (y - b[i, 1])
                        - s
                    ),
                    b[i - 1, 1],
                    b[i, 1],
                    xtol=1e-14,
                )
            while True:
                mode, _ = motion(y, state, tip, i, active)
                if mode != active:
                    switches.append((mode, y))
                    active = mode
                # Fourth-order steps within each moving facet only.
                dy = (b[i - 1, 1] - y) / steps
                for _ in range(steps if active < 2 else 0):

                    def f(u, z, tip=tip, i=i, active=active):
                        mode, d = motion(u, z, tip, i, active)
                        assert mode == active
                        return d

                    k1 = f(y, state)
                    k2 = f(y + dy / 2, state + k1 * dy / 2)
                    k3 = f(y + dy / 2, state + k2 * dy / 2)
                    k4 = f(y + dy, state + k3 * dy)
                    state += dy * (k1 + 2 * k2 + 2 * k3 + k4) / 6
                    y += dy
                y = b[i - 1, 1]
                assert motion(y, state, tip, i, active)[0] == active
                q, c, t = position(y, state, tip)
                s = q[0] - b[i - 1, 0]
                if wrench(q - c, [1, -slope(i - 1)])[2] > 0:
                    break
                i -= 1

            assert 0 < t < arc
            # Radial normal is inside the cone of the two incident
            # nose facets. The entire nose is outside this swept disk.
            shifted = nose + [s, state[1]]
            assert np.min((shifted - q) @ (q - c)) > -1e-13
            assert abs(np.linalg.norm(q - c) - r) < 1e-14
            assert abs(np.linalg.norm(shifted - c, axis=1).min() - r) < 1e-13
            bracket(t, *state, s, eps)
            if tip == records[0]:
                print(
                    "Releases, first tangent from entry, deficit",
                    switches,
                    degrees(t - entry),
                    radii.max() - r,
                )
        print(
            "Pressure, back, steps, eps, yaw, side, slide, Q entry/min/max",
            m.strength,
            back,
            steps,
            eps,
            degrees(state[0]),
            state[1],
            s,
            ratios[0],
            min(ratios),
            max(ratios),
        )
        assert [n for n, y in switches] == ([1, 0] if side < 0 else [])
        assert -0.0187 < s < -0.01865
        if early:
            np.testing.assert_allclose(
                [y for _, y in switches], [0.006702838, 0.003836623], atol=1e-9, rtol=0
            )
            print("Initial slide per radian of yaw", min(fast), max(fast))
            if back:
                assert -19.65 < min(fast) < -19.64 and 0.1807 < min(ratios) < 0.1808
            else:
                assert -20.40 < min(fast) < -20.39 and 0.1653 < min(ratios) < 0.1654
        else:
            assert not fast and min(ratios) > 0.17
        # Unreflect to express the final displacement in the forward
        # slot basis. Hold the collar in space and find the first bank a
        # positively rotating staff could reach (a geometry test only).
        delta, h = state
        a = angle + side * delta
        alpha = side * (delta - lag)
        shift = np.array([s, side * h])
        world = turn(a) @ m.frame @ shift

        def staff_slack(theta):
            v = points @ mirror @ turn(theta - alpha).T
            return -((v - shift) @ (planes[:, :2] @ m.frame).T + planes[:, 2])

        takeup = brentq(lambda u: staff_slack(u).min(), -1e-5, 0.005, xtol=1e-14)
        _, walls = np.where(staff_slack(takeup) < 1e-10)
        bank = (planes[walls, :2] @ m.frame)[:, 1]
        if side < 0:
            assert len(bank) == 1 and bank[0] < -0.999
            if early:
                expected = 0.164748 if back else 0.165883
                assert abs(degrees(takeup) - expected) < 1e-6
            else:
                assert 0.17 < degrees(takeup) < 0.19
        else:
            assert len(bank) == 2 and abs(takeup) < 1e-11
        print(
            "Last tangent from entry (deg), s h alpha(rad) world x y takeup(deg)",
            degrees(t - entry),
            *shift,
            alpha,
            *world,
            degrees(takeup),
        )
        return np.r_[state, s]

    # Hand the actual last pose to the minute 16 forward takeup test.
    if graded_only:
        m.strength = 1
        delta, h, s = trial(0, 2, 1e-11)
        return side * (delta - lag), s, side * h

    for m.strength in [0, 1]:
        for back in [0, 0.02]:
            coarse = trial(back, 1, 1e-7)
            fine = trial(back, 2, 1e-11)
            print("Refinement", fine - coarse)
            assert np.max(np.abs(fine - coarse)) < 1e-11


if __name__ == "__main__":
    scene = trimesh.load_scene(MODEL, process=False)
    model = Pressure(scene)
    for side, data in zip([-1, 1], read(PROGRAM), strict=True):
        check(scene, model, side, data[0]["rotation"], data[-1]["rotation"])
