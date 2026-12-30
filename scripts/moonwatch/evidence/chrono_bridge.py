"""Check the exported chronograph bridge against service picks and moving parts.

Run from the repository root with the environment for assembly.py and Shapely.
The CSV holds archived measurements on both sides of the same DTK 3861 part.
Model distances are in mm. No photographic height calibration is assumed.
"""

import csv
import json
import subprocess
from pathlib import Path

import fcl
import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

from assembly import MODEL, POSES, shape
from bridge_views import project
from yoke_leaf import leaf_shapes


def solids(scene, name, material=None, contact=None):
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != name:
            continue
        matrix, key = scene.graph[node]
        mesh = scene.geometry[key]
        if material and mesh.visual.material.name != material:
            continue
        meta = scene.graph.transforms.edge_data[name, node]["metadata"]
        if contact and meta.get("contact") != contact:
            continue
        ends = np.cumsum(meta["solidFaces"])
        assert ends[-1] == len(mesh.faces)
        for faces in np.split(mesh.faces, ends[:-1]):
            part = trimesh.Trimesh(mesh.vertices, faces, process=False)
            part.remove_unreferenced_vertices()
            yield part.apply_transform(matrix)


def axis(scene, name):
    return scene.graph[name][0][:2, 3]


def body(mesh):
    return fcl.CollisionObject(shape(mesh.vertices, mesh.faces))


def distance(a, b):
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())


def check_bearings(scene):
    # Resolve each through jewel by the shaft it surrounds. A nearest
    # surface alone could be a washer beside the shaft or an end gap.
    jewels = list(solids(scene, "works", "ruby"))
    (deck,) = solids(scene, "works", "stripes")
    assert len(jewels) == 3
    for name, radius, bore in (
        ("runner", 0.623, 0.101), ("counter", 0.623, 0.101), ("transfer", 0.480, 0.074)
    ):
        center = axis(scene, name)
        (shaft,) = [m for m in solids(scene, name, "polish") if m.bounds[1, 2] > 3.9]
        rings = [
            m for m in jewels if np.linalg.norm(m.bounds.mean(0)[:2] - center) < 0.001
        ]
        (jewel,) = rings
        # Require a through stone flush against the machined wall. Across
        # the straight seat the deck and ruby must match in all directions.
        # Two millionths of a mm allow for Float32 at the counter.
        v = jewel.vertices
        r = np.linalg.norm(v[:, :2] - center, axis=1)
        assert abs(r.max() - radius) < 2e-6
        assert abs(r.min() - bore) < 2e-6
        assert abs(v[:, 2].min() - 3.42) < 2e-6
        seat = deck.vertices
        wall = seat[(seat[:, 2] > 3.39) & (seat[:, 2] < 3.78), :2] - center
        wall = wall[np.linalg.norm(wall, axis=1) < radius + 0.02]
        assert len(wall) and abs(np.linalg.norm(wall, axis=1) - radius).max() < 2e-6
        for points in (wall, v[abs(r - radius) < 2e-6, :2] - center):
            angles = np.sort(np.arctan2(points[:, 1], points[:, 0]))
            assert np.diff(angles, append=angles[0] + 2 * np.pi).max() < 0.08
        assert distance(body(deck), body(jewel)) < 2e-6
        # The broad lower cup must also clear the full rotating shoulder.
        (shoulder,) = [
            m for m in solids(scene, name)
            if 3.32 < m.bounds[1, 2] < 3.6 and m.extents[2] > 0.5
            and np.linalg.norm(m.bounds.mean(0)[:2] - center) < 0.01
        ]
        gap = distance(body(shoulder), body(jewel))
        assert gap > 0.038, (name, gap)
        journal = v[abs(r - bore) < 2e-6, 2]
        assert np.linalg.norm(shaft.bounds.mean(0)[:2] - center) < 0.001, name
        low = max(shaft.bounds[0, 2], journal.min())
        high = min(shaft.bounds[1, 2], journal.max())
        radial = distance(body(shaft), body(jewel))
        assert high - low > 0.17 and 0.017 < radial < 0.019, (name, low, high, radial)
        print(
            f"{name} shaft in jewel, journal {high - low:.4f}, gap {radial:.6f}, "
            f"shoulder gap {gap:.6f}, ruby radius {radius:.3f}"
        )

    # Check the other supports independently of the upper bridge. Select
    # by axis and a witness plane through each journal, then measure the
    # overlap and minimum distance on the complete solids. The model
    # counter has both a bushing and a stepped journal in the annular setting.
    for name, finish, owner, metal, z, overlap, gap in (
        ("coupling", "silver", "arm", "steel", 2.43, 0.102, 0.027),
        ("coupling", "polish", "arm", "ruby", 3.29, 0.163, 0.018),
        ("transfer", "polish", "centerBridge", "ruby", 2.10, 0.065, 0.018),
        ("counter", "chrome", "plate", "brass", -2.0, 1.489, 0.025),
        ("counter", "chrome", "plate", "ruby", -0.72, 0.16, 0.018),
        ("hourRecorder", "steel", "dialPlate", "brass", -2.25, 0.248, 0.018),
        ("hourRecorder", "polish", "hourBridge", "steel", -3.14, 0.088, 0.018),
    ):
        center = axis(scene, name)

        def at_plane(group, material):
            (piece,) = [
                m
                for m in solids(scene, group, material)
                if m.bounds[0, 2] < z < m.bounds[1, 2]
                and np.linalg.norm(m.bounds.mean(0)[:2] - center) < 0.005
            ]
            return piece

        shaft = at_plane(name, finish)
        seat = at_plane(owner, metal)
        span = min(shaft.bounds[1, 2], seat.bounds[1, 2]) - max(
            shaft.bounds[0, 2], seat.bounds[0, 2]
        )
        closest = distance(body(shaft), body(seat))
        # Axial planes are Float32. Allow .0033 for chord sag on small
        # polygonal bores up to radius .258 with at least 20 facets.
        assert abs(span - overlap) < 1e-5 and abs(closest - gap) < 0.0033, (
            name,
            owner,
            span,
            closest,
        )
        print(
            f"{name} in {owner} {metal}, overlap {span:.4f}, surface gap {closest:.6f}"
        )


def index_rows():
    path = Path(__file__).parents[1] / "PHOTO-INDEX-31.csv"
    with path.open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def check_labels(scene):
    rows = index_rows()
    for photo in ("16", "17"):
        view = [r for r in rows if r["photo"] == photo and "bearing" in r["label"]]
        assert len(view) == 3

        def point(keyword):
            (row,) = [r for r in view if keyword in r["label"].lower()]
            return complex(float(row["x"]), float(row["y"]))

        # Register with just the two large jewels. Y points down in the
        # photos. The detached underside has the opposite handedness.
        a, b, target = map(point, ("runner", "minute", "transfer"))
        origin = complex(*axis(scene, "runner"))
        ratio = (complex(*axis(scene, "transfer")) - origin) / (
            complex(*axis(scene, "counter")) - origin
        )
        if photo == "16":
            ratio = ratio.conjugate()
        gap = abs(a + ratio * (b - a) - target)
        crossed = abs(b + ratio * (a - b) - target)
        print(
            f"DTK {photo}, held-out transfer error {gap:.2f} px, crossed labels {crossed:.2f} px"
        )
        # Broad split between plausible and crossed, not a camera tolerance.
        assert gap < 0.06 * abs(b - a) and crossed > 0.45 * abs(b - a), photo


def flat_face(mesh, high):
    z = mesh.bounds[int(high), 2]
    faces = mesh.triangles[np.max(abs(mesh.triangles[:, :, 2] - z), axis=1) < 1e-6]
    return unary_union([Polygon(f[:, :2]) for f in faces])


def check_fixing(scene, controls, plate):
    # Use the receiving openings in the exported train bridge as the
    # observations. Neither proposed dowel is a camera control.
    (receiver,) = solids(scene, "centerBridge", "stripes")
    face = flat_face(receiver, True)
    openings = np.array([h.centroid.coords[0] for h in face.interiors])
    marks = np.array([[-2.16, 4.74], [-8.14, 7.375], controls[-1]])
    holes = openings[
        np.linalg.norm(openings[None] - marks[:, None], axis=2).argmin(axis=1)
    ]
    assert np.linalg.norm(holes - marks, axis=1).max() < 0.001
    # Manual picks on DTK's 800 px frames. Runner, counter, transfer,
    # optionally inspection port, then main fixing. Last two held out.
    views = {
        "17": [
            [107, 325],
            [396, 371],
            [264, 272],
            [193, 291],
            [351, 133],
            [231, 132],
            [499, 59],
        ],
        "18": [[408, 267], [524, 176], [494, 257], [570, 297], [516, 331], [662, 291]],
        "21": [[398, 293], [518, 199], [486, 278], [562, 312], [506, 343], [654, 309]],
    }
    for view, raw in views.items():
        picks = np.asarray(raw)
        landmarks = controls if len(raw) == 7 else controls[[0, 1, 2, 4]]
        for n in (3, len(landmarks)):
            fit, _, rank, _ = np.linalg.lstsq(
                np.c_[landmarks[:n], np.ones(n)], picks[:n], rcond=None
            )
            assert rank == 3
            prediction = np.c_[holes, np.ones(3)] @ fit
            err = np.linalg.norm(prediction - picks[[-2, -1, -3]], axis=1)
            print(
                f"DTK {view}, {n} controls, projection errors {err[0]:.2f}/{err[1]:.2f} px"
                + (f", fixing {err[2]:.2f} px" if n == 3 else "")
            )
            if n > 3:
                # Gross correspondence only. A plausible match does not
                # establish depth or prove bearing on a specific surface.
                assert err[:2].max() < 14, (view, err)
    # DTK 17 distinguishes the two local mountings from its narrow leaf.
    # The previous diagonal tie between those posts was over 5 mm long.
    seats = list(solids(scene, "jumperSeat"))
    assert seats and all(
        any(
            np.linalg.norm(m.vertices[:, :2] - axis(scene, name), axis=1).max() < 1.01
            for name in ("minuteJumper", "minuteLeaf")
        )
        for m in seats
    ), "Unexpected tie between seats"

    # The shaft, runout and thread share the working axis. Include
    # the whole helix in clearance measurements, not just its core.
    stems = [
        m for m in solids(scene, "works", "steel", "chronographScrew")
        if m.bounds[0, 2] < plate.bounds[0, 2]
    ]
    assert len(stems) == 3
    shank = trimesh.util.concatenate(stems)
    tip = flat_face(shank, False)
    assert tip.centroid.distance(Point(holes[2])) < 0.001, "Off-axis shank"
    low, high = shank.bounds[:, 2]
    assert low < receiver.bounds[0, 2] and abs(high - 3.398) < 1e-6
    # Resolve the two steps independently by their sockets. An axial
    # match alone would accept a second projection beside the first.
    steps = list(solids(scene, "works", "brushed"))
    assert len(steps) == 4, "Expected two lands and two projections"
    supports = []
    for xy in holes[:2]:
        pair = [m for m in steps if flat_face(m, True).contains(Point(xy))]
        assert len(pair) == 2, ("Missing land or projection", xy)
        supports.append(sorted(pair, key=lambda m: -m.extents[2]))
    land = supports[0][0]
    # Trace witnesses in the two 800 px photographs. Use the five
    # landmarks to fit each camera, with the edge picks kept out of the
    # registration. These contour checks reuse the modeling views.
    for view, marks_px, surface, picks, limit in (
        (
            16,
            [[605, 109], [416, 331], [449, 164], [518, 134], [298, 130]],
            flat_face(plate, True),
            [(84, 158), (82, 173), (97, 190), (117, 196), (164, 198),
             (211, 201), (245, 213), (248, 262), (222, 330), (242, 352)],
            5,
        ),
        (
            17,
            views["17"][:5],
            flat_face(supports[1][0], False),
            [(436, 27), (511, 26), (539, 59), (537, 82), (475, 132), (435, 70)],
            10,
        ),
    ):
        fit = np.linalg.lstsq(np.c_[controls, np.ones(5)], marks_px, rcond=None)[0]
        xy = np.asarray(surface.exterior.coords)
        edge = LineString(np.c_[xy, np.ones(len(xy))] @ fit)
        errors = [edge.distance(Point(p)) for p in picks]
        print(f"DTK {view}, mean edge miss {np.mean(errors):.2f} px, max {max(errors):.2f}")
        assert np.mean(errors) < limit and max(errors) < 2 * limit, (view, errors)

    lower = trimesh.util.concatenate(list(solids(scene, "bridge")))
    gaps = [
        distance(body(shank), body(piece)) for piece in (plate, land, receiver, lower)
    ]
    print(
        f"Shank Z {low:.3f}–{high:.3f}, gap to deck, land, train face and body",
        np.round(gaps, 6),
    )
    assert all(0.01 < g < 0.20 for g in gaps), gaps

    # Reject a floating projection, a thin unsupported deck or a foot
    # perched on the train face. The tiny axial display gap between the
    # land and receiver is intentional. No clamp force is simulated.
    underside = flat_face(plate, False)
    # Bound the balance over a full turn with a cylinder per solid.
    # Include hub and masses, even where they sit higher than the rim.
    center = axis(scene, "balance")
    sweep = [
        (np.linalg.norm(m.vertices[:, :2] - center, axis=1).max(), m.bounds[1, 2])
        for m in solids(scene, "balance")
    ]
    for label, xy, (land, pilot), area, ratio, depth, clearance_target, pixels in zip(
        ("round", "slot"), holes[:2], supports, (9, 3), (0.8, 0.65),
        (0.221, 0.311), (0.045, 0.035), ([231, 128], [499, 56]),
    ):
        foot = flat_face(land, False)
        cap = flat_face(pilot, True)
        point = Point(xy)
        assert abs(land.bounds[1, 2] - plate.bounds[0, 2]) < 1e-6
        assert abs(pilot.bounds[1, 2] - land.bounds[0, 2]) < 1e-6
        assert foot.contains(cap) and cap.centroid.distance(point) < 0.001
        assert foot.area > area and 0.67 < cap.area < 0.68
        tip = pilot.bounds[0, 2]
        radius = np.linalg.norm(pilot.vertices[:, :2] - xy, axis=1).max()
        orbit = np.linalg.norm(center - xy) - radius
        margin_to_balance = min(max(orbit - r, tip - top) for r, top in sweep)
        assert margin_to_balance > 0.039
        # Projection centers above include the shaded sides. Here compare
        # the exposed flat ends themselves on the registered 3D camera.
        miss = np.linalg.norm(project(17, [*xy, tip]) - pixels)
        assert miss < 4, (label, miss)
        backing = underside.intersection(foot).area / foot.area
        seat = foot.intersection(face).area / foot.area
        gap = land.bounds[0, 2] - receiver.bounds[1, 2]
        insertion = receiver.bounds[1, 2] - pilot.bounds[0, 2]
        clearance = min(distance(body(pilot), body(m)) for m in (receiver, lower))
        margin = point.distance(underside.boundary)
        print(
            f"{label} land, deck margin {margin:.4f}, backing {backing:.1%}, "
            f"over receiver {seat:.1%}, axial gap {gap:.5f}, insertion {insertion:.4f}, "
            f"clearance {clearance:.5f}, swept balance margin {margin_to_balance:.5f}, "
            f"DTK 17 end miss {miss:.2f} px"
        )
        assert underside.contains(cap) and backing > 0.98
        assert seat > ratio and 0 < gap < 0.005 and abs(insertion - depth) < 1e-5
        assert abs(clearance - clearance_target) < 0.001


def report_support(scene):
    # Require each cap independently. One seated post could hide a
    # completely unsupported second post in a group distance check.
    (plate,) = solids(scene, "works", "stripes")
    deck = flat_face(plate, False)
    unseated = []
    for name, metal in (("minuteJumper", "steel"), ("minuteLeaf", "brass")):
        center = Point(axis(scene, name))
        (post,) = [
            m
            for m in solids(scene, "jumperSeat", metal)
            if np.linalg.norm(m.bounds.mean(0)[:2] - axis(scene, name)) < 0.001
        ]
        cap = flat_face(post, True)
        coverage = deck.intersection(cap).area / cap.area
        gap = plate.bounds[0, 2] - post.bounds[1, 2]
        margin = center.distance(deck.boundary) * (1 if deck.contains(center) else -1)
        unresolved = not deck.contains(cap) or coverage < 0.999 or gap != 0
        if unresolved:
            unseated.append(name)
        print(
            f"{name} support, cap coverage {coverage:.1%}, signed center margin {margin:.4f}, "
            f"axial gap {gap:.6f}" + (" UNRESOLVED" if unresolved else "")
        )
        assert cap.area > (0.03 if metal == "steel" else 0.05), name
        assert abs(post.bounds[1, 2] - 3.37) < 1e-6

    # Aperture and post picks from wire_crosscheck.py. The two B frames
    # belong to one 3861 service. Hold out both possible attachment points.
    views = {
        "B442": [
            [185, 276],
            [358, 411],
            [313, 299],
            [257, 286],
            [422, 237],
            [479, 391],
            [480, 213],
        ],
        "B451": [
            [293, 111],
            [507, 168],
            [381, 196],
            [338, 159],
            [402, 299],
            [559, 266],
            [395, 369],
        ],
        "DTK14": [
            [543, 368],
            [723, 254],
            [668, 359],
            [612, 366],
            [771, 411],
            [836, 282],
            [824, 461],
        ],
    }
    underside = {
        int(r["point"]): [float(r["x"]), float(r["y"])]
        for r in index_rows()
        if r["photo"] == "17"
    }
    views["DTK17"] = [underside[i] for i in (1, 3, 2, 8, 9)]

    def feature(metal, near):
        (mesh,) = [
            m
            for m in solids(scene, "works", metal)
            if np.linalg.norm(m.bounds.mean(0)[:2] - near) < 0.02
        ]
        return np.array(flat_face(mesh, True).centroid.coords[0])

    controls = np.array(
        [axis(scene, n) for n in ("runner", "counter", "transfer")]
        + [feature("polish", [-1.782, 1.132]), feature("slot", [-4.914, 5.103])]
    )
    check_fixing(scene, controls, plate)
    top = [feature("steel", [-9.17, 2.84]), feature("brass", [-5.346, 7.263])]
    lower = [axis(scene, "minuteJumper"), axis(scene, "minuteLeaf")]
    np.testing.assert_allclose(top, lower, atol=1e-5, rtol=0)
    for view, picks in views.items():
        for n in ((3,) if view == "DTK17" else (3, 5)):
            fit, _, rank, _ = np.linalg.lstsq(
                np.c_[controls[:n], np.ones(n)], picks[:n], rcond=None
            )
            assert rank == 3
            print(
                f"{view}, {n} controls, held-out error in px for jumper and clamp",
                end="",
            )
            for label, xy in (("lower", lower), ("upper", top)):
                err = np.linalg.norm(np.c_[xy, np.ones(2)] @ fit - picks[-2:], axis=1)
                print(f", {label} {err[0]:.2f}/{err[1]:.2f}", end="")
            print()
    return unseated


def check_clearance(scene):
    works = trimesh.util.concatenate(list(solids(scene, "works")))
    deck = body(works)
    # Extend the actual west upper pin in memory only. The visible circle
    # is not evidence of an uninterrupted foot on the opposite side.
    (west,) = [m for m in solids(scene, "works", "steel") if m.bounds[1, 0] < -8]
    x, y = west.bounds.mean(0)[:2]
    (plate,) = solids(scene, "works", "stripes")
    bottom = plate.bounds[0, 2]
    foot = trimesh.creation.cylinder(west.extents[0] / 2, height=bottom - 2.60)
    bad = body(foot.apply_translation([x, y, (bottom + 2.60) / 2]))
    samples = json.loads(subprocess.check_output(["node", POSES, "--minute"]))
    poses = [p for key in ("frames", "controls") for p in samples[key].values()]
    for name in ("minuteJumper", "minuteLeaf"):
        center = np.r_[axis(scene, name), 0]
        mesh = trimesh.util.concatenate(list(solids(scene, name)))
        # The blade stays seated in its clamp. The viewer bends its
        # local vertices with the jumper angle before applying that seat.
        angles = {p["rotation"]["minuteJumper"] for p in poses}
        assert len(angles) > 50, name
        if name == "minuteLeaf":
            seat = samples["frames"]["ready"]["rotation"][name]
            assert all(p["rotation"][name] == seat for p in poses)
            shapes = leaf_shapes(mesh, center, poses, driver="minuteJumper")
            assert len({v.tobytes() for v in shapes.values()}) > 50, "Frozen blade"
        else:
            moving = body(mesh.apply_translation(-center))
        gaps, hits = [], 0
        for rocker in angles:
            angle = rocker
            if name == "minuteLeaf":
                moving = fcl.CollisionObject(shape(shapes[rocker], mesh.faces))
                angle = seat
            moving.setTranslation(center)
            c, s = np.cos(angle), np.sin(angle)
            moving.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))
            gaps.append(distance(deck, moving))
            hits += distance(bad, moving) <= 0
        print(
            f"{name}, {len(angles)} jumper angles from {len(poses)} poses, deck gap {min(gaps):.6f}, "
            f"west extension intersections {hits}"
        )
        assert min(gaps) > 0.005
        if name == "minuteJumper":
            assert hits > 0, "west extension control failed to interfere"


if __name__ == "__main__":
    model = trimesh.load_scene(MODEL, process=False)
    check_labels(model)
    check_bearings(model)
    unseated = report_support(model)
    check_clearance(model)
    if unseated:
        raise SystemExit(
            "Missing full flat post seats under deck: " + ", ".join(unseated)
        )
