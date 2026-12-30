"""Test passive entry from rest against the exact chord of an exported tooth.

No impact, anticipatory web movement, axis play or deformation is allowed.
The entering coupling may use its full angular backlash after contact.
Run from the repository root with Shapely 2.
"""

from itertools import product

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis
from pickup_capture import matrix, polar, profile
from pickup_chain import read

PROGRAM = """
import {initialClock,push,advance,pose,clutchPivot,couplingCenter,clutchDuration,
        driveRadius,couplingRadius,toothEntry} from "./src/features/moonwatch/mechanism.ts";
const c=initialClock(36);
push(c,"toggle",0);
advance(c,1000*toothEntry*clutchDuration);
const p=pose(c);
advance(c,115);
const q=pose(c);
if(p.rotation.drive!==0 || q.rotation.drive!==0) throw Error("fourth moved");
console.log(JSON.stringify([clutchPivot,p.coupling,couplingCenter(1),
    driveRadius,couplingRadius,p.rotation.coupling,q.coupling]));
"""


def check(scene):
    pivot, start, end, rd, rc, c, after = read(PROGRAM)
    pivot = np.array(pivot)
    fourth = axis(scene, "drive")
    arm = start - pivot
    turn = polar(end - pivot) - polar(arm)
    assert (polar(after - pivot) - polar(arm)) / turn > 0.0275
    tips, r, cz = profile(scene, "coupling", "gold", 60)
    rim, rr, wz = profile(scene, "runner", "brass", 160)
    driver, _outer, dz = profile(scene, "drive", "brass", 80)
    assert min(cz[1], wz[1]) > max(cz[0], wz[0])
    assert min(cz[1], dz[1]) > max(cz[0], dz[0])
    fixed = shapely.Polygon(driver + fourth)
    web = shapely.Polygon(rim)
    shapely.prepare(fixed)
    # u measures the carrier arc from first possible tip-circle
    # contact to final mesh. delta is coupling play in degrees.
    d = rd + rc
    ratio = d / rc
    length = np.linalg.norm(arm) * abs(turn)
    rmin = d - 1.1 * length
    assert np.linalg.norm(end - fourth) > d - 1e-9 and np.linalg.norm(fourth) > r + rr

    def place(u):
        center = pivot + matrix(turn * u) @ arm
        roll = polar(center - fourth) - polar(start - fourth)
        return center, c + roll * ratio

    def points(u, delta):
        center, theta = place(u)
        return tips @ matrix(theta + np.radians(delta)).T + center

    # bound |arg(z)''| by |z''/z|+|z'/z|², then differentiate
    # center + rotated vertex. The second derivative in delta is
    # at most the tip radius when measured in radians.
    rate = length / rmin
    curv = length * abs(turn) + r * (
        ratio * rate * abs(turn) + (ratio + ratio**2) * rate**2
    )

    def span(lo, hi, left, right):
        corners = np.array([points(u, k) for u in [lo, hi] for k in [left, right]])
        error = curv * (hi - lo) ** 2 / 8 + r * np.radians(right - left) ** 2 / 8
        return corners, error

    # Every point of an edge lies inside the convex hull of its
    # endpoint poses enlarged by the interpolation error.
    def enclose(v, err):
        offsets = np.array(list(product([-err, err], repeat=2)))
        p = v[:, :, :, None] + offsets.T
        return shapely.convex_hull(
            shapely.multipoints(p.transpose(1, 0, 3, 2).reshape(len(v[0]), -1, 2))
        )

    before, first, last = -0.06, 0.0266, 0.0275
    # A clockwise moving driven flank overtakes even the farthest
    # allowed initial angle before the tip circles can meet.
    clear = -0.01
    center, early = place(clear)
    assert np.linalg.norm(center) > rr + r
    assert place(before)[1] - early > np.radians(0.04 + 0.031)
    # d(arg(center-fourth))/du has the sign of
    # turn * dot(center-fourth,center-pivot).
    assert (
        turn * np.dot(start - fourth, arm)
        + abs(turn) * length * (np.linalg.norm(arm) + np.linalg.norm(start - fourth))
        < 0
    )
    for lo, hi in zip(np.linspace(before, last, 17), np.linspace(before, last, 17)[1:]):
        for delta in [0.031, 0.035, -0.04]:
            v, err = span(lo, hi, delta, delta)
            v = v[[0, 2]]
            if delta == 0.031:
                edges = np.concatenate([v, np.roll(v, 1, axis=1)])
                assert not shapely.intersects(fixed, enclose(edges, err)).any()
            else:
                inside = shapely.contains_xy(fixed, *v[0].T)
                assert (
                    inside.any()
                    and shapely.contains(fixed, enclose(v[:, inside], err)).any()
                )
    print("Excluded coupling limits and free interior angle (deg)", -0.04, 0.035, 0.031)
    # Separate every coupling edge from the stationary web by
    # either its tip disk or the supporting plane of one tooth.
    k = 1507
    face = rim[k : k + 2]
    t = face[1] - face[0]
    t /= np.linalg.norm(t)
    n = np.array([t[1], -t[0]])
    h = np.max(rim @ n)
    np.testing.assert_allclose(face @ n, h, atol=1e-12, rtol=0)

    def dot(a, b):
        return np.sum(a * b, axis=-1)

    free = []
    for lo, hi in zip(np.linspace(clear, first, 10), np.linspace(clear, first, 10)[1:]):
        sets, err = span(lo, hi, 0.031, 0.035)
        m = sets.mean(0)
        normal = np.roll(m, -1, axis=0) + m
        normal /= np.linalg.norm(normal, axis=1)[:, None]
        nxt = np.roll(sets, -1, axis=1)
        plane = np.minimum(sets @ n, nxt @ n) - h
        outside = np.minimum(dot(sets, normal), dot(nxt, normal)) - rr
        limit = np.maximum(plane.min(axis=0), outside.min(axis=0))
        free.append(limit.min() - err)
    print("Minimum stationary separating margin through u=0.0266 (model mm)", min(free))
    assert min(free) > 0
    # Track the same vertex. Include all permitted angular play
    # from the first possible contact onward.
    v, err = span(first, last, -0.04, 0.035)
    q = v[:, 1364, :]
    angles = np.radians([-0.40, 0.22])
    walls = [h - (q @ (matrix(theta) @ n)).max() - err for theta in angles]
    end_margin = h - np.max(np.linalg.norm(q[-2:], axis=1)) - err
    # The vertex stays within the tooth width and above its root
    # for every angle in the pocket. Verify that rectangle is solid.
    assert np.max(q @ t) < 0 < np.min(q @ n)
    ylo = np.min(q @ t) - np.max(q @ n) * np.sin(angles[1]) - err
    yhi = np.max(q @ t) * np.cos(angles[0]) - np.max(q @ n) * np.sin(angles[0]) + err
    transverse = max(-ylo, yhi)
    low = (
        (q @ n).min() * np.cos(max(abs(angles)))
        - np.max(abs(q @ t)) * max(abs(angles))
        - err
    )
    high = h - min(*walls, end_margin)
    box = shapely.Polygon(
        [
            low * n - transverse * t,
            high * n - transverse * t,
            high * n + transverse * t,
            low * n + transverse * t,
        ]
    )
    print("Two wall margins and final enclosed margin (model mm)", *walls, end_margin)
    assert min(*walls, end_margin) > 0 and web.contains(box)


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
