"""Screen exported triangle meshes at the viewer's assembled poses.

Usage from repo root: python scripts/moonwatch/evidence/assembly.py
Pass --sections to isolate the 360-control sectional sweep.
Requires trimesh, numpy, python-fcl, and the project's Node.
To repeat the prior centreline test with its original bands, supply
--centred-458 path/to/the/uncompressed/458/movement.glb.
"""
import json
import math
import subprocess
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import fcl
import numpy as np
import trimesh
from catch_leg import JOINT, catch_shapes, check_join

MODEL = Path("public/assets/moonwatch/movement.glb")
POSES = Path("scripts/moonwatch/evidence/poses.mjs")


# These solids share a hub, joint or axis in the teaching model.
SHARED = {
    ("hammer", "hammerFeet"),
    ("balance", "spring"), ("barrel", "lid"), ("counter", "minuteHeart"),
    ("heart", "runner"),
}
# These four interfaces intersected in the earlier reconstruction.
LIMITS = {
    ("escape", "fork"): .035, ("escape", "roller"): .02,
    ("fork", "roller"): .02, ("finger", "transfer"): .012,
}


def shape(vertices, faces):
    model = fcl.BVHModel()
    model.beginModel(len(faces), len(vertices))
    model.addSubModel(vertices, faces)
    model.endModel()
    return model



# Support pairs listed from mainplate to caseback, then keyed in the
# alphabetical order used in the all-pairs and assembly reports.
SEAT_PLANES = {
    ("plate", "bridge"): 1.046,
    ("bridge", "centerBridge"): 2.066,
    ("bridge", "levers"): 2.141,
    ("plate", "intermediateBridge"): 1.415,
    ("plate", "escapeBridge"): 1.125,
    ("plate", "balanceCock"): 0.96,
    ("jumperSeat", "works"): 3.37,
}
BRIDGE_SEATS = {tuple(sorted(pair)): z for pair, z in SEAT_PLANES.items()}


def verify_bridge_seats(scene):
    groups = defaultdict(list)
    needed = {name for pair in SEAT_PLANES for name in pair}
    for node in scene.graph.nodes_geometry:
        name = scene.graph.transforms.parents[node]
        if name not in needed:
            continue
        matrix, key = scene.graph[node]
        groups[name].append(scene.geometry[key].copy().apply_transform(matrix))
    meshes = {name: trimesh.util.concatenate(pieces) for name, pieces in groups.items()}
    objects = {name: fcl.CollisionObject(shape(m.vertices, m.faces)) for name, m in meshes.items()}
    # The continuous train bridge has more than 200,000 touching triangle pairs.
    # Reject a truncated list before checking every interface.
    limit = 524288
    for (lower, upper), z in SEAT_PLANES.items():
        hits = fcl.CollisionResult()
        fcl.collide(objects[lower], objects[upper],
                    fcl.CollisionRequest(num_max_contacts=limit, enable_contact=True), hits)
        assert 0 < len(hits.contacts) < limit, upper
        low = meshes[lower].triangles[[c.b1 for c in hits.contacts], :, 2].max(axis=1)
        high = meshes[upper].triangles[[c.b2 for c in hits.contacts], :, 2].min(axis=1)
        assert np.array_equal(low, high) and np.all(abs(low - z) < 1e-6), upper
        print("Flat bridge contact", lower, upper, len(low), "triangles at", z)


def slide_face(mesh, center):
    # The folded strap passes above the hammer. Isolate only the
    # vertical driver, which extends into the heel's height range.
    z = mesh.triangles[:, :, 2]
    faces = mesh.faces[(z.min(axis=1) < -3.04) & (z.max(axis=1) > -2.94)]
    if len(faces) < 2:
        raise ValueError("Missing slide drive face")
    return fcl.CollisionObject(shape(mesh.vertices - center, faces))


def audit():
    legacy = "--centred-458" in sys.argv
    model = Path(sys.argv[sys.argv.index("--centred-458") + 1]) if legacy else MODEL
    command = ["node", POSES, "--mounts"]
    if legacy:
        command.append("--centred")
    samples = json.loads(subprocess.check_output(command))
    frames = samples["frames"]
    scene = trimesh.load_scene(model, process=False)
    verify_bridge_seats(scene)
    groups = defaultdict(list)
    mounts = defaultdict(list)
    # As in the viewer, counter-rotate the fixed bearings and posts.
    # all_pairs.py separately checks fixed and moving faces against
    # every other physical group. Here measure the actual bearing gaps.
    anchors = defaultdict(list)
    # Restore stationary hardware inside the moving group's frame.
    # This keeps it in the full set of pair checks through the stroke.
    journals = ("hourLock", "hourSwitch", "lockSpring")
    for node in scene.graph.nodes_geometry:
        matrix, key = scene.graph[node]
        parent = scene.graph.transforms.parents[node]
        meta = scene.graph.transforms.edge_data[parent, node]["metadata"]
        if meta.get("contact") in ("windingHook", "runnerStaff") or (
            parent in journals and meta.get("fixed")
        ):
            mounts[parent].append(scene.geometry[key].copy().apply_transform(matrix))
            continue
        fixed = meta.get("fixed")
        target = anchors if fixed and parent in ("windingWheel", "click", "clickSpring", "camJumper", "hammerSpring", "settingBridge", "yokeSpring") else groups
        target[parent].append(scene.geometry[key].copy().apply_transform(matrix))

    centers = {k: scene.graph[k][0][:3, 3] for k in groups}
    objects = {}
    face = slide_face(trimesh.util.concatenate(groups["hourSlide"]), centers["hourSlide"])
    spring_stud = min(groups["spring"],key=lambda m:len(m.faces))
    for name, elements in groups.items():
        mesh = trimesh.util.concatenate(elements)
        objects[name] = fcl.CollisionObject(shape(mesh.vertices - centers[name], mesh.faces))
        objects[name].setTranslation(centers[name])

    print(len(objects), "groups", len(frames), "poses", flush=True)
    counts = defaultdict(list)
    # The keyless works and the pusher demonstration replace sections
    # of the assembled watch. Test each with the parts it acts on.
    keyless = {
        "stem", "windingPinion", "slidingPinion", "windingWheel", "ratchet", "click",
        "clickSpring", "settingGear", "settingIdler", "settingLever", "yoke",
        "balanceStop", "yokeSpring",
    }
    switching = {
        "lowerPusherRod", "lowerLever",
    }
    body = set(groups) - keyless - switching - {"resetScale", "hourHammer","hourSlide"}
    pairs = list(combinations(sorted(body), 2))
    print(len(body), "assembled groups,",len(pairs),"pairs per pose",flush=True)
    if len(groups) != 103 or len(pairs) != 3570:
        raise ValueError("Recheck audit coverage and expected interfaces")
    gaps = defaultdict(list)

    stationary = {}
    for name, pieces in anchors.items():
        mesh = trimesh.util.concatenate(pieces)
        stationary[name] = fcl.CollisionObject(shape(mesh.vertices, mesh.faces))

    for blade, target in (("hammerSpring", .006), ("camJumper", .006)):
        seat = fcl.distance(stationary[blade], objects["levers"], fcl.DistanceRequest(), fcl.DistanceResult())
        if abs(seat - target) > .0001:
            raise ValueError(f"{blade} shared spring seat gap {seat}")

    # The close-up and full assembly use the same mount angles as the viewer.
    # Update the strip for full assembly checks. The separate clutch sweep
    # tests only the clutch, and never reads the barrel.
    from ribbon import ribbons
    from yoke_leaf import REAR_LEAVES, leaf_shapes
    levels = list(dict.fromkeys(
        p["compaction"] for table in (frames, samples["controls"]) for p in table.values()
    ))
    vertices_by_level, strip_faces, _ = ribbons(levels)
    strips = dict(zip(levels, vertices_by_level))
    yoke_leaf = trimesh.util.concatenate(groups["tripSpring"])
    bends = leaf_shapes(yoke_leaf, centers["tripSpring"], (
        p for table in (frames, samples["controls"], samples["clutch"]) for p in table.values()
    ))
    finger, = groups["settingBridge"]
    fingers = leaf_shapes(finger, centers["settingBridge"], (
        p for table in (frames, samples["controls"], samples["clutch"]) for p in table.values()
    ), driver="settingLever")
    wire, = groups["yokeSpring"]
    post = trimesh.util.concatenate(anchors["yokeSpring"])
    returns = leaf_shapes(wire, centers["yokeSpring"], (
        p for table in (frames, samples["controls"], samples["clutch"]) for p in table.values()
    ), driver="yokeSpring")
    blade, = groups["minuteLeaf"]
    minute_shapes = leaf_shapes(blade, centers["minuteLeaf"], (
        p for table in (frames, samples["controls"], samples["clutch"]) for p in table.values()
    ), driver="minuteJumper")
    hour_leaf = trimesh.util.concatenate(groups["lockSpring"])
    hour_bends = leaf_shapes(hour_leaf, centers["lockSpring"], (
        p for table in (frames, samples["controls"], samples["clutch"]) for p in table.values()
    ), driver="lockSpring")
    guide, = groups["boltGuide"]
    legs, leg_faces = catch_shapes(
        p["rotation"]["boltSpring"]
        for table in (frames, samples["controls"], samples["clutch"]) for p in table.values()
    )
    rear_spans = {n: trimesh.util.concatenate(groups[n]) for n in REAR_LEAVES}
    rear_bends = {n: leaf_shapes(span, centers[n], (
        p for table in (frames, samples["controls"], samples["clutch"]) for p in table.values()
    ), driver=n) for n, span in rear_spans.items()}
    mounts_at = {}
    def transform(pose):
        # Reassemble the bending wire and stationary post into one
        # collision body, as both must clear every adjacent group.
        angle = pose["rotation"]["yokeSpring"]
        if mounts_at.get("yokeSpring") != angle:
            mounts_at["yokeSpring"] = angle
            pin = post.copy()
            pin.apply_transform(trimesh.transformations.rotation_matrix(
                -angle, [0, 0, 1], centers["yokeSpring"]
            ))
            part = trimesh.util.concatenate([wire, pin])
            vertices = np.vstack([returns[angle], pin.vertices - centers["yokeSpring"]])
            objects["yokeSpring"] = fcl.CollisionObject(shape(vertices, part.faces))
            objects["yokeSpring"].setTranslation(centers["yokeSpring"])
        for n, span in rear_spans.items():
            a = pose["rotation"][n]
            if mounts_at.get(n) != a:
                mounts_at[n] = a
                objects[n] = fcl.CollisionObject(shape(rear_bends[n][a], span.faces))
                objects[n].setTranslation(centers[n])
        leg = legs[pose["rotation"]["boltSpring"]]
        objects["boltSpring"] = fcl.CollisionObject(shape(leg, leg_faces))
        objects["boltSpring"].setTranslation(centers["boltSpring"])
        vertices = minute_shapes[pose["rotation"]["minuteJumper"]]
        objects["minuteLeaf"] = fcl.CollisionObject(shape(vertices, blade.faces))
        objects["minuteLeaf"].setTranslation(centers["minuteLeaf"])
        vertices = fingers[pose["rotation"]["settingLever"]]
        objects["settingBridge"] = fcl.CollisionObject(shape(vertices, finger.faces))
        objects["settingBridge"].setTranslation(centers["settingBridge"])
        vertices = bends[pose["rotation"]["resetTrip"]]
        objects["tripSpring"] = fcl.CollisionObject(shape(vertices, yoke_leaf.faces))
        objects["tripSpring"].setTranslation(centers["tripSpring"])
        if pose["compaction"] in strips:
            strip = strips[pose["compaction"]]
            objects["coil"] = fcl.CollisionObject(shape(strip.astype(float), strip_faces))
            objects["coil"].setTranslation(centers["coil"])
        for name, angle in (("arbor", pose["hookIndex"]),
                            ("runner", pose["rotation"]["heart"] - pose["rotation"]["runner"]),
                            *((k, -pose["rotation"][k]) for k in journals)):
            if mounts_at.get(name) == angle:
                continue
            mounts_at[name] = angle
            section = trimesh.util.concatenate(mounts[name])
            section.apply_transform(trimesh.transformations.rotation_matrix(angle, [0, 0, 1], centers[name]))
            part = trimesh.util.concatenate([*groups[name], section])
            vertices = part.vertices - centers[name]
            if name == "lockSpring":
                vertices[:len(hour_leaf.vertices)] = hour_bends[-angle]
            objects[name] = fcl.CollisionObject(shape(vertices, part.faces))
            objects[name].setTranslation(centers[name])
        for name, angle in pose["rotation"].items():
            c, s = math.cos(angle), math.sin(angle)
            objects[name].setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))
        for name, angle in pose["axial"].items():
            c, s = math.cos(angle), math.sin(angle)
            objects[name].setRotation(np.array([[1,0,0],[0,c,-s],[0,s,c]]))
        for name, xy in (pose["translation"] | {"coupling":pose["coupling"]}).items():
            objects[name].setTranslation(np.array([*xy, centers[name][2]]))
        check_join(objects["boltGuide"], objects["boltSpring"], guide, leg, leg_faces)

    def seated(pose):
        return (pose["rotation"]["hammerFeet"] == frames["ready"]["rotation"]["hammerFeet"]
                and pose["rotation"]["brake"] > 0)

    def inspect_sections():
        works = keyless | {
            "crown", "motion", "cannon", "hourWheel", "coil", "arbor", "balance",
            "spring", "roller",
        }
        levers = switching | {
            "upperPusher", "lowerPusher", "lowerSleeve", "upperSleeve", "cam",
            "camPivot", "camJumper", "hammerSpring", "switchTail", "tripSpring",
            "hammerBolt", "boltSpring", "boltGuide", "minuteLeaf", "jumperSeat",
            "upperLever", "upperPusherRod", "pawl", "startPivot", "resetTrip",
            "buttonScrews", "supports", "hammer", "hammerFeet", "brakePivot",
            "minuteHeart", "heart", "runner", "drive", "coupling", "counter", "arm",
            "brake",
        }
        # All pairs involving the originally sectional pieces, including
        # cross-layer checks against the closed case and both plates.
        assembled = set(groups) - {"resetScale"}
        section_pairs = set(combinations(sorted(works),2)) | set(combinations(sorted(levers),2))
        cross = set(combinations(sorted(assembled),2)) - set(pairs)
        section_pairs.update(cross)
        for other in ("hourRecorder", "hours", "hourClutch"):
            section_pairs.add(("hourHammer", other))
        section_pairs.add(("hourHammer","hourLock"))
        section_pairs.add(("hourSlide","hourLock"))
        for cover in ("hourBridge","dialSupport","dialBlade","settingBridge"):
            for member in ("hourHammer","hourSlide","settingLever","yoke","settingIdler","settingGear"):
                section_pairs.add((cover,member))
        for wheel in ("ratchet","windingWheel","click"):
            for member in ("barrel","coil","lid","center","third"):
                section_pairs.add((wheel, member))
        for part in keyless:
            section_pairs.add(("counter", part))
        driven = [("hourHammer","hourLock"), ("hourSlide","hourHammer"), ("hourSlide","lowerPusherRod")]
        for other in ("hourHammer","hourRecorder","hours","lowerPusherRod"):
            section_pairs.add(("hourSlide",other))
        contacts = defaultdict(list)
        measured = {}
        supports = {
            ("balanceStop", "slidingPinion"): .012, ("balanceStop", "plate"): .011,
            ("stem", "slidingPinion"): .009, ("yokeSpring", "yoke"): .014,
            ("settingLever", "stem"): .012, ("settingLever", "yoke"): .012,
            ("yoke", "slidingPinion"): .016, ("click", "bridge"): .006,
            ("clickSpring", "bridge"): .006,
            ("windingWheel", "plate"): .005, ("yokeSpring", "dialPlate"): .005,
            ("settingIdler", "dialPlate"): .005, ("hourHammer", "hourBridge"): .006,
        }
        # The plate and spring are cut from one blank. Only the finger
        # flexes. Test its contact separately from the fixed screw heads.
        ranges = defaultdict(list)
        for label, pose in samples["controls"].items():
            transform(pose)
            for part, bridge, lo, hi in (
                ("finger", objects["settingBridge"], .007, .011),
                ("cover", stationary["settingBridge"], .04, .05),
            ):
                gap = fcl.distance(bridge, objects["settingLever"],
                                   fcl.DistanceRequest(), fcl.DistanceResult())
                if not lo < gap < hi:
                    raise ValueError(f"{label} setting {part} to pin or lever {gap}")
                ranges[part, "settingLever"].append(gap)
            for (driver, member), limit in supports.items():
                body = objects[driver] if driver == "yokeSpring" else stationary.get(driver, objects[driver])
                gap = fcl.distance(body, objects[member],
                                   fcl.DistanceRequest(), fcl.DistanceResult())
                if not 0 < gap < limit:
                    raise ValueError(f"{label} {driver} to {member} clearance {gap}")
                ranges[driver, member].append(gap)
            if label.startswith(("pull", "in")):
                gap = fcl.distance(objects["balance"], objects["balanceStop"],
                                   fcl.DistanceRequest(), fcl.DistanceResult())
                measured[label, "balanceStop"] = gap
            if label in ("start0", "start10", "zero0", "zero38", "zero58"):
                for a, b in (("hammerFeet", "heart"), ("hammerFeet", "minuteHeart")):
                    distance=fcl.distance(objects[a],objects[b],fcl.DistanceRequest(),fcl.DistanceResult())
                    measured[label,b] = distance
                    print(label,a,b,round(distance,5),flush=True)
            if label in ("start0","start20","stop58","zero35","zero47","zero58"):
                lock_gap = fcl.distance(objects["hourLock"], objects["hourRecorder"],
                                        fcl.DistanceRequest(), fcl.DistanceResult())
                lifted = label in ("start20", "zero47")
                print(label, "hour lock to recorder", round(lock_gap, 5), flush=True)
                if not (lock_gap > .15 if lifted else 0 < lock_gap < .04):
                    raise ValueError(f"Check hour lock at {label}")
            if label in ("zero35", "zero47", "zero58"):
                gap = fcl.distance(objects["hourHammer"], objects["hourRecorder"],
                                   fcl.DistanceRequest(), fcl.DistanceResult())
                print(label, "hour hammer to recorder", round(gap, 5), flush=True)
                if (label == "zero47" and gap > .001) or (label != "zero47" and gap < .03):
                    raise ValueError(f"Check hour hammer at {label}")
            for a,b in driven:
                gap=fcl.distance(objects[a],objects[b],fcl.DistanceRequest(),fcl.DistanceResult())
                # The slide stays on the heel. The returning rod can
                # separate from the slide once the hammer is fully open.
                lift = pose["rotation"]["hourLock"] < -.0001
                contact = b == "hourHammer" or (b == "hourLock" and label.startswith("zero") and lift)
                if b == "lowerPusherRod":
                    rod = np.linalg.norm(pose["translation"][b])
                    strap = np.linalg.norm(pose["translation"][a])
                    offset = np.linalg.norm(centers[b][:2]) - np.linalg.norm(centers[a][:2])
                    if not .004 < gap - (rod - strap - offset) < .009:
                        raise ValueError(f"Check rod take-up at {label}: {gap}")
                    if label in ("zero0", "zero58") and gap < .5:
                        raise ValueError(f"Rod did not clear the slide at {label}")
                    if pose["rotation"]["hourHammer"] < samples["controls"]["zero0"]["rotation"]["hourHammer"] - 1e-6:
                        contact = True
                if b == "hourHammer":
                    face.setTranslation(objects[a].getTranslation())
                    drive = fcl.distance(face, objects[b], fcl.DistanceRequest(), fcl.DistanceResult())
                    if not .0059 < drive < .0062:
                        raise ValueError(f"Check reset drive face at {label}: {drive}")
                if gap <= 0 or (contact and gap > .015):
                    raise ValueError(f"Check drive {a} to {b} at {label}: {gap}")
                if label in ("zero0","zero35","zero47","zero58"):
                    print(label,a,b,round(gap,5),flush=True)
            for pair in section_pairs:
                a, b = pair
                if fcl.collide(objects[a], objects[b], fcl.CollisionRequest(), fcl.CollisionResult()):
                    contacts[pair].append(label)
        for pair, values in ranges.items():
            print("Support", *pair, len(values), min(values), max(values))
        # The stop now rotates around a post. Project the full width of
        # its upturned face against the nominal balance circle, including
        # the terminal corner that is closest during most of the pull.
        from scipy.spatial import ConvexHull
        stop = trimesh.util.concatenate(groups["balanceStop"])
        top = stop.vertices[stop.vertices[:, 2] > 1.4, :2]
        tip = top[ConvexHull(top).vertices] - centers["balanceStop"][:2]
        lengths = np.roll(tip, -1, axis=0) - tip
        d = centers["balance"][:2] - centers["balanceStop"][:2]
        for prefix in ("pull", "in"):
            errors = []
            for i in range(33):
                label = f"{prefix}{i}"
                angle = samples["controls"][label]["rotation"]["balanceStop"]
                c, s = math.cos(angle), math.sin(angle)
                delta = np.array([[c, s], [-s, c]]) @ d - tip
                u = np.sum(delta * lengths, axis=1) / np.sum(lengths ** 2, axis=1)
                nearest = delta - np.clip(u, 0, 1)[:, None] * lengths
                predicted = np.linalg.norm(nearest, axis=1).min() - 5.56
                actual = measured[label, "balanceStop"]
                # The ideal surface clears by the numerical film.
                # Allow half a film for rim faceting and 2 nm for export.
                if not legacy and label in ("pull32", "in0") and not (
                    .000098 < predicted < .000102
                    and predicted - .000002 <= actual <= .000152
                ):
                    raise ValueError(f"{label} rim at full pull: {predicted}, {actual}")
                errors.append(abs(actual - predicted))
                if actual <= 0 or errors[-1] > (.007 if legacy else .000052):
                    raise ValueError(f"Stop travel at {label}: {predicted} vs {actual}")
            ends = [measured[f"{prefix}{i}", "balanceStop"] for i in (0, 16, 32)]
            print(prefix, "balance to stop", ends, "max projection error", max(errors))
            if prefix == "in":
                ends.reverse()
            if legacy:
                if not (1.099 < ends[0] < 1.107 and .503 < ends[1] < .511 and ends[2] < .01):
                    raise ValueError("Original centred stop does not reach and release the rim")
            else:
                # At the same stem position the active shoulder changes
                # with direction. Use the high flat's leading edge at
                # 0.227 - 0.007, not the sharp corner outside the bevel.
                mid = .51448471 if prefix == "pull" else .41376648
                for actual, nominal in zip(ends, (1.01458514, mid, .0001)):
                    if not nominal - .000002 < actual < nominal + .000052:
                        raise ValueError(f"{prefix}: stop gap {actual}, expected {nominal}")
        for cam in ["heart","minuteHeart"]:
            for key in ("start0", "zero38", "zero58"):
                if measured[key, cam] >= .01:
                    raise ValueError(f"Hammer misses {cam} at {key}")
            if min(measured["start10", cam], measured["zero0", cam]) <= .35:
                raise ValueError(f"Hammer fails to lift clear of {cam}")
        for other in ("hours", "hourClutch"):
            if contacts.get(("hourHammer", other)):
                raise ValueError(f"Hour hammer fouls {other}")
        if any(not label.startswith("zero") for label in contacts.get(("hourHammer", "hourRecorder"), [])):
            raise ValueError("Hour hammer touches the recorder outside reset")
        for pair in section_pairs:
            if "counter" in pair and keyless.intersection(pair) and contacts.get(pair):
                raise ValueError(f"Minute arbor fouls keyless works at {pair}")
        for pair in contacts:
            if pair[0] in ("ratchet","windingWheel","click") and pair[1] in ("barrel","coil","lid","center","third") and contacts[pair]:
                raise ValueError(f"Check winding clearance {pair}")
            if pair[0] in ("hourBridge","dialSupport","dialBlade","settingBridge") and contacts[pair]:
                raise ValueError(f"Check cover clearance {pair}")
        if contacts.get(("brake","hammerFeet")):
            raise ValueError("Brake fouls hammer")
        joins = {("settingLever","stem"),
                 ("hourHammer","hourRecorder")}
        print("Pairs in full assembly",len(set(pairs)|cross), "of",len(assembled)*(len(assembled)-1)//2)
        for pair in sorted(cross-joins):
            if contacts.get(pair):
                print("Cross",pair,contacts[pair][:5],flush=True)
        if any(contacts.get(pair) for pair in cross-joins):
            raise ValueError("Check cross-layer interference")
        print("Sectional sweep",len(samples["controls"]),"poses",len(section_pairs),"pairs")
        for (a,b), hits in sorted(contacts.items()):
            print("section",a,b,len(hits),hits[0],hits[-1],flush=True)
        for pair in [("windingPinion","windingWheel"), ("settingGear","slidingPinion"),
                     ("slidingPinion","windingWheel"), ("balanceStop","windingWheel"), ("settingGear", "yoke"), ("upperPusher", "upperSleeve"),
                     ("lowerPusher", "lowerSleeve"), ("upperPusherRod", "upperSleeve"),
                     ("lowerPusherRod", "lowerSleeve")]:
            if pair in contacts:
                raise ValueError(f"Interference between {pair}: {contacts[pair][:3]}")
        for cam in ["heart", "minuteHeart"]:
            if any(not label.startswith("zero") and not seated(samples["controls"][label]) for label in contacts["hammerFeet",cam]):
                raise ValueError(f"Check hammer contact with {cam} during reset")
        return contacts

    if "--sections" in sys.argv:
        return inspect_sections()

    def set_angle(name,angle):
        c, s = math.cos(angle), math.sin(angle)
        objects[name].setRotation(np.array([[c,-s,0],[s,c,0],[0,0,1]]))
    def gap(angle):
        set_angle("switchTail",angle)
        return fcl.distance(objects["cam"], objects["switchTail"],fcl.DistanceRequest(),fcl.DistanceResult())
    if "--follower" in sys.argv:
        table=[]
        for angle,_ in samples["contact"][::10]:
            set_angle("cam",angle)
            low,high=-.07,.1
            for _ in range(20):
                mid=(low+high)/2
                if gap(mid)>.003:high=mid
                else:low=mid
            table.append(round(high,6))
        print(json.dumps(table))
        return
    # The slotted heads are below the rotating arms. The raised lip and
    # jewel are alongside the rim. Check both heights over a full turn,
    # including orientations the balance never reaches at small amplitude.
    for support in ("plate", "bridge", "intermediateBridge", "escapeBridge", "balanceCock", "center", "centerBridge", "drive", "runner", "works"):
        minimum = math.inf
        for angle in np.linspace(0, math.tau, 721):
            set_angle("balance", angle)
            distance = fcl.distance(objects["balance"], objects[support],
                                    fcl.DistanceRequest(), fcl.DistanceResult())
            if distance <= 0:
                raise ValueError(f"Balance strikes {support} at {angle}")
            minimum = min(minimum, distance)
        print("Balance sweep", support, "721 positions, closest surface", round(minimum, 6), flush=True)

    distances=[]
    for angle,lever in samples["contact"]:
        set_angle("cam",angle)
        distances.append(gap(lever))
    print("Cam nose clearance",len(distances),min(distances),max(distances),flush=True)
    if min(distances)<=0 or max(distances)>.015:
        raise ValueError("Recheck follower profile using --follower")
    objects["finger"].setTranslation(centers["finger"])
    for (a, b), clearance in LIMITS.items():
        distances=[]
        for angles in samples["clearance"]:
            for n in (a,b):
                set_angle(n,angles[n])
            distances.append(fcl.distance(objects[a],objects[b],fcl.DistanceRequest(),fcl.DistanceResult()))
        print("Sweep",a,b,len(distances),"closest approach",min(distances),flush=True)
        if not 0 < min(distances) < clearance:
            raise ValueError(f"Check travel of {a} against {b}")
    def distance(a, b):
        return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())

    # Include the interpolation points between all 512 knots, plus
    # both sides of the wrap. Check the spring as well as the teeth.
    tracks = defaultdict(list)
    for ratchet, angle, leaf in samples["click"]:
        set_angle("click", angle)
        set_angle("clickSpring", leaf)
        set_angle("ratchet", ratchet)
        tracks["Ratchet and click"].append(distance(objects["click"], objects["ratchet"]))
        tracks["Heel and return leaf"].append(distance(objects["click"], objects["clickSpring"]))
        for k in ("click", "clickSpring"):
            tracks[k + " and post"].append(distance(objects[k], stationary[k]))
    assert len(samples["click"]) == 4097
    for label, values in tracks.items():
        print(label, len(values), "positions", min(values), max(values), flush=True)
        limit = .016 if label in ("Ratchet and click", "Heel and return leaf") else .021
        if not 0 < min(values) <= max(values) < limit:
            raise ValueError("Review contact or support at " + label)
    gaps_jumper=[]
    for angle,lever in samples["jumper"]:
        set_angle("counter",angle)
        set_angle("minuteJumper",lever)
        gaps_jumper.append(fcl.distance(objects["counter"],objects["minuteJumper"],fcl.DistanceRequest(),fcl.DistanceResult()))
    print("Minute jumper",len(gaps_jumper),"positions",min(gaps_jumper),max(gaps_jumper),flush=True)
    if min(gaps_jumper)<=0 or max(gaps_jumper)>.03:
        raise ValueError("Check minute jumper")
    stud={}
    for label,frame in samples["controls"].items():
        transform(frame)
        stud[label]=fcl.distance(objects["cam"],objects["pawl"],fcl.DistanceRequest(),fcl.DistanceResult())
        for name in ("upperPusher","lowerPusher","upperPusherRod","lowerPusherRod","lowerLever","upperLever","crown","stem"):
            for shell in ("caseBand","rim"):
                if fcl.collide(objects[name],objects[shell],fcl.CollisionRequest(),fcl.CollisionResult()):
                    raise ValueError(f"{label}: {name} fouls {shell}")
    print("Pawl to cam",len(stud),"poses",min(stud.values()),max(stud.values()),flush=True)
    if min(stud.values()) <= 0:
        raise ValueError("Pawl fouls the cam")
    for name in ("start", "stop"):
        if max(stud[name+str(i)] for i in range(3,15)) > .013:
            raise ValueError("Lost the driving face on " + name)
        if min(stud[name+str(i)] for i in (0,58)) < .15:
            raise ValueError("Pawl failed to clear the cam on " + name)
    print("Crown, stem and controls clear the shell",flush=True)
    inspect_sections()
    # The section view omits the engraved bridge. With all visible plates
    # installed, check that the two new faces stay in the free space below
    # it and that neither oscillating lever cuts through a pivot head.
    def inspect_caseback():
        checks = [
            ("hammerSpring", "hammer"), ("camJumper", "cam"),
            ("hammerFeet", "works"), ("hammerFeet", "brake"),
            ("hammerFeet", "runner"), ("hammerFeet", "counter"),
            ("hammerFeet", "upperLever"), ("hammerFeet", "levers"),
            ("buttonScrews","resetTrip"), ("buttonScrews","lowerLever"),
            ("lowerLever","resetTrip"), ("resetTrip","levers"),
            ("hammer", "works"), ("hammer", "buttonScrews"),
            ("arm","clutchSpring"), ("clutchSpring","levers"),
            ("clutchSpring","switchTail"), ("cam","hammer"), ("cam","brake"),
            ("hourSwitch","switchTail"), ("hourSwitch","hourLock"),
            ("hourSwitch","lockSpring"), ("hourSwitch","dialPlate"),
            ("switchTail","bridge"), ("switchTail","plate"), ("switchTail","dialPlate"),
            ("arm", "bridge"), ("arm", "cam"), ("arm", "balance"),
            ("levers", "finger"), ("levers","runner"), ("levers","counter"),
            ("arm", "switchTail"), ("arm", "levers"),
            ("cam", "camPivot"), ("switchTail", "supports"),
            ("balance", "roller"), ("bridge", "escapeBridge"),
            ("arm", "drive"), ("arm", "coupling"), ("brakePivot", "hammer"),
            ("brakePivot", "cam"), ("brakePivot", "brake"),
            ("startPivot","upperLever"), ("upperPusherRod", "upperLever"), ("pawl", "upperLever"), ("upperLever", "bridge"), ("pawl","levers"), ("upperPusherRod","plate"), ("upperPusherRod","barrel"), ("resetTrip", "hammer"), ("hammer", "hammerBolt"), ("lowerLever", "hammerBolt"),
            ("pawl", "resetTrip"), ("tripSpring", "resetTrip"), ("hammerBolt", "boltSpring"),
            ("hammerBolt", "boltGuide"), ("hammerBolt", "bridge"), ("boltGuide", "boltSpring"),
            ("lowerLever", "lowerPusherRod"),
            ("minuteJumper","minuteLeaf"), ("minuteJumper","jumperSeat"),
        ]
        minimum = {pair: math.inf for pair in checks}
        maximum = defaultdict(float)
        phases = 0
        for label, frame in samples["controls"].items():
            if not label.startswith(("start", "stop", "zero")):
                continue
            transform(frame)
            phases += 1
            # The cam supports the hammer until it reaches the catch. The
            # brake follow the cam back. The hour hammer can override the
            # switch and lift the lock away from its contact during Reset.
            # The guide sits in the bridge opening. Testing against levers
            # here previously rewarded an unsupported wedge over the wire.
            tracking = [("camJumper","cam",.007), ("hammerSpring","hammer",.007),
                        ("arm","cam",.003), ("arm","clutchSpring",.012),
                        ("switchTail","hourSwitch",.011), ("levers","finger",.005),
                                ("upperPusherRod","upperLever",.012),
                                ("pawl","upperLever",.012),
                                ("pawl","resetTrip",.008), ("tripSpring","resetTrip",.014),
                                ("hammerBolt","bridge",.009), ("boltSpring","hammerBolt",.007),
                                ("boltGuide","boltSpring",.019), ("boltGuide","bridge",.006),
                                ("minuteJumper","minuteLeaf",.007), ("jumperSeat","minuteLeaf",.007),
                                ("minuteJumper","jumperSeat",.021), ("jumperSeat","works",0), ("upperPusher","upperPusherRod",.00901),
                                ("lowerPusher","lowerPusherRod",.00901),
                                ("lowerLever","lowerPusherRod",.0051)]
            if label.startswith("start"):
                tracking.append(("cam", "hammer", .008))
            if label.startswith("stop"):
                tracking.append(("cam", "brake", .006))
                if frame["rotation"]["hammer"] > 0:
                    tracking.append(("cam", "hammer", .008))
                else:
                    tracking.append(("hammer", "hammerBolt", .007))
            if label.startswith("zero"):
                tracking.append(("lowerLever","hammerBolt",.01))
            if not label.startswith("zero"):
                tracking.append(("hourSwitch","hourLock",.007))
            for a, b, limit in tracking:
                gap = fcl.distance(objects[a],objects[b],fcl.DistanceRequest(),fcl.DistanceResult())
                maximum[a,b] = max(maximum[a,b],gap)
                # Both 0.370 case pins now meet the floor of a 0.379
                # blind recess. The end and shoulder gaps agree to
                # 0.00001. Test insertion and bore clearance separately
                # in button_sockets.py so a loose pin cannot pass here.
                if b == a + "Rod" and gap < .00899:
                    raise ValueError(f"{label} missing socket clearance {a} {gap}")
                if gap > limit:
                    raise ValueError(f"{label} disconnected {a} + {b}: {gap}")
            for pair in checks:
                a,b = pair
                distance = fcl.distance(objects[a],objects[b],fcl.DistanceRequest(),fcl.DistanceResult())
                if pair == JOINT:
                    # transform already verified both sides of the common end plane.
                    assert distance == 0
                elif distance <= 0:
                    raise ValueError(f"{label}: check {a} against {b}")
                if pair == ("upperPusherRod", "plate") and distance < .035:
                    raise ValueError(f"{label}: upper plunger entering the recess wall {distance}")
                minimum[pair] = min(minimum[pair],distance)
        for (a,b),value in maximum.items():
            print("Maximum tracking gap",a,b,round(value,6))
        if phases != 177:
            raise ValueError("Missing pusher phases")
        print("Additional assembled pusher checks",phases,"poses",len(checks),"pairs")
        for (a,b),gap in minimum.items():
            print("Caseback clearance",a,b,round(gap,6),flush=True)

    inspect_caseback()
    # Equal intervals of one beat alternate the sign of the balance angle.
    springs = {}
    for label, pose in frames.items():
        transform(pose)
        key = pose["hair"]
        if key not in springs:
            vertices = np.asarray(samples["springs"][key]).reshape(-1,3)
            faces = np.asarray(samples["faces"]).reshape(-1,3)
            fixed = spring_stud.vertices - centers["spring"]
            springs[key] = fcl.CollisionObject(shape(np.vstack((vertices, fixed)),
                                                     np.vstack((faces, spring_stud.faces+len(vertices)))))
            springs[key].setTranslation(centers["spring"])
        objects["spring"] = springs[key]
        # Sample the true exported tooth and shoe surfaces in both states.
        if label in ("ready", "free", "held", "zero", "resume") or (
            label.startswith("run") and int(label[3:]) < 9
        ):
            state = "engaged" if label.startswith("run") or label == "resume" else "disengaged"
            for name in ("coupling", "brake"):
                distance = fcl.distance(objects[name], objects["runner"],
                                        fcl.DistanceRequest(), fcl.DistanceResult())
                if name == "brake":
                    gaps[name, "holding" if label == "held" else "clear"].append(distance)
                else:
                    gaps[name, state].append(distance)
        for a, b in pairs:
            if fcl.collide(objects[a], objects[b], fcl.CollisionRequest(), fcl.CollisionResult()):
                counts[(a, b)].append(label)
    for pair, states in sorted(counts.items()):
        kind = "catch seam" if pair == JOINT else "flat" if pair in BRIDGE_SEATS else "shared" if pair in SHARED else "seat" if pair in (("hammerFeet", "heart"), ("hammerFeet", "minuteHeart")) else "NEW"
        print(kind, " + ".join(pair), len(states), states[0], states[-1])
    print(len(counts), "pairs with surface contacts, including shared hubs.")
    print("A sampled surface test cannot detect full containment or exclude collisions between samples.")
    for (part, state), values in sorted(gaps.items()):
        print(f"{part} to runner, {state}, n={len(values)}: {min(values):.6f} to {max(values):.6f} model units")
    # Check the resting contacts as well as the live return and start.
    for point in ("heart", "minuteHeart"):
        hits=counts.pop(("hammerFeet",point),[])
        if any(label != "reset" and not seated(frames[label]) for label in hits):
            raise ValueError(f"Hammer face touching {point} outside reset: {hits[:4]}")
    assert all(len(counts[pair]) == len(frames) for pair in BRIDGE_SEATS)
    assert len(counts.pop(JOINT)) == len(frames)
    new = set(counts) - SHARED - BRIDGE_SEATS.keys()
    if new:
        raise ValueError(f"Unexpected surface intersections: {sorted(new)}")
    if min(gaps["coupling", "disengaged"]) <= max(gaps["coupling", "engaged"]):
        raise ValueError("Runner clearance failed to increase on stop")
    if min(gaps["brake", "clear"]) <= max(gaps["brake", "holding"]):
        raise ValueError("Brake failed to lift on start")
    clutch_pairs = [
        ("drive", "coupling"), ("coupling", "runner"),
        ("runner", "brake"), ("heart", "brake"),
    ]
    clashes = defaultdict(list)
    for label, pose in samples["clutch"].items():
        transform(pose)
        for a, b in clutch_pairs:
            if fcl.collide(objects[a], objects[b], fcl.CollisionRequest(), fcl.CollisionResult()):
                clashes[(a, b)].append(label)
    print(len(samples["clutch"]), "additional clutch poses across speeds and drive phases")
    for pair, states in clashes.items():
        print(" + ".join(pair), len(states), states[:8])
    if clashes:
        raise ValueError("Interference during clutch travel")
    print("No sampled intersections in the four clutch and brake pairs")
    return counts


if __name__ == "__main__":
    audit()
