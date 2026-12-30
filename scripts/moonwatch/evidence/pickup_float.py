"""Can play in both the collar and the transfer close the loaded drive?

Run at the repo root with the assembly dependencies and Shapely 2.1.
Fixed runner, counter and jewel axes. Allow the transfer shaft to move
in both jewels. Exclusions apply to single tooth contact with positive
normal torque at the counter. An undecided box need not be attainable.
"""

from math import cos, hypot, radians, sin, sqrt, tan

import numpy as np
import shapely as sh
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import PROGRAM, read, seat
from pickup_crest import collar_bounds
from pickup_rock import room
from pickup_seat import bore, slide_axis
from recorder_faces import section
from transfer_retention import EPS, bearing, pivot
from transfer_retention import check as retained

CONTACT = 0.0006


def play(scene, center, limit):
    # Contract each oblique cut along the inclination. This turns the
    # shaft section into the original polygon. The contracted bore is
    # still within its circumscribing disk. In any displacement
    # direction a supporting vertex projects at least the inradius.
    pins = sorted(solids(scene, "transfer", "polish"), key=lambda m: m.bounds[0, 2])
    bounds = []
    for group, pin in zip(("centerBridge", "works"), pins, strict=True):
        (stone,) = [
            m
            for m in solids(scene, group, "ruby")
            if np.linalg.norm(m.bounds.mean(0)[:2] - center) < 0.001
        ]
        _, _, radius = bearing(stone, center)
        lo, hi, support, _ = pivot(pin, center)
        low, high = [
            np.unique(pin.vertices[pin.vertices[:, 2] == z, :2], axis=0)
            for z in (lo, hi)
        ]
        np.testing.assert_array_equal(low, high)
        r = np.linalg.norm(low - center, axis=1).min()
        shift = sqrt(support**2 + radius**2 - r**2) - support
        bounds.append(float(shift / cos(limit) + EPS))
    print("Upper bounds on radial play at both cuts", bounds)
    return max(bounds)


def profile(mesh, xy, height):
    # Both toothed plates are straight extrusions.
    assert len(np.unique(mesh.vertices[:, 2])) == 2
    sides = np.ptp(mesh.triangles[:, :, 2], axis=1) > 0
    assert (mesh.face_normals[sides, 2] == 0).all()
    outer, holes = section(mesh, xy, height)
    shape = sh.Polygon(outer.exterior, [h.exterior for h in holes])
    assert shape.is_valid
    return shape


def turn(shape, angle, xy=0):
    return sh.transform(shape, lambda v: v @ rotation(angle, False)[:2, :2].T + xy)


def working_edges(counter):
    # Stock on the left, tangent t, inward normal (-ty, tx).
    # Positive counter torque requires p dot t > 0. Keep the whole
    # segment even if only one endpoint qualifies, including corners.
    outer = sh.orient_polygons(counter)
    allowed = []
    for loop in (outer.exterior, *outer.interiors):
        xy = np.asarray(loop.coords)
        for a, b in zip(xy[:-1], xy[1:]):
            edge = b - a
            if max(a @ edge, b @ edge) >= -1e-9 * np.linalg.norm(edge):
                allowed.append([a, b])
    return sh.MultiLineString(allowed)


def penetration(wheel, counter):
    # At a common interior point each profile contains an open disk.
    # Under rotation and oblique slicing the transfer disk can expand
    # but cannot shrink. If the centers move apart by less than the
    # sum of the radii, interference persists throughout the box.
    zone = wheel.intersection(counter)
    if zone.is_empty:
        return 0.0
    points = sh.centroid(sh.get_parts(zone))
    points = points[sh.contains(wheel, points) & sh.contains(counter, points)]
    return (
        sh.distance(points, wheel.boundary) + sh.distance(points, counter.boundary)
    ).max(initial=0)


def enclosure(scene, bar, collar, frame, seat, depth, lead):
    z, dz, lean, yaw, along, side = seat
    (shaft,) = solids(scene, "runner", "steel", "runnerStaff")
    lo, hi = np.unique(shaft.vertices[:, 2])[1:-1]
    xy = shaft.vertices[shaft.vertices[:, 2] == lo, :2] @ frame
    radius = np.linalg.norm(xy, axis=1).max()
    flats = bore(collar)
    flats = flats[flats[:, 2] > -0.27]
    assert len(flats) == 2 and np.linalg.norm(flats[:, :2] @ frame[:, 0]) < 1e-8
    # Choose two planes inside the straight bore. Even at full lean,
    # both cuts through the shaft remain in the straight extrusion.
    half = min(collar.extents[2] / 2, min(z - lo, hi - z) - dz - 0.61 * sin(lean)) - EPS
    assert half > 0
    assert radius / cos(lean) + hypot(along, side) + half * tan(lean) < 0.61
    error = radius * (1 / cos(lean) - 1)
    extent = -flats[:, 2].min() + error + EPS
    pieces = []
    vertices = np.unique(bar.vertices[:, :2], axis=0)
    # Opposed flats limit yaw, lateral shift and lean together. Every
    # staff vertex projects on the transverse axis at both ends of
    # each yaw cell. A positive lower bound at both endpoints holds in
    # between by concavity. Keep the strongest vertex for each flat.
    grid = np.linspace(-yaw, lead, 65)
    for a, b in zip(grid[:-1], grid[1:]):
        projections = xy @ np.array([[-sin(a), -sin(b)], [cos(a), cos(b)]])
        grip = min((s * projections).min(axis=1).max() for s in (-1, 1))
        assert grip > 0
        slack = extent - grip
        if slack < 0:
            continue
        # In collar coordinates the shift across the slot is B plus
        # the cut height times the transverse slope. Thus |B| plus
        # half times the absolute slope is at most slack. Projecting
        # a bar vertex uses the sine instead of the tangent.
        across = slack * max(1, depth / half)
        length = along + depth * sin(lean)
        for x in (-length, length):
            for y in (-across, across):
                for phi in (a, b):
                    pieces.append(
                        (vertices + frame @ [x, y])
                        @ rotation(phi, False)[:2, :2].T
                    )
    return sh.multipoints(np.vstack(pieces)).convex_hull


def exclude(gear, center, angle, radius, pitch, gaps, bounds, upright=False):
    hull, counter, working, extra, bar_dz, counter_dz = gaps
    u, limit, product = bounds
    slope = 0 if upright else tan(limit)
    stack = [(np.zeros(3), np.array([u, u, radius * pitch / 2]))]
    visits = 0
    while stack:
        v, r = stack.pop()
        # First two coordinates are the offset at the test section,
        # third is yaw times the tooth radius. The transfer may reseat
        # anywhere in this pitch. An unloaded flank is allowed to open.
        near = np.linalg.norm(np.maximum(abs(v[:2]) - r[:2], 0))
        if near > u:
            continue
        mid = angle + v[2] / radius
        wheel = turn(gear, mid, center + v[:2])
        visits += 1
        # Interpolate the squared axis offsets between the two cuts.
        # An off-center shaft cannot simultaneously reach full tilt.
        lean = min(slope, sqrt(max(0, u**2 - near**2) / product))
        stretch = radius * (hypot(1, lean) - 1)
        change = r[2] + stretch + EPS
        local = change + hypot(*r[:2])
        absolute = change + u + hypot(*v[:2])
        reach = extra + min(local + (bar_dz + CONTACT) * lean, absolute)
        if wheel.distance(hull) > reach + CONTACT:
            continue
        edge = min(local + (counter_dz + CONTACT) * lean, absolute)
        if wheel.distance(working) > edge + CONTACT:
            continue
        if penetration(wheel, counter) > min(local, absolute):
            continue
        if max(r) < 0.00005:
            return False, visits
        j = r.argmax()
        half = r.copy()
        half[j] *= 0.5
        for sign in (-1, 1):
            child = v.copy()
            child[j] += sign * half[j]
            stack.append((child, half))
    return True, visits


def check():
    cuts, limit, floor, ceiling = retained(MODEL)
    scene = trimesh.load_scene(MODEL, process=False)
    drive = Surface(scene, "drive", "brass", 80)
    coupling = Surface(scene, "coupling", "gold", 60)
    web = Surface(scene, "runner", "brass", 160)
    transfer = Surface(scene, "transfer", "brass", 20)
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    (wheel,) = solids(scene, "transfer", "brass")
    (counter,) = solids(scene, "counter", "gold")
    direction = slide_axis(collar, bar)
    frame = np.column_stack((direction, [-direction[1], direction[0]]))
    seat_bounds = room(scene, bar, collar, frame)
    z, dz, lean, yaw, along, side = seat_bounds
    depth = max(abs(bar.bounds[:, 2] - z))
    reach = np.linalg.norm(bar.vertices[:, :2], axis=1).max() + hypot(along, side)
    extra = (reach + 2 * depth) * (1 - cos(yaw) + 1 - cos(lean)) + EPS
    bar_dz = depth + dz + reach * sin(lean)
    counter_dz = max(abs(counter.bounds[:, 2] - z))
    span = max(bar_dz, counter_dz) + CONTACT
    assert cuts[0] < z - span < z + span < cuts[1] and floor < z < ceiling
    print("Test height, collar envelope, height allowances", z, extra, bar_dz, counter_dz)
    center, tip = axis(scene, "transfer"), axis(scene, "counter")
    gear, stator = profile(wheel, center, z), profile(counter, tip, z)
    face = working_edges(stator)
    u = play(scene, center, limit)
    bounds = u, limit, (z - cuts[0]) * (cuts[1] - z)
    free, trailing = [
        enclosure(scene, bar, collar, frame, seat_bounds, depth, phi)
        for phi in (yaw, 0)
    ]
    backlash, lag, *_ = collar_bounds(scene, bar)

    # Positive control from the independent centered lap. Check both
    # contacts on the actual triangles and on the selected working edges.
    index = Surface(scene, "counter", "gold", 30)
    p = {"rotation": {"transfer": 0, "counter": 0}, "translation": {}}
    index.place(p)
    angle = seat(index, transfer, p, -1)
    nose = body(bar)
    staff = radians(352.25998695)
    nose.setRotation(rotation(staff - lag - 1e-7, False))
    assert 0 < distance(nose, transfer.mesh) < 1e-6
    assert turn(gear, angle, center).distance(turn(face, 0, tip)) < 1e-6
    check_gaps = (
        turn(trailing, staff), turn(stator, 0, tip), turn(face, 0, tip),
        extra, bar_dz, counter_dz,
    )

    def trial(theta, gaps, upright=False):
        return exclude(
            gear, center, theta, transfer.radius, transfer.pitch, gaps, bounds, upright
        )

    assert not trial(angle, check_gaps, True)[0]
    print("Centered counter-lift control preserved, staff angle", np.degrees(staff))
    misses = []
    visits = 0
    for i, p in enumerate(read(PROGRAM)):
        angles = p["rotation"]
        drive.place(p)
        roll = seat(drive, coupling, p, 1)
        shift = seat(coupling, web, p, -1, -roll * 2 * web.pitch / coupling.pitch)
        staff = angles["runner"] + shift - backlash
        fixed = (
            turn(stator, angles["counter"], tip),
            turn(face, angles["counter"], tip),
            extra, bar_dz, counter_dz,
        )
        theta = angles["transfer"]
        gaps = (turn(free, staff), *fixed)
        excluded, count = trial(theta, gaps)
        misses.append(excluded)
        visits += count
        if not excluded:
            print("Undecided at zero-based start, beat", i // 7, 353 + i % 7)
    matrix = np.array(misses).reshape(9, 7)
    print("Exclusions by start", matrix.sum(axis=1), "boxes examined", visits)
    assert matrix.all(), "A loaded pickup position could not be excluded"


if __name__ == "__main__":
    check()
