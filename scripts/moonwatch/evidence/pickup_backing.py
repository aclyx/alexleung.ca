"""Does the new runner outline explain the DTK 19 shoulder or pickup?

Pass the same DTK 19 image as pickup_profile.py, optionally a GLB.
Allow all rotation angles independently even at the two shoulder points.
"""

import itertools
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from pickup_crest import collar_bounds
from pickup_facets import post_center
from pickup_lap import extension
from pickup_profile import shoulder
from pickup_seat import reset_stroke, slide_axis
from pickup_shoulder import radius, rim_fit
from PIL import Image


def translation(scene, plate, along, angle, stroke, out):
    # Irrespective of backing angle, the entire bore fits in a circle
    # around its own centre. A staff point on the opposite side must fit,
    # even after the collar takes up its whole angular clearance. Lateral
    # offsets cannot increase available travel along the slot.
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    radial = np.linalg.norm(plate.vertices[:, :2], axis=1)
    outer = radial[radial < 0.35].max()
    v = staff.vertices[:, :2]
    longitudinal = v @ along
    transverse = v @ [-along[1], along[0]]
    limits = []
    support = body(staff)
    test = body(plate)
    assert distance(test, support) > 0.00124
    for sign, shift in ((1, -stroke), (-1, out)):
        i = np.argmax(sign * longitudinal)
        pair = staff.vertices[np.linalg.norm(v - v[i], axis=1) < 1e-6, 2]
        assert pair.min() <= plate.bounds[0, 2] and pair.max() >= plate.bounds[1, 2]
        limit = (
            outer
            - sign * longitudinal[i] * np.cos(angle)
            + abs(transverse[i]) * np.sin(angle)
        )
        limits.append(limit)
        test.setTranslation(np.r_[shift * along, 0])
        assert distance(test, support) <= 0 and abs(shift) > limit
    print("Maximum translations from concentric (mm)", np.array(limits))
    assert max(limits) < 0.001501


def profile(web, vertices, path, allowance):
    expected = "094550fb8cce342ab97967703dbe39bd5db894db52aa0e8b7be4244146c8f940"
    assert sha256(path.read_bytes()).hexdigest() == expected
    with Image.open(path) as photo:
        gray = photo.convert("L")
        native = np.asarray(gray, float)
        small = np.asarray(gray.resize((800, 450), Image.Resampling.LANCZOS), float)
    rows = []
    radii = np.linalg.norm(vertices[:, :2], axis=1)
    z = web.bounds[0, 2] - vertices[:, 2]
    for roll, cutoff, fixed in itertools.product(
        (14.75, 15, 15.25, 15.375), (145, 175, 205, 215), (False, True)
    ):
        phi = np.radians(roll)
        rim, _, _, residual = rim_fit(
            small, phi, cutoff, fixed * web.extents[2] / radius(web)
        )
        _, b, q, cy, r = rim
        s, u = r / radius(web), np.sqrt(1 - q * q)
        edge = shoulder(native, phi, cutoff)
        assert residual < 1.1 and min(edge) > 35
        # Maximum projected X at ANY Y. The expression is convex in XYZ,
        # so the vertex maximum also bounds complete triangles at all rolls.
        shortfall = edge - (b + s * np.max(q * radii + u * z))
        # Grant the full finger translation, the outermost radius at the
        # lowest Z and 3 px toward the model in both image coordinates.
        transverse = (np.array([20, 48]) - cy - 3) / s
        depth = np.sqrt((radii.max() + allowance) ** 2 - transverse**2)
        extra = ((edge - 3 - b) / s - q * depth) / u - z.max()
        rows.append([*shortfall, *extra])
    print("Shortfall at Y=20,48 (px), minimum extra depth (mm)")
    print(np.percentile(rows, [0, 50, 100], axis=0))
    assert len(rows) == 32 and np.all(np.min(rows, axis=0) > [5, 4, 0.03, 0.07])


def check(scene, path):
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    (wheel,) = solids(scene, "transfer", "brass")
    (plate,) = solids(scene, "runner", "silver")
    (rim,) = [m for m in solids(scene, "runner", "steel") if radius(m) > 1]
    web = max(solids(scene, "runner", "brass"), key=radius)
    pads = sorted(solids(scene, "runner", "dark"), key=radius)
    caps = [m for m in solids(scene, "runner", "polish") if 2.5 < m.bounds[0, 2] < 2.56]
    assert len(pads) == len(caps) == 3
    vertices = np.vstack([m.vertices for m in [plate, rim, *pads, *caps]])
    _, lag, bound, delta, lateral = collar_bounds(scene, bar)
    along = slide_axis(collar, bar)
    stroke = reset_stroke()
    out = extension(scene, collar, along, lag)
    print("Reset and outer limit (mm)", stroke, out)
    translation(scene, plate, along, bound, stroke, out)

    _, b, c = map(post_center, pads)
    t = (c - b) / np.linalg.norm(c - b)
    n = np.array([-t[1], t[0]])
    # Measure the actual supporting face. Both corners and at least one
    # intervening point must lie on the same line.
    p = rim.vertices[:, :2]
    offset = (p - b) @ n
    face = p[offset > offset.max() - 1e-6] @ t
    print("Steel outer face offset and span (mm)", offset.max(), np.ptp(face))
    assert (
        abs(offset.max() - 0.5) < 1e-6 and np.ptp(face) > 2.79 and min(abs(face)) < 0.1
    )
    print(
        "Angle to slot (deg), reset across face (mm)",
        np.degrees(np.arcsin(abs(n @ along))),
        stroke * abs(n @ along),
    )
    transfer = axis(scene, "transfer")
    reach = (
        np.linalg.norm(transfer)
        - np.linalg.norm(wheel.vertices[:, :2] - transfer, axis=1).max()
    )
    allowance = np.linalg.norm(delta) + lateral
    gap = reach - np.linalg.norm(vertices[:, :2], axis=1).max() - allowance
    print("All-angle margin to transfer with full slide (mm)", gap)
    assert gap > 0.191
    profile(web, vertices, path, allowance)


if __name__ == "__main__":
    scene = trimesh.load_scene(
        sys.argv[2] if len(sys.argv) > 2 else MODEL, process=False
    )
    check(scene, Path(sys.argv[1]))
