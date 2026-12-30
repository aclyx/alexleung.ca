"""Sample entry with a carrier free to yield and a stationary web until flank pickup.

A conditional path, not a dynamics model. The fourth stays on the loaded
flank. Test the two actual crest flats with and without tangential traction.
Carrier fraction u runs from first tip-circle tangency to full mesh.
"""

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, distance
from chrono_states import Surface
from pickup_capture import matrix, polar, profile
from pickup_chain import read
from pickup_flanks import Pair, cross
from pickup_lap import load_at
from scipy.optimize import brentq

PROGRAM = """
import {initialClock,push,advance,pose,clutchPivot,couplingCenter,clutchDuration,
        driveRadius,couplingRadius,toothEntry,impulseWindow} from "./src/features/moonwatch/mechanism.ts";
const c=initialClock(36);
push(c,"toggle",0);
advance(c,1000*toothEntry*clutchDuration);
const p=pose(c), arc=[];
for(let i=0;i<=400;i++){
  const ms=(1-impulseWindow*(1-i/400))*1000/6;
  advance(c,ms);
  const q=pose(c);
  arc.push([ms,q.rotation.drive,q.coupling]);
}
if(p.rotation.drive!==0) throw Error("fourth moved");
console.log(JSON.stringify([clutchPivot,p.coupling,couplingCenter(1),
    driveRadius,couplingRadius,p.rotation.coupling,arc]));
"""


def check(scene):
    pivot, start, end, rd, rc, c, arc = read(PROGRAM)
    pivot = np.array(pivot)
    X = axis(scene, "drive")
    arm = start - pivot
    turn = polar(end - pivot) - polar(arm)
    length = np.linalg.norm(arm) * abs(turn)
    tips, _r, cz = profile(scene, "coupling", "gold", 60)
    rim, _rr, wz = profile(scene, "runner", "brass", 160)
    driver, _, dz = profile(scene, "drive", "brass", 80)
    assert min(cz[1], wz[1]) > max(cz[0], wz[0])
    assert min(cz[1], dz[1]) > max(cz[0], dz[0])
    dc = Pair(driver, tips)
    cw = Pair(tips, rim)
    wheel = Surface(scene, "coupling", "gold", 60)
    web = Surface(scene, "runner", "brass", 160)
    shaft = Surface(scene, "drive", "brass", 80)
    face = rim[1507:1509]
    v = face[1] - face[0]
    v /= np.linalg.norm(v)
    n = np.array([v[1], -v[0]])
    windows = np.array(
        [[ms, d, (polar(xy - pivot) - polar(arm)) / turn] for ms, d, xy in arc]
    )
    idx = windows[:, 1].argmin()
    recoil = windows[idx, 1]
    assert windows[:, 2].min() > 0.9 and recoil < 0
    assert np.all(np.diff(windows[: idx + 1, 1]) < 0) and np.all(
        np.diff(windows[idx:, 1]) > 0
    )
    assert abs(windows[-1, 1] - np.radians(1)) < 1e-10

    def center(u):
        return pivot + matrix(turn * u) @ arm

    def place(d, u):
        Q = center(u)
        C = c + (polar(Q - X) - polar(start - X)) * (rd + rc) / rc - d * rd / rc
        bias, mD, mC = dc.gap(X, d, Q, C)[1]
        assert mD < 0 and mC < 0
        return Q, C + bias, bias

    def vertex(d, u, stage):
        Q, C, _ = place(d, u)
        Y = tips[1364:1366] @ matrix(C).T + Q
        if stage == 1:
            # Coupling corner moving along web tooth.
            a, b = Y[0], face[0]
            normal = n
            step = face[1] - face[0]
            share = (a - b) @ step / (step @ step)
        else:
            # Web corner moving along coupling tooth. The reaction on
            # the coupling is the inward normal of its own surface.
            a, b = Y[0], face[1]
            step = Y[1] - Y[0]
            share = (b - a) @ step / (step @ step)
            normal = np.array([-step[1], step[0]]) / np.linalg.norm(step)
        p = a if stage == 1 else b
        return (a - b) @ normal, share, p, normal, Q, C

    def contact(d, stage):
        u = brentq(lambda u: vertex(d, u, stage)[0], -0.01, 0.05, xtol=1e-13)
        return u, *vertex(d, u, stage)[1:]

    def edge(stage, lo, hi):
        return brentq(
            lambda d: contact(d, stage)[1] - 1,
            np.radians(lo),
            np.radians(hi),
            xtol=1e-14,
        )

    first = edge(1, 0.5, 0.7)
    last = edge(2, 0.7, 0.85)
    assert abs(contact(first, 1)[0] - contact(first, 2)[0]) < 1e-10
    print("Recoil (deg), u", np.degrees(recoil), contact(recoil, 1)[0])
    print("Fourth angle (deg), carrier u, pulse ms")
    for d, k in [(0, 1), (first, 1), (last, 2)]:
        print(
            np.degrees(d),
            contact(d, k)[0],
            np.interp(d, windows[idx:, 1], windows[idx:, 0]),
        )
    u0 = contact(0, 1)[0]
    u1 = contact(first, 1)[0]
    u2 = contact(last, 2)[0]
    print("Retreat to corner (mm)", length * (u0 - u1))

    def pose(Q, C, d, w=0):
        return {
            "rotation": {"drive": d, "coupling": C, "runner": w},
            "coupling": Q,
            "translation": {},
        }

    def drive_check(p):
        shaft.place(p)
        for sign in [-1, 1]:
            wheel.place(p, sign * 1e-6)
            assert (distance(shaft.mesh, wheel.mesh) > 0) == (sign < 0)

    # Work against a unit tangential carrier force. Hold the drive
    # angle and use the local loaded-flank derivative to eliminate
    # the ideal fourth reaction. This ignores carrier bearing drag.
    def torque(d, u, p, Q, F):
        eps = 1e-5
        dx = (center(u + eps) - center(u - eps)) / (2 * eps)
        dcdu = (place(d, u + eps)[1] - place(d, u - eps)[1]) / (2 * eps)
        moment = cross(p - Q, F)
        reaction = -(dx @ F + dcdu * moment) / length
        assert moment > 0 and reaction > 0
        return -cross(p, F) / reaction

    hold, push = [], []
    mu = 0.032

    # Control: simply stopping the carrier at first contact fails.
    Q, C, _ = place(first / 2, u0)
    wheel.place(pose(Q, C, first / 2))
    assert distance(wheel.mesh, web.mesh) <= 0
    # During the short unlock recoil motion reverses. Holding the
    # web through this phase requires a reverse reaction. Check
    # that friction then still permits loading the fourth flank.
    limits = []
    for d in np.linspace(0, recoil, 9):
        u, _, p, N, Q, C = contact(d, 1)
        T = np.array([-N[1], N[0]])
        limits.append(-cross(p - Q, N) / cross(p - Q, T))
        hold.append(torque(d, u, p, Q, N + mu * T))
        assert hold[-1] < 0
    print("Upper bound for positive coupling moment on recoil", min(limits))
    assert min(limits) > 0.032
    # Unit normal pressure, sliding along +t on both faces. The
    # friction on the coupling is -mu*t. Report minimum coefficients
    # for opposing the fourth and for driving the web forward.
    rows = []
    for k, lo, hi in [(1, recoil, first), (2, first, last)]:
        prev = -1
        for j, d in enumerate(np.linspace(lo, hi, 61)):
            u, s, p, N, Q, C = contact(d, k)
            assert prev < s and -1e-8 < s < 1 + 1e-8
            prev = s
            if j % 10 == 0:
                drive_check(pose(Q, C, d))
                for sign in [-1, 1]:
                    wheel.place(pose(center(u + sign * 1e-6), C, d))
                    assert (distance(wheel.mesh, web.mesh) > 0) == (sign < 0)
            T = np.array([-N[1], N[0]])
            hold.append(torque(d, u, p, Q, N - mu * T))
            assert hold[-1] > 0
            m0 = np.array([cross(p - Q, N), -cross(p, N)])
            gain = np.array([-cross(p - Q, T), cross(p, T)])
            assert min(gain) > 0
            rows.append([u, *m0, *(-m0 / gain)])
    values = np.array(rows)
    print("Frictionless coupling and web minima (mm)", values[:, 1:3].min(axis=0))
    print(
        "Minimum traction for positive coupling and web moments",
        values[:, 3:].max(axis=0),
    )
    print("Peak rebound along second face (mm)", length * (max(values[61:, 0]) - u1))
    assert (
        values[61, 1] < 0 and values[:, 3].max() < 0.002 and values[:, 4].max() < 0.032
    )

    # Illustrative continuation in free space, under the cam limit.
    # Use half the remaining arc by the end of the impulse, then
    # approach the stop at fixed drive. No transit speed is inferred.
    final = windows[-1, 1]

    def path(s):
        return min(final, last + (final - last) * 2 * s), u2 + (1 - u2) * s

    def limit(s):
        d, u = path(s)
        Q, C, bias = place(d, u)
        ref = (
            d
            + (polar(Q) - polar(end) - polar(Q - X) + polar(end - X)) * (rd + rc) / rd
            - bias * rc / rd
        )
        m = cw.gap(Q, C, np.zeros(2), ref)
        low, hi = ref + m[:, 0]
        return low, hi, *m[0, 1:]

    s0 = brentq(lambda s: limit(s)[0], 0.35, 0.6)
    print("Next push (fourth deg, carrier u)", np.degrees(path(s0)[0]), path(s0)[1])
    prev = -1
    for j, s in enumerate(
        np.r_[np.linspace(0.0001, s0, 81)[:-1], np.linspace(s0, 1, 81)]
    ):
        d, u = path(s)
        Q, C, _ = place(d, u)
        low, hi, mc, mw = limit(s)
        w = max(0, low)
        assert hi > w and (w > prev or prev == w == 0 or abs(s - s0) < 1e-12)
        prev = w
        if s < s0:
            assert w == 0
        else:
            assert min(mc, mw) > 2
        if j % 10:
            continue
        P = pose(Q, C, d, w)
        drive_check(P)
        wheel.place(P)
        if s < s0:
            web.place(P)
            assert w == 0 and distance(wheel.mesh, web.mesh) > 0
        else:
            # Test both signs of post-entry slip.
            web.place(P, 3e-8)
            p, N, _ = load_at(wheel.mesh, web.mesh)
            T = np.array([-N[1], N[0]])
            for sign in [-1, 1]:
                push.append(torque(d, u, p, Q, N + sign * mu * T))
            for sign in [-1, 1]:
                web.place(P, sign * 1e-6)
                assert (distance(wheel.mesh, web.mesh) > 0) == (sign > 0)
    print(
        "Web torque / carrier force, tips and flanks (mm)",
        min(hold),
        max(hold),
        min(push),
        max(push),
    )
    assert min(push) > max(abs(np.array(hold)))
    print("Web at full mesh after one beat (deg)", np.degrees(prev))
    assert 0 < np.degrees(prev) < 1


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
