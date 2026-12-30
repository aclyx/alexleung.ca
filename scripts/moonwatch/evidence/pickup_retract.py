"""Can a transfer tooth push the fully extended pickup inward on reset?

Hold the sweep at -5 degrees. Grant axial compression and distributed
fork pressure as in pickup_sliding.py. Use a frictionless nose and kinetic
friction opposing pure inward motion. No periodic restoration is imposed.
"""

from math import atan2, degrees, radians, tau

import numpy as np
import shapely
import trimesh
from backing_support import backing_loads
from chrono_bridge import MODEL, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import read, seat
from pickup_drive import drive_faces, stop, wrench
from pickup_lap import load_at, static_limit
from pickup_seat import bore
from pickup_sliding import Trial
from recorder_faces import section
from scipy.optimize import brentq
from scipy.spatial import ConvexHull
from shapely import MultiPoint, Point
from shapely.ops import nearest_points

PROGRAM = """
import {initialClock,push,pose,advance,resetTime,resetBrakeSwing}
  from "./src/features/moonwatch/mechanism.ts";
console.log(JSON.stringify([16,6].map(n=>{
  const c=initialClock(36), t=n*60000+355*1000/6;
  push(c,"toggle",0); push(c,"toggle",t); push(c,"reset",t+350);
  return [0,n===16 ? .305 : .39,n===16 ? .315 : .405, .55].map(f=>{
    advance(c,t+350+1000*resetTime(f));
    const {rotation:r}=pose(c);
    if (f && (r.brake!==resetBrakeSwing || c.engaged!==0)) throw Error('brake or clutch');
    return {rotation:r,translation:{}};
  });
})));
"""


def turn(a):
    return rotation(a, False)[:2, :2]


def bearing(v):
    return atan2(v[1], v[0])


def check(scene):
    m = Trial(scene)
    along = m.frame[:, 0]
    (bar,) = solids(scene, "finger", "chrome")
    (ring,) = solids(scene, "finger", "silver")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (gear,) = solids(scene, "transfer", "brass")
    nose = body(bar)
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    center = transfer.center[:2]
    z = ring.bounds[:, 2].mean()
    disk, holes = section(bar, np.zeros(2), z)
    assert not holes
    teeth, _ = section(gear, center, z)
    rim = np.asarray(teeth.exterior.coords)
    swept = MultiPoint(bar.vertices[:, :2]).convex_hull
    v = staff.vertices[:, :2] @ m.frame
    v = v[ConvexHull(v).vertices]
    lag = stop(ring, v, m.frame, 1)
    reverse = stop(ring, v, m.frame, -1)
    # The mirrored end differs by less than 1e-8 model mm.
    # Use the common available extension and verify angular freedom.
    planes = bore(ring)
    normals = planes[:, :2] @ m.frame
    ends = normals[:, 0] < -1e-6

    def maximum(a):
        limit = v @ turn(a).T @ normals.T + planes[:, 2]
        return np.min(limit[:, ends] / normals[ends, 0])

    end = min(maximum(lag), maximum(-reverse))
    assert 0 <= m.end - end < 1e-8
    assert min(map(maximum, np.linspace(-reverse, lag, 129))) >= end - 1e-12

    def gap(phi, a, s):
        rot = rotation(a, False)
        nose.setRotation(rot)
        nose.setTranslation(rot @ np.r_[s * along, 0])
        transfer.mesh.setRotation(rotation(phi, False))
        return distance(nose, transfer.mesh)

    def all_clear(a, radius):
        return brentq(
            lambda s: swept.distance(Point(center @ turn(a) - s * along)) - radius,
            -end,
            end,
        )

    def approach_case(side, held, early, late):
        print("Transfer motion", "CW, minute 16" if side < 0 else "CCW, minute 6")
        start = held["rotation"]["transfer"]
        sweep = held["rotation"]["heart"]
        assert all(
            abs(p["rotation"]["heart"] - radians(-5)) < 1e-9
            for p in (held, early, late)
        )
        counter.place(held)
        for k in (-1, 1):
            transfer.place(held, k * radians(0.16))
            assert distance(counter.mesh, transfer.mesh) <= 0
        # Find a point on the actual transfer rim inside the nose and
        # bound all movement in the current tooth space and angular play.
        points = (rim @ turn(start).T + center) @ turn(sweep) - end * along
        inner = points[shapely.contains_xy(disk, *points.T)]
        depth = shapely.distance(disk.boundary, shapely.points(inner))
        margin = (
            depth.max()
            - transfer.radius * radians(0.16)
            - np.linalg.norm(inner + end * along, axis=1).max() * radians(0.10)
        )
        print(
            "Minimum interference at displayed counter and full extension (mm)", margin
        )
        assert margin > 0.003 and max(lag, reverse) < radians(0.10)

        # Allow another initial counter angle. Start with the contacting
        # tooth clear, then find the first loaded flank on the approach.
        # For CCW backdrive this includes travel before the displayed stop.
        def entry(a):
            origin = start - radians(6)

            def f(u):
                return gap(origin + side * u, a, end) - 0.95e-7

            assert f(0) > 0
            hi = next(u for u in np.radians(np.arange(0.125, 18, 0.125)) if f(u) < 0)
            root = brentq(f, hi - radians(0.125), hi, xtol=1e-13)
            # Reject an earlier tooth through a microradian before
            # entry using the maximum arc of any transfer point.
            pending = [(0.0, root - 1e-6)]
            while pending:
                lo, hi = pending.pop()
                mid = (lo + hi) / 2
                if f(mid) < transfer.radius * (hi - lo) / 2:
                    assert hi - lo > 1e-9
                    pending.extend([(lo, mid), (mid, hi)])
            return origin + side * root

        # Determine the torque at both limits before choosing the
        # active bank. The 16 minute trial loads the opposite corners.
        approach = {}
        for a in (sweep - lag, sweep + reverse):
            phi = approach[a] = entry(a)
            gap(phi, a, end)
            x, n, _ = load_at(nose, transfer.mesh)
            assert side * wrench(x, n)[2] < -1.8
        angle = sweep + reverse if side < 0 else sweep - lag
        phi = approach[angle]
        mirror = np.diag([1.0, side])
        axes = turn(angle) @ m.frame @ mirror
        faces = drive_faces(scene, m.frame @ mirror)
        # Reflect the transverse axis if the nose moment is positive.
        # In this frame resisting flat moments are always positive.
        transfer.mesh.setRotation(rotation(phi, False))
        p = {
            "rotation": {
                "transfer": phi,
                "counter": held["rotation"]["counter"]
                - (phi - start) * counter.pitch / transfer.pitch,
            },
            "translation": {},
        }
        ci = p["rotation"]["counter"] + seat(transfer, counter, p, -side)
        print(
            "Entry transfer offset, counter, pickup (deg)",
            np.degrees([phi - start, ci, angle]),
        )
        assert side * (late["rotation"]["counter"] - ci) < 0
        if side < 0:
            assert early["rotation"]["counter"] < ci
        else:
            # This contact would precede even the first displayed
            # counter position by about 0.201 degrees.
            assert 0.20 < degrees(ci - early["rotation"]["counter"]) < 0.21

        # Keep pressure and all in-plane forces at the same reference
        # height as in the outward trial. Fork and backing friction now
        # act outward. Their centroid y coordinates coincide.
        def probe(travel):
            theta = phi + side * radians(travel)
            s = (
                end
                if travel == 0
                else brentq(
                    lambda s: gap(theta, angle, s) - 0.95e-7, -end, end, xtol=1e-13
                )
            )
            gap(theta, angle, s)
            x, n, y = load_at(nose, transfer.mesh)
            assert disk.boundary.distance(Point(x @ turn(angle) - s * along)) < 2e-7
            assert teeth.boundary.distance(Point((y - center) @ turn(theta))) < 2e-7
            load = wrench(x @ axes, n @ axes)
            arm = wrench((y - center) @ axes, -n @ axes)[2]
            cp = m.field(angle, s)[0] @ mirror

            def forces(mu, back):
                rays = np.array(
                    [wrench(p, n + [mu, 0]) for p, n in zip(*faces, strict=True)]
                ).T
                top = cp + [m.h / 2 * (0.20 - back), 0]
                assert min(backing_loads(top, m.support)) > 0
                drag = wrench(cp, [0.20, 0]) + wrench(top, [back, 0])
                matrix = np.column_stack((rays, load))
                solution = np.linalg.solve(matrix, -drag)
                assert np.linalg.norm(matrix @ solution + drag) < 1e-10
                return solution

            if travel == 0:
                # For sticking, the two flats can resist the nose by
                # themselves. Static pressure patches need no shear.
                limit = static_limit(faces, load)
                print(
                    "Signed pickup arm, critical flat friction", load[2] * side, limit
                )
                assert 0.05 < limit < 0.06
                for back in (0, 0.02):
                    trial = forces(0.10, back)
                    print("Back friction, inward kinetic solution", back, trial)
                    assert trial[2] < 0
            return np.r_[s, arm, forces(0.04, 0.02), forces(0.05, 0.02)]

        # Find the first approaching tooth corner's exact radial limit
        # separately. Contact probes back off 0.000000095 model mm.
        limit = all_clear(angle, transfer.radius)
        q = nearest_points(swept, Point(center @ turn(angle) - limit * along))[0]
        world = turn(angle) @ (np.asarray(q.coords[0]) + limit * along)
        vertices = np.unique(gear.vertices[:, :2], axis=0) - center
        corners = vertices[np.linalg.norm(vertices, axis=1) > transfer.radius - 1e-5]
        phase = (
            side * (bearing(world - center) - np.arctan2(*corners.T[::-1]) - phi) % tau
        )
        corner = corners[np.argmin(phase)]
        first = all_clear(angle, np.linalg.norm(corner))
        q = nearest_points(swept, Point(center @ turn(angle) - first * along))[0]
        world = turn(angle) @ (np.asarray(q.coords[0]) + first * along)
        d = side * (bearing(world - center) - bearing(corner) - phi) % tau
        assert gap(phi + side * d, angle, first - 1e-7) > 0
        assert gap(phi + side * d, angle, first + 1e-7) <= 0
        print(
            "First limiting travel (deg), slide, all-angle limit (mm)",
            degrees(d),
            first,
            limit,
        )
        travel = np.r_[
            np.arange(56) / 100, np.arange(0.56, 1.98, 0.025), degrees(d) - 0.0001
        ]
        values = np.array([probe(u) for u in travel])
        assert np.max(np.diff(values[:, 0])) < 0 and np.max(values[:, 1]) < 0, (
            np.max(np.diff(values[:, 0])),
            np.max(values[:, 1]),
        )
        force = values[:, [4, 7]]
        print(
            "Load ratios at .04 and .05, entry and sampled maxima",
            force[0],
            force.max(0),
        )
        assert force.min() > 0
        if m.joined:
            expected = [1.38186, 4.47832] if side < 0 else [1.66028, 6.99042]
        else:
            expected = [1.38930, 4.50889] if side < 0 else [1.65220, 6.94845]
        np.testing.assert_allclose(force[0], expected, atol=1e-4, rtol=0)
        assert np.all(force.max(0) > force[0])
        normals = values[:, [2, 3, 5, 6]]
        if side < 0:
            fail = np.flatnonzero(normals.min(1) < 0)[0]
            print(
                "Last supported and first failed slides", values[fail - 1 : fail + 1, 0]
            )
            assert (
                -0.01855 < values[fail, 0] < -0.0182 and normals[fail, [0, 2]].max() < 0
            )
        else:
            print("Minimum flat reaction", normals.min())
            assert normals.min() > 0.1
        assert 0 <= first - limit < 1e-7

    for side, (held, early, late, _) in zip([-1, 1], read(PROGRAM), strict=True):
        approach_case(side, held, early, late)


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
