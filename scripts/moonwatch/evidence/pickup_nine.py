"""Conditional tip escape and positive flank pickup on nine starting beats.

A start may be delayed across two pulses. Test both passive reset limits,
neutral, and an intermediate trial within the play. Use the fourth angle
and closing limit from the zero-start trajectory shifted by whole beats.
No common holding torque, Coulomb coefficient or web pose is measured.
"""

from functools import lru_cache

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, solids
from pickup_capture import matrix, polar, profile
from pickup_chain import read
from pickup_crest import collar_bounds
from pickup_drive import stop
from pickup_flanks import Pair, cross
from pickup_pause import PROGRAM
from pickup_seat import slide_axis
from scipy.optimize import brentq
from scipy.spatial import ConvexHull

# Rows are trailing seat, zero, leading seat and a selected interior
# pose. transfer_clock checks the resulting lap endpoints independently.
CAPTURE = np.array(
    [
        [-1, -1, -1, -1, -1, -1, 0, -1, 0],
        [0, 0, 0, 0, 1, 0, 1, 0, 1],
        [1, 1, 2, 1, 2, 1, 2, 1, 2],
        [1] * 9,
    ]
)

RESET = """
import {initialClock,push,pose,advance,resetTime,resetBrakeSwing}
  from "./src/features/moonwatch/mechanism.ts";
console.log(JSON.stringify([355,5].map(k=>{
  const c=initialClock(36), t=60000*6+k*1000/6;
  push(c,"toggle",0);push(c,"toggle",t);push(c,"reset",t+350);
  return Array.from({length:401},(_,i)=>{
    advance(c,t+350+1000*resetTime(i/400));
    const {rotation:r}=pose(c);
    return [r.sweep*180/Math.PI,r.brake-resetBrakeSwing,c.engaged];
  });
})));
"""


def banks(reverse, play):
    # Hold the web wherever both walls are clear. Follow a wall once
    # the resetting staff has used up the clearance in that direction.
    # The single-input play operator is monotone in the initial web
    # coordinate. Endpoints therefore enclose every intermediate start.
    for frames, sign in zip(read(RESET), (1, -1), strict=True):
        a, brake, engaged = np.array(frames).T
        a = np.radians(a)
        assert np.all(engaged == 0) and np.all(sign * np.diff(a) >= -1e-9)
        assert np.max(abs(brake[np.abs(np.diff(a, prepend=a[0])) > 1e-9])) < 1e-9
        low, high = -reverse, play
        assert abs(a[-1]) < 1e-9 and abs(a[0]) > high - low
        w = a[0] + np.array([low, high])
        for x in a:
            w = np.clip(w, x + low, x + high)
        expected = low if sign == 1 else high
        print(
            "Reset start and web bounds at release (deg)",
            np.degrees(a[0]),
            np.degrees(w),
        )
        assert np.max(abs(w - expected)) < 1e-9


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

    @lru_cache(maxsize=512)
    def place(d, u):
        Q = center(u)
        C = c + (polar(Q - X) - polar(start - X)) * (rd + rc) / rc - d * rd / rc
        bias, mD, mC = dc.gap(X, d, Q, C)[1]
        assert mD < 0 and mC < 0
        return Q, C + bias, bias

    # Each delayed case uses a measured crest corner and web edge.
    # "edge" means that the rim corner already bears on the coupling
    # face. A missing row means direct ordinary-flank contact.
    delayed = [
        {
            0: (1364, 1533),
            2: (1365, 1559),
            4: (1390, 1533),
            5: (1390, 1533, True),
            7: (1391, 1559),
        },
        {0: (1364, 1507), 2: (1365, 1533), 5: (1390, 1507), 7: (1391, 1533)},
        {0: (1364, 1481), 3: (1365, 1507), 5: (1390, 1481), 7: (1391, 1507)},
        {2: (1365, 1507), 4: (1390, 1481), 6: (1391, 1507), 8: (1391, 1533)},
    ]
    # Use the actual vertices of the shaft and both opposing walls.
    (bar,) = solids(scene, "finger", "chrome")
    play = collar_bounds(scene, bar)[0]
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (collar,) = solids(scene, "finger", "silver")
    body = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    along = slide_axis(collar, bar)
    frame = np.column_stack((along, [-along[1], along[0]]))
    v = staff.vertices[:, :2] @ frame
    reverse = stop(body, v[ConvexHull(v).vertices], frame, 1)
    banks(reverse, play)
    pitch = 2 * np.pi / 160
    mu = 0.1

    # Build closed sectors from both complete vertical outlines.
    # Restrict to 0.4 radians on either side of the mesh. The largest
    # possible intersection half-angle is under 0.21 radians. The carrier
    # bearing and each moving tooth rotate by under 0.15 rad in this test.
    def sectors(d0, w):
        def ids(x, y):
            angle = np.arctan2(x[:, 1], x[:, 0]) - y
            take = np.flatnonzero(abs((angle + np.pi) % (2 * np.pi) - np.pi) < 0.4)
            assert np.all(np.diff(take) == 1)
            return take

        Q, C, _ = place(d0, 0.5)
        A = tips[ids(tips, polar(-Q) - C)]
        B = rim[ids(rim, polar(Q) - w)]

        def polygons(Q, C, W):
            return shapely.Polygon(A @ matrix(C).T + Q), shapely.Polygon(
                B @ matrix(W).T
            )

        return polygons

    def crest(d, i, k, edge=False):
        f = rim[k : k + 2] @ matrix(w).T

        def value(u):
            Q, C, _ = place(d, u)
            a, b = tips[i : i + 2] @ matrix(C).T + Q
            line = b - a if edge else f[1] - f[0]
            N = np.array([line[1], -line[0]]) / np.linalg.norm(line)
            if edge:
                N = -N
                share = (f[1] - a) @ line / (line @ line)
                p = f[1]
                gap = (a - p) @ N
            else:
                share = (a - f[0]) @ line / (line @ line)
                p = a
                gap = (a - f[0]) @ N
            return gap, share, p, N, Q, C

        u = brentq(lambda u: value(u)[0], -0.1, 0.2)
        return u, *value(u)[1:]

    def ratio(d, u, Q, p, N, mu, static=False):
        T = np.array([-N[1], N[0]])
        a = cross(p - Q, N)
        b = -cross(p - Q, T)
        if static:
            assert abs(a / b) < mu
            mu = -a / b
        F = N - mu * T
        moment = cross(p - Q, F)
        if not static:
            assert moment > 0, (i, np.degrees(w), d, a, b, moment)
        eps = 1e-5
        dx = (center(u + eps) - center(u - eps)) / (2 * eps)
        dcdu = (place(d, u + eps)[1] - place(d, u - eps)[1]) / (2 * eps)
        reaction = -(dx @ F + dcdu * moment) / length
        assert reaction > 0
        return -cross(p, F) / reaction

    def wait(key):
        d = d0
        while key:
            j, k, *edge = key
            if j == 1391 and k == 1533 and i == 8:
                nxt = (1416, 1481)
                stop = brentq(
                    lambda a, key=key, nxt=nxt: crest(a, *key)[0] - crest(a, *nxt)[0],
                    d,
                    d + np.radians(0.5),
                )
            else:
                nxt = (j, k, True) if not edge and j % 26 == 12 else None
                stop = brentq(
                    lambda a, key=key: crest(a, *key)[1] - 1, d, d + np.radians(1.5)
                )
            if nxt:
                assert abs(crest(stop, *key)[0] - crest(stop, *nxt)[0]) < 1e-8
            prev = -1
            steps = list(np.linspace(d, stop, 13))
            if d < d0 + one < stop:
                steps.append(d0 + one)
            for a in sorted(set(steps)):
                u, share, p, N, Q, C = crest(a, *key)
                assert prev < share and -1e-7 <= share <= 1 + 1e-7, (i, key, share)
                prev = share
                for sign in [-1, 1]:
                    P, R = polygons(center(u + sign * 1e-6), C, w)
                    assert shapely.intersects(P, R) == (sign > 0), (i, a, key)
                hold.append(ratio(a, u, Q, p, N, mu))
                if a in (d0, d0 + one):
                    hold.append(ratio(a, u, Q, p, N, mu, True))
                    # Retain both pose and tangential static grip
                    # while the fourth eases off its loaded flank.
                    M = Pair(tips, driver).gap(Q, C, X, a + recoil)
                    assert M[0, 0] < 0 < M[1, 0] and abs(M[1, 0] + recoil) < 1e-9
            d, key = stop, nxt
        return d, u

    one = np.radians(1)
    for w, table, expected in zip(
        [-reverse, 0.0, play, np.radians(1.45)], delayed, CAPTURE, strict=True
    ):
        chosen = []
        print("Initial web (deg)", np.degrees(w))
        for i in range(9):
            d0 = i * one
            polygons = sectors(d0, w)
            hold = []
            push = []
            if i in table:
                # Test the initial clear side of the pocket independently
                # of the continuation along the two contacting chords.
                initial = crest(d0, *table[i])[0]
                for z in np.linspace(0, initial, 13)[:-1]:
                    Q, C, _ = place(d0, z)
                    assert not shapely.intersects(*polygons(Q, C, w))
                release, U = wait(table[i])
            else:
                release, U = d0, 0
            d1 = d0 + one * max(1, np.ceil((release - d0) / one))

            def path(s, is_direct=i not in table, d0=d0, d1=d1, release=release, U=U):
                # Direct entries: cam limit through the first pulse.
                # Delayed entries: half of free arc before pulse end.
                if is_direct:
                    return d0, s
                return min(d1, release + (d1 - release) * 2 * s), U + (1 - U) * s

            # Track the nearest unblocked angular interval just after
            # contact releases. Do not impose the playback tooth choice.
            def sample(d, u, shift=None, w=w):
                Q, C, bias = place(d, u)
                ref = (
                    d
                    + (polar(Q) - polar(end) - polar(Q - X) + polar(end - X))
                    * (rd + rc)
                    / rd
                    - bias * rc / rd
                )
                if shift is None:
                    shift = round((w - ref) / pitch)
                ref += shift * pitch
                pair = cw.gap(Q, C, np.zeros(2), ref)
                if pair is None:
                    return -np.inf, np.inf, shift, Q, C
                lower, upper = ref + pair[:, 0]
                return lower, upper, shift, Q, C

            _, _, shift, _, _ = sample(*path(0.02))
            uend = windows[0, 2] if i not in table else 1.0

            def slack(s, shift=shift, w=w):
                return sample(*path(s), shift)[0] - w

            s0 = brentq(slack, 0.001, uend)
            approach = [
                path(s)
                for s in np.r_[
                    np.linspace(0.0002, s0, 9)[:-1], np.linspace(s0, uend, 17)
                ]
            ]
            if i not in table:
                approach.extend(
                    (d0 + d, u)
                    for _, d, u in windows[
                        sorted({1, idx, *range(10, len(windows) - 1, 20)})
                    ]
                )
                approach.extend([(d1, windows[-1, 2]), (d1, 1.0)])
            prev = w
            for station, (d, u) in enumerate(approach):
                lower, upper, _, Q, C = sample(d, u, shift)
                angle = max(w, lower)
                assert angle < upper and angle >= prev - 1e-10, (
                    i,
                    station,
                    angle,
                    upper,
                    prev,
                )
                prev = angle
                if station < 8:
                    A, B = polygons(Q, C, w)
                    assert angle == w and not shapely.intersects(A, B)
                elif station % 4 == 0 or station == len(approach) - 1:
                    A, B = polygons(Q, C, angle - 1e-7)
                    assert shapely.intersects(A, B)
                    A, B = polygons(Q, C, angle + 1e-7)
                    p, q = np.array(shapely.shortest_line(A, B).coords)
                    h = np.linalg.norm(p - q)
                    assert 2e-7 < h < 3e-7
                    N = (p - q) / h
                    for s in [-mu, mu]:
                        push.append(ratio(d, u, Q, p, N, s))
            assert max(map(abs, hold), default=0) < 0.5 and min(push) > 1.0
            displayed = -round(d0 / pitch)
            chosen.append(shift - displayed)
            lead = sample(d0 + 2 * np.pi, 1.0, shift)[0] - 2 * np.pi
            print(
                i,
                shift - displayed,
                "release",
                round(np.degrees(release - d0), 5),
                "push u",
                round(path(s0)[1], 5),
                "hold",
                round(max(map(abs, hold), default=0), 5),
                "push",
                round(min(push), 5),
                "sweep",
                round(np.degrees(lead - play), 5),
            )

        print("Captured pitch relative to playback", chosen)
        np.testing.assert_array_equal(chosen, expected)


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
