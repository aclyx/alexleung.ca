"""Can one radial position serve both reverse reset and the next minute?

Run at repo root in the assembly environment. Keep the indexed transfer
motion over the last tooth, allow free rotation at the staff. No inertia
model. Condition on no independent kick ahead of that tooth at 0.522.
"""

from math import degrees, radians

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import read, seat
from pickup_lap import load_at
from pickup_rock import room
from pickup_seat import nose_circle, slide_axis
from recorder_faces import section
from scipy.optimize import brentq
from shapely import Point


def turn(t):
    return rotation(t, False)[:2, :2]


def check(scene):
    rows = read("""
    import {initialClock, push, pose, advance, resetTime, heartReset, resetBrakeSwing}
      from "./src/features/moonwatch/mechanism.ts";
    const c=initialClock(36), stop=6*60000+355*1000/6;
    push(c,'toggle',0); push(c,'toggle',stop); push(c,'reset',stop+350);
    console.log(JSON.stringify([.39,.405,.522,.539].map(progress=>{
      advance(c,stop+350+1000*resetTime(progress));
      const {rotation:r}=pose(c);
      if (r.brake!==resetBrakeSwing || c.engaged!==0) throw Error('brake or clutch');
      // A test heart released at -45° gives the negative stop for the same hammer.
      const limit=heartReset(52.5,progress).seconds;
      return {progress,rotation:{...r,heart:limit},translation:{}};
    })));
    """)
    (bar,) = solids(scene, "finger", "chrome")
    (wheel,) = solids(scene, "transfer", "brass")
    nose = body(bar)
    hammer = Surface(scene, "hammerFeet", "brushed")
    heart = Surface(scene, "heart", "brushed")
    minute = Surface(scene, "minuteHeart", "brushed")
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    center = transfer.center[:2]
    transfer.mesh.setTranslation(transfer.center)

    # At the start of backdrive the hammer has substantial headroom.
    lo, hi = [p["rotation"]["transfer"] for p in rows[:2]]
    arms = []
    phases = []
    hammer.place(rows[1])
    for angle in np.radians(np.arange(-5, -9.6, -0.5)):
        nose.setRotation(rotation(angle, False))
        heart.place(rows[1], angle - rows[1]["rotation"]["heart"])
        assert distance(hammer.mesh, heart.mesh) > 0

        def gap(phi):
            transfer.mesh.setRotation(rotation(phi, False))
            return distance(nose, transfer.mesh) - 0.95e-7

        end = next(phi for phi in np.linspace(lo, hi, 181) if gap(phi) < 0)
        value = brentq(gap, lo, end, xtol=1e-13)
        gap(value)
        x, n, y = load_at(nose, transfer.mesh)
        torque = x[0] * n[1] - x[1] * n[0]
        assert torque < 0 and lo < value < hi
        arms.append(torque)
        phases.append(degrees(value))
        lo = value

    print(
        "CCW transfer at first/last CW contact, arm extrema",
        phases[0],
        phases[-1],
        min(arms),
        max(arms),
    )
    # A small coast after backdrive would clear every transfer phase.
    # Use the whole nose projection, including the bevels.
    hull = shapely.MultiPoint(bar.vertices[:, :2]).convex_hull
    clear = hull.distance(Point(center @ turn(radians(-9.75)))) - transfer.radius
    assert clear > 0.00027
    print("At -9.75 deg, gap to swept transfer circle (mm)", clear)

    def counter_barriers(gold, wheel, counter, transfer, angles, limits):
        # A material point on the fixed transfer boundary pierces the
        # rotating counter. Its radius in counter coordinates bounds its
        # displacement to the nearest angular sample. Ignore distant edges.
        a = counter.center[:2]
        b = transfer.center[:2]
        z0 = max(gold.bounds[0, 2], wheel.bounds[0, 2])
        z1 = min(gold.bounds[1, 2], wheel.bounds[1, 2])
        assert z0 < z1
        gear, holes = section(gold, a, (z0 + z1) / 2)
        gear = gear.difference(shapely.union_all(holes))
        shapely.prepare(gear)
        rim, _ = section(wheel, b, (z0 + z1) / 2)
        teeth = np.asarray(rim.exterior.coords)
        samples = np.linspace(min(angles) - 1e-6, max(angles) + 1e-6, 161)
        loss = (samples[1] - samples[0]) * counter.radius / 2
        bounds = []
        for v in limits:
            points = teeth @ turn(radians(v)).T + b - a
            points = points[np.linalg.norm(points, axis=1) < counter.radius]
            depths = []
            for phase in samples:
                xy = points @ turn(phase)
                inside = xy[shapely.contains_xy(gear, *xy.T)]
                depths.append(
                    shapely.distance(gear.boundary, shapely.points(inside)).max()
                )
            bounds.append(min(depths) - loss)
        print(
            "Counter interval (deg), loss and penetration margins (mm)",
            np.degrees(samples[[0, -1]]),
            loss,
            bounds,
        )
        assert min(bounds) > 0.004

    # In the frame rotating with the pickup, follow one corner of the
    # advancing tooth. At some instant it crosses the positive slot axis.
    (collar,) = solids(scene, "finger", "silver")
    along = slide_axis(collar, bar)
    frame = np.column_stack([along, [-along[1], along[0]]])
    z, dz, lean, yaw, travel, side = room(scene, bar, collar, frame)
    vertices = np.unique(wheel.vertices[:, :2], axis=0) - center
    # At -18 degrees this corner is the one nearest the staff.
    corner = vertices[
        np.argmin(np.linalg.norm(vertices @ turn(radians(-18)).T + center, axis=1))
    ]
    assert abs(np.linalg.norm(corner) - transfer.radius) < 1e-5

    def vertex(v):
        return (center + turn(radians(v)) @ corner) @ frame

    def barrier(angles):
        return np.array([degrees(np.arctan2(*vertex(v)[::-1])) for v in angles])

    limits = (-21, -12.9)
    # The radius squared is convex here: center dot rotated corner < 0.
    # Its bearing decreases because that dot plus r² is also negative.
    # Bound both over the full interval using the first endpoint.
    assert (
        center @ turn(radians(limits[0])) @ corner
        + np.linalg.norm(center) * transfer.radius * radians(limits[1] - limits[0])
        + transfer.radius**2
        < 0
    )
    assert min(vertex(v)[0] for v in limits) > 2
    p0, p1 = rows[-2:]
    for p in (p0, p1):
        hammer.place(p)
        heart.place(p, 1e-6)
        assert distance(hammer.mesh, heart.mesh) > 0
        heart.place(p, -1e-6)
        assert distance(hammer.mesh, heart.mesh) <= 0
        minute.place(p, -1e-6)
        assert distance(hammer.mesh, minute.mesh) > 0
        minute.place(p, 1e-6)
        assert distance(hammer.mesh, minute.mesh) <= 0
        counter.place(p)
        base = p["rotation"]["transfer"]
        angles = np.degrees([base + seat(counter, transfer, p, s) for s in (-1, 1)])
        assert -21 < angles.min() < angles.max() < -12.9
        lim = degrees(p["rotation"]["heart"])
        print(
            "Reset fraction, transfer flanks, negative hammer limit, blocked pickup",
            p["progress"],
            angles,
            lim,
            barrier(angles),
        )
        if p is p0:
            assert -5 + degrees(yaw) < min(barrier(angles)) and lim < -10
        else:
            assert lim - degrees(yaw) > max(barrier(angles))

    (gold,) = solids(scene, "counter", "gold")
    counter_barriers(
        gold,
        wheel,
        counter,
        transfer,
        [p["rotation"]["counter"] for p in (p0, p1)],
        limits,
    )

    # At that crossing an inscribed disk in the bar midplane stays
    # within the wheel slab. Its center can miss the ray only slightly.
    blade, holes = section(bar, [0, 0], z)
    assert not holes
    _, tip = nose_circle()
    L = np.linalg.norm(tip)
    assert blade.contains(Point(tip)) and abs(tip @ frame[:, 1]) < 1e-8
    disk = blade.exterior.distance(Point(tip)) * np.cos(lean)
    reach = np.linalg.norm(bar.vertices[:, :2], axis=1).max() + np.hypot(travel, side)
    error = reach * (1 - np.cos(lean)) + 1e-8
    assert dz + reach * np.sin(lean) < min(abs(wheel.bounds[:, 2] - z))
    assert np.all(
        wheel.face_normals[np.ptp(wheel.triangles[:, :, 2], axis=1) > 0, 2] == 0
    )
    near = np.linalg.norm(center) - transfer.radius
    far = max(np.linalg.norm(vertex(v)) for v in limits)
    assert near > L + travel + error
    withdraw = L - error + np.sqrt(disk**2 - (side + error) ** 2) - far
    assert withdraw > 0.008
    print("Farthest corner, required radial withdrawal (mm)", far, withdraw)

    # After reset the counter must reach its half pitch again. Even if
    # the hand may overrun, what radial reach is needed on the driving
    # flank? Give the finger every orientation about the staff axis.
    p = {
        "rotation": {"counter": counter.pitch / 2, "transfer": -transfer.pitch / 2},
        "translation": {},
    }
    counter.place(p)
    phi = p["rotation"]["transfer"] + seat(counter, transfer, p, -1)
    outer, _ = section(wheel, center, z)
    target = outer.distance(Point(-center @ turn(phi)))
    depth = max(abs(bar.bounds[:, 2] - z))
    assert min(bar.vertices[:, :2] @ along) > travel

    def radial_gap(pull):
        # Projected tilt contracts the in-plane vector, with extra
        # horizontal displacement from the finite bar thickness.
        radius = np.linalg.norm(bar.vertices[:, :2] - along * pull, axis=1).max()
        return target - radius - side - depth * np.sin(lean)

    limit = brentq(lambda t: radial_gap(t) - 0.0006, 0, withdraw)
    assert withdraw - limit > 0.004
    print(
        "Crest distance, gap if held, maximum remaining withdrawal and minimum outward recovery (mm)",
        target,
        radial_gap(withdraw),
        limit,
        withdraw - limit,
    )


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
