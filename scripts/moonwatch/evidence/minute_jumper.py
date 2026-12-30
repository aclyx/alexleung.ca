"""Compare the jumper to DTK 16/17, then exercise its actual contact surfaces.

Run from the root with the chrono_bridge.py environment. Use --before
with the preceding GLB for a comparison at its archived zero pose. The
optional --photos directory holds the unmodified 800 px PDF extracts.
"""

import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import LineString, MultiPoint, Point, Polygon
from shapely.ops import unary_union

from bridge_views import project
from yoke_leaf import leaf_shapes
from chrono_bridge import MODEL, POSES, axis, body, distance, flat_face, solids


# 800 px service frames. Neither the rocker nor its fittings set the cameras.
# On 16 the bridge masks the root, so sample only the exposed return.
EDGES = {
    16: [
        (249, 380), (262, 390), (275, 400), (289, 410), (303, 420), (322, 430),
        (339, 436), (347, 436), (349, 430), (347, 420), (344, 410), (338, 404),
        (328, 402), (314, 400), (308, 398), (302, 390), (297, 380),
    ],
    17: [
        (478, 223), (480, 212), (487, 210), (516, 224), (538, 235), (550, 253),
        (547, 277), (539, 318), (531, 344), (522, 369), (510, 386), (504, 384),
        (495, 365), (496, 357), (516, 335), (511, 297), (506, 291), (490, 283),
        (483, 264), (484, 243),
    ],
}


def rotation(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def scan(photos, view, curve, check):
    from PIL import Image

    # The two exposed flanks are isolated on light background in these
    # rows. Keep the rows fixed even if a shortened hook misses all of them.
    if view == 16:
        file, start, stop, low, high = "img-031.jpg", 384, 435, 236, 355
    else:
        file, start, stop, low, high = "img-032.jpg", 346, 385, 474, 563
    image = np.asarray(Image.open(photos / file).convert("L"))
    assert image.shape == (450, 800)
    for cutoff in (130, 165, 210):
        dark = image[start:stop, low:high] < cutoff
        assert dark.any(axis=1).all()
        left = low + dark.argmax(axis=1)
        right = high - 1 - dark[:, ::-1].argmax(axis=1)
        points = np.column_stack((np.r_[left, right], np.tile(np.arange(start, stop), 2)))
        gaps = [curve.distance(Point(p)) for p in points]
        print(f"DTK {view} exposed hook, {len(gaps)} edges L < {cutoff}, "
              f"mean/max {np.mean(gaps):.2f}/{max(gaps):.2f} px")
        if check:
            assert np.mean(gaps) < 6 and max(gaps) < 14, (view, cutoff)


def compare(scene, lever, spring, photos=None, baseline=False):
    def error(name, curve, picks, mean, peak):
        gaps = [curve.distance(Point(p)) for p in picks]
        print(f"{name} ({len(gaps)} picks) mean/max {np.mean(gaps):.2f}/{max(gaps):.2f} px")
        if not baseline:
            assert np.mean(gaps) < mean and max(gaps) < peak, (name, gaps)

    (web,) = solids(scene, "minuteJumper", "brushed")
    pivot = axis(scene, "minuteJumper")
    for view, picks in EDGES.items():
        high = view == 16
        face = flat_face(web, high)
        outline = (np.asarray(face.exterior.coords) - pivot) @ rotation(lever)[:2, :2].T + pivot
        xyz = np.c_[outline, np.full(len(outline), web.bounds[int(high), 2])]
        limits = (5, 12) if high else (3, 7)
        curve = LineString(project(view, xyz))
        error(f"DTK {view} rocker", curve, picks, *limits)
        if photos:
            scan(photos, view, curve, not baseline)

    root = axis(scene, "minuteLeaf")
    (leaf,) = solids(scene, "minuteLeaf", "steel")
    centerline = leaf.bounds.copy()
    centerline[:, 1] = leaf.bounds[:, 1].mean()
    centerline[:, 2] = leaf.bounds[0, 2]
    centerline[:, :2] = (centerline[:, :2] - root) @ rotation(spring)[:2, :2].T + root
    error("DTK 17 leaf", LineString(project(17, centerline)),
          [(408, 109), (426, 139), (443, 169), (460, 199), (470, 219)], 2, 4)
    metal = np.vstack([m.vertices for m in solids(scene, "jumperSeat", "gold")])
    error("DTK 17 clamp", MultiPoint(project(17, metal)).convex_hull.exterior,
          [(362, 56), (374, 49), (389, 46), (406, 79), (404, 88), (381, 98), (372, 83)],
          3, 6)


def pivot_fit(scene):
    # Diagnostic planar sensitivity check, independent of the parallax
    # cameras above. Last pick is always held out. Normalize by each
    # registration's own scale before combining views of different sizes.
    five = [
        [[605, 109], [416, 331], [449, 164], [518, 134], [298, 130], [250, 330]],
        [[107, 325], [396, 371], [264, 272], [193, 291], [351, 133], [518, 257]],
        [[185, 276], [358, 411], [313, 299], [257, 286], [422, 237], [479, 391]],
        [[293, 111], [507, 168], [381, 196], [338, 159], [402, 299], [559, 266]],
    ]
    three = [
        [[800, 978], [628, 978], [665, 797], [569.230, 909.055]],
        [[608, 541], [489, 541], [516, 427], [448.203, 496.793]],
        [[594, 266], [711, 224], [745, 349], [774.690, 251.791]],
    ]
    controls = [axis(scene, name) for name in ("runner", "counter", "transfer")]
    candidates = np.array([[-9.099, 2.673], [-8.973, 3.296], axis(scene, "minuteJumper")])
    misses = []
    for marks in five + three:
        if len(marks) == 6:
            ref = controls + [[-1.782, 1.132], [-4.914, 5.103]]
        else:
            ref = controls[:2] + [[-5.346, 7.263]]
        fit = np.linalg.lstsq(np.c_[ref, np.ones(len(ref))], marks[:-1], rcond=None)[0]
        expected = np.linalg.solve(fit[:2].T, marks[-1] - fit[2])
        misses.append(np.linalg.norm(candidates - expected, axis=1))
    rms = np.sqrt(np.mean(np.square(misses), axis=0))
    print("Seven-view RMS in model mm, old top / old bottom / refit", rms.round(4))
    assert rms[2] < min(rms[:2])


def supports(scene):
    (plate,) = solids(scene, "works", "stripes")
    top = flat_face(plate, True)
    for name in ("minuteJumper", "minuteLeaf"):
        center = axis(scene, name)
        (ring,) = [
            m for m in solids(scene, "works", "dark")
            if np.linalg.norm(m.bounds.mean(0)[:2] - center) < 0.01
        ]
        foot = flat_face(ring, False)
        assert top.contains(foot) and abs(ring.bounds[0, 2] - plate.bounds[1, 2]) < 1e-6
        print(f"{name} upper rim backed, margin {top.boundary.distance(foot):.4f}")

    (web,) = solids(scene, "minuteJumper", "brushed")
    (collar,) = solids(scene, "minuteJumper", "gold")
    (post,) = solids(scene, "jumperSeat", "steel")
    (lip,) = solids(scene, "jumperSeat", "dark")
    (shoe,) = solids(scene, "minuteJumper", "polish")
    (heel,) = solids(scene, "minuteJumper", "steel")
    under = flat_face(web, False)
    # A thin pin touching only a corner of the return used to pass a
    # connectedness check. Require a broad shoe and full bearing for both.
    for piece, area in ((shoe, 0.2), (heel, 0.01)):
        cap = flat_face(piece, True)
        assert cap.area > area and under.contains(cap)
        assert distance(body(web), body(piece)) <= 0
    front, rear = flat_face(collar, False), flat_face(web, True)
    front_overlap = front.intersection(flat_face(lip, True)).area
    planes = post.triangles
    shoulder = planes[np.max(abs(planes[:, :, 2] - 2.798), axis=1) < 1e-5]
    shoulder_face = unary_union([Polygon(f[:, :2]) for f in shoulder])
    rear_overlap = rear.intersection(shoulder_face).area
    assert front_overlap > 0.04 and rear_overlap > 0.05
    print(f"Retaining overlaps {front_overlap:.5f} and {rear_overlap:.5f} square mm")
    assert abs(collar.bounds[0, 2] - lip.bounds[1, 2] - 0.019) < 1e-5
    assert abs(shoulder[0, 0, 2] - web.bounds[1, 2] - 0.020) < 1e-5
    return web, collar, post, lip, shoe, heel


def motion(scene, samples):
    web, collar, post, lip, shoe, heel = supports(scene)
    (leaf,) = solids(scene, "minuteLeaf", "steel")
    (gear,) = solids(scene, "counter", "gold")
    (wheel,) = solids(scene, "counter", "brass")
    clamp = list(solids(scene, "jumperSeat", "gold"))
    (base,) = [m for m in clamp if m.bounds[0, 2] > leaf.bounds[1, 2]]
    jaws = [m for m in clamp if m is not base]
    assert len(jaws) == 2 and all(len(flat_face(m, False).interiors) == 1 for m in jaws)
    for jaw in jaws:
        assert jaw.bounds[0, 2] < leaf.bounds[0, 2] < leaf.bounds[1, 2] < jaw.bounds[1, 2]
        assert distance(body(jaw), body(base)) <= 0

    def moving(mesh, name="minuteJumper"):
        center = np.r_[axis(scene, name), 0]
        obj = body(mesh.copy().apply_translation(-center))
        obj.setTranslation(center)
        return obj

    stem, bush, pad, cam = map(moving, (web, collar, shoe, heel))
    rim, hub = moving(gear, "counter"), moving(wheel, "counter")
    pin, stop, seat, left, right = map(body, (post, lip, base, *jaws))

    def check(label, readings, low, high):
        lo, hi = min(readings), max(readings)
        print(f"{label}, {len(readings)} gaps {lo:.7f}–{hi:.7f}")
        assert low < lo <= hi < high, (label, lo, hi)

    def swing(q):
        for obj in (stem, bush, pad, cam):
            obj.setRotation(rotation(q))

    pitch = samples["jumper"]
    assert len(pitch) == 513
    tip, arm = [], []
    for w, q in pitch:
        swing(q)
        rim.setRotation(rotation(w))
        hub.setRotation(rotation(w))
        tip.append(distance(pad, rim))
        arm.append(distance(stem, hub))
    check("Shoe to counter teeth", tip, 0.0058, 0.0062)
    print(f"Web to counter body, minimum {min(arm):.7f}")
    assert min(arm) > 0.11
    # Freeze the moving shoe at every interior sample. On approach
    # a forward nudge must reduce the gap. Beyond the crest it must
    # open the gap so the loaded shoe can follow without another lift.
    offset = np.pi / (30 * 512)
    adverse = []
    for i, (w, q) in enumerate(pitch):
        if i in (0, 256, 512):
            continue
        swing(q)
        rim.setRotation(rotation(w - offset))
        back = distance(pad, rim)
        rim.setRotation(rotation(w + offset))
        forward = distance(pad, rim)
        if not (forward < tip[i] < back if i < 256 else back < tip[i] < forward):
            adverse.append(i)
    print("Adverse half-interval perturbations at 510 interior positions", len(adverse))
    assert not adverse, adverse

    def perturb(label, fraction, lever):
        swing(lever)
        rows = []
        for mark in (np.arange(30) + fraction) * (2 * np.pi / 30):
            row = []
            for delta in (-0.001, 0, 0.001):
                rim.setRotation(rotation(mark + delta))
                row.append(distance(pad, rim))
            rows.append(row)
        print(f"{label} at -0.001, 0, +0.001 rad across 30 teeth",
              np.min(rows, axis=0), np.max(rows, axis=0))
        return np.array(rows).T

    # Freeze the returned shoe and move the wheel either side of every
    # mark. A shoe resting on just one flank opens a larger gap to one
    # side. Use the exported solids independently of the pitch table.
    back, at, forward = perturb("Seated shoe", 0, pitch[0][1])
    assert np.all(at > np.maximum(back, forward) + 0.001)
    assert np.max(abs(back - forward)) < 0.0001
    # At every half pitch the raised shoe must let the wheel turn
    # away on either side, including on the reverse trip during reset.
    back, at, forward = perturb("Raised shoe", 0.5, pitch[256][1])
    assert np.all(at < np.minimum(back, forward))
    assert np.max(abs(back - forward)) < 0.000001
    # A jammed jumper must conflict with the next tooth at half pitch.
    swing(pitch[0][1])
    rim.setRotation(rotation(pitch[256][0]))
    assert distance(pad, rim) <= 0

    angles = {
        (p["rotation"]["minuteJumper"], p["rotation"]["minuteLeaf"])
        for key in ("frames", "controls") for p in samples[key].values()
    }
    assert len(angles) > 100
    gaps, moments = [], []
    root = axis(scene, "minuteLeaf")
    pivot = axis(scene, "minuteJumper")
    lever = heel.bounds.mean(0)[:2] - pivot
    seated = samples["frames"]["ready"]["rotation"]["minuteLeaf"]
    assert all(a == seated for _, a in angles), "The blade slides in the clamp"
    angles.update((q, seated) for _, q in pitch)
    shapes = leaf_shapes(leaf, np.r_[root, 0], (
        {"rotation": {"minuteJumper": q}} for q, _ in sorted(angles)
    ), driver="minuteJumper")
    # Use material stations on the exported faces, including both sides of the jaw.
    local = leaf.vertices - np.r_[root, 0]
    stations, ids = np.unique(local[:, 0], return_inverse=True)
    assert len(stations) >= 30 and abs(stations[1] - 0.93) < 1e-6
    def midpoints(points):
        return np.array([points[ids == i].mean(axis=0) for i in range(len(stations))])

    seated_shape = shapes[pitch[0][1]]
    lengths = np.linalg.norm(np.diff(midpoints(seated_shape), axis=0), axis=1)
    strain, slide, travel = [], [], []
    for q, a in sorted(angles):
        swing(q)
        flexed = shapes[q]
        centers = midpoints(flexed)
        strain.append(np.max(abs(np.linalg.norm(np.diff(centers, axis=0), axis=1) / lengths - 1)))
        motion = np.linalg.norm(flexed - seated_shape, axis=1)
        slide.append(motion[ids <= 1].max())
        travel.append(motion.max())
        blade = body(trimesh.Trimesh(flexed, leaf.faces, process=False))
        blade.setTranslation(np.r_[root, 0])
        blade.setRotation(rotation(a))
        # Both lips flank the spring instead of sitting on one side.
        normal = rotation(a)[:2, 1]
        side = [(jaw.vertices[:, :2] - root) @ normal for jaw in jaws]
        assert min(max(v) for v in side) < -0.045 and max(min(v) for v in side) > 0.045
        # The heel must be on the loaded side. The leaf normal there
        # must urge the shoe toward the valley on every pose.
        tangent = rotation(a) @ (centers[-1] - centers[-2])
        normal = np.array([-tangent[1], tangent[0]]) / np.linalg.norm(tangent[:2])
        offset = rotation(q)[:2, :2] @ lever
        assert (pivot + offset - root) @ normal > 0
        moments.append(offset[0] * normal[1] - offset[1] * normal[0])
        gaps.append([distance(u, v) for u, v in (
            (blade, cam), (blade, stem), (blade, seat), (blade, left), (blade, right),
            (stem, pin), (bush, pin), (bush, stop),
        )])
    print(f"Clamp drift {max(slide):.8f}, tip travel {max(travel):.8f}, peak strain {max(strain):.8f}")
    assert max(slide) < 1e-6 and 0.010 < max(travel) < 0.011 and max(strain) < 1e-5
    print(f"Leaf moment arm {min(moments):.4f}–{max(moments):.4f}")
    assert min(moments) > 0.18
    limits = [
        ("Heel", 0.0059, 0.0064), ("Web", 0.0099, 0.0101),
        ("Bed", 0.0059, 0.0061), ("First lip", 0.005, 0.014),
        ("Second lip", 0.005, 0.014), ("Web journal", 0.018, 0.021),
        ("Collar journal", 0.018, 0.021), ("Retainer", 0.0189, 0.0191),
    ]
    for values, (label, low, high) in zip(np.array(gaps).T, limits, strict=True):
        check(label, values, low, high)
    # Moving either lip inwards should trap the leaf.
    blade = moving(leaf, "minuteLeaf")
    blade.setRotation(rotation(seated))
    normal = rotation(seated)[:2, 1]
    for lip, mesh in zip((left, right), jaws, strict=True):
        sense = np.sign((mesh.bounds.mean(0)[:2] - root) @ normal)
        lip.setTranslation(np.r_[-0.03 * sense * normal, 0])
        assert distance(blade, lip) <= 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--photos", type=Path)
    args = parser.parse_args()
    if args.before:
        old = trimesh.load_scene(args.before, process=False)
        compare(old, 0.011199035644531256, -2.176080133909775, args.photos, True)
    current = trimesh.load_scene(MODEL, process=False)
    data = json.loads(subprocess.check_output(["node", POSES, "--minute"]))
    ready = data["frames"]["ready"]["rotation"]
    compare(current, ready["minuteJumper"], ready["minuteLeaf"], args.photos)
    pivot_fit(current)
    motion(current, data)
