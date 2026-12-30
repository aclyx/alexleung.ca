"""All co-installed physical groups, including usually isolated cutaways.

Use the viewer transforms and fixed screw flags. The spring ribbons
use their actual deformed vertices at the selected time and reserve.
Pass --stop-retention for the additional axial withdrawal study.
"""

import json
import subprocess
import sys
from collections import defaultdict
from itertools import combinations, product

import fcl
import numpy as np
import trimesh
from assembly import BRIDGE_SEATS, MODEL, POSES, SHARED, shape, verify_bridge_seats
from catch_leg import JOINT, catch_shapes, check_join
from ribbon import ribbons
from scipy.spatial import ConvexHull
from stop_retention import stop_retention
from yoke_leaf import REAR_LEAVES, leaf_shapes

scene = trimesh.load_scene(MODEL, process=False)
verify_bridge_seats(scene)
samples = json.loads(subprocess.check_output(["node", POSES, "--minute", "--mounts"]))
pieces = defaultdict(list)
origins = {}
for node in scene.graph.nodes_geometry:
    parent = scene.graph.transforms.parents[node]
    if parent == "resetScale":
        continue
    transform, key = scene.graph[node]
    origins[parent] = scene.graph[parent][0][:3, 3]
    meta = scene.graph.transforms.edge_data[parent, node]["metadata"]
    mesh = scene.geometry[key].copy().apply_transform(transform)
    if parent == "hammerFeet":
        blade_limits = np.cumsum([0, *meta["solidFaces"]])
        assert len(blade_limits) == 3 and blade_limits[-1] == len(mesh.faces)
    mount = meta.get("contact")
    if mount not in ("windingHook", "runnerStaff"):
        mount = meta.get("fixed", False)
    pieces[parent, mount].append(mesh)
objects = defaultdict(dict)
seat_meshes = {}
for (parent, fixed), meshes in pieces.items():
    m = trimesh.util.concatenate(meshes)
    if not fixed and parent in ("hammerFeet", "heart", "minuteHeart", "hourHammer", "hourRecorder"):
        seat_meshes[parent] = m
    objects[parent][fixed] = fcl.CollisionObject(
        shape(m.vertices - origins[parent], m.faces)
    )
pairs = list(combinations(sorted(objects), 2))
assert len(pairs) == 5151
levels = list(
    dict.fromkeys(
        p["compaction"]
        for table in ("frames", "controls")
        for p in samples[table].values()
    )
)
vertices_by_level, strip_faces, _ = ribbons(levels)
strips = dict(zip(levels, vertices_by_level))
springs = {}
stud = min(pieces["spring", False], key=lambda m: len(m.faces))
counts = defaultdict(list)


def check_corner(heart, contacts):
    # At tip contact the separating plane follows the cam flank. A
    # projection beyond the end of the blade is free space. Test the
    # two actual solids along every edge normal, including the short
    # end of the blade. Do not allow penetration anywhere in a section.
    def points(name):
        body = objects[name][False]
        vertices = seat_meshes[name].vertices - origins[name]
        return vertices @ body.getRotation().T + body.getTranslation()

    ends = points("hammerFeet")
    heart_points = points(heart)
    cam = heart_points[(heart_points[:,2] >= 2.87999) & (heart_points[:,2] < 3.111), :2]
    cam = cam[ConvexHull(cam).vertices]
    # Choose the complete connected blade in the export. A moving
    # corner of the other blade can pass close to the minute staff.
    mesh = seat_meshes["hammerFeet"]
    assert len(pieces["hammerFeet", False]) == 1
    blade = np.searchsorted(blade_limits, contacts[0].b1, side="right") - 1
    lo, hi = blade_limits[blade:blade+2]
    tip = ends[np.unique(mesh.faces[lo:hi]), :2]
    tip = tip[ConvexHull(tip).vertices]
    assert len(tip)==4
    for contact in contacts:
        assert lo <= contact.b1 < hi
        face = heart_points[seat_meshes[heart].faces[contact.b2]]
        assert face[:,2].min() >= 2.87999 and face[:,2].max() <= 3.11001
    edges = np.vstack([np.roll(v,1,axis=0)-v for v in (tip,cam)])
    axes = edges[:,::-1] * [-1,1] / np.linalg.norm(edges,axis=1)[:,None]
    a,b = tip@axes.T,cam@axes.T
    depth = min((a.max(0)-b.min(0)).min(),(b.max(0)-a.min(0)).min())
    assert abs(depth)<2e-5, (heart,depth)
    return len(contacts),max(0,depth)


# A face can touch its own heart. Recover the two intersecting triangles
# from every report and test their vertices against the working plane.
# FCL's witness point can lie outside the actual intersection.
def check_seat(pair, opening, front):
    hammer, heart = pair
    axis, pivot = origins[heart][:2], origins[hammer][:2]
    angle = samples["heartSeat"]["hourSeatAngle" if front else "minuteSeatAngle" if heart == "minuteHeart" else "rearSeatAngle"]
    normal = np.array([np.cos(angle + opening), np.sin(angle + opening)])
    plane = (axis - pivot) @ [np.cos(angle), np.sin(angle)] - samples["heartSeat"]["seat" if front else "rearSeat"]
    contacts = fcl.CollisionResult()
    fcl.collide(
        objects[hammer][False], objects[heart][False],
        fcl.CollisionRequest(num_max_contacts=1024, enable_contact=True), contacts,
    )
    assert 0 < len(contacts.contacts) < 1024
    if not front and opening != 0:
        return check_corner(heart, contacts.contacts)
    maximum = 0
    for name, sign, field in [(hammer, 1, "b1"), (heart, -1, "b2")]:
        body = objects[name][False]
        indices = [getattr(q, field) for q in contacts.contacts]
        mesh = seat_meshes[name]
        vertices = mesh.vertices[mesh.faces[indices]] - origins[name]
        pts = vertices @ body.getRotation().T + body.getTranslation()
        off = sign * ((pts[:, :, :2] - pivot) @ normal - plane)
        maximum = max(maximum, np.max(off))
        assert maximum < 2e-5, (name, opening, maximum)
        assert np.all(np.max(off, axis=1) > -2e-5), (name, opening)
    return len(contacts.contacts), maximum


# A correctly seated pair of exported float32 faces can land on
# either side of zero. Check the actual closest points when the two
# triangles are separated. Intersections still require check_seat above.
def check_closed_gap(pair):
    a, b = pair
    result = fcl.DistanceResult()
    gap = fcl.distance(
        objects[a][False], objects[b][False],
        fcl.DistanceRequest(enable_nearest_points=True), result,
    )
    assert 0 <= gap < 2e-5, (a, b, gap)
    reference = samples["heartSeat"]
    angle = reference["hourSeatAngle" if pair == front else "minuteSeatAngle" if b == "minuteHeart" else "rearSeatAngle"]
    normal = np.array([np.cos(angle), np.sin(angle)])
    for p in result.nearest_points:
        depth = (p[:2] - origins[b][:2]) @ normal
        assert abs(depth + reference["seat" if pair == front else "rearSeat"]) < 2e-5, (depth, gap)
        if pair == front:
            assert -2.981 < p[2] < -2.839, (p, gap)
        else:
            # The witness must be on the working face of the heart,
            # below its index and above the gear plane.
            assert 2.87999 <= p[2] <= 3.11001, (p, gap)
    return gap


rear = {("hammerFeet", "heart"), ("hammerFeet", "minuteHeart")}
front = ("hourHammer", "hourRecorder")
seats = []
closed_gaps = []
rear_gaps = {pair: [] for pair in rear}
closed_hours = 0
closed = samples["frames"]["ready"]["rotation"]["hammerFeet"]
req = fcl.CollisionRequest()
leaf = trimesh.util.concatenate(pieces["tripSpring", False])
bends = leaf_shapes(leaf, origins["tripSpring"], (
    p for table in ("frames", "controls") for p in samples[table].values()
))
finger, = pieces["settingBridge", False]
fingers = leaf_shapes(finger, origins["settingBridge"], (
    p for table in ("frames", "controls") for p in samples[table].values()
), driver="settingLever")
hour_leaf = trimesh.util.concatenate(pieces["lockSpring", False])
hour_bends = leaf_shapes(hour_leaf, origins["lockSpring"], (
    p for table in ("frames", "controls") for p in samples[table].values()
), driver="lockSpring")
wire, = pieces["yokeSpring", False]
returns = leaf_shapes(wire, origins["yokeSpring"], (
    p for table in ("frames", "controls") for p in samples[table].values()
), driver="yokeSpring")
blade, = pieces["minuteLeaf", False]
minute_shapes = leaf_shapes(blade, origins["minuteLeaf"], (
    p for table in ("frames", "controls") for p in samples[table].values()
), driver="minuteJumper")
guide, = pieces["boltGuide", False]
legs, leg_faces = catch_shapes(
    p["rotation"]["boltSpring"] for table in ("frames", "controls") for p in samples[table].values()
)
rear_spans = {n: trimesh.util.concatenate(pieces[n, False]) for n in REAR_LEAVES}
rear_bends = {n: leaf_shapes(span, origins[n], (
    p for table in (samples["frames"], samples["controls"]) for p in table.values()
), driver=n) for n, span in rear_spans.items()}
seams = []
for source in ["frames", "controls"]:
    for label, pose in samples[source].items():
        for n, span in rear_spans.items():
            objects[n][False] = fcl.CollisionObject(
                shape(rear_bends[n][pose["rotation"][n]], span.faces)
            )
        objects["minuteLeaf"][False] = fcl.CollisionObject(
            shape(minute_shapes[pose["rotation"]["minuteJumper"]], blade.faces)
        )
        objects["settingBridge"][False] = fcl.CollisionObject(
            shape(fingers[pose["rotation"]["settingLever"]], finger.faces)
        )
        objects["lockSpring"][False] = fcl.CollisionObject(
            shape(hour_bends[pose["rotation"]["lockSpring"]], hour_leaf.faces)
        )
        objects["yokeSpring"][False] = fcl.CollisionObject(
            shape(returns[pose["rotation"]["yokeSpring"]], wire.faces)
        )
        objects["tripSpring"][False] = fcl.CollisionObject(
            shape(bends[pose["rotation"]["resetTrip"]], leaf.faces)
        )
        objects["coil"][False] = fcl.CollisionObject(
            shape(strips[pose["compaction"]].astype(float), strip_faces)
        )
        leg = legs[pose["rotation"]["boltSpring"]]
        objects["boltSpring"][False] = fcl.CollisionObject(shape(leg, leg_faces))
        if "hair" in pose:
            k = pose["hair"]
            if k not in springs:
                vertices = np.asarray(samples["springs"][k]).reshape(-1, 3)
                faces = np.asarray(samples["faces"]).reshape(-1, 3)
                springs[k] = fcl.CollisionObject(
                    shape(
                        np.vstack([vertices, stud.vertices - origins["spring"]]),
                        np.vstack([faces, stud.faces + len(vertices)]),
                    )
                )
            objects["spring"][False] = springs[k]
        for name, meshes in objects.items():
            pivot = origins[name]
            xyz = (
                pose["coupling"]
                if name == "coupling"
                else pose["translation"].get(name, pivot[:2])
            )
            angle = pose["axial"].get(name, pose["rotation"].get(name, 0))
            c, s = np.cos(angle), np.sin(angle)
            r = np.array(
                [[1, 0, 0], [0, c, -s], [0, s, c]]
                if name in pose["axial"]
                else [[c, -s, 0], [s, c, 0], [0, 0, 1]]
            )
            for fixed, body in meshes.items():
                if fixed in ("windingHook", "runnerStaff"):
                    theta = (angle + pose["hookIndex"] if fixed == "windingHook"
                             else pose["rotation"]["heart"])
                    u, v = np.cos(theta), np.sin(theta)
                    body.setRotation(np.array([[u, -v, 0], [v, u, 0], [0, 0, 1]]))
                elif not fixed:
                    body.setRotation(r)
                body.setTranslation(np.array([*xyz, pivot[2]]))
        if "--stop-retention" in sys.argv and source == "controls" and label in (
            "pull0", "pull16", "pull32", "set65", "in32"
        ):
            stop_retention(label, objects, pieces)
        seams.append(check_join(
            objects["boltGuide"][False], objects["boltSpring"][False], guide, leg, leg_faces
        ))
        returning = (source == "controls" and label.startswith("zero")) or (
            source == "frames" and label.startswith("partialReset")
        )
        seated = abs(pose["rotation"]["hourHammer"]) < 1e-10
        if seated:
            assert returning and abs(pose["rotation"]["hourRecorder"]) < 1e-7, label
            closed_hours += 1
        for a, b in pairs:
            if any(
                fcl.collide(x, y, req, fcl.CollisionResult())
                for x, y in product(objects[a].values(), objects[b].values())
            ):
                pair = (a, b)
                if pair == front:
                    assert returning, label
                    seats.append(check_seat(pair, pose["rotation"][a], True))
                if pair in rear:
                    opening = pose["rotation"][a] - closed
                    assert returning or opening == 0 or label == "reset", label
                    seats.append(check_seat(pair, opening, False))
                if not counts[a, b]:
                    print("first", a, b, source, label, flush=True)
                counts[a, b].append((source, label))
            elif seated and (a, b) == front:
                closed_gaps.append(check_closed_gap(front))
            elif (a, b) in rear and pose["rotation"][a] == closed:
                rear_gaps[a, b].append(check_closed_gap((a, b)))
print(
    len(pairs),
    "pairs in",
    len(samples["frames"]),
    "states and",
    len(samples["controls"]),
    "control samples",
    len(levels),
    "reserve levels",
)
for pair, hits in sorted(counts.items()):
    print(*pair, len(hits), hits[0], hits[-1])

assert closed_hours > 0
assert all(len(counts[p]) == len(samples["frames"]) + len(samples["controls"]) for p in BRIDGE_SEATS)
assert len(counts.pop(JOINT)) == len(seams) == len(samples["frames"]) + len(samples["controls"])
print("Catch root contacts", len(seams), "maximum corner error", max(seams))
verified = set(counts) - SHARED - BRIDGE_SEATS.keys()
if closed_gaps:
    verified.add(front)
for pair, distances in sorted(rear_gaps.items()):
    if distances:
        verified.add(pair)
    print("Rear heart closures", *pair, "positive gaps", len(distances),
          "largest gap", max(distances, default=0))
assert verified == rear | {front}, verified
print("Hour heart closures", closed_hours, "positive gaps", len(closed_gaps),
      "largest gap", max(closed_gaps, default=0))
print("Hammer triangle pairs", sum(n for n, _ in seats),
      "max crossing of working plane", max((e for _, e in seats), default="no intersections"))
