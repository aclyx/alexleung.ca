"""Can the initially stationary web enter the next space at every start?

Start the shaft at zero. Try an initially centred web and both limits
of passive reset travel on the exported outlines.
Allow motion of the web once a tooth can touch it. Keep
the carrier track, with angular play limited only by fourth-wheel contact.
Run at the repository root with the assembly environment and Shapely 2.
"""

from math import atan2, tau

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import read, seat
from pickup_crest import collar_bounds, register
from pickup_drive import stop
from pickup_seat import slide_axis
from scipy.spatial import ConvexHull

PROGRAM = """
import {initialClock, advance, push, pose, resetTime, clutchPivot, couplingCenter,
        toothEntry, driveRadius, couplingRadius, impulseWindow}
  from "./src/features/moonwatch/mechanism.ts";
function start(t, stop) {
  const c = initialClock(36);
  const reset = [];
  if (stop) {
    push(c, "toggle", 0);
    push(c, "toggle", stop);
    push(c, "reset", stop + 350);
    for (let i = 0; i <= 200; ++i) {
      advance(c, stop + 350 + 1000 * resetTime(i / 200));
      const {rotation: r} = pose(c);
      if (r.heart !== r.sweep || c.engaged !== 0) throw Error("reset in mesh");
      reset.push([r.sweep, r.runner, r.brake]);
    }
  }
  advance(c, t);
  const first = pose(c).rotation.drive;
  push(c, "toggle", t);
  advance(c, t + 108);
  const free = pose(c);
  advance(c, t + (1 - impulseWindow) * 1000 / 6);
  const early = pose(c);
  if (Math.abs(early.rotation.drive - first) > 1e-9)
    throw Error("fourth wheel moved");
  advance(c, t + 60000);
  const {rotation: r} = pose(c);
  if (Math.abs(r.drive - first - 2 * Math.PI) > 1e-9)
    throw Error("missed lap");
  return [early.coupling, r, reset, free.coupling, free.rotation.runner];
}
const trials = [3, 1, 6, 8].map(i => {
  const t = (i === 3 ? 0 : 60000) + i * 1000 / 6;
  return i === 3 ? [i, start(t, 0)] :
    [i, start(t, 0), start(t, 10000), start(t, 50000)];
});
// The first counterexample starts before either reset is possible.
console.log(JSON.stringify([clutchPivot, couplingCenter(0), couplingCenter(toothEntry),
    couplingCenter(1), driveRadius, couplingRadius, trials]));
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


def reset_limits(trial, takeup, reverse):
    """Slide the web only when a returning staff flat overtakes it."""
    beat, (early, w, _, free, turn), *paths = trial
    starts = [0.0]
    for j, (center, pose, reset, _, _) in enumerate(paths):
        # Same input and carrier at restart. The two 60 degree strokes
        # differ only in which working flat can drive the web to zero.
        np.testing.assert_allclose(center, early, rtol=0, atol=1e-12)
        for wheel in ("drive", "coupling", "runner", "sweep"):
            assert abs(pose[wheel] - w[wheel]) < 1e-12
        staff, web, brake = np.array(reset).T
        sign = 1 if j == 0 else -1
        assert abs(staff[0] - sign * tau / 6) < 1e-10
        assert staff[-1] == 0 and np.all(sign * np.diff(staff) < 1e-10)
        assert np.all(brake[1:][np.diff(staff) != 0] > 0)
        # These limits are monotone. Intersect the previous position
        # with each allowed interval, starting anywhere inside the bore.
        ends = staff[0] + np.array([-reverse, 0, takeup])
        for angle in staff[1:]:
            ends = np.clip(ends, angle - reverse, angle + takeup)
        np.testing.assert_allclose(
            ends, takeup if j == 0 else -reverse, atol=1e-12, rtol=0
        )
        starts.append(ends[1])
        print(
            "Reset, displayed and passive end (deg)",
            np.degrees([staff[0], web[-1], ends[1]]),
        )
    return beat, early, w, np.array(starts), free, turn


def capture(scene, setup, trial, takeup, reverse, leads):
    pivot, rest, entry, end, rd, rc = setup
    beat, early, w, initial, free, turn_before = reset_limits(trial, takeup, reverse)
    print("Start phase (beats)", beat)
    pivot = np.array(pivot)
    start = entry - pivot
    turn = polar(end - pivot) - polar(start)
    before = (polar(early - pivot) - polar(start)) / turn
    assert 0.8 < before < 1
    spokes, outer, z = profile(scene, "runner", "brass", 160)
    tips, radius, cz = profile(scene, "coupling", "gold", 60)
    air = np.linalg.norm(free) - outer - radius
    assert air > 0
    print(
        "At 108 ms, tip-circle gap and displayed web (mm, deg)",
        air,
        np.degrees(turn_before),
    )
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
    if beat == 3:
        assert abs(np.degrees(half) - 1.875) < 1e-8
    # Find an interval where each stationary start is still clear
    # but the intervening orientations have already become obstructed.
    split = {3: 0.15, 1: 0.05, 6: 0.05, 8: 0.15}[beat]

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
    stationary = [shapely.Polygon(spokes @ matrix(i).T) for i in initial]
    for u in np.linspace(-0.01, split, 65):
        xy, angle, _ = position(u)
        moving = shapely.Polygon(tips @ matrix(angle).T + xy)
        distances.append([gear.distance(moving) for gear in stationary])
    margin = np.min(distances, axis=0) - tip_rate * (split + 0.01) / 128 - play
    print("Clearance bound to stationary web (mm)", margin)
    assert np.min(margin) > 0

    # At each sample find a coupling vertex strictly inside the
    # runner when its angle is halfway between the two candidate
    # spaces. That same vertex must stay inside for its entire cell.
    wall = position(split)[2]
    spaces = np.floor((initial - wall) / pitch).astype(int) + 1
    assert np.all(np.abs(initial - (wall + (spaces - 0.5) * pitch)) < pitch / 2)
    # The first test uses the original grid. Check the narrower
    # initial overlaps after reset with finer subdivisions.
    count = 32 if beat == 3 else 512
    for lo, hi, n, phases in [(split, 0.8, count, 0), (0.8, 1, 10, 48)]:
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
        # One pitch of the web changes every vertex by < 1e-6 after
        # cyclic permutation (profile). Cover BOTH bounding walls at
        # every candidate space, including the preceding one.
        loss += 1e-6 * max(abs(spaces - 1).max(), abs(spaces).max())
        print(
            "Barrier interval, minimum depth, certified margin (mm)",
            lo,
            hi,
            min(depths),
            min(depths) - loss,
        )
        assert min(depths) > loss
    assert abs(leads[beat] - (half - pitch / 2)) < pitch / 2
    # Re-seat at the actual phase after reset, including variation
    # among nominally identical teeth in the exported float mesh.
    drive = Surface(scene, "drive", "brass", 80)
    coupling = Surface(scene, "coupling", "gold", 60)
    rim = Surface(scene, "runner", "brass", 160)
    pose = {"rotation": w, "coupling": end, "translation": {}}
    drive.place(pose)
    roll = seat(drive, coupling, pose, 1)
    home = -roll * 2 * rim.pitch / coupling.pitch
    loaded = np.array([seat(coupling, rim, pose, -1, home + k * pitch) for k in spaces])
    hand = np.degrees(w["runner"] + loaded - takeup)
    np.testing.assert_allclose(
        hand,
        np.degrees(tau + leads[beat] + pitch * spaces - takeup),
        atol=0.0001,
        rtol=0,
    )
    print(
        "Only possible space indices and corresponding seated hand (deg)", spaces, hand
    )
    if beat == 3:
        assert position(0.15)[2] > 0
        assert 358.28 < hand[0] < 358.29
        assert leads[3] < half < leads[3] + pitch
    else:
        assert spaces[1] == spaces[0] + 1 and spaces[2] == spaces[0] - 1
        assert hand[1] > 360 and hand[2] < 358.44
        np.testing.assert_allclose(hand[1] - hand[2], 4.5, atol=0.0001, rtol=0)


def check(scene):
    *setup, trials = read(PROGRAM)
    leads, *_ = register(scene)
    (bar,) = solids(scene, "finger", "chrome")
    takeup = collar_bounds(scene, bar)[0]
    # Verify the reverse bank on the exported flats as well.
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (collar,) = solids(scene, "finger", "silver")
    web = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    along = slide_axis(collar, bar)
    frame = np.column_stack((along, [-along[1], along[0]]))
    v = staff.vertices[:, :2] @ frame
    reverse = stop(web, v[ConvexHull(v).vertices], frame, 1)
    print("Opposite bank limits (deg)", np.degrees([-reverse, takeup]))
    assert 2.418 < np.degrees(reverse) < 2.422
    for trial in trials:
        capture(scene, setup, trial, takeup, reverse, leads)


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
