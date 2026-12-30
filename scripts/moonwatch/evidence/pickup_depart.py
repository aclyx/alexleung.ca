"""What happens as the staff starts moving after the stationary resets?

Conditional trial on the final prescribed heart arcs. Follow the two
loaded forward corners at minute 6. At minute 16, bound the available
space without presuming a solution of the single-corner takeup.
"""

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, solids
from pickup_chain import read
from pickup_drive import stop, wrench
from pickup_escape import hull
from pickup_retract import PROGRAM, turn
from recorder_faces import section
from runner_load import Pressure
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar
from shapely import MultiPoint, Point, Polygon

TAIL = """
import {heartReset,minuteIndex} from "./src/features/moonwatch/mechanism.ts";
console.log(JSON.stringify([16,6].map(n=>Array.from({length:2401},(_,i)=>{
 const f=.55+i*.000025;
 const r=heartReset(n*60+355/6,f);
 return [f,(n===16?-Math.PI:0)-minuteIndex.ratio*r.minutes,r.seconds];
}))));
"""


def check(scene):
    m = Pressure(scene)
    (bar,) = solids(scene, "finger", "chrome")
    (ring,) = solids(scene, "finger", "silver")
    (gear,) = solids(scene, "transfer", "brass")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    c = axis(scene, "transfer")
    teeth, _ = section(gear, c, ring.bounds[:, 2].mean())
    rim = np.array(teeth.exterior.coords)
    nose = hull(bar, m.frame)
    edge = [nose[:, 1].argmax(), nose[:, 1].argmin()]
    b = nose[nose[:, 0] >= nose[edge, 0].min()]
    b = b[np.argsort(b[:, 1])]
    lag = stop(ring, hull(staff, m.frame), m.frame, 1)

    def limit(a, t):
        # Minimum horizontal separation from the convex nose is attained
        # either at a transfer vertex or at a nose vertex. Ignore gear
        # edges lying entirely beyond the extended bar.
        points = (rim @ turn(t).T + c) @ turn(a) @ m.frame
        x, y = points.T
        nearby = np.flatnonzero(np.minimum(x[:-1], x[1:]) < b[:, 0].max() + m.end)
        s = m.end
        q = None
        k = 0.0
        keep = (y > b[0, 1]) & (y < b[-1, 1])
        v = x[keep] - np.interp(y[keep], b[:, 1], b[:, 0])
        if len(v) and v.min() < s:
            s = v.min()
            q = points[keep][v.argmin()]
            j = b[:, 1].searchsorted(q[1])
            dx, dy = b[j] - b[j - 1]
            k = dx / dy
        for j in nearby:
            (x1, y1), (x2, y2) = points[j : j + 2]
            u = b[(b[:, 1] > min(y1, y2)) & (b[:, 1] < max(y1, y2))]
            if len(u):
                k1 = (x2 - x1) / (y2 - y1)
                r = x1 + (u[:, 1] - y1) * k1 - u[:, 0]
                if r.min() < s:
                    s = r.min()
                    q = u[r.argmin()] + [s, 0]
                    k = k1
        if q is not None:
            wheel = Polygon(points)
            assert wheel.disjoint(Polygon(nose + [s - 1e-9, 0]))
            assert wheel.intersects(Polygon(nose + [s + 1e-9, 0]))
        return s, q, k

    clockwise, reverse = map(np.array, read(TAIL))
    for data, rows in zip(read(PROGRAM), (clockwise, reverse), strict=True):
        last = data[-1]["rotation"]
        assert np.max(abs(rows[0, 1:] - [last["transfer"], last["heart"]])) < 1e-10
        assert abs(rows[-1, 2]) < 1e-10

    # Bound the complete radial interval by a convex hull. Even the
    # angular play and side play cannot close the minute 16 gap.
    swept = MultiPoint(np.vstack((nose + [m.end, 0], nose - [m.end, 0]))).convex_hull
    gaps = [
        swept.distance(Polygon((rim @ turn(t).T + c) @ turn(a) @ m.frame))
        for f, t, a in clockwise
    ]
    print("Minute 16, minimum gap before angular and side play", min(gaps))
    assert min(gaps) > 0.006

    # Recompute the final stationary tangent on the forward bank
    # independently of the tip traversal in pickup_escape.py.
    location = c @ turn(reverse[0, 2] - lag) @ m.frame
    radius = np.linalg.norm(gear.vertices[:, :2] - c, axis=1).max()
    initial = brentq(
        lambda s: Polygon(nose).distance(Point(location - [s, 0])) - radius,
        -m.end,
        m.end,
        xtol=1e-14,
    )
    assert abs(initial + 0.01865900078369842) < 1e-12

    def trial(rows, beta):
        f, t, heart = rows.T
        a = heart - lag
        caps = [limit(psi, u) for psi, u in zip(a, t, strict=True)]
        cap = np.array([x[0] for x in caps])
        assert -0.01565 < cap.min() < -0.01563

        # The sampled tail is measured with the forward banks seated.
        # Use the minute 6 final slide from pickup_escape.
        def free(start, s):
            sol = solve_ivp(
                lambda u, x: [m.solve(u, x[0], 0.04, beta)],
                (start, a[-1]),
                [s],
                dense_output=True,
                rtol=1e-8,
                atol=1e-10,
            )
            assert sol.success
            return sol.sol

        unforced = free(a[0], initial)(a).ravel()
        i0 = np.flatnonzero(cap < unforced)[0]
        assert 0.5635 < f[i0] < 0.5648
        intrusion = (unforced - cap).max()
        if m.joined:
            # Unrestrained motion would intrude farther into the
            # transfer. Keep the two backing conditions separate.
            if beta:
                assert 0.000296 < intrusion < 0.000297
            else:
                assert 0.003154 < intrusion < 0.003155
        else:
            assert 0.00015 < intrusion < 0.0031
        # Recover the required relative slide speed from the normal
        # velocity equality, then solve for two flat loads and nose force.
        held = []
        for i in range(i0, len(a) - 1):
            u, q, k = caps[i]
            center = c @ turn(a[i]) @ m.frame
            n = np.array([-1, k]) / np.hypot(1, k)
            load = wrench(q, n)
            arm = wrench(q - center, -n)[2]
            ratio = (t[i + 1] - t[i - 1]) / (a[i + 1] - a[i - 1])
            v = -(load[2] + ratio * arm) / load[0]
            cp, field = m.field(a[i], u)
            F = 0.2 * field(v)
            top = cp + m.h / 2 * (F[:2] + [0.2 * beta * np.sign(v), 0])
            assert np.linalg.norm(top) < m.support
            drag = F + wrench(top, [-0.2 * beta * np.sign(v), 0])
            N, M, Q = np.linalg.solve(
                np.column_stack([m.reaction(0.04 * np.sign(v)), load]), -drag
            )
            assert min(N, M) > 0
            if Q < 0:
                break
            held.append(Q)
        assert 0.5650 < f[i] < 0.5652 and min(held) > 0 and Q < 0
        # Locate departure within the last sample interval. Approximate
        # free speed locally by a constant and interpolate the two measured
        # rotations. A cusp can change the force discontinuously.
        speed = m.solve(a[i], cap[i], 0.04, beta)

        def clearance(u):
            theta = np.interp(u, a[i - 1 : i + 1], t[i - 1 : i + 1])
            return limit(u, theta)[0] - speed * (u - a[i])

        release = minimize_scalar(
            clearance,
            bounds=(a[i - 1], a[i]),
            method="bounded",
            options={"xatol": 1e-13},
        )
        assert release.success
        start = release.x
        s = release.fun + speed * (start - a[i])
        result = free(start, s)(a[i:]).ravel()
        assert min(cap[i:] - result) > -1e-9
        print(
            "Backing ratio, step, first hit, peak unrestrained intrusion, minimum cap, Q range and next inadmissible Q, departure, slide, final",
            beta,
            f[1] - f[0],
            f[i0],
            max(unforced - cap),
            min(cap),
            min(held),
            max(held),
            Q,
            np.interp(start, a, f),
            s,
            result[-1],
        )
        if m.joined:
            expected = -0.0117344 if beta else -0.0079393
            assert abs(result[-1] - expected) < 1e-7
        return result[-1]

    final = {}
    for beta in [0, 0.10]:
        coarse = trial(reverse[::2], beta)
        fine = trial(reverse, beta)
        assert abs(coarse - fine) < 1e-6
        final[beta] = fine
    return final


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
