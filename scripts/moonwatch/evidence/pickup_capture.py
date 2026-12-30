"""Can the initially stationary web enter the next space at every start?

One counterexample on the exported tooth outlines. The shaft and web
start at zero. Allow motion of the web once a tooth can touch it. Keep
the carrier track, with angular play limited only by fourth-wheel contact.
Run at the repository root with the assembly environment and Shapely 2.
"""

from math import atan2, tau

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, solids
from gears import rotation
from pickup_chain import read
from pickup_crest import collar_bounds, register

PROGRAM = """
import {initialClock, advance, push, pose, clutchPivot, couplingCenter,
        toothEntry, driveRadius, couplingRadius, impulseWindow}
  from "./src/features/moonwatch/mechanism.ts";
const c=initialClock(36), t=3*1000/6;
advance(c,t);
const first=pose(c).rotation.drive;
push(c,"toggle",t);
advance(c,t+(1-impulseWindow)*1000/6);
const early=pose(c);
if(Math.abs(early.rotation.drive-first)>1e-9) throw Error("fourth wheel moved");
advance(c,t+60000);
const {rotation:r}=pose(c);
if(Math.abs(r.drive-first-2*Math.PI)>1e-9) throw Error("missed lap");
console.log(JSON.stringify([clutchPivot, couplingCenter(0), couplingCenter(toothEntry),
  couplingCenter(1), early.coupling, driveRadius, couplingRadius, r]));
"""


def matrix(angle):
    return rotation(angle, False)[:2, :2]


def polar(xy):
    return atan2(xy[1], xy[0])


def profile(scene, name, material, teeth):
    # Verify the outline comes from the vertical triangles. Inner
    # windows are below the radial cut, out of reach of either rim.
    part = max(solids(scene, name, material), key=lambda m: m.extents[0])
    tri = part.triangles
    low, high = part.bounds[:, 2]
    floor = tri[:, :, 2] == low
    assert np.all(floor | (tri[:, :, 2] == high))
    side = floor.sum(axis=1) == 2
    assert np.all(part.face_normals[side, 2] == 0)
    edges = tri[side][floor[side]].reshape(-1, 2, 3)[:, :, :2] - axis(scene, name)
    radius = np.linalg.norm(edges, axis=2).max()
    keep = np.linalg.norm(edges, axis=2) > 0.90 * radius
    assert np.all(keep[:, 0] == keep[:, 1])
    outer = edges[keep[:, 0]]
    xy = np.unique(outer.reshape(-1, 2), axis=0)
    assert len(xy) == len(outer) == 26 * teeth
    vertices = xy[np.argsort(np.arctan2(xy[:, 1], xy[:, 0]))]
    pairs = {frozenset(map(tuple, e)) for e in outer}
    assert all(
        frozenset((tuple(a), tuple(b))) in pairs
        for a, b in zip(vertices, np.roll(vertices, 1, axis=0))
    )
    # Reduction of the drive phase modulo one fourth-wheel pitch.
    # A single pitch shift contributes at most 1e-6 in vertex drift.
    rolled = vertices @ matrix(tau / teeth).T
    assert np.linalg.norm(rolled - np.roll(vertices, -26, axis=0), axis=1).max() < 1e-6
    return vertices, radius, (low, high)


def check(scene):
    pivot, rest, entry, end, early, rd, rc, w = read(PROGRAM)
    pivot = np.array(pivot)
    start = entry - pivot
    turn = polar(end - pivot) - polar(start)
    before = (polar(early - pivot) - polar(start)) / turn
    assert 0.8 < before < 1
    spokes, outer, z = profile(scene, "runner", "brass", 160)
    tips, radius, cz = profile(scene, "coupling", "gold", 60)
    assert min(z[1], cz[1]) - max(z[0], cz[0]) > 0.09
    teeth, drive_radius, dz = profile(scene, "drive", "brass", 80)
    assert min(dz[1], cz[1]) > max(dz[0], cz[0])
    driver = shapely.Polygon(teeth)
    shapely.prepare(driver)
    web = shapely.Polygon(spokes)
    shapely.prepare(web)
    fourth = axis(scene, "drive")
    # Begin a little before nominal circle entry to allow for Float32
    # radii. Earlier on the carrier arc the center distance can only
    # be larger. The derivative of its square is proportional to a sine.
    assert abs(polar(end - pivot) - polar(rest - pivot)) < tau / 2
    for arm in (rest - pivot, end - pivot):
        assert turn * (-arm[1] * pivot[0] + arm[0] * pivot[1]) < 0
    length = np.linalg.norm(start) * abs(turn)
    d = rd + rc
    np.testing.assert_allclose([np.linalg.norm(end), np.linalg.norm(end - fourth)], d)
    assert (
        d - 1.01 * length - radius > 0.9 * outer
        and d - 1.01 * length - outer > 0.9 * radius
    )
    assert d - 1.01 * length - radius > 0.90 * drive_radius
    pitch = tau / 160
    half = w["runner"] - tau + pitch / 2
    assert abs(np.degrees(half) - 1.875) < 1e-8

    def position(u):
        # u is the fraction of carrier angle from first circle
        # tangency to full mesh. Transport the half-space offset
        # along the two center lines before adding fourth rotation.
        xy = pivot + matrix(turn * u) @ start
        roll = polar(xy - fourth) - polar(end - fourth)
        advance = polar(xy) - polar(end)
        coupling = w["coupling"] + tau * rd / rc + roll * d / rc
        barrier = half + (advance - roll) * d / rd
        return xy, coupling, barrier

    # Bound both angular rates by carrier speed / minimum center
    # distance. Use arc length to cover all angles between samples.
    rate = length / (d - 1.01 * length)
    rim_rate = outer * 2 * rate * d / rd
    tip_rate = length + radius * rate * d / rc

    def penetration(polygon, limit, v, phase):
        v = v[np.linalg.norm(v, axis=1) < limit] @ matrix(phase)
        internal = v[shapely.contains_xy(polygon, *v.T)]
        return shapely.distance(polygon.boundary, shapely.points(internal)).max()

    # Enclose the coupling in its existing drive space by proving
    # both boundary angles impossible. The chosen outer bounds
    # deliberately exceed the play. They are not bearing tolerances.
    early_limit, late_limit = np.radians([0.04, 0.40])
    for lo, hi, n, phases, limit in [
        (-0.01, 0.8, 810, 0, early_limit),
        (0.8, 1, 10, 48, late_limit),
    ]:
        depths = []
        for u in np.linspace(lo, hi, n + 1):
            xy, angle, _ = position(u)
            for phase in np.linspace(0, tau / 80, phases + 1):
                for side in (-1, 1):
                    v = (
                        tips @ matrix(angle - phase * rd / rc + side * limit).T
                        + xy
                        - fourth
                    )
                    depths.append(
                        penetration(driver, drive_radius, v, w["drive"] + phase)
                    )
        loss = tip_rate * (hi - lo) / (2 * n)
        if phases:
            loss += (drive_radius + radius * rd / rc) * tau / 80 / (
                2 * phases
            ) + 2 * 81e-6
        print(
            "Excluded coupling offset (deg), depth margin (mm)",
            np.degrees(limit),
            min(depths) - loss,
        )
        assert min(depths) > loss

    play = radius * early_limit
    assert np.linalg.norm(position(-0.01)[0]) > outer + radius
    distances = []
    for u in np.linspace(-0.01, 0.15, 65):
        xy, angle, _ = position(u)
        moving = shapely.Polygon(tips @ matrix(angle).T + xy)
        distances.append(web.distance(moving))
    margin = min(distances) - tip_rate * 0.16 / 128 - play
    print("Initial zero web clearance bound (mm)", margin)
    assert margin > 0

    # At each sample find a coupling vertex strictly inside the
    # runner when its angle is halfway between the two candidate
    # spaces. That same vertex must stay inside for its entire cell.
    for lo, hi, n, phases in [(0.15, 0.8, 32, 0), (0.8, 1, 10, 48)]:
        advance = np.linspace(0, tau / 80, phases + 1)
        offsets = [tips @ matrix(-a * rd / rc).T for a in advance]
        depths = []
        for u in np.linspace(lo, hi, n + 1):
            xy, angle, wall = position(u)
            for phase, shift in zip(advance, offsets):
                v = shift @ matrix(angle).T + xy
                depths.append(penetration(web, outer, v, wall + phase))
        # One drive pitch moves the coupling by one tooth and the
        # runner by two. Allow all 80 shifts plus one for recoil.
        loss = (tip_rate + rim_rate) * (hi - lo) / (2 * n)
        loss += radius * (late_limit if phases else early_limit)
        if phases:
            loss += (outer + radius * rd / rc) * tau / 80 / (2 * phases) + 3 * 81e-6
        print(
            "Barrier interval, minimum depth, certified margin (mm)",
            lo,
            hi,
            min(depths),
            min(depths) - loss,
        )
        assert min(depths) > loss
    assert position(0.15)[2] > 0
    leads, *_ = register(scene)
    (bar,) = solids(scene, "finger", "chrome")
    takeup = collar_bounds(scene, bar)[0]
    hand = np.degrees(tau + leads[3] - takeup)
    print("Seated sweep in displayed space (deg)", hand)
    assert 358.28 < hand < 358.29
    assert leads[3] < half < leads[3] + pitch


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
