"""Could the advancing minute counter turn the sweep on reset?

Run from the repo root. Grant a centered pickup held by the existing
flats. Check the load direction through the first tooth with a released
brake and an unseated hammer. Reset from 16 minutes plus 355 beats.
"""

from math import atan2, degrees, radians, tau

import numpy as np
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import read, seat
from pickup_drive import drive_faces, stop, wrench
from pickup_lap import load_at, static_limit
from pickup_seat import nose_circle, slide_axis
from scipy.optimize import brentq
from scipy.spatial import ConvexHull
from shapely import MultiPoint, Point
from shapely.ops import nearest_points

PROGRAM = """
import {initialClock,push,pose,advance,resetTime,resetBrakeSwing}
from "./src/features/moonwatch/mechanism.ts";
const c=initialClock(36), stop=16*60000+355*1000/6;
push(c,'toggle',0); push(c,'toggle',stop); push(c,'reset',stop+350);
console.log(JSON.stringify(Array.from({length:21},(_,i)=>{
  const progress=.305+i*.0005;
  advance(c,stop+350+1000*resetTime(progress));
  const {rotation:r,coupling,translation}=pose(c);
  if (r.brake!==resetBrakeSwing || c.engaged!==0) throw Error('brake or clutch');
  return {rotation:r,translation,coupling};
})));
"""


def turn(a):
    return rotation(a, False)[:2, :2]


def check(scene):
    poses = read(PROGRAM)
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    (wheel,) = solids(scene, "transfer", "brass")
    nose = body(bar)
    along = slide_axis(collar, bar)
    frame = np.column_stack([along, [-along[1], along[0]]])
    # Force on the pickup turns it counterclockwise, so use the
    # opposite pair of corners. Reflection lets static_limit work in
    # exactly the same sign convention as the lap test.
    mirrored = frame @ np.diag([1.0, -1.0])
    faces = drive_faces(scene, mirrored)
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    v = staff.vertices[:, :2] @ mirrored
    lag = stop(collar, v[ConvexHull(v).vertices], mirrored, 1)
    start = radians(-5) + lag
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    hammer = Surface(scene, "hammerFeet", "brushed")
    heart = Surface(scene, "heart", "brushed")
    runner = Surface(scene, "runner", "brass", 160)
    shoe = Surface(scene, "brake", "dark", contact="brakeShoe")
    coupling = Surface(scene, "coupling", "gold", 60)
    center = transfer.center[:2]
    w0 = poses[0]["rotation"]["transfer"]
    values = []
    max_r = max(
        np.linalg.norm(v.vertices[:, :2], axis=1).max()
        for v in solids(scene, "heart", "brushed")
    )
    (m,) = solids(scene, "brake", "dark", "brakeShoe")
    for p in poses:
        w = p["rotation"]
        counter.place(p)
        delta = seat(counter, transfer, p, 1)
        shoe.place(p)
        coupling.place(p)
        runner.place(p)
        assert abs(w["heart"] - radians(-5)) < 1e-9
        hammer.place(p)
        heart.place(p, start - lag - w["heart"])
        # Subtract motion to any heart position as far as zero.
        heart_gap = distance(hammer.mesh, heart.mesh)

        # Bound the change in brake clearance over ANY rim phase.
        # The rim is contained inside its outer circle.
        shoe_gap = distance(shoe.mesh, runner.mesh)

        base = shoe.center[:2]
        vertices = (m.vertices[:, :2] - base) @ turn(
            w["brake"]
        ).T + shoe.mesh.getTranslation()[:2]
        assert (
            shoe_gap
            >= MultiPoint(vertices).convex_hull.distance(Point(0, 0)) - runner.radius
        )
        shoe_gap = (
            MultiPoint(vertices).convex_hull.distance(Point(0, 0)) - runner.radius
        )
        clutch_gap = (
            np.linalg.norm(coupling.mesh.getTranslation()[:2])
            - coupling.radius
            - runner.radius
        )
        values.append(
            [
                degrees(w0 - w["transfer"] - delta),
                heart_gap - max_r * radians(5),
                shoe_gap,
                clutch_gap,
            ]
        )
    values = np.array(values)
    print(
        "Flank motion and minimum hammer, brake and clutch gaps",
        values.min(axis=0),
        values.max(axis=0),
    )
    assert np.min(values[:, 1:]) > 0.1 and np.min(np.diff(values[:, 0])) >= 0
    # Exact planar limit for clearance to a complete turn of teeth.
    # Circumferential rounding in the asset makes the largest corner
    # radius slightly different from the one that first meets the bar.
    v = np.unique(wheel.vertices[:, :2], axis=0) - center
    R = transfer.radius
    corners = v[np.linalg.norm(v, axis=1) > R - 1e-5]
    hull = MultiPoint(bar.vertices[:, :2]).convex_hull

    def limit(s, radius):
        return hull.distance(Point(center @ turn(s))) - radius

    release = brentq(limit, start, 0, args=(R,))
    print("Absolute clearance boundary at finger angle", degrees(release))
    # Choose the first entering vertex. The next corner of its tooth
    # has a larger polar angle and enters later in clockwise rotation.
    az = np.arctan2(*corners.T[::-1])
    _, nose_center = nose_circle()
    rel = turn(start) @ nose_center - center
    i = np.argmin((az + w0 - atan2(rel[1], rel[0])) % tau)
    rad = np.linalg.norm(corners[i])
    gap = 0.95e-7
    # Find a sample just outside the all-angle clearance boundary.
    # This small margin depends on the exported rounding of the tips.
    end = brentq(limit, start, 0, args=(rad + gap,))
    print(
        "At last active face: excess over R and rotation", rad + gap - R, degrees(end)
    )
    assert -lag < release < end < 0 and limit(end, R) > 0

    def trial(s):
        nose.setRotation(rotation(s, False))
        # At the tangent the instantaneous reaction passes through
        # the transfer axis. Approach from the side opposing the load.
        point = nearest_points(Point(center @ turn(s)), hull)[1]
        rel = turn(s) @ point.coords[0] - center
        a = atan2(rel[1], rel[0])
        hi = (az[i] + w0 - a) % tau

        def clear(travel):
            transfer.mesh.setRotation(rotation(w0 - travel, False))
            return distance(nose, transfer.mesh) - gap

        if s < end:
            assert clear(hi) < 0
            motion = brentq(clear, hi - radians(3), hi, xtol=1e-14)
        else:
            motion = hi
        assert abs(clear(motion)) < 1e-10
        x, n, y = load_at(nose, transfer.mesh)
        np.testing.assert_allclose(
            y, center + turn(w0 - motion) @ corners[i], atol=2e-7, rtol=0
        )
        local = turn(s) @ mirrored
        load = wrench(x @ local, n @ local)
        m = wrench(y - center, -n)[2]
        mu = static_limit(faces, load)
        return [degrees(s), degrees(motion), -load[2], m, mu]

    rows = np.array([trial(s) for s in np.linspace(start, end, 257)])
    print("Pickup, travel, bar arm, wheel arm, friction bound")
    print(rows[[0, -1]])
    print(rows.min(0), rows.max(0))
    assert np.diff(rows[:, 1]).min() > 0 and rows[:, 2].min() > 0.44
    assert rows[:-1, 3].min() > 0 and abs(rows[-1, 3]) < 1e-6
    assert 0.38 < rows[:, 4].max() < 0.39
    assert values[0, 0] < rows[0, 1] < rows[-1, 1] < values[-1, 0]
    # A later strike on the heart can carry the staff to zero while
    # the pickup waits at the tangent. No opposite flat forces motion.
    assert end - lag < 0 and -lag < end < lag
    print("Staff angle at release (deg)", degrees(end - lag))
    # Exclude any missed earlier contact with a different tooth.
    nose.setRotation(rotation(start, False))
    # The finger cannot already be on its reverse flat with all other
    # angles at their displayed values. Let the transfer start where
    # it last pushed the counter. The counter takes up its own play
    # before the transfer begins to turn.
    transfer.mesh.setRotation(rotation(w0, False))
    assert distance(nose, transfer.mesh) <= 0
    counter.place(poses[0])
    initial = -seat(counter, transfer, poses[0], -1)
    g = distance(nose, transfer.mesh)
    assert initial > 0 and g > 0

    # Check the initial take-up directly with the transfer fixed.
    def flank(delta):
        counter.place(poses[0], delta)
        return distance(counter.mesh, transfer.mesh)

    assert flank(0) > 0 and flank(radians(0.5)) <= 0
    mark = brentq(lambda x: flank(x) - 1e-7, radians(0.01), radians(0.5))
    assert all(flank(t) > 0 for t in np.linspace(0, mark, 65))
    assert flank(mark + 1e-6) <= 0
    print("Counter motion to take up backlash (deg)", degrees(mark))
    print("Initial clockwise transfer offset (deg), opening (mm)", degrees(initial), g)
    intervals = [(initial, radians(rows[0, 1]) - 1e-6)]
    while intervals:
        a, b = intervals.pop()
        mid = (a + b) / 2
        transfer.mesh.setRotation(rotation(w0 - mid, False))
        if distance(nose, transfer.mesh) > R * (b - a) / 2:
            continue
        assert b - a > 1e-10
        intervals.extend([(a, mid), (mid, b)])


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
