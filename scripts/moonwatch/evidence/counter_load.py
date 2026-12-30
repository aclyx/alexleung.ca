"""Measure the jumper load from the actual shoe and heel through one pitch.

Run from the repository root. Grant fixed bearing axes and frictionless
tooth contacts. Close the drawing gaps on the exported parts independently
of the playback counter positions. Forces use a unit of axial fork load.
"""

import subprocess

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import seat as gear
from pickup_crest import exclude
from pickup_drive import wrench
from pickup_extended import seat as collar
from pickup_lap import load_at
from runner_load import Pressure
from scipy.optimize import brentq
from scipy.spatial import ConvexHull


def arm(p, n):
    return p[0] * n[1] - p[1] * n[0]


class Jumper:
    def __init__(self, scene):
        def moving(name, mat):
            (mesh,) = solids(scene, name, mat)
            origin = np.r_[axis(scene, name), 0.0]
            piece = body(mesh.copy().apply_translation(-origin))
            piece.setTranslation(origin)
            return mesh, piece, origin[:2]

        _, self.pad, self.pivot = moving("minuteJumper", "polish")
        heel, self.cam, _ = moving("minuteJumper", "steel")
        _, self.wheel, self.counter = moving("counter", "gold")
        strip, self.blade, self.root = moving("minuteLeaf", "steel")
        self.heel = heel.vertices[:, :2] - self.pivot
        self.seat = float(
            subprocess.check_output(
                [
                    "node",
                    "--input-type=module",
                    "-e",
                    """import {pose,initialClock} from './src/features/moonwatch/mechanism.ts'; console.log(pose(initialClock()).rotation.minuteLeaf);""",
                ]
            )
        )
        self.blade.setRotation(rotation(self.seat, False))
        self.axes = rotation(self.seat, False)[:2, :2]
        self.half = strip.extents[1] / 2
        self.inertia = strip.extents[2] * strip.extents[1] ** 3 / 12
        self.stations = np.unique(strip.vertices[:, 0] - self.root[0])
        self.clamp = self.stations[1]

    def measure(self, f):
        self.wheel.setRotation(rotation(f * np.pi / 15, False))

        def gap(q):
            self.pad.setRotation(rotation(q, False))
            return distance(self.pad, self.wheel) - 9.5e-8

        q = brentq(gap, -0.06, 0.03, xtol=1e-14)
        gap(q)
        a, n, b = load_at(self.pad, self.wheel)
        toe = arm(a - self.pivot, n)
        opposing = arm(b - self.counter, -n)
        self.cam.setRotation(rotation(q, False))
        h = distance(self.cam, self.blade)
        v = self.heel @ rotation(q, False)[:2, :2].T + self.pivot
        section = (v - self.root) @ self.axes
        flat = section[:, 1].min() - self.half
        assert abs(max(0, flat) - h) < 1e-7
        # For imposed bending, locate the heel corner against the
        # tangent at the loading station. Compare its plane with
        # the actual 32 intervals of the leaf.
        slope = 0.0
        for _ in range(5):
            k = (section[:, 1] - slope * section[:, 0]).argmin()
            offset = self.half / np.hypot(1, slope)
            length = section[k, 0] + slope * offset - self.clamp
            rise = section[k, 1] - offset
            slope = 1.5 * rise / length
        assert 0 < length < self.stations[-1] - self.clamp
        z = np.maximum(0, (self.stations - self.clamp) / length)
        t = np.minimum(1, z)
        u = rise * (t * t * (3 - t) / 2 + np.maximum(0, z - 1) * 1.5)
        m = slope * t * (2 - t)
        offset = self.half / np.hypot(1, m)
        x = self.stations - offset * m
        y = u + offset
        error = section[:, 1] - np.interp(section[:, 0], x, y)
        assert abs(error.min()) < 1e-5
        normal = self.axes @ np.array([-slope, 1]) / np.hypot(1, slope)
        lever = arm(v[k] - self.pivot, normal)
        assert lever > 0 and toe < 0
        return np.array([q, toe, opposing, flat, lever, length, rise, error.min()])

    def reversal(self, lo, hi, sign):
        # The two working flanks meet at a discontinuity of normal.
        assert sign * self.measure(lo)[2] < 0 < sign * self.measure(hi)[2]
        for _ in range(19):
            mid = (lo + hi) / 2
            if sign * self.measure(mid)[2] > 0:
                hi = mid
            else:
                lo = mid
        assert sign * self.measure(lo)[2] < 0 < sign * self.measure(hi)[2]
        return lo, hi


def chain(scene, rows, fall):
    model = Pressure(scene)
    S, lag = collar(scene, model)
    (bar,) = solids(scene, "finger", "chrome")
    shift = np.r_[model.frame[:, 0] * model.end, 0]
    hull = trimesh.convex.convex_hull(
        np.vstack((bar.vertices + shift, bar.vertices - shift))
    )
    bar.apply_translation(shift)
    tip = body(bar)
    c = Surface(scene, "counter", "gold", 30)
    t = Surface(scene, "transfer", "brass", 20)
    x, y = model.faces[0].max(0)
    mu = 0.04
    L = np.array([1, -mu * mu * y / x, -mu / x])
    rays = model.reaction(-mu)
    support = np.column_stack((rays, S[:, 2]))
    # This functional eliminates the two fully mobilized outward
    # flat reactions and bounds the admissible pressure on the nose.
    assert np.linalg.norm(L @ rays) < 1e-8
    assert L @ S[:, 2] < 0 and max(L @ model.reaction(mu)) < 0
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    top = staff.vertices[abs(staff.vertices[:, 2] - staff.bounds[1, 2]) < 1e-6, :2]
    eqn = ConvexHull(top @ rotation(lag, False)[:2, :2].T @ model.frame).equations
    (back,) = solids(scene, "runner", "silver")
    # Place the trial external reaction inside the teeth common to
    # every parallel coupling height, even with the raised runner.
    web = Surface(scene, "runner", "brass", 160)
    coupling = Surface(scene, "coupling", "gold", 60)
    common = np.array(
        [
            max(web.z[0] + 0.043, coupling.z[0] + 0.040),
            min(web.z[1] + 0.043, coupling.z[1] - 0.040),
        ]
    )
    assert common[1] - common[0] > 0.00899
    # Also retain the web midplane as the original control, requiring
    # the coupling above its nominal height. It is outside this band.
    heights = np.r_[common - 0.043, web.z.mean()] - back.bounds[0, 2] + model.h
    print("Relative drive heights (both limits, control), nose", heights, model.h / 2)
    baseline = []
    # Compute the incoming angle from scratch and then approach
    # along the same flank. No displayed minute positions enter.
    prev = np.radians(351.0)
    out = []

    def gap(a):
        tip.setRotation(rotation(a, False))
        return distance(tip, t.mesh) - 9.5e-8

    # Close the jumper first and hold the counter in the measured
    # valley. Enclose all radial slides and the full backlash range
    # by increasing the exclusion margin at the middle angle.
    f = rows[0][0]
    p = {
        "rotation": {"counter": f * c.pitch, "transfer": -f * t.pitch},
        "translation": {},
    }
    c.place(p)
    lo, hi = [gear(c, t, p, d) for d in (-1, 1)]
    t.place(p, (lo + hi) / 2)
    exclude(hull, t, -0.1, 350, 0.0006 + t.radius * (hi - lo) / 2)
    hits = []
    for bias in np.linspace(hi, lo, 33):
        t.place(p, bias)
        assert gap(prev) > 0
        a = brentq(gap, prev, np.radians(352), xtol=1e-14)
        gap(a)
        A, n, B = load_at(tip, t.mesh)
        assert arm(A, n) < -1 and arm(B - t.center[:2], -n) < -1
        hits.append(a)
        prev = a
    print(
        "Valley transfer play, first and last sweep in takeup (deg)",
        np.degrees([hi - lo, hits[0] + lag, hits[-1] + lag]),
    )
    assert min(np.diff(hits)) > 0
    prev = hits[-2]
    for f, row in rows:
        p = {
            "rotation": {"counter": f * c.pitch, "transfer": -f * t.pitch},
            "translation": {},
        }
        c.place(p)
        offset = gear(c, t, p, -1)
        t.place(p, offset + 4e-8)
        a, n, b = load_at(c.mesh, t.mesh)
        Rc = arm(a - c.center[:2], n)
        Rt = arm(b - t.center[:2], -n)
        t.place(p, offset)
        root = prev
        assert gap(root) > 0
        while gap(root) > 0:
            root += 0.001
            assert root < 2 * np.pi
        a = brentq(gap, root - 0.001, root, xtol=1e-14)
        gap(a)
        prev = a
        A, n, B = load_at(tip, t.mesh)
        axes = rotation(a, False)[:2, :2] @ model.frame
        load = wrench(A @ axes, n @ axes)
        tn = arm(B - t.center[:2], -n)
        _, shoe, opposing, _, lever, *_ = row
        # Convert one unit at the minute leaf into the required tooth
        # pressures at the jumper, gear and bar, balancing each pivot.
        force = -lever / shoe
        force *= -opposing / Rc
        force *= -Rt / tn
        assert min(Rc, Rt, -tn, -load[2]) > 1
        center, w = model.field(a, model.end)
        F = 0.2 * w(0)
        assert L @ F > 0
        capacity = -L @ F / (L @ load) if L @ load < 0 else np.inf

        # For the trial rotor resultant of runner_load.py take the
        # nose pressure at the mid-plane of the collar.
        def limit(h, load=load, center=center, F=F):
            slope = (h - 0.5 * model.h) * (eqn[:, :2] @ load[:2])
            base = eqn[:, :2] @ (center + h * F[:2]) + eqn[:, 2]
            assert max(base) < 0
            return min(-base[slope > 0] / slope[slope > 0])

        # At fixed force the pressure centre is affine in the height.
        # Fit at both endpoints therefore covers the entire interval.
        lower, upper, control = map(limit, heights)
        baseline.append(min(control, capacity) / force)
        thrust = min(lower, upper)
        allowed = min(thrust, capacity)
        low = np.linalg.solve(support, -F)
        high = np.linalg.solve(support, -F - allowed * load)
        assert min(low.min(), high.min()) > -1e-8
        assert force > 0
        out.append(
            [
                f,
                a,
                force,
                capacity,
                thrust,
                allowed / force,
                lever / (-shoe),
                load[2],
                Rc,
                Rt,
                tn,
                -f * t.pitch + offset,
            ]
        )
    out = np.array(out)

    print(
        "Incoming nose force per leaf force, flat and thrust capacities, common leaf limit"
    )
    print(out[:, 2:6].min(0), out[:, 2:6].max(0))
    print("Limiting station (pitch)", out[out[:, 5].argmin(), 0])
    print(
        "Sweep angles at valley, half pitch, last resisting station",
        np.degrees(out[[0, -2, -1], 1] + lag),
    )
    assert abs(hits[-1] - out[0, 1]) < 1e-9
    assert np.min(np.diff(out[:, 1])) > 0
    assert np.max(np.diff(out[:, -1])) < 0
    assert 0.10 < out[:, 2].max() < 0.12 and out[:, 2].min() > 0
    assert out[:, 3].min() > 0.25 and out[:, 4].min() > 1
    print("Control at web midplane", min(baseline))
    assert 9 < min(baseline) < 11
    assert 11 < out[:, 5].min() < 12
    assert 358.48 < np.degrees(out[-1, 1] + lag) < 358.52
    # Stop the driver here and let the jumper take over. The counter
    # traverses backlash first. After that, the reaction on it must
    # resist, and the transfer reaction must drive it clockwise.
    held = out[-1, -1]
    waits = 0
    loads = []
    gaps = []
    for f, row in fall:
        p = {
            "rotation": {"counter": f * c.pitch, "transfer": -f * t.pitch},
            "translation": {},
        }
        c.place(p)
        offset = gear(c, t, p, 1)
        turn = -f * t.pitch + offset
        if turn > held:
            t.mesh.setRotation(rotation(held, False))
            assert distance(c.mesh, t.mesh) > 0
            waits += 1
        else:
            t.place(p, offset - 4e-8)
            a, n, b = load_at(c.mesh, t.mesh)
            Rc = arm(a - c.center[:2], n)
            Rt = arm(b - t.center[:2], -n)
            assert max(Rc, Rt) < -1
            # Returning force available at transfer per unit leaf force.
            loads.append(-row[4] / row[1] * row[2] * Rt / Rc)
            t.place(p, offset)
        gaps.append(distance(tip, t.mesh))
    print(
        "Backlash-only samples, outgoing torque arm range, minimum nose gap",
        waits,
        min(loads),
        max(loads),
        min(gaps),
    )
    assert min(gaps) > 0 and 0 < waits < 10 and min(loads) > 0
    return out


def check(scene):
    j = Jumper(scene)
    result = np.array([j.measure(f) for f in np.linspace(0, 1, 257)])
    print(
        "Rocker, its shoe arm, counter arm, heel gap, leaf arm, span, deflection, fit error"
    )
    print(result.min(0), result.max(0))
    assert max(abs(result[:, -1])) < 1e-7
    first, last = np.where(result[:, 3] < 0)[0][[0, -1]]
    assert first == 51 and last == 206
    for lo, hi in [((first - 1) / 256, first / 256), (last / 256, (last + 1) / 256)]:
        print(
            "Straight strip contact limit (pitch)",
            brentq(lambda f: j.measure(f)[3], lo, hi),
        )
    peak = j.reversal(0.49, 0.51, 1)
    rest = j.reversal(-0.002, 0.002, -1)
    print("Crest and valley reversal (pitch)", peak, rest)
    assert -0.0005 < rest[0] < rest[1] < 0
    assert 0.5035 < peak[0] < peak[1] < 0.5037
    assert result[128, 2] < 0
    assert np.max(result[:129, 2]) < 0 < np.min(result[129:256, 2])
    # Small-deflection stiffness per unit Young's modulus. Assume zero
    # residual force at the actual valley just for this scale estimate.
    free = j.measure(rest[1] + 1e-6)[6]
    demand = 3 * j.inertia * (free - result[:, 6]) / (result[:, 5] ** 3)
    print("Minimum free offset at the valley, peak leaf force / E", free, demand.max())
    rows = [(rest[1] + 1e-6, j.measure(rest[1] + 1e-6))]
    rows.extend((i / 256, v) for i, v in enumerate(result[:129]))
    rows.append((peak[0] - 1e-6, j.measure(peak[0] - 1e-6)))
    fall = [(peak[1] + 1e-6, j.measure(peak[1] + 1e-6))]
    fall.extend((i / 256, result[i]) for i in range(129, 256))
    fall.append((1 + rest[0] - 1e-6, j.measure(1 + rest[0] - 1e-6)))
    return result, chain(scene, rows, fall)


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
