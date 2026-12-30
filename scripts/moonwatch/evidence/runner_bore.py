"""Can the service views or radial loading select the runner bore?

Run from the repository root with 06.png, then ref-040.jpg and ref-042.jpg
from pdfimages -j on the audit. All optical bounds are conditional on the
other modeled parts. No actual friction coefficient is assumed.
"""

import sys
from hashlib import sha256
from itertools import product
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, solids
from pickup_capture import profile
from pickup_chain import PROGRAM, read
from pickup_drive import stop
from pickup_facets import upright
from pickup_flanks import Pair
from pickup_port import runner
from pickup_seat import bore, slide_axis
from pickup_shoulder import radius, rim_fit
from PIL import Image
from recorder_faces import section
from scipy.spatial import ConvexHull
from shapely.affinity import rotate
from shapely.geometry import Point


def photos(paths, thickness, upper, lower):
    for path, key in zip(
        paths,
        [
            "508f663d11c3fde86b6c2eef3a42b6a0595cfd2555882d85c3bfcf8985e0954d",
            "aeaed242fed94636f0589bac3ec7957006ecde25bb78744d9d85ba4589471364",
            "094550fb8cce342ab97967703dbe39bd5db894db52aa0e8b7be4244146c8f940",
        ],
    ):
        assert sha256(Path(path).read_bytes()).hexdigest() == key
    for path, f in zip(paths[:2], [upright, runner]):
        with Image.open(path) as image:
            red = np.asarray(image.convert("RGB"), float)[:, :, 0]
        _, rect, *_ = f(red)
        # Scaled orthography. The rectifier maps ellipse to circle.
        tilt = np.arccos(1 / np.linalg.cond(rect))
        print(path, "rear tilt (deg)", np.degrees(tilt))
        assert tilt < upper
    with Image.open(paths[2]) as image:
        gray = np.asarray(
            image.convert("L").resize((800, 450), Image.Resampling.LANCZOS), float
        )
    q = [
        rim_fit(gray, np.radians(roll), cut, fixed * thickness)[0][2]
        for roll, cut, fixed in product(
            (14.75, 15, 15.25, 15.375), (145, 175, 205, 215), (False, True)
        )
    ]
    lo, hi = np.arccos([max(q), min(q)])
    print("DTK 19 tilt range (deg)", np.degrees([lo, hi]))
    assert lo > lower


def arms(scene):
    driver, _, _ = profile(scene, "drive", "brass", 80)
    tips, _, _ = profile(scene, "coupling", "gold", 60)
    rim, _, _ = profile(scene, "runner", "brass", 160)
    X = axis(scene, "drive")
    outer, inner = Pair(driver, tips), Pair(tips, rim)
    moments = []
    for p in read(PROGRAM):
        Q = np.array(p["coupling"])
        r = p["rotation"]
        d, c, w = r["drive"], r["coupling"], r["runner"]
        bias, md, mc = outer.gap(X, d, Q, c)[1]
        _, ma, mw = inner.gap(Q, c + bias, np.zeros(2), w - 0.75 * bias)[0]
        assert mc < 0 < ma and md < 0 < mw
        moments.append(mw)
    print(
        "Loaded tooth moments per unit normal, model mm",
        len(moments),
        min(moments),
        max(moments),
    )
    assert len(moments) == 63
    return min(moments)


def radial_only(m, R, r, rs, D):
    # Web center fixed. The staff can translate by D in any direction.
    # Any radial wall reached has an outward normal within alpha of
    # that translation, since the unshifted staff fits in radius rs.
    alpha = np.arccos((r - rs) / D)
    # Per unit normal force, an edge with support h in [r,R] has
    # moment >= -t plus f*h, where f is signed friction along +90°.
    t = np.sqrt(R * R - r * r)
    print("Normal half-angle (deg), radial moment limit (mm)", np.degrees(alpha), t)

    # A frictionless driving tooth gives a positive moment >= m times
    # the resultant force. For any fixed unit vector e, equilibrium
    # would require sum(M + m * dot(e,F)) <= 0 over wall reactions.
    # Choose e to equalize the worst bounds at both endpoints of
    # the friction interval. The original expression is affine in f.
    def bound(mu):
        turn = np.arcsin(-mu * (R + r) / (2 * m * (np.sin(alpha) + mu * np.cos(alpha))))
        result = []
        for f in [-mu, mu]:
            angle = alpha + abs(np.arctan(f) - turn)
            assert angle < np.pi
            proj = np.hypot(1, f) * np.cos(angle)
            result.append(-t + min(f * R, f * r) + m * proj)
        return min(result)

    print("Moment residual lower bounds at 0.94 and 1.00", bound(0.94), bound(1.0))
    assert bound(0.94) > 0 and bound(1.0) < 0


def wall(mesh, z, lower, upper):
    # Every cut edge is extruded through the claimed height.
    t = mesh.triangles
    use = (
        (np.linalg.norm(t[:, :, :2], axis=2).max(axis=1) < 0.35)
        & (t[:, :, 2].min(axis=1) < z)
        & (t[:, :, 2].max(axis=1) > z)
    )
    lo, hi = np.unique(t[use, :, 2])
    assert lo <= lower and hi >= upper
    pairs = {}
    for tri in t[use]:
        a, b = np.unique(tri[:, :2], axis=0)
        pairs.setdefault((tuple(a), tuple(b)), []).append(tri)
    for faces in pairs.values():
        assert len(faces) == 2
        vertices, count = np.unique(np.vstack(faces), axis=0, return_counts=True)
        assert sorted(count) == [1, 1, 2, 2]
        # The shared edge must be the diagonal.
        assert np.linalg.norm(np.ptp(vertices[count == 2, :2], axis=0)) > 0
        assert np.ptp(vertices[count == 2, 2]) == hi - lo


def check(scene, paths):
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (back,) = solids(scene, "runner", "silver")
    (hub,) = solids(scene, "heart", "steel")
    web = max(solids(scene, "runner", "brass"), key=radius)
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    along = slide_axis(collar, bar)
    frame = np.column_stack((along, [-along[1], along[0]]))
    xy = staff.vertices[:, :2] @ frame
    v = xy[ConvexHull(xy).vertices]
    origin = Point(0, 0)
    shaft, _ = section(staff, [0, 0], 2.72)
    boss, (seat,) = section(hub, [0, 0], 2.784)
    _, (hole,) = section(back, [0, 0], 2.6)
    _, apertures = section(web, [0, 0], 2.72)
    (cut,) = (a for a in apertures if a.contains(origin))
    R = max(np.linalg.norm(a.exterior.coords, axis=1).max() for a in (cut, hole))
    rs = radius(staff)
    # At neutral the fitted boss and staff fill one disk. A matched
    # bore cannot tolerate yaw. Copying the round backing bore instead
    # admits all angles, not just those stopping on the present flats.
    assert seat.hausdorff_distance(shaft) < 1e-10
    assert cut.contains(shaft) and hole.exterior.distance(origin) > rs
    assert not seat.covers(rotate(shaft, 0.001, origin=(0, 0), use_radians=True))
    print(
        "Minimum current gap and lower bound at round bore",
        cut.exterior.distance(shaft),
        hole.exterior.distance(origin) - rs,
    )
    print("Current play (deg)", np.degrees([stop(web, v, frame, s) for s in (-1, 1)]))

    # A direct sightline must exit the web through its central hole.
    # All alternative cuts lie within R. The web and backing have
    # continuous, vertical central walls and the staff spans both.
    assert back.bounds[1, 2] == web.bounds[0, 2]
    assert all(p.distance(origin) > 0.5 for p in apertures if not p.contains(origin))
    wall(web, 2.72, *web.bounds[:, 2])
    wall(back, 2.6, *back.bounds[:, 2])
    wall(staff, 2.72, back.bounds[0, 2], 2.784)
    # Rear rays have to miss the solid disk just above the web.
    upper = np.arctan((boss.exterior.distance(origin) - R) / (2.784 - web.bounds[1, 2]))
    # Below, a ray through the backing must fit in radius R while
    # avoiding the shaft disk of radius a. Its longest XY path is
    # a chord tangent to that disk.
    a = shaft.exterior.distance(origin)
    lower = np.arctan(2 * np.sqrt(R * R - a * a) / back.extents[2])
    print(
        "Rear maximum and underside minimum occluded tilt (deg)",
        np.degrees([upper, lower]),
    )
    photos(paths, web.extents[2] / radius(web), upper, lower)

    # Every shift direction has a supporting shaft vertex of projection
    # >= a and length >= q. Require it to remain in the backing bore.
    q = np.linalg.norm(v, axis=1).min()
    D = np.sqrt(a * a + R * R - q * q) - a
    planes = bore(web)
    h = -planes[:, 2]
    flats = h[h < 0.3]
    assert len(flats) == 2 and np.max(np.abs(planes[h < 0.3, :2] @ along)) < 1e-6
    radial = min(h[h > 0.3].min(), hole.exterior.distance(origin))
    # Over [-1.5,1.5] degrees the maximum support toward a flat is
    # attained at a corner. Include orientation rounding in the angle.
    phi = np.radians(1.5) + 1e-6
    y = np.max(np.abs(v[:, 1]))
    assert y < rs * np.cos(phi)
    peak = y * np.cos(phi) + np.sqrt(rs**2 - y**2) * np.sin(phi)
    print("Maximum shift and remaining flat gap (mm)", D, flats.min() - peak - D)
    assert flats.min() - peak - D > 0.00093
    radial_only(arms(scene), R, radial, rs, D)


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False), sys.argv[1:])
