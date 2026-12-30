"""All web angles during brake travel and both passive reset directions."""

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, distance, solids
from chrono_states import Surface
from pickup_capture import matrix
from pickup_chain import read
from pickup_crest import collar_bounds
from pickup_drive import stop
from pickup_flanks import cross
from pickup_seat import slide_axis
from scipy.spatial import ConvexHull

PROGRAM = """
import {initialClock,push,pose,advance,resetTime,brakeSwing,resetBrakeSwing,
        couplingCenter} from "./src/features/moonwatch/mechanism.ts";
const times=[10000,50000,5000/6,355000/6,361000/6,359000/6];
const trials=times.map(stop=>{
  const c=initialClock(36);
  push(c,'toggle',0); push(c,'toggle',stop); push(c,'reset',stop+350);
  return Array.from({length:61},(_,i)=>{
    advance(c,stop+350+1000*resetTime(i/60));
    const {rotation:r}=pose(c);
    if (c.engaged!==0 || r.heart!==r.sweep) throw Error('withdrawal or shaft');
    return [r.heart,r.brake];
  });
});
console.log(JSON.stringify([brakeSwing,resetBrakeSwing,couplingCenter(0),trials]));
"""


def check(scene):
    running, reset, park, trials = read(PROGRAM)
    rim = Surface(scene, "runner", "brass", 160)
    wheel = Surface(scene, "coupling", "gold", 60)
    for part in (rim, wheel):
        for m in solids(scene, part.name):
            r = np.linalg.norm(m.vertices[:, :2] - part.center[:2], axis=1)
            assert r.max() <= part.radius + 1e-10
    b = axis(scene, "brake")
    (shoe,) = solids(scene, "brake", "dark", "brakeShoe")
    x = shoe.vertices[:, :2] - b
    # Half the derivative of |b + R(t)x| squared is cross(R(t)x,b).
    # It is linear in x, and positive at both ends of a sub-pi
    # interval means positive throughout by sine interpolation.
    assert 0 < running < reset < np.pi
    assert min(cross(x @ matrix(t).T, b).min() for t in (0, reset)) > 0

    def radial(t):
        # Separate triangles preserve the concavity of the shoe.
        xy = x @ matrix(t).T + b
        faces = shapely.polygons(xy[shoe.faces])
        return shapely.distance(faces, shapely.Point(0, 0)).min() - rim.radius

    margins = [float(radial(t)) for t in (0, running, reset)]
    print("Shoe to complete swept circle, stop, run and reset", margins)
    assert min(margins) > 0 and min(margins[1:]) > 0.12
    # Bound even a translated brake on the fixed cylindrical shoulder.
    # Intersect the unchamfered band of both walls at a common height.
    (shoulder,) = [
        m
        for m in solids(scene, "bridge", "steel")
        if m.bounds[0, 2] < 3.0 < m.bounds[1, 2]
        and np.max(np.linalg.norm(m.vertices[:, :2] - b, axis=1)) < 0.54
    ]
    (lever,) = solids(scene, "brake", "brushed", "brakeLever")

    def section(mesh):
        lines = mesh.section([0, 0, 1], [*b, 3.0]).discrete
        holes = [shapely.Polygon(line[:, :2] - b) for line in lines]
        assert all(h.is_valid for h in holes) and len(holes) == 2
        return sorted(holes, key=shapely.area)

    _, post = section(shoulder)
    bore, _ = section(lever)
    center = shapely.Point(0, 0)
    assert post.contains(center) and bore.contains(post)
    inset = post.exterior.distance(center)
    play = np.linalg.norm(bore.exterior.coords, axis=1).max() - inset
    print("Brake translation bound and remaining reset gap", play, margins[-1] - play)
    assert 0 < play < 0.03
    # The brass is the widest part of the web. Exclude the staff
    # and its pivots, which rotate with the heart.
    feet = min(
        m.bounds[0, 2] for name in ("hammer", "hammerFeet") for m in solids(scene, name)
    )
    high = max(
        m.bounds[1, 2]
        for m in solids(scene, "runner")
        if np.max(np.linalg.norm(m.vertices[:, :2], axis=1)) > 1.0
    )
    for part in solids(scene, "brake"):
        if part.bounds[0, 2] > high or np.array_equal(part.bounds, shoe.bounds):
            continue
        # Even the motion of the most distant corner cannot close
        # the radial gap to the stud or the lower yoke.
        xy = part.vertices[:, :2]
        dist = shapely.convex_hull(shapely.multipoints(xy)).distance(center)
        assert dist - reset * np.linalg.norm(xy - b, axis=1).max() - play > rim.radius
    separation = np.linalg.norm(park) - rim.radius - wheel.radius
    print("Hammer z and withdrawn coupling radial margins", feet - high, separation)
    assert feet - high > 0.039 and separation > 0.10
    # Negative control for detecting contact on the original teeth.
    brake = Surface(scene, "brake", "dark", contact="brakeShoe")
    for w in [-0.04, 0.0, 0.04]:
        p = {"translation": {}, "rotation": {"runner": w, "brake": 0}}
        rim.place(p)
        brake.place(p)
        assert distance(brake.mesh, rim.mesh) >= margins[0] - 1e-8
        brake.place(p, np.radians(-0.03))
        assert distance(brake.mesh, rim.mesh) <= 0

    (bar,) = solids(scene, "finger", "chrome")
    front = collar_bounds(scene, bar)[0]
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (collar,) = solids(scene, "finger", "silver")
    body = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    along = slide_axis(collar, bar)
    frame = np.column_stack((along, [-along[1], along[0]]))
    v = staff.vertices[:, :2] @ frame
    back = stop(
        body,
        v[ConvexHull(v).vertices],
        frame,
        1,
    )
    for j, trial in enumerate(trials):
        shaft, angles = np.array(trial).T
        # Grant any initial position, even if the stopped brake,
        # outgoing clutch or partial reset moved the web earlier.
        k = np.flatnonzero(angles == reset)[0]
        assert np.all(angles[k:] == reset) and shaft[-1] == 0
        sign = np.sign(shaft[k])
        assert np.all(sign * np.diff(shaft[k:]) <= 1e-10)
        margin = abs(shaft[k]) - front - back
        assert (margin > 0) == (j < 4)
        ends = shaft[k] + np.array([-back, front])
        for a in shaft[k + 1 :]:
            ends = np.clip(ends, a - back, a + front)
        print(
            "Remaining shaft angle, excess over play, final leads (deg)",
            np.degrees([shaft[k], margin, *ends]),
        )
        if margin < 0:
            # A one-degree stroke cannot erase all initial phases.
            assert np.ptp(ends) > np.radians(3.8)
            continue
        np.testing.assert_allclose(
            ends, front if sign > 0 else -back, atol=1e-10, rtol=0
        )


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
