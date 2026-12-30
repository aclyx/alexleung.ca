"""Forces at the outward stop from before first touch through release.

Run from the repo root. The fork load is hypothetical. Test one unit of
axial compression and any nonnegative nose normal. The backing co-rotates
and need not apply shear. A separate sensitivity case imposes inward drag.
"""

import numpy as np
import shapely
import trimesh
from backing_support import backing_loads
from chrono_bridge import MODEL, axis, solids
from gears import rotation
from pickup_crest import collar_bounds
from pickup_drive import wrench
from pickup_lap import static_limit, trial
from pickup_seat import bore
from pickup_sliding import Trial
from scipy.spatial import ConvexHull
from shapely import MultiLineString, Point, get_coordinates
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient

MU = 0.10
FORK = 0.20


def seat(scene, model):
    (bar,) = solids(scene, "finger", "chrome")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (ring,) = solids(scene, "finger", "silver")
    (transfer,) = solids(scene, "transfer", "brass")
    _, lag, *_ = collar_bounds(scene, bar)
    turn = rotation(lag, False)[:2, :2]
    v = staff.vertices[:, :2] @ turn.T @ model.frame
    v = v[ConvexHull(v).vertices]
    h = bore(ring)
    n = h[:, :2] @ model.frame
    slack = -((v - [model.end, 0]) @ n.T + h[:, 2])
    i, j = np.where(slack < 1e-8)
    assert slack.min() > -1e-10 and len(i) == 3
    stop = np.argmin(n[j, 0])
    p, end = v[i[stop]], n[j[stop]]
    assert end[0] < -0.99
    position = np.vstack([model.faces[0], p])
    normals = np.vstack([model.faces[1], end])
    # Forces on the four vertical sides can all act at the collar's
    # mid-height. Use the arm about the staff, not the translated hole.
    z = np.mean(ring.bounds[:, 2])
    assert (
        transfer.bounds[0, 2]
        < bar.bounds[0, 2]
        < z
        < bar.bounds[1, 2]
        < transfer.bounds[1, 2]
    )
    for m in (bar, transfer):
        xy = m.vertices[:, :2]
        side = ConvexHull(xy).vertices
        for x in xy[side]:
            heights = m.vertices[(xy == x).all(axis=1), 2]
            assert heights.min() < z < heights.max()
    # Confirm each projected staff point is on BOTH actual sections.
    for m, xy in (
        (staff, position @ model.frame.T @ turn),
        (ring, (position - [model.end, 0]) @ model.frame.T),
    ):
        section = trimesh.intersections.mesh_plane(m, [0, 0, 1], [0, 0, z])
        outline = MultiLineString(section[:, :, :2].tolist())
        assert max(outline.distance(Point(a)) for a in xy) < 1e-7
    support = np.array([wrench(x, f) for x, f in zip(position, normals, strict=True)]).T
    print("Contact plane Z, endpoint, stop reaction and torque", z, p, support[:, 2])
    assert support[2].min() > 0
    return support, lag


def pressure_bound(model, angle):
    # Check the rotation-only field independently. For each segment
    # of a prong contact, midpoint and endpoint averages bound the
    # integral of |x| by convexity, without a quadrature error model.
    center, field = model.field(angle, model.end)
    load = field(0)
    axes = rotation(angle, False)[:2, :2] @ model.frame
    fork = affine_transform(model.foot, (*axes.T.ravel(), 0, 0))
    ring = affine_transform(model.ring, (*model.frame.T.ravel(), model.end, 0))
    patch = fork.intersection(ring)
    assert patch.geom_type == model.foot.geom_type
    assert len(shapely.get_parts(patch)) == (1 if model.joined else 2)
    np.testing.assert_allclose(np.array(patch.centroid.coords[0]), center, atol=1e-9)
    lower, upper = np.zeros((2, 3))
    for part in shapely.get_parts(patch):
        assert not part.interiors
        xy = np.array(orient(part).exterior.coords)
        d = np.diff(xy, axis=0)
        p = xy[:-1, None, :] + np.linspace(0, 1, 17)[None, :, None] * d[:, None, :]
        r = np.linalg.norm(p, axis=2)
        lo = np.linalg.norm(0.5 * (p[:, 1:] + p[:, :-1]), axis=2).mean(axis=1)
        hi = (0.5 * (r[:, 1:] + r[:, :-1])).mean(axis=1)
        w = -np.c_[d, (xy[:-1, 0] * d[:, 1] - xy[:-1, 1] * d[:, 0]) / 3]
        lower += np.minimum(lo[:, None] * w, hi[:, None] * w).sum(0)
        upper += np.maximum(lo[:, None] * w, hi[:, None] * w).sum(0)
    diff = np.maximum(upper / patch.area - load, load - lower / patch.area)
    return center, load, patch.area, diff


def fork_trial(model, support):
    # Between samples the ring stays fixed in the slot frame. The
    # change in the prong overlap is bounded by the area swept by
    # the fork perimeter. Bound changes of normalized averages twice,
    # once for changed area and once for normalization.
    reach = np.linalg.norm(get_coordinates(model.foot), axis=1).max()
    radius = np.linalg.norm(get_coordinates(model.ring), axis=1).max() + model.end
    angles = np.radians(np.linspace(310, 360, 501))
    delta = reach * model.foot.length * np.diff(angles).max() / 2
    B = np.linalg.inv(support)
    result = []
    threshold = []
    x, y = model.faces[0][np.argmax(model.faces[1][:, 1])]
    # Supporting functional for maximum outward shear at both flats.
    # It is zero on the positive-X rays, negative on the opposite
    # rays and on the end. A negative external value excludes balance.
    test = np.array([1, -MU * MU * y / x, -MU / x])
    assert test @ support[:, 2] < 0
    for p, n in zip(*model.faces, strict=True):
        assert abs(test @ wrench(p, n + [MU, 0])) < 1e-9
        assert test @ wrench(p, n - [MU, 0]) < 0
    for a in angles:
        c, w, area, err = pressure_bound(model, a)
        eps = 2 * delta / area
        err = err + eps * np.array([1, 1, radius]) + 1e-8
        cy = c[1] + model.h / 2 * FORK * w[1]
        beta = (test @ w) / (1 + MU * cy / x)
        threshold.append(beta)
        peak = c + model.h / 2 * FORK * (w[:2] + [beta, 0])
        assert min(backing_loads(peak, model.support)) > 0
        # The zero-load threshold is attained with no end reaction.
        rays = np.array(
            [wrench(p, n + [MU, 0]) for p, n in zip(*model.faces, strict=True)]
        ).T
        u = w + beta * np.array([-1, 0, cy])
        z = np.linalg.solve(rays[1:], -u[1:])
        assert min(z) > 0 and np.linalg.norm(u + rays @ z) < 1e-9
        for beta in (0, 0.1):
            # Optional residual inward shear. The actual relative speed
            # is zero once the collar is out. No such shear is required.
            back = c + model.h / 2 * FORK * (w[:2] + [beta, 0])
            weights = backing_loads(back, model.support)
            assert min(weights) > 0
            center_error = (
                eps * radius + model.h / 2 * FORK * np.linalg.norm(err[:2]) + 1e-8
            )
            reserve = model.support - np.linalg.norm(back) - center_error
            assert reserve > 0
            demand = FORK * (w + beta * np.array([-1, 0, back[1]]))
            forces = -B @ demand
            lower = forces - FORK * abs(B) @ (err + [0, 0, beta * center_error])
            assert min(lower) > 0
            # Independent three-dimensional force and moment check at
            # the staff center halfway up the collar. The two fork
            # tangentials have a distributed moment supplied by field().
            force = np.r_[FORK * w[:2], 1.0]
            moment = (
                np.cross([*c, 0], [0, 0, 1])
                + np.cross([0, 0, -model.h / 2], force)
                + [0, 0, FORK * w[2]]
            )
            backing = np.array([-FORK * beta, 0, -1])
            force += backing + np.r_[support[:2] @ forces, 0]
            moment += np.cross([*back, model.h / 2], backing) + [
                0,
                0,
                support[2] @ forces,
            ]
            assert max(np.linalg.norm(force), np.linalg.norm(moment)) < 1e-9
            result.append(np.r_[forces, -demand[2], min(lower), reserve])
    print(
        "Fork only, unit axial, beta 0 and .10: flat loads, end, staff torque, bounded minimum and backing reserve"
    )
    print("Minimum", np.min(result, axis=0))
    print("Maximum", np.max(result, axis=0))
    print(
        "Hypothetical residual drag ratio limit, sampled",
        min(threshold),
        max(threshold),
    )
    assert 0 < min(threshold) <= max(threshold) < 1


def nose_branch(scene, model, pose):
    """Continue the supporting face between all sampled poses."""
    (bar,) = solids(scene, "finger", "chrome")
    (wheel,) = solids(scene, "transfer", "brass")
    c = axis(scene, "transfer")
    v = bar.vertices[:, :2] @ model.frame + [model.end, 0]
    v = v[ConvexHull(v).vertices]
    # The transfer is prismatic across the bar. Pick the closest actual
    # edge at the first pose. Its outward normal loads the finger.
    heights = wheel.triangles[:, :, 2]
    overlap = (heights.max(1) > bar.bounds[0, 2]) & (heights.min(1) < bar.bounds[1, 2])
    assert np.all(wheel.face_normals[overlap, 2] == 0)
    triangles = shapely.polygons(wheel.triangles[:, :, :2] - c)
    wheel_xy = shapely.union_all(triangles[shapely.area(triangles) > 0])
    points = np.asarray(orient(wheel_xy).exterior.coords)
    sides = np.stack((points[:-1], points[1:]), axis=1)
    rb = np.linalg.norm(v, axis=1).max()
    rw = np.linalg.norm(points, axis=1).max()

    def transform(t, a):
        # Transfer turns clockwise, finger counterclockwise.
        relative = rotation(t + a, False)[:2, :2] @ model.frame
        return v @ relative.T - c @ rotation(a, False)[:2, :2].T, relative

    first, _ = transform(*pose[0])
    distances = shapely.distance(shapely.linestrings(sides), shapely.Polygon(first))
    i = np.argmin(distances)
    q, r = sides[i]
    length = np.linalg.norm(q - r)
    tangent = (r - q) / length
    normal = tangent[::-1] * [1, -1]
    # A face behind this line cannot contact a bar supported by it
    # in the interior of q-r. Bound all other edges by their travel.
    sides = np.delete(sides, i, axis=0)
    other = shapely.linestrings(sides[np.max((sides - q) @ normal, axis=1) > 0])
    steps = np.stack([np.roll(v, k, axis=0) - v for k in (-1, 1)])
    sizes = np.linalg.norm(steps, axis=2)
    x, y = model.faces[0][np.argmax(model.faces[1][:, 1])]
    cap = 0.071
    assert cap < MU < x / y
    margins = []
    assert np.diff(pose, axis=0).min() > 0
    pad = 1e-6
    for t, a in pose:
        b, _ = transform(t, a)
        assert 0 < min((b - q) @ normal) < 2e-7
        b, _ = transform(t + pad, a)
        assert min((b - q) @ normal) < 0

    def cross(p, n):
        return p[:, 0] * n[1] - p[:, 1] * n[0]

    # Append one box with the finger fixed at the crest. Grant transfer
    # travel through one pitch from first touch, plus pickup_lap's
    # angular repeat tolerance. Its derivative alone must open the gap.
    release = pose[0, 1] + 2 * np.pi / 20 + pad
    assert release > pose[-1, 1]
    pose = np.vstack([pose, [pose[-1, 0], release]])
    for (t, a), (dt, da) in zip(
        0.5 * (pose[1:] + pose[:-1]), np.diff(pose, axis=0), strict=True
    ):
        b, relative = transform(t, a)
        ht, ha = dt / 2 + pad, da / 2
        gap = shapely.distance(other, shapely.Polygon(b)).min() - rb * ht - rw * ha
        n = normal @ relative
        # A support vertex must have both neighbors in the positive
        # half-space. Retain every possible vertex over this angle box.
        err = ht + ha
        active = ((steps @ n) >= -err * sizes - 1e-12).all(axis=0)
        along = (b[active] - q) @ tangent
        drift = rb * err + np.linalg.norm(c) * ha
        edge = min(along.min(), length - along.max()) - drift
        # For the minimum signed plane gap the finger derivative is
        # -m and the transfer derivative is arm. Strict signs bracket a
        # continuous unique root even when the support vertex changes.
        m = -cross(v[active], n).max() - rb * err
        arm = cross(b[active], normal).min() - drift
        if dt == 0:
            print(
                "Held finger through release, other teeth and gap derivative", gap, arm
            )
            assert min(gap, arm) > 0
            continue
        # Bound the polynomial from static_limit at cap using the worst
        # force components. A positive result puts the root below cap.
        # m > x*S suffices for both flat pressures to be positive.
        radial, tangential = -n - err
        margin = m * cap + y * tangential * cap**2 + x * (n[0] - err)
        margins.append(
            [gap, edge, m, arm, radial, tangential, m - x * (-n[1] + err), margin]
        )
    print(
        "Continuous nose bounds, other teeth, flank ends, two lever arms, inward and tangential force, compression and friction margins",
        np.min(margins, axis=0),
    )
    assert np.min(margins) > 1e-6


def check(scene):
    model = Trial(scene)
    support, lag = seat(scene, model)
    fork_trial(model, support)
    # Keep the outward-stop normal from the fork construction. Add
    # any nonnegative multiple of the nose solution supported only by
    # the two flats. Convex friction cones preserve admissibility.
    contacts, pose = [], []

    def collect(root, advance, load):
        pose.append([root, advance])
        mu = static_limit(model.faces, load)
        assert 0 < mu < MU
        contacts.append([np.degrees(root), -load[2], mu])

    _, crest = trial(scene, 128, True, observe=collect)
    assert len(contacts) == 145 and 310 < contacts[0][0] < contacts[-1][0] < 360
    assert abs(contacts[-1][0] - np.degrees(crest - lag)) < 1e-7
    print(
        "Nose only: finger angle, staff torque and static flat coefficient at unit nose force"
    )
    print("Minimum", np.min(contacts, axis=0))
    print("Maximum", np.max(contacts, axis=0))
    nose_branch(scene, model, np.array(pose))


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
