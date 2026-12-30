"""Both directions of sliding during a complete forward turn.

Use python scripts/moonwatch/evidence/pickup_orbit.py at the repository
root. The independent variable is rotation in radians, not elapsed time.
Only the minute pickup and pressure on its two faces are solved here.
"""

import numpy as np
import trimesh
from chrono_bridge import MODEL, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import seat as seat_gear
from pickup_crest import exclude
from pickup_drive import wrench
from pickup_extended import seat
from pickup_seat import bore
from runner_load import Pressure
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.spatial import ConvexHull


class Orbit:
    def __init__(self, scene, beta, mu=0.04):
        m = self.model = Pressure(scene)
        support, self.lag = seat(scene, m)
        (staff,) = solids(scene, "runner", "steel", "runnerStaff")
        (ring,) = solids(scene, "finger", "silver")
        v = staff.vertices[:, :2] @ rotation(self.lag, False)[:2, :2].T @ m.frame
        v = v[ConvexHull(v).vertices]
        h = bore(ring)
        n = h[:, :2] @ m.frame
        slack = -(v @ n.T + h[:, 2])
        idx = n[:, 0] > 1e-5
        self.lo = -np.min(slack[:, idx] / n[idx, 0])
        self.hi = m.end
        endg = slack + self.lo * n[:, 0]
        i, j = np.where((endg < 1e-8) & idx)
        assert len(i) == 1 and endg.min() > -1e-10
        assert abs(self.lo + self.hi) < 1e-8
        self.walls = {-1: wrench(v[i[0]], n[j[0]]), 1: support[:, 2]}
        assert self.walls[-1][0] > 0.99
        self.beta = beta
        self.mu = mu
        self.min_flat = np.inf
        self.max_center = 0.0
        self.count = 0

    def solve(self, a, s, hold=True):
        # k is signed shear utilization. k=1 opposes outward sliding,
        # k=-1 opposes inward sliding. The web co-rotates with the staff.
        m = self.model
        c, field = m.field(a, s)

        def residual(v, k, wall=0, full=False):
            b = self.beta * k
            rays = m.reaction(self.mu * k)
            w = field(v)
            center = c + m.h * 0.1 * (w[:2] + [b, 0])
            w[0] -= b
            w[2] += b * center[1]
            if wall:
                mat = np.column_stack((rays, self.walls[wall]))
                loads = np.linalg.solve(mat, -w)
            else:
                mat = rays
                loads = np.linalg.solve(rays[1:], -w[1:])
            err = w + mat @ loads
            if full:
                assert abs(err).max() < 1e-8 and min(loads) > -1e-9
                assert np.linalg.norm(center) < m.support
                self.min_flat = min(self.min_flat, min(loads[:2]) * 0.2)
                self.max_center = max(self.max_center, np.linalg.norm(center))
                self.count += 1
            return err[0]

        right = residual(0, 1)
        left = residual(0, -1)
        assert left > right
        wall = 0
        if right <= 0 <= left:
            # One admissible sticking solution. Nothing selects a
            # particular shear within a static friction cone.
            v = 0.0
            k = brentq(lambda u: residual(0, u), -1, 1)
        else:
            k = 1 if right > 0 else -1
            if hold and (s == self.hi if k > 0 else s == self.lo):
                wall = k
                v = 0.0
            else:
                v = brentq(lambda t: residual(t, k), min(k * 0.8, 0), max(k * 0.8, 0))
        residual(v, k, wall, True)
        return v, left, right, wall

    def path(self, x, refine=False, *, start=0):
        # Follow the currently active end while it can hold. At either
        # end the collar can stick after the wall has unloaded. Leave
        # only when even saturated opposing shear cannot maintain rest.
        assert self.lo <= x <= self.hi
        step = 0.015 if refine else 0.04
        a = np.radians(start)
        end = np.radians(350)
        sections = []
        for _ in range(8):
            if a >= end:
                return sections
            if x in (self.lo, self.hi):
                hand = 1 if x == self.hi else -1

                def leave(t, x=x, hand=hand):
                    _, left, right, _ = self.solve(t, x)
                    return left if hand > 0 else -right

                if leave(a) > 0:
                    first = a
                    for b in np.linspace(a, end, 1 + int(np.ceil((end - a) / step)))[
                        1:
                    ]:
                        if leave(b) <= 0:
                            a = brentq(leave, first, b)
                            break
                        first = b
                    else:
                        a = end
                    sections.append((a, x, None))
                    if a == end:
                        return sections

            def f(t, y):
                return [self.solve(t, np.clip(y[0], self.lo, self.hi), False)[0]]

            def strike(t, y):
                return min(y[0] - self.lo, self.hi - y[0])

            strike.terminal = True
            strike.direction = -1
            sol = solve_ivp(
                f,
                (a, end),
                [x],
                max_step=step,
                events=strike,
                rtol=1e-9 if refine else 1e-7,
                atol=1e-11 if refine else 1e-10,
                dense_output=True,
            )
            assert sol.success and sol.t[-1] > a
            a = sol.t[-1]
            x = sol.y[0, -1]
            if sol.status == 1:
                assert abs(abs(x) - self.hi) < 1e-8
                x = self.hi if x > 0 else self.lo
            sections.append((a, x, sol.sol))
        raise AssertionError("unexpected number of wall changes")


def samples(sections, angles):
    ends = [u for u, _, _ in sections]
    for a in angles:
        _, x, solution = sections[np.searchsorted(ends, a)]
        yield x if solution is None else solution(a)[0]


def check(scene):
    (bar,) = solids(scene, "finger", "chrome")
    wheel = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    pose = {"rotation": {"counter": 0.0, "transfer": 0.0}, "translation": {}}
    counter.place(pose)
    o = Orbit(scene, 0.1)
    d = np.r_[o.hi * o.model.frame[:, 0], 0.0]
    hull = trimesh.convex.convex_hull(np.vstack((bar.vertices + d, bar.vertices - d)))
    for sign in (-1, 1):
        seat_gear(counter, wheel, pose, sign)
        exclude(hull, wheel, -0.1, 350, 0.0006)
    angles = np.radians(np.arange(351))
    for ratio in (0.1, 0.0, 0.3):
        o.beta = ratio
        o.model.order(6)
        for initial in [o.hi, -0.018699, 0.0, o.lo]:
            sections = o.path(initial)
            print(
                "Backing ratio, initial and section ends (deg, mm)",
                ratio,
                initial,
                np.round([(np.degrees(a), x) for a, x, _ in sections], 8).tolist(),
                flush=True,
            )
            values = np.array(list(samples(sections, angles)))
            assert values.min() >= o.lo - 1e-9 and values.max() <= o.hi + 1e-9
            if ratio == 0.3:
                assert abs(values[-1] - initial) < 1e-9
                if o.model.joined:
                    assert np.max(abs(values - initial)) < 1e-9
            else:
                assert abs(values[-1] - o.hi) < 1e-9
                assert abs(values[200] - o.lo) < 1e-9
                if o.model.joined:
                    # Return to the outer wall is independent of initial
                    # slide after the loaded collar reaches the inner wall.
                    expected = 311.18029 if ratio else 280.71676
                    assert sections[-2][1] == o.hi
                    assert abs(np.degrees(sections[-2][0]) - expected) < 0.0002
                if initial == o.hi:
                    assert len(sections) == 5
                    assert np.min(values[:60]) > o.hi - 1e-10
                    o.model.order(10)
                    repeated = o.path(initial, True)
                    o.model.order(6)
                    assert len(repeated) == len(sections)
                    error = np.degrees(
                        max(
                            abs(a[0] - b[0])
                            for a, b in zip(sections, repeated, strict=True)
                        )
                    )
                    refined = list(samples(repeated, angles))
                    print(
                        "Refinement errors (deg, mm)", error, max(abs(values - refined))
                    )
                    assert error < 0.0002 and max(abs(values - refined)) < 1e-6
        for angle in np.radians(np.linspace(350, 360, 41)):
            assert o.solve(angle, o.hi)[0] == 0
    print(
        "Evaluations, minimum flat normal, maximum backing offset",
        o.count,
        o.min_flat,
        o.max_center,
    )
    if o.model.joined:
        # The U shifts the center towards the heel. Check the observed
        # range as well as the geometric backing limit used at each solve.
        assert 0.2348 < o.min_flat < 0.2349
        assert 0.1885 < o.max_center < 0.1886 < o.model.support
    else:
        assert o.min_flat > 0 and o.max_center < 0.18


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
