"""Can a released counter or a tooth on reset restore the sliding pickup?

Run at the repository root in the assembly environment with Shapely 2
and SciPy. Test both transfer directions, including sustained sliding
on either flank at a fixed finger angle. Impacts are excluded.
"""

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import read, seat
from pickup_crest import collar_bounds
from pickup_drive import wrench
from pickup_fork import reset_strokes
from pickup_lap import extension, load_at
from pickup_seat import slide_axis
from scipy.optimize import brentq
from shapely.geometry.polygon import orient


def release(scene, bar, frame, stop):
    wheel = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)

    def travel(fraction, side):
        p = {
            "rotation": {
                "counter": fraction * counter.pitch,
                "transfer": -fraction * wheel.pitch,
            },
            "translation": {},
        }
        counter.place(p)
        return fraction * wheel.pitch - seat(counter, wheel, p, side)

    crest = travel(0.5, -1)
    parked = travel(1, 1)
    print(
        "Transfer travel from crest to opposite seat (deg)", np.degrees(parked - crest)
    )
    def overshoot_trial(slide):
        probe = body(bar.copy().apply_translation(np.r_[frame[:, 0] * slide, 0]))

        def gap(turn):
            wheel.mesh.setRotation(rotation(-turn, False))
            return distance(probe, wheel.mesh)

        def approach(angle):
            probe.setRotation(rotation(angle, False))
            return gap(crest) - 1e-7

        # Hold the incoming pickup at the crest and let the counter
        # run on beyond its seat. Locate the next obstructing tooth.
        angle = brentq(approach, *np.radians([-9, -0.7 if not slide else -1.5]))
        probe.setRotation(rotation(angle, False))
        hit = parked
        while gap(hit) > 0:
            hit += wheel.pitch / 72
            assert hit < parked + wheel.pitch
        arrived = brentq(lambda z: gap(z) - 1e-7, parked, hit)
        assert gap(arrived + 1e-5) <= 0
        # The entire open interval also covers the reverse path.
        pending = [(crest, arrived)]
        while pending:
            lo, hi = pending.pop()
            mid = (lo + hi) / 2
            if gap(mid) <= wheel.radius * (hi - lo) / 2:
                assert hi - lo > 1e-10
                pending.extend([(lo, mid), (mid, hi)])

        def reaction(turn):
            gap(turn)
            a, normal, b = load_at(probe, wheel.mesh)
            radial = rotation(angle, False)[:2, :2] @ frame[:, 0]
            # Unit clockwise wheel speed. A negative approach rate
            # closes contact on the stationary finger.
            d = b - wheel.center[:2]
            rate = np.array([d[1], -d[0]]) @ (-normal)
            return normal @ radial, wrench(a, normal)[2], rate

        first, second = reaction(crest), reaction(arrived)
        assert first[0] < 0 and first[1] < 0 and first[2] > 0
        assert second[0] < 0 and second[1] > 0 and second[2] < 0

        # Seat the counter as driver against the stationary transfer.
        # Express the new lift as a fraction of the crest displacement,
        # without assuming a spring law or available energy.
        base = counter.pitch * arrived / wheel.pitch
        p = {"rotation": {"counter": base}, "translation": {}}
        angle_out = base + seat(wheel, counter, p, 1)
        lift = read(f"""
          import {{jumperAngle as j}} from "./src/features/moonwatch/mechanism.ts";
          console.log(JSON.stringify((j({float(angle_out)})-j(0))/(j(Math.PI/30)-j(0))));
        """)
        print(
            "Slide, incoming and overshoot reactions (radial, arm, rate)",
            slide,
            first,
            second,
        )
        print(
            "Transfer and counter overshoot (deg), rocker lift fraction",
            np.degrees([arrived - parked, angle_out - counter.pitch]),
            lift,
        )
        overshoot = np.degrees(angle_out - counter.pitch)
        if slide:
            assert 1.69 < overshoot < 1.70
            assert 0.52 < lift < 0.53
        else:
            assert 3.03 < overshoot < 3.04
            assert 0.78 < lift < 0.79

    overshoot_trial(0)
    overshoot_trial(stop)


def sliding(scene, bar, frame, angle_limit, travel, lateral):
    (teeth,) = solids(scene, "transfer", "brass")
    c = axis(scene, "transfer") @ frame
    span = np.linalg.norm(c)
    radius = np.linalg.norm(
        teeth.vertices[:, :2] - axis(scene, "transfer"), axis=1
    ).max()
    lower = span - radius

    # Work in the fixed slot frame. Enclose the whole permitted
    # travel including the outer stop, and all accessible normal cones.
    faces = shapely.polygons(bar.triangles[:, :, :2])
    outline = shapely.union_all(faces[shapely.area(faces) > 0])
    assert outline.equals(outline.convex_hull)
    assert outline.covers(shapely.MultiPoint(bar.vertices[:, :2]))
    xy = np.array(orient(outline).exterior.coords) @ frame
    assert xy[:, 0].min() > travel
    vertices = np.hypot(xy[:, 0] + travel, abs(xy[:, 1]) + lateral)
    reachable = np.maximum(vertices[1:], vertices[:-1]) >= lower
    dx, dy = np.diff(xy, axis=0)[reachable].T
    normals = np.c_[dy, -dx] / np.hypot(dx, dy)[:, None]
    assert normals[:, 0].min() > 0.19
    reach = vertices.max()
    # Bound the angle between the outward slide and the ray from
    # any contact to the wheel center. First use the triangle of
    # centers and contact, then allow the width of the entire bar.
    beta = np.arccos((span**2 - radius**2 - reach**2) / (2 * radius * reach))
    beta += np.arcsin((abs(xy[:, 1]).max() + lateral) / lower)
    print(
        "Maximum ray angle (deg), minimum friction for outward power",
        np.degrees(beta),
        1 / np.tan(beta),
    )
    assert 1 / np.tan(beta) > 2.96

    # Only the lands and their end corners can supply a normal
    # this close to the ray. Each flat has constant support. At
    # vertices grant every normal, including both limiting normals.
    lo, hi = bar.bounds[:, 2]
    assert teeth.bounds[0, 2] < lo < hi < teeth.bounds[1, 2]
    tri = teeth.triangles
    z = tri[:, :, 2]
    sides = (z.max(axis=1) > lo) & (z.min(axis=1) < hi)
    assert np.all(teeth.face_normals[sides, 2] == 0)
    a = tri[sides, 0, :2] - axis(scene, "transfer")
    rho = np.linalg.norm(teeth.vertices[:, :2] - axis(scene, "transfer"), axis=1)
    support = (a * teeth.face_normals[sides, :2]).sum(axis=1)
    minimum = span - reach
    land = support[support >= minimum * np.cos(beta)]
    assert len(land) == 40
    closest = min(rho[rho >= minimum].min(), land.min())

    # During the 13 passes the runner is at -5 degrees. With
    # clockwise transfer, outward friction would require n_y<0
    # and a point ABOVE the transfer center. The adjacent edges
    # bound all corners with a negative normal component as well.
    theta = np.arctan2(c[1], c[0]) + np.radians(5)
    y = span * np.sin(theta + np.array([-angle_limit, angle_limit]))
    rows = np.stack((xy[1:], xy[:-1]), axis=1)[reachable]
    below = rows[normals[:, 1] < 0, :, 1].max() + lateral
    print("Highest available negative-normal point and center range (mm)", below, y)
    assert below < y.min()
    # Grant reversal. A candidate must now have n_y>0 and be
    # below the center. Bound the normal slope by the ray slope.
    dy_max = y.max() - rows[normals[:, 1] > 0, :, 1].min() + lateral
    dx_min = np.sqrt(closest**2 - dy_max**2)
    slope = dy_max / dx_min
    # A support point p of the convex bar obeys n.p >= n.q for
    # its most extended vertex q. Thus p_x >= q_x - slope*(p_y-q_y).
    qx, qy = xy[xy[:, 0].argmax()]
    slide = span - dx_min - qx + slope * (y.max() - qy + lateral)
    print("Reversed, least friction and greatest slide (mm)", 1 / slope, slide)
    assert 1 / slope > 100 and slide < -0.017
    stroke = reset_strokes(frame[:, 0])
    assert -stroke < slide < 0


def check(scene):
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    along = slide_axis(collar, bar)
    frame = np.column_stack([along, [-along[1], along[0]]])
    _, lag, bound, delta, lateral = collar_bounds(scene, bar)
    sliding(scene, bar, frame, bound, np.linalg.norm(delta), lateral)
    release(scene, bar, frame, extension(scene, collar, along, lag))


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
