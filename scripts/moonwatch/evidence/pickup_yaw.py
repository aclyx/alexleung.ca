"""At the minute 16 reset, can one surviving corner guide a yaw motion?

Local, quasistatic continuation from the first lost normal in
pickup_retract.py. Grant compression, hold sweep and backing stationary,
use distributed kinetic friction, then release the second corner.
"""

from itertools import product
from math import degrees, radians

import numpy as np
import trimesh
from backing_support import backing_loads
from chrono_bridge import MODEL, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import read
from pickup_drive import stop, wrench
from pickup_lap import load_at
from pickup_retract import PROGRAM, turn
from pickup_seat import bore
from pickup_sliding import Trial
from recorder_faces import section
from scipy.optimize import brentq, root
from scipy.spatial import ConvexHull
from shapely import MultiPoint, Point, get_parts
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient


def pressure(model, angle, axes, shift, pivot, back=0.02):
    # Reflect into the local clockwise frame. Normalize clockwise yaw
    # speed to one. Stationary corner contact supplies dh/dyaw = -p.x,
    # so a point (x,y) slips at (v-y, x-p.x), v=ds/dyaw.
    nodes, w = model.nodes, model.weights
    ring = affine_transform(model.ring, (*turn(angle).ravel(), *(axes @ shift)))
    patch = affine_transform(model.foot.intersection(ring), (*axes.T.ravel(), 0, 0))
    paths = [np.asarray(orient(o).exterior.coords) for o in get_parts(patch)]
    step = np.concatenate([np.diff(o, axis=0) for o in paths])
    start = np.concatenate([o[:-1] for o in paths])
    points = start[:, None, :] + (nodes + 1)[None, :, None] * step[:, None, :] / 2
    # Affine pressure 1 + g.x in the local slot frame. Integrate its
    # mass and first moment using signed triangles from the origin.
    g = np.zeros(2)
    if getattr(model, "strength", 0):
        g = -model.strength * (axes.T @ model.axis) / model.length
    linear = points @ g
    assert 1 + (start @ g).min() >= 0
    cross = start[:, 0] * step[:, 1] - start[:, 1] * step[:, 0]
    mass = cross @ ((0.5 + linear / 3) @ w) / 2
    cp = np.einsum("ij,ijk,i,j->k", 1 / 3 + linear / 4, points, cross, w) / (2 * mass)
    # Two opposing annular sectors from backing_support.py, with
    # uniform pressure in each sector. Integrate shear in polar coordinates.
    r = 0.48 + 0.1 * nodes
    psi = np.pi / 4 * nodes
    base = np.column_stack(
        [np.outer(r, np.cos(psi)).ravel(), np.outer(r, np.sin(psi)).ravel()]
    )
    weights = np.outer(r * w, w).ravel()
    weights /= weights.sum()
    assert abs((base.T @ weights)[0] - model.support) < 1e-10

    def field(v, horizontal=pivot):
        c = np.array([horizontal, v])
        # Green's theorem as in pickup_sliding.py, now with a moving
        # centre of rotation in both coordinates.
        # With r=|x-c|, pressure P=1+g.x and J a quarter turn,
        # integrate -P J grad(r) by parts. The extra term is
        # Jg integral(r). Split the moment integral of -r P into
        # homogeneous parts about c, of degrees one and two.
        rho = np.linalg.norm(points - c, axis=2) * w / (2 * mass)
        lever = cross - c[0] * step[:, 1] + c[1] * step[:, 0]
        radial = (rho.sum(1) @ lever) / 3
        f = -(rho * (1 + linear)).sum(1) @ step + np.array([-g[1], g[0]]) * radial
        moment = -(1 + g @ c) * radial - (rho * (linear - g @ c)).sum(1) @ lever / 4
        fork = 0.20 * (wrench(c, f) + [0, 0, moment])
        # Recover the pressure center that balances both lean moments.
        if not back:
            assert min(backing_loads(cp + model.h / 2 * fork[:2], model.support)) > 0
            return fork
        rear = cp
        for _ in range(12):
            x, y = rear / np.linalg.norm(rear)
            a = base @ np.array([[x, y], [-y, x]])
            a = np.vstack([a, -a])
            plus, minus = backing_loads(rear, model.support)
            x, y = (a - c).T
            shear = (
                back
                * np.column_stack([y, -x])
                * (np.r_[plus * weights, minus * weights] / np.hypot(x, y))[:, None]
            )
            total = shear.sum(0)
            torque = np.sum(a[:, 0] * shear[:, 1] - a[:, 1] * shear[:, 0])
            target = cp + model.h / 2 * (fork[:2] - total)
            if np.linalg.norm(target - rear) < 1e-11:
                return fork + np.r_[total, torque]
            rear = target
        raise AssertionError("backing equilibrium")

    field.center = cp
    return field


def check(scene):
    m = Trial(scene)
    frame = m.frame @ np.diag([1.0, -1.0])
    (bar,) = solids(scene, "finger", "chrome")
    (ring,) = solids(scene, "finger", "silver")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    points = staff.vertices[:, :2] @ frame
    points = points[ConvexHull(points).vertices]
    lash = stop(ring, points, frame, 1)
    held = read(PROGRAM)[0][0]["rotation"]
    base = held["heart"] + lash
    planes = bore(ring)
    normals = planes[:, :2] @ frame
    upper = -planes[normals[:, 1] > 0.99999, 2].item()
    nose = body(bar)
    wheel = Surface(scene, "transfer", "brass", 20)
    wheel.mesh.setTranslation(wheel.center)
    center = wheel.center[:2]

    def geometry(delta):
        angle = base - delta
        corners = points @ turn(lash - delta).T
        joint = corners[np.argmax(corners[:, 1])]
        return angle, turn(angle) @ frame, joint, joint[1] - upper, corners

    def gap(t, angle, axes, s, h):
        nose.setRotation(rotation(angle, False))
        nose.setTranslation(np.r_[axes @ [s, h], 0])
        wheel.mesh.setRotation(rotation(t, False))
        return distance(nose, wheel.mesh)

    axes = turn(base) @ frame
    entry = brentq(
        lambda t: gap(t, base, axes, m.end, 0) - 0.95e-7,
        held["transfer"] - radians(12),
        held["transfer"] - radians(11),
        xtol=1e-13,
    )

    def released(delta, travel, step):
        # Remove the last normal. Side shift is now a second unknown.
        # The clockwise instantaneous centre is (-dh/dyaw,ds/dyaw).
        h = geometry(delta)[3]
        speeds = [-1.0, 0.14]
        swept = MultiPoint(bar.vertices[:, :2]).convex_hull
        for i in range(70):
            a, R, p, _wall, corners = geometry(delta)
            d = travel + i * step
            t = entry - radians(d)
            s = brentq(
                lambda s, t=t, a=a, R=R, h=h: gap(t, a, R, s, h) - 0.95e-7,
                -m.end,
                m.end,
                xtol=1e-13,
            )
            gap(t, a, R, s, h)
            slack = -np.max((corners - [s, h]) @ normals.T + planes[:, 2])
            assert slack > 0 if i else abs(slack) < 1e-10
            x, n, y = load_at(nose, wheel.mesh)
            load = wrench(x @ R, n @ R)
            arm = wrench((y - center) @ R, -n @ R)[2]
            field = pressure(m, a, R, [s, h], p[0])

            def residual(u, field=field, load=load):
                drag = field(*u)
                return (drag - load * drag[0] / load[0])[1:]

            result = root(residual, speeds)
            assert result.success and np.linalg.norm(result.fun) < 1e-9
            speeds = result.x
            v, j = speeds
            force = -field(*speeds)[0] / load[0]
            assert force > 0 and v < 0 and p[0] > j
            if i == 0:
                print("Opening per radian, tooth force", p[0] - j, force)
            rate = -(load[2] - j * load[1] + load[0] * v) / arm
            if rate < 0:
                # Stop on reversal of transfer torque, without advancing
                # past that sample. The gap includes the 95e-9 probe.
                point = Point(center @ turn(a) - frame @ [s, h])
                margin = swept.distance(point) - wheel.radius
                print(
                    "Sign change, travel interval, yaw, slide, staff clearance, envelope margin",
                    d - step,
                    d,
                    degrees(delta),
                    s,
                    slack,
                    margin,
                )
                assert arm > 0 and 2 < d < 2.02 and abs(margin) < 2e-6
                return
            inc = radians(step) / rate
            delta += inc
            h -= j * inc
        raise AssertionError("no release")

    def follow(delta, travel, mu):
        a, R, p, h, corners = geometry(delta)
        t = entry - radians(travel)
        s = brentq(lambda s: gap(t, a, R, s, h) - 0.95e-7, -m.end, m.end, xtol=1e-13)
        assert np.max((corners - [s, h]) @ normals.T + planes[:, 2]) < 1e-10
        gap(t, a, R, s, h)
        x, n, y = load_at(nose, wheel.mesh)
        load = wrench(x @ R, n @ R)
        arm = wrench((y - center) @ R, -n @ R)[2]
        slope = load[2] - p[0] * load[1]
        assert arm < 0 and slope < 0 and p[0] > 0.18
        ray = wrench(p, [mu, 1])
        field = pressure(m, a, R, [s, h], p[0])

        def residual(v, full=False):
            drag = field(v)
            normal, force = np.linalg.solve(
                np.column_stack([ray[:2], load[:2]]), -drag[:2]
            )
            if full:
                return normal, force
            return (drag + normal * ray + force * load)[2]

        v = brentq(residual, -10, 0)
        normal, force = residual(v, True)
        # Normal component of the relative velocity must vanish.
        rate = -(slope + load[0] * v) / arm
        assert rate > 0 and force > 0 and v - p[1] < 0
        return s, rate, normal, force, slope, -slope / load[0]

    print(
        "At 1.83 deg, slide, speed ratio, normal, force, gap slope and required slide per radian",
        follow(0, 1.83, 0.04),
    )
    for mu in (0.04, 0.05):
        for start, step, n in [(1.825, 0.005, 16), (1.823, 0.002, 24)]:
            # Local Euler trials starting inside the lost-contact
            # interval, with zero initial yaw. No jump is prescribed.
            m.quad(n)
            delta = 0.0
            for i in range(60):
                d = start + i * step
                s, rate, normal, _force, *_ = follow(delta, d, mu)
                if normal < 0:
                    print(
                        "mu, step, first failed travel, yaw (deg), slide, normal",
                        mu,
                        step,
                        d,
                        degrees(delta),
                        s,
                        normal,
                    )
                    if m.joined:
                        # The remaining corner unloads earlier with
                        # pressure over the heel of the U.
                        assert 1.882 < d < 1.886 and 0.00481 < degrees(delta) < 0.00484
                        assert -0.018563 < s < -0.018558
                        assert -0.00224 < normal < -0.00222
                    else:
                        assert 1.91 < d < 1.92 and 0.004 < degrees(delta) < 0.006
                        assert -0.01862 < s < -0.0186 and normal < -0.005
                    if mu == 0.04:
                        released(delta, d, step)
                    break
                delta += radians(step) / rate
            else:
                raise AssertionError("no loss of support")
    # No fixed yaw can give all-angle clearance after this partial
    # withdrawal. For a fixed bar point its squared distance from
    # the transfer centre is convex in each translation and in yaw
    # here (the centre dot rotated point is positive).
    z = ring.bounds[:, 2].mean()
    shape, _ = section(bar, [0, 0], z)
    q = np.asarray(shape.exterior.coords) @ frame
    q = q[q[:, 0] > 2.3]
    bounds = []
    for a, s, h in product([-0.1, 0.1], [-0.01862, -0.01834], [-0.000625, 0.000625]):
        v = (q + [s, h]) @ frame.T @ turn(radians(-5 + a)).T
        assert min(v @ center) > 8
        bounds.append(np.linalg.norm(v - center, axis=1))
    depth = wheel.radius - np.max(bounds, axis=0).min()
    print(
        "Minimum intrusion into swept transfer disk over all yaw and lateral play",
        depth,
    )
    assert depth > 0.00003


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
