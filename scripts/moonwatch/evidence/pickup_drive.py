"""Test the limits of a passive drive in the exported runner and pickup.

Run from the repo root with the assembly environment. This is a rigid,
frictionless counterfactual followed by a separate static friction test.
No forces, material coefficients or factory fits are measured.
"""

import json
import subprocess
import sys

import fcl
import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, body, solids
from gears import rotation
from pickup_seat import bore, nose_circle, reset_stroke, slide_axis
from scipy.optimize import brentq
from scipy.spatial import ConvexHull


def operating_angles():
    # At 160 teeth and 360 beats per turn, nine integral start beats
    # repeat the phase. Also retain a mid-lap period of stationary transfer.
    code = """
    import {initialClock,advance,push,pose} from "./src/features/moonwatch/mechanism.ts";
    const poses=[];
    for(let i=0;i<9;i++){
      const c=initialClock(36), t=i*1000/6;
      advance(c,t); push(c,"toggle",t);
      const stroke=[];
      for(let k=134;k<=359;k++) {
        if(k>=180 && k<353) continue;
        advance(c,t+k*1000/6);
        const {rotation:r,translation:p}=pose(c);
        if(r.finger!==r.heart || r.finger!==r.sweep || p.finger.some(Boolean))
          throw Error("pickup off center");
        stroke.push([r.runner,r.finger,r.transfer]);
      }
      poses.push(stroke);
    }
    console.log(JSON.stringify(poses));
    """
    raw = subprocess.check_output(["node", "--input-type=module", "-e", code])
    data = np.array(json.loads(raw))
    assert data.shape == (9, 53, 3)
    assert np.all(data[:, :46, 2] == 0)
    return data[:, :46], data[:, 46:]


def stop(wall, vertices, frame, sign, withdrawal=0):
    # Solve each vertex against EVERY bore plane, including the curved ends.
    # In the bore frame, n dot rotated(v) = A cos(t) + B sin(t).
    # Subtract the inward translation of the collar from the staff position.
    planes = bore(wall)
    n = planes[:, :2] @ frame
    d = -planes[:, 2] - withdrawal * n[:, 0]
    a = vertices @ n.T
    b = sign * np.column_stack((-vertices[:, 1], vertices[:, 0])) @ n.T
    assert np.all(a < d)
    amp = np.hypot(a, b)
    roots = np.where(
        amp >= d,
        (np.arctan2(b, a) - np.arccos(np.minimum(d / amp, 1))) % (2 * np.pi),
        np.inf,
    )
    limit = roots.min()
    # A nonzero derivative is the signed moment arm of a normal force.
    # The opposite flats should arrest the same direction of rotation.
    i, j = np.where(roots <= limit + 1e-6)
    assert np.min(n[j, 1]) < -0.999 and np.max(n[j, 1]) > 0.999
    lever = -a[i, j] * np.sin(limit) + b[i, j] * np.cos(limit)
    assert np.min(lever) > 0.16
    return limit


def seating(scene, frame, stroke):
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (collar,) = solids(scene, "finger", "silver")
    web = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    v = staff.vertices[:, :2] @ frame
    v = v[ConvexHull(v).vertices]
    stops = []
    for sign in (-1, 1):
        w = stop(web, v, frame, sign)
        c = stop(collar, v, frame, sign)
        drawn = stop(collar, v, frame, sign, stroke)
        assert 2.418 < np.degrees(w) < 2.422
        assert 0.0950 < np.degrees(c) < 0.0953 and abs(c - drawn) < 1e-6
        stops.append((w, c))
    # Forward drive requires the rim to lead the staff, and the staff
    # to lead the pickup. Those two relative rotations have opposite signs.
    play = stops[0][0] + stops[1][1]
    print("rim, collar, combined take-up (deg)", np.degrees([*stops[0], play]))
    return play


def drive_faces(scene, frame):
    # The staff leads the finger under forward load. Seat both corners
    # against the actual collar planes in the frame of the radial slot.
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (collar,) = solids(scene, "finger", "silver")
    v = staff.vertices[:, :2] @ frame
    v = v[ConvexHull(v).vertices]
    angle = stop(collar, v, frame, 1)
    points = v @ rotation(angle, False)[:2, :2].T
    planes = bore(collar)
    normals = planes[:, :2] @ frame
    slack = -(points @ normals.T + planes[:, 2])
    assert slack.min() >= -1e-9
    i, j = np.where(slack < 1e-8)
    assert len(i) == 2
    assert np.prod(normals[j, 1]) < -0.99999
    assert np.all(points[i, 0] * normals[j, 1] > 0.18)
    return points[i], normals[j]


def wrench(point, force):
    x, y = point
    u, v = force
    return np.array([u, v, x * v - y * u])


def friction_limit(faces, load):
    # A planar static test. Represent each Coulomb cone by its two
    # bounding rays. A positive combination in three dimensions needs
    # at most three rays, so try each omitted ray in turn. Reactions
    # must balance both force components AND moment about the staff.
    points, normals = faces
    tangents = np.column_stack((-normals[:, 1], normals[:, 0]))
    direct = np.array([wrench(p, n) for p, n in zip(points, normals)])
    shear = np.array([wrench(p, n) for p, n in zip(points, tangents)])
    # Two normals alone cannot support the nose at this angle.
    scale = np.linalg.lstsq(direct.T, -load, rcond=None)[0]
    assert np.linalg.norm(scale @ direct + load) > 0.6

    def balances(mu):
        rays = np.vstack((direct + mu * shear, direct - mu * shear))
        for omit in range(4):
            basis = np.delete(rays, omit, axis=0)
            coeff = np.linalg.solve(basis.T, -load)
            if coeff.min() >= 0:
                assert np.linalg.norm(coeff @ basis + load) < 1e-9
                return True
        return False

    # Stay below the coefficient that reverses a driving moment.
    lo, hi = 0, min(direct[:, 2] / abs(shear[:, 2])) * 0.99
    assert balances(hi)
    for _ in range(30):
        mid = (lo + hi) / 2
        if balances(mid):
            hi = mid
        else:
            lo = mid
    return hi


def smooth_contact(wheel, center, frame, faces):
    # Solve independently for the intended circle against all wall
    # segments of the centered transfer. Its vertical walls cover the
    # whole bar. The fore-and-aft locations of the flats are unchanged.
    radius, tip = nose_circle()
    tri = wheel.triangles
    floor = tri[:, :, 2] == wheel.bounds[0, 2]
    rows = floor.sum(axis=1) == 2
    edges = tri[rows][floor[rows]].reshape(-1, 2, 3)[:, :, :2]
    start = edges[:, 0]
    step = edges[:, 1] - start
    length2 = (step**2).sum(axis=1)
    assert length2.min() > 0

    def seat(finger, pinion):
        turn = rotation(pinion, False)[:2, :2]

        def contact(delta):
            radial = rotation(finger + delta, False)[:2, :2]
            # Express circle center and closest point in the tooth frame.
            v = (radial @ tip - center) @ turn - start
            t = np.clip((v * step).sum(axis=1) / length2, 0, 1)
            residual = v - t[:, None] * step
            d = np.linalg.norm(residual, axis=1)
            i = np.argmin(d)
            normal = residual[i] @ turn.T @ radial / d[i]
            return d[i] - radius, normal

        advance = brentq(lambda a: contact(a)[0] - 1e-7, 0, 0.002)
        gap, normal = contact(advance)
        assert abs(gap - 1e-7) < 1e-10
        # Apply the force on its line of action through the circle center.
        load = wrench(tip @ frame, normal @ frame)
        return advance, normal, friction_limit(faces, load)

    return seat


def check(scene, *, coarse=False):
    (bar,) = solids(scene, "finger", "chrome")
    (wheel,) = solids(scene, "transfer", "brass")
    center = axis(scene, "transfer")
    (collar,) = solids(scene, "finger", "silver")
    radial = slide_axis(collar, bar)
    frame = np.column_stack((radial, [-radial[1], radial[0]]))

    # Witness an actual withdrawal from the five reset sequences.
    stroke = reset_stroke()
    assert 0.01897 < stroke < 0.01901
    play = seating(scene, frame, stroke)
    # The two circumscribed disks separate for ANY pair of angles.
    reach = np.linalg.norm(center) - np.linalg.norm(
        wheel.vertices[:, :2] - center, axis=1
    ).max()

    def margin(draw):
        return reach - np.linalg.norm(bar.vertices[:, :2] - draw * radial, axis=1).max()

    assert margin(0) < -0.018 and margin(stroke) > 0.00024
    print("stroke and all-angle bypass margin", stroke, margin(stroke))

    tip = body(bar)
    teeth = body(wheel.apply_translation(-np.r_[center, 0]))
    teeth.setTranslation(np.r_[center, 0])
    request = fcl.DistanceRequest(enable_nearest_points=True)

    def gap(angle):
        tip.setRotation(rotation(angle, False))
        return fcl.distance(tip, teeth, request, fcl.DistanceResult())

    _, steps = operating_angles()
    difference, free = [], []
    for rim, finger, pinion in steps.reshape(-1, 3):
        teeth.setRotation(rotation(pinion, False))
        assert 0 < gap(finger) < 0.0006
        # Hold the transfer and rim angles fixed. Seat both positive
        # driving flanks instead of prescribing the finger's angle.
        difference.append(finger - (rim - play))
        free.append(gap(rim - play))
    assert min(difference) > 0 and min(free) > 0.01
    print("63 seated lag (deg)", np.degrees([min(difference), max(difference)]))
    print("63 seated tip gaps", min(free), max(free))

    # Independent trial. Hold only the transfer wheel at each of seven
    # indexed beats. Find the incoming tooth contact with a 1e-7 numerical
    # gap, small enough to recover a stable normal before intersection.
    faces = drive_faces(scene, frame)
    smooth = smooth_contact(wheel, center, frame, faces)
    limits = []
    forces = []
    reference = []
    for _, finger, pinion in steps.reshape(-1, 3):
        teeth.setRotation(rotation(pinion, False))
        assert gap(finger + 0.002) <= 0
        advance = brentq(lambda a, start=finger: gap(start + a) - 1e-7, 0, 0.002)
        turn = rotation(finger + advance, False)
        tip.setRotation(turn)
        result = fcl.DistanceResult()
        d = fcl.distance(tip, teeth, request, result)
        a, b = result.nearest_points
        normal = (a - b)[:2] / d
        assert abs(np.linalg.norm(normal) - 1) < 1e-5
        inward = -normal @ turn[:2, :2] @ radial
        # The equal and opposite reaction should turn the transfer in its
        # prescribed negative direction. This is torque per unit normal.
        x, y = b[:2] - center
        moment = y * normal[0] - x * normal[1]
        forces.append([np.degrees(advance), inward, moment])
        # Counterfactual only. Grant the missing angular registration,
        # a frictionless nose and a full reaction at the driven flats.
        local = turn[:2, :2] @ frame
        load = wrench(a[:2] @ local, normal @ local)
        limits.append(friction_limit(faces, load))
        angle, radial_normal, mu = smooth(finger, pinion)
        cosine = normal @ turn[:2, :2] @ radial_normal
        deviation = np.arccos(np.clip(cosine / np.linalg.norm(normal), -1, 1))
        reference.append([np.degrees(abs(advance - angle)), np.degrees(deviation), mu])
    probes = np.array(forces)
    assert np.all((probes[:, 0] > 0) & (probes[:, 0] < 0.05))
    assert np.all(probes[:, 1] > 0.60) and np.all(probes[:, 2] < -0.70)
    print("First start, advance (deg), inward component, transfer arm (mm)")
    print(np.round(probes[:7], 6))
    print("Minimum static coefficient by beat, range across nine starts")
    bounds = np.array(limits).reshape(9, 7)
    print(np.round([bounds.min(axis=0), bounds.max(axis=0)], 6))
    # Once contact is granted, the seven transfers repeat across starts.
    # The last beat is the limiting load on the centered collar.
    assert np.ptp(bounds, axis=0).max() < 1e-6
    assert np.all(bounds[:, :6] < 0.15)
    ideal = np.asarray(reference)
    error = np.max(abs(ideal[:, 2] - limits))
    print("Smooth coefficients", ideal[:7, 2])
    print("Largest advance / normal errors (deg) and coefficient error",
          ideal[:, 0].max(), ideal[:, 1].max(), error)
    if coarse:
        assert np.all((bounds[:, 6] > 0.25) & (bounds[:, 6] < 0.26))
        assert error > 0.025
    else:
        assert ideal[:, 0].max() < 0.0002 and ideal[:, 1].max() < 0.51
        assert error < 0.005
        assert np.all((bounds[:, 6] > 0.23) & (bounds[:, 6] < 0.235))


if __name__ == "__main__":
    check(trimesh.load_scene(sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False))
