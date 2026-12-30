"""Can a rigid collar rock enough to bridge a loaded miss or pass the
transfer on reset? Run from the repository root with assembly dependencies.

Fixed straight staff and exported fork and backing seats. Allow any free
collar displacement continuously reachable from the nominal pose.
"""

from math import atan, cos, degrees, hypot, radians, sin, tau

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import PROGRAM, read, seat
from pickup_crest import collar_bounds, exclude, register
from pickup_fork import axial_face, reset_samples
from pickup_seat import bore, nose_circle, slide_axis
from recorder_faces import section
from scipy.optimize import brentq
from shapely.geometry import MultiPoint, Point


def room(scene, bar, collar, frame):
    (back,) = solids(scene, "runner", "silver")
    (fork,) = solids(scene, "levers", "brushed", "runnerSpring")
    (shaft,) = solids(scene, "runner", "steel", "runnerStaff")
    cover = axial_face(back, 0)
    support = axial_face(fork, 1)
    top = axial_face(collar, 1)
    assert top.equals(axial_face(collar, 0))
    origin = Point(0, 0)
    # Start inside a loose box. Before its first exit, every point
    # on the test circle and both points on the fork are covered.
    tilt, travel, lift = 0.02, 0.03, 0.01
    radius, prong = 0.57, 0.475
    z = collar.bounds[:, 2].mean()
    thickness = collar.extents[2]
    assert len(np.unique(collar.vertices[:, 2])) == 2
    assert len(cover.interiors) == len(top.interiors) == 1
    assert (
        max(np.hypot(*cover.interiors[0].xy)) < radius < cover.exterior.distance(origin)
    )
    xy = prong * np.array([-0.5, np.sqrt(0.75)])
    assert all(support.contains(Point(sign * xy)) for sign in (-1, 1))
    # The projection of either collar face contracts by at most
    # 1-cos(tilt) and translates by at most shift.
    shift = travel + thickness / 2 * sin(tilt)
    assert prong - shift > max(np.hypot(*top.interiors[0].xy))
    assert (radius + shift) / cos(tilt) < top.exterior.distance(origin)

    floor = fork.bounds[1, 2]
    ceiling = back.bounds[0, 2]
    # Some point on the test circle rises by radius*tan(angle)
    # relative to the origin. At least one prong is at or below
    # the midplane's height at the origin. The tilted faces are
    # separated vertically by thickness/cos(angle).
    slope = (ceiling - floor - thickness) / radius
    dz = max(ceiling - z, z - floor) - thickness / 2 + slope * travel
    assert 0 < atan(slope) < tilt and 0 < dz < lift
    lean = atan(slope)
    print("Maximum lean (deg), center height change (mm)", degrees(lean), dz)
    # Through the collar midplane the staff is a straight extrusion.
    # An oblique slice expands its footprint in one direction by sec.
    # Factor collar orientation as yaw then minimum rotation to tilt.
    lo, hi = np.unique(shaft.vertices[:, 2])[1:-1]
    assert max(np.hypot(*top.exterior.xy)) < 0.611
    assert lo < z - lift - tilt * 0.611 and z + lift + tilt * 0.611 < hi
    slab = [
        np.unique(shaft.vertices[shaft.vertices[:, 2] == h, :2], axis=0)
        for h in (lo, hi)
    ]
    np.testing.assert_array_equal(*slab)
    xy = slab[0] @ frame
    r = np.linalg.norm(xy, axis=1).max()
    error = r * (1 / cos(lean) - 1)
    flats = bore(collar)
    flats = flats[flats[:, 2] > -0.27]
    assert len(flats) == 2 and np.linalg.norm(flats[:, :2] @ frame[:, 0]) < 1e-8
    yaw = radians(0.11)
    for sign in (-1, 1):
        span = np.ptp(xy @ [sign * sin(yaw), cos(yaw)])
        assert span - 2 * error > -flats[:, 2].sum()
    # At all intermediate angles, use one staff extremum on each
    # side. The shift in oblique coordinates is B^-1 @ t where B
    # is the horizontal compression of the rotated collar plane.
    ext = max(np.hypot(*top.interiors[0].xy))

    def limit(i, extent):
        support = []
        for sign in (-1, 1):
            v = sign * xy[np.argmax(sign * xy[:, i])]
            support.append(v[i] * cos(yaw) - abs(v[1 - i]) * sin(yaw))
        return extent - min(support) + error

    along = limit(0, ext)
    side = limit(1, -flats[:, 2].min())
    assert hypot(along, side) < travel
    print("Allowed offset along and across slot in tilted plane (mm)", along, side)
    return z, dz, lean, yaw, along, side


def check(scene):
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    (wheel,) = solids(scene, "transfer", "brass")
    direction = slide_axis(collar, bar)
    frame = np.column_stack((direction, [-direction[1], direction[0]]))
    z, dz, lean, yaw, along, side = room(scene, bar, collar, frame)
    center = axis(scene, "transfer")
    section_tip, _ = section(bar, [0, 0], z)
    _, tip = nose_circle()
    disk = section_tip.exterior.distance(Point(tip))
    assert disk > 0.05499 and section_tip.contains(Point(tip))
    length = np.linalg.norm(tip)
    np.testing.assert_allclose(tip @ frame, [length, 0], atol=1e-8, rtol=0)
    depth = max(abs(bar.bounds[:, 2] - z))
    reach = np.linalg.norm(bar.vertices[:, :2], axis=1).max() + hypot(along, side)
    assert dz + sin(lean) * reach < min(abs(wheel.bounds[:, 2] - z))
    # The projected bar is enclosed by this swept hull enlarged
    # for lateral shift, yaw and the loss and shear from inclination.
    hull = MultiPoint(
        np.vstack([bar.vertices[:, :2] + s * direction for s in (-along, along)])
    ).convex_hull
    extra = side + reach * (yaw + 1 - cos(lean)) + depth * sin(lean)
    print("Planar dilation (mm), embedded disk radius (mm)", extra, disk * cos(lean))
    seated_gaps(scene, bar, hull, wheel, z, center, extra)
    crest(scene, bar, wheel, direction * along, yaw, extra - reach * yaw)
    held_reset(wheel, center, frame, length, disk, along, side, lean, yaw)


def seated_gaps(scene, bar, hull, wheel, z, center, extra):
    drive = Surface(scene, "drive", "brass", 80)
    coupling = Surface(scene, "coupling", "gold", 60)
    web = Surface(scene, "runner", "brass", 160)
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    play = collar_bounds(scene, bar)[0]
    outline, holes = section(wheel, center, z)
    assert len(np.unique(wheel.vertices[:, 2])) == 2
    assert np.all(
        wheel.face_normals[np.ptp(wheel.triangles[:, :, 2], axis=1) > 0, 2] == 0
    )
    gear = shapely.Polygon(outline.exterior, [h.exterior for h in holes])
    rows = []
    for p in read(PROGRAM):
        w = p["rotation"]
        drive.place(p)
        counter.place(p)
        roll = seat(drive, coupling, p, 1)
        lead = seat(counter, transfer, p, -1)
        mid = -roll * 2 * web.pitch / coupling.pitch
        angle = w["transfer"] + lead
        for k in range(3):
            shift = seat(coupling, web, p, -1, mid + k * web.pitch)
            staff = w["runner"] + shift - play
            # Work in staff orientation. Shift and rotate the gear.
            cw = rotation(staff, False)[:2, :2].T @ center
            rot = rotation(angle - staff, False)[:2, :2]
            tooth = shapely.transform(gear, lambda v: v @ rot.T + cw)
            gap = tooth.distance(hull) - extra
            rows.append(gap)
    assert len(rows) == 63 * 3
    for k, gaps in enumerate(np.array(rows).reshape(9, 7, 3).transpose(2, 0, 1)):
        excluded = gaps > 0.0006
        count = (~excluded.any(axis=1)).sum()
        print(
            "Spaces advanced, upper bound on intact traces, exclusions",
            k,
            count,
            excluded.sum(),
        )
        assert (count, excluded.sum()) == [(0, 63), (5, 21), (9, 0)][k]
        if k == 0:
            print("Minimum separation after all allowances (mm)", gaps.min())
            assert gaps.min() > 0.0181


def crest(scene, bar, wheel, slide, yaw, extra):
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    # Could a different common clocking allow ANY contact schedule
    # with a forward loaded drive, no reversal and no hand overrun?
    _, residues, pitch, span = register(scene)
    delta = np.r_[slide, 0]
    envelope = trimesh.convex.convex_hull(
        np.vstack([bar.vertices + delta, bar.vertices - delta])
    )
    # The full bar stays within this spatial distance of the envelope
    # in projection. All bar heights in the envelope are inside the gear.
    assert wheel.bounds[0, 2] < bar.bounds[0, 2] < bar.bounds[1, 2] < wheel.bounds[1, 2]
    allowance = 0.0006 + extra
    for f in (0, 0.5):
        p = {
            "rotation": {"counter": counter.pitch * f, "transfer": -transfer.pitch * f},
            "translation": {},
        }
        counter.place(p)
        seat(counter, transfer, p, -1)
        if f == 0:
            exclude(envelope, transfer, -degrees(yaw), 351, allowance)
    probe = body(envelope)

    def residual(angle):
        probe.setRotation(rotation(angle, False))
        return distance(probe, transfer.mesh) - allowance

    end = brentq(residual, radians(351), radians(359.3)) - 1e-6
    assert 2 * yaw < radians(1)
    exclude(envelope, transfer, 350, degrees(end), allowance)
    width = tau - end + yaw
    arc = (residues[:, None] - residues) % pitch
    best = np.max(np.sum(arc <= width, axis=0))
    print(
        "Window, missing span (deg), upper bound on starts",
        degrees(width),
        degrees(span - width),
        best,
    )
    assert width < span and best == 8


def held_reset(wheel, center, frame, length, disk, along, side, lean, yaw):
    # In the held runner frame a specific vertex of each advancing
    # tooth must cross y=0. Bound disk center error on both axes.
    poses = reset_samples()
    stop = radians(-5)
    held = poses[np.max(np.abs(poses[:, :3] - stop), axis=1) < 1e-10]
    w = held[:, 3]
    assert np.all(held == poses[: len(w)]) and np.all(np.diff(w) <= 1e-12)
    axes = rotation(stop, False)[:2, :2] @ frame
    x, y = center @ axes

    vertices = (np.unique(wheel.vertices[:, :2], axis=0) - center) @ axes
    radii = np.linalg.norm(vertices, axis=1)
    corners = vertices[radii > radii.max() - 1e-5]
    angles = np.arctan2(*corners.T[::-1])
    order = np.argsort(angles)
    a = angles[order]
    assert len(a) == 40
    # One corner per tooth, independent of which pair straddles -pi.
    assert np.max(abs(np.diff(a[::2], append=a[0] + tau) - tau / 20)) < 1e-5
    r = np.linalg.norm(corners[order[::2]], axis=1)
    travel = (w[0] + a[::2] - np.pi - np.arcsin(y / r)) % tau
    crossings = travel < w[0] - w[-1]
    print(
        "Transfer travel (deg), corner crossings",
        degrees(w[0] - w[-1]),
        crossings.sum(),
    )
    assert crossings.sum() == 13
    # Center of the inscribed disk can be offset only a little
    # laterally. The tooth corner lies outward from it at y=0,
    # so avoiding the disk requires a positive radial withdrawal.
    lever = length + hypot(along, side)
    dx = lever * ((1 - cos(lean)) + (1 - cos(yaw))) + side * sin(yaw) + 1e-8
    dy = lever * (1 - cos(lean) + sin(yaw)) + side + 1e-8
    abscissa = x - np.sqrt(r[crossings] ** 2 - y * y)
    assert length + along + dx < abscissa.min()
    required = length - dx + np.sqrt((disk * cos(lean)) ** 2 - dy * dy) - abscissa.max()
    print("Minimum necessary inward shift at each of these crossings (mm)", required)
    assert required > 0.018


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
