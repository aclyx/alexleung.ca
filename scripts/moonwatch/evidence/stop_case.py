"""Can the existing case or journal react stem thrust with the square free?

At the lifted full-pull poses, keep both pinion axes fixed. Treat the
crown and stem as one rigid body. Assume a single active pulling flat,
as in stop_feed. Include any roll through square clearance and small
lean. No external pull, seals, hidden bearings or other applied forces.
"""

import itertools

import fcl
import numpy as np
import trimesh
from detent_assembly import neighbours
from keyless_contact import gap, pieces
from shapely.geometry import MultiPoint, Point
from shapely.ops import polygonize
from stop_float import body
from stop_lifted import Lifted
from stop_square import MU, rail
from stop_support import inputs

A, B = -19.78, -8.85
DRIFT = 0.020
ANGLE = 0.035
WINDOW = (-19.84, -18.45)
O = np.zeros(2)


def bounds(m, z):
    return m.bounds[:, 0], np.max(np.linalg.norm(m.vertices[:, 1:] - [0, z], axis=1))


def bore(case, z):
    cuts = trimesh.intersections.mesh_plane(case, [1, 0, 0], [A, 0, z])
    segments = (cuts[:, :, 1:] - [0, z]).round(6)
    loops = [p.exterior for p in polygonize(segments.tolist()) if p.contains(Point(*O))]
    assert len(loops) == 1
    (ring,) = loops
    upper = np.linalg.norm(ring.coords, axis=1).max() + 2e-6
    # Check the inner radial envelope throughout the possible band.
    h = case.triangles
    keep = (h[:, :, 0].min(1) < WINDOW[1]) & (h[:, :, 0].max(1) > WINDOW[0])
    projected = h[keep, :, 1:] - [0, z]
    lower = min(MultiPoint(t).convex_hull.distance(Point(*O)) for t in projected) - 2e-6
    print("Case bore radial bounds", lower, upper)
    assert 0.529 < lower <= upper < 0.531
    return lower, upper


def check():
    scene, models, c, poses = inputs()
    cases = [Lifted(models, c, p) for p in poses]
    trial = cases[0]
    center = trial.bodies["inner"].getTranslation()
    z = center[2]
    dx = center[0] - c["stem"][0]
    case = trimesh.util.concatenate(list(pieces(scene, "caseBand")))
    stems = list(pieces(scene, "stem"))
    crown = list(pieces(scene, "crown"))
    pinions = list(pieces(scene, "slidingPinion"))
    (square,) = [m for m in stems if m.extents[0] > 2 and m.extents[1] < 0.5]
    (socket,) = [
        m for m in pinions if 0.71 < m.extents[1] < 0.73 and m.extents[0] > 0.7
    ]
    (tube,) = [m for m in crown if m.extents[0] > 3]
    assert np.allclose(c["stem"][1:], [0, z], atol=1e-7)
    assert np.allclose(c["slidingPinion"][1:], [0, z], atol=1e-7)
    # The scripted assembly prescribes a common axis and motion.
    # There is no mesh contact at the indicated buried joint.
    joint = gap(
        body(trimesh.util.concatenate(stems)), body(trimesh.util.concatenate(crown))
    )
    print("Crown to stem surface clearance", joint)
    assert joint > 0.005
    for k in cases:
        assert k.pose["axial"]["stem"] == k.pose["axial"]["crown"]
        assert k.pose["translation"]["stem"] == k.pose["translation"]["crown"]
        assert np.max(abs(k.slider - trial.slider)) < 1e-6
    inner, outer = bore(case, z)
    # A round disk fits the shaft at each section even after roll.
    # A section normal to the fixed pinion axis can only enlarge it.
    half, flats = rail(square, c["stem"])
    width, lands = rail(socket, c["slidingPinion"], True)
    assert lands[0] < B - trial.slider[0] < lands[1]
    _, radius = bounds(tube, z)
    v = tube.vertices
    strong = v[np.linalg.norm(v[:, 1:] - [0, z], axis=1) > radius - 1e-6]
    ends = np.quantile(strong[:, 0], [0, 1])
    perimeters = [
        MultiPoint(strong[abs(strong[:, 0] - end) < 1e-6, 1:] - [0, z]).convex_hull
        for end in ends
    ]

    assert perimeters[0].hausdorff_distance(perimeters[1]) < 2e-6
    inset = perimeters[0].exterior.distance(Point(*O))
    faces = tube.triangles
    # Recover the actual side facets between the two bevels.
    wall = (faces[:, :, 0].max(1) > ends[0] + 1e-5) & (
        faces[:, :, 0].min(1) < ends[1] - 1e-5
    )
    n = tube.face_normals[wall]
    assert len(n) == 2 * (len(perimeters[0].exterior.coords) - 1)
    assert abs(n[:, 0]).max() < 1e-6
    projected = ((faces[wall, :, 1:] - [0, z]) * n[:, None, 1:]).sum(2)
    assert abs(projected - inset).max() < 1e-6
    inset -= 2e-6

    # Initial local tilt limit only establishes that both sections
    # remain inside the uninterrupted lands. Afterwards use the
    # geometric bound implied by the two sections themselves.
    def margin(x, r):
        return DRIFT + abs(x - center[0]) * (1 - np.cos(ANGLE)) + r * np.sin(ANGLE)

    for x, r, lo, hi in [
        (A, radius, *(ends + dx)),
        (B, np.sqrt(2) * half, *(flats + center[0])),
    ]:
        assert lo + margin(lo, r) < x < hi - margin(hi, r)
    first = outer - inset
    last = np.sqrt(2) * (width - half + 2e-6)
    lean = np.arctan((first + last) / (B - A))
    print("Axis limits near the case and square, tilt radians", first, last, lean)
    assert lean < 0.007 < ANGLE

    def sway(x):
        return (abs(x - B) * first + abs(x - A) * last) / (B - A)

    # Every possible touch on the case has to be on the cylindrical
    # part of the tube. It lies on the same side of the guide as
    # the displacement from B to A. Bound each tube normal there.
    lim = max(map(sway, WINDOW))
    far = radius / np.cos(lean)
    min_offset = inner - far
    assert 0 < last < min_offset < lim
    # q is transverse offset of the shaft centre at the contact plane,
    # w the transverse vector to the tube edge. |q+w| >= inner.
    cos = (inner**2 - lim**2 - far**2) / (2 * lim * far)
    assert 0 < cos < 1
    # A side normal differs from the radial direction by no more
    # than the polygon allowance plus the tilt of the oblique section.
    mismatch = (
        np.arccos(cos)
        + np.arcsin(last / min_offset)
        + np.arccos(inset / radius)
        + 2 * lean
    )
    # Project force balance on the transverse displacement direction.
    # All possible reactions point the same way. External +X stud
    # normal can counter them only via its small lean and friction.
    transverse = np.cos(mismatch) - MU * np.sin(mismatch)
    ratio = (np.sin(lean) + MU) / transverse
    residual = np.cos(lean) - MU * np.sin(lean) - (np.sin(lean) + MU) * ratio
    print(
        "Max normal mismatch, min transverse per guide normal, sum guide normals per stud normal <=, unbalanced axial >=",
        np.degrees(mismatch),
        transverse,
        ratio,
        residual,
    )
    assert transverse > 0 and residual > 0
    # Check both banks cannot hold the stud at once. Its projected
    # width even including its whole height fits between the two flats.
    lever = list(pieces(scene, "settingLever"))
    (stud,) = [m for m in lever if m.extents[2] > 1.5]
    rest = body(
        trimesh.util.concatenate([m for m in lever if m is not stud]), c["settingLever"]
    )
    diameter = (
        2 * np.linalg.norm(stud.vertices[:, :2] - stud.bounds.mean(0)[:2], axis=1).max()
    )
    projected = diameter + stud.extents[2] * np.sin(lean)
    collars = sorted(
        [m for m in stems if m.extents[1] > 1.2], key=lambda m: m.bounds[0, 0]
    )
    left, right = collars
    opening = right.bounds[0, 0] - left.bounds[1, 0]
    print("Stud width at most, flat separation", projected, opening)
    assert projected < opening

    # Circumscribed collision envelopes over the entire motion box.
    envelopes = []
    narrow = []
    other = []
    banks = []
    for m in stems + crown:
        (lo, hi), r = bounds(m, z)
        lo += dx
        hi += dx
        eps = (
            DRIFT
            + max(abs(lo - center[0]), abs(hi - center[0])) * (1 - np.cos(lean))
            + r * np.sin(lean)
            + 1e-6
        )
        lo -= eps
        hi += eps
        cuts = np.linspace(lo, hi, 21) if m in stems and hi - lo > 3 else [lo, hi]
        if m is tube:
            assert ends[0] + dx + eps < WINDOW[0] < WINDOW[1] < ends[1] + dx - eps
            cuts = [lo, *WINDOW, hi]
        for a, b in itertools.pairwise(cuts):
            R = (r / np.cos(lean) + max(sway(a), sway(b)) + 2e-6) / np.cos(np.pi / 96)
            seg = np.array([[a, 0, z], [b, 0, z]])
            solid = trimesh.creation.cylinder(R, segment=seg, sections=96)
            envelopes.append(solid)
            if (a, b) != WINDOW:
                narrow.append(solid)
            if m in collars:
                banks.append((a, b, R))
            else:
                other.append(solid)
    # Even at a single angled or edge stud contact of arbitrary force,
    # about that contact the guide reactions have an unopposed moment
    # on the axis normal to X and the transverse displacement.
    arm = min(a for a, b, r in banks) - WINDOW[1]
    reach = max(r for a, b, r in banks) + far + lim
    moment = arm * transverse - reach * (np.sin(lean) + MU)
    print(
        "Arm at least, transverse reach at most, unbalanced moment per unit guide normal at least",
        arm,
        reach,
        moment,
    )
    assert moment > 0

    all_parts = body(trimesh.util.concatenate(envelopes))
    not_tube = body(trimesh.util.concatenate(narrow))
    not_collars = body(trimesh.util.concatenate(other))
    print("Case clearance outside band", gap(not_tube, body(case)))
    print("Winding journal clearance", gap(all_parts, trial.bodies["windingPinion"]))
    print("Remaining shaft to lever", gap(not_collars, trial.bodies["stud"]))
    bypass = body(
        trimesh.util.concatenate([m for m in pinions if m is not socket]),
        c["slidingPinion"],
    )
    clear = {}
    count = 0
    for k in cases:
        q, _, _ = k.seat()
        k.place(q)
        assert gap(all_parts, k.bodies["balanceStop"]) > 0
    for i, g, _, obj in neighbours(scene, cases):
        if g in ("stem", "crown"):
            continue
        if g == "slidingPinion":
            assert abs(obj.getTranslation()[0] - trial.slider[0]) < 1e-6
            bypass.setTranslation(obj.getTranslation())
            bypass.setRotation(obj.getRotation())
            obj = bypass
        probe = (
            not_tube
            if g == "caseBand"
            else not_collars
            if g == "settingLever"
            else all_parts
        )
        if g == "settingLever":
            rest.setTranslation(obj.getTranslation())
            rest.setRotation(obj.getRotation())
            assert gap(all_parts, rest) > 0
        count += 1
        assert (
            fcl.collide(probe, obj, fcl.CollisionRequest(), fcl.CollisionResult()) == 0
        ), (i, g)
        if g in ("windingPinion", "slidingPinion", "settingLever", "caseBand"):
            d = gap(probe, obj)
            assert d > 0, (i, g, d)
            clear[g] = min(clear.get(g, np.inf), d)
    assert count == 1808
    print(
        "Pairs",
        count,
        "nearest envelopes",
        sorted(clear.items(), key=lambda x: x[1]),
    )


if __name__ == "__main__":
    check()
