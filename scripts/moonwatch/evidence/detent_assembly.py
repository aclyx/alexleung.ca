"""Check the mounted assembly during both detent trials and a stuck-flank insertion.

Run at the checkout root with stop_detent and the evidence helpers on
PYTHONPATH. Uses the same fixed mounts and spring ribbons as all_pairs.
Screens mounted-part pairs involving moving selector parts only.
"""

import json
import subprocess
from collections import defaultdict
from itertools import combinations

import fcl
import numpy as np
import trimesh
from assembly import shape
from catch_leg import catch_shapes
from keyless_contact import gap
from keyless_contact import pieces as rawpieces
from ribbon import ribbons
from scipy.spatial.transform import Rotation
from stop_detent import RETURN, angle, detents, follow, seat
from stop_drive import turn
from stop_lifted import Lifted
from stop_support import inputs
from yoke_leaf import REAR_LEAVES, leaf_shapes


def neighbours(scene, cases):
    # Recompute elastic selector deflections at the load-bearing
    # angles. All rolls have the same balance phase and winding state.
    p = cases[0].pose
    for c in cases:
        for name, k in [("settingLever", "stud"), ("yoke", "toe")]:
            r = c.bodies[k].getRotation()
            c.pose["rotation"][name] = np.arctan2(r[1, 0], r[0, 0])
        c.pose["translation"]["slidingPinion"] = c.slider[:2].tolist()
        assert c.pose["rotation"]["balance"] == p["rotation"]["balance"]
        assert c.pose["compaction"] == p["compaction"]
    data = json.loads(
        subprocess.check_output(
            [
                "node",
                "--input-type=module",
                "-e",
                """
        import {readFileSync} from 'node:fs';
        import {
          balanceRibbon, hairspring, ribbonIndices, hookRegistration,
          initialClock, settingPivot, keyless, settingSpringAngle, yokeReturnAngle
        } from './src/features/moonwatch/mechanism.ts';
        const rotations = JSON.parse(readFileSync(0));
        const span = rotations.map(r => [
          settingSpringAngle(-Math.sin(r.settingLever)*settingPivot[1]/keyless.stemTravel),
          yokeReturnAngle(r.yoke)
        ]);
        console.log(JSON.stringify({
          span, hook:hookRegistration(initialClock(36).preload),
          hair:Array.from(balanceRibbon(rotations[0].balance)),
          faces:ribbonIndices(hairspring.segments)
        }));
        """,
            ],
            input=json.dumps([c.pose["rotation"] for c in cases]).encode(),
        )
    )
    for c, (setting, yoke) in zip(cases, data["span"], strict=True):
        c.pose["rotation"].update(settingBridge=setting, yokeSpring=yoke)

    pieces = defaultdict(list)
    for node in scene.graph.nodes_geometry:
        group = scene.graph.transforms.parents[node]
        if group in ("resetScale", "balanceStop"):
            continue
        transform, key = scene.graph[node]
        meta = scene.graph.transforms.edge_data[group, node]["metadata"]
        fixed = meta.get("contact")
        if fixed not in ("windingHook", "runnerStaff"):
            fixed = meta.get("fixed", False)
        pieces[group, fixed].append(
            scene.geometry[key].copy().apply_transform(transform)
        )
    assert len({g for g, _ in pieces}) == 101
    drivers = {g: g for g in (*REAR_LEAVES, "lockSpring", "yokeSpring")}
    drivers.update(
        tripSpring="resetTrip", settingBridge="settingLever", minuteLeaf="minuteJumper"
    )
    for (g, fixed), parts in pieces.items():
        pivot = scene.graph[g][0][:3, 3]
        mesh = trimesh.util.concatenate(parts)
        if not fixed and g in drivers:
            driver = drivers[g]
            shapes = leaf_shapes(mesh, pivot, (c.pose for c in cases), driver=driver)
            models = {a: shape(x, mesh.faces) for a, x in shapes.items()}
        elif not fixed and g == "boltSpring":
            driver = g
            legs, faces = catch_shapes(c.pose["rotation"][g] for c in cases)
            models = {a: shape(x, faces) for a, x in legs.items()}
        else:
            driver = None
            if not fixed and g == "coil":
                x, faces, _ = ribbons([p["compaction"]])
                model = shape(x[0].astype(float), faces)
            elif not fixed and g == "spring":
                stud = min(parts, key=lambda m: len(m.faces))
                hair = np.asarray(data["hair"]).reshape(-1, 3)
                faces = np.asarray(data["faces"]).reshape(-1, 3)
                model = shape(
                    np.vstack([hair, stud.vertices - pivot]),
                    np.vstack([faces, stud.faces + len(hair)]),
                )
            else:
                model = shape(mesh.vertices - pivot, mesh.faces)
        for j, c in enumerate(cases):
            pose = c.pose
            rot = pose["rotation"]
            if driver:
                model = models[rot[driver]]
            xy = (
                pose["coupling"]
                if g == "coupling"
                else pose["translation"].get(g, pivot[:2])
            )
            if fixed == "windingHook":
                matrix = turn(rot[g] + data["hook"])
            elif fixed == "runnerStaff":
                matrix = turn(rot["heart"])
            elif fixed:
                matrix = np.eye(3)
            elif g in pose["axial"]:
                matrix = Rotation.from_rotvec([pose["axial"][g], 0, 0]).as_matrix()
            else:
                matrix = turn(rot.get(g, 0))
            body = fcl.CollisionObject(
                model, fcl.Transform(matrix, np.r_[xy, pivot[2]])
            )
            yield j, g, fixed, body


def path(c, offsets):
    b = c.bodies
    q, _, _ = c.seat()
    x0 = c.slider[0]
    v0 = angle(b["stud"])
    y0 = angle(b["follower"])
    stem = b["inner"].getTranslation()

    def slider(x):
        for k in ["winding", "floor", "slider", "setting"]:
            b[k].setTranslation(np.r_[x, c.slider[1:]])

    def stemslide(x):
        for k in ["inner", "outer"]:
            b[k].setTranslation(np.r_[x, stem[1:]])

    def yoke(y):
        for k in ["toe", "follower"]:
            b[k].setRotation(turn(y))

    ret = []
    for delta in offsets:
        theta = v0 + delta
        for k in ["stud", "flank"]:
            b[k].setRotation(turn(theta))
        z = seat(b, "inner", "stud", stem[0] + 0.11, stem[0] - 0.001, stemslide)
        y = seat(b, "follower", "flank", y0 + 0.001, y0 - 0.06, yoke)
        x = seat(b, "setting", "toe", x0 + 0.001, x0 - 0.20, slider)
        c.place(q)
        if gap(b["horn"], b["setting"]) <= 0:
            follow(c, q, RETURN, x)
        assert gap(b["stud"], b["outer"]) > 0
        ret.append((theta, y, x, z, b["balanceStop"].getTransform()))
    return ret


def deflections(scene, paths):
    vals = np.asarray([[(row[0], row[1]) for row in path] for path in paths])
    assert np.ptp(vals, axis=0).max() < 1e-10
    code = """
 import {settingPivot,keyless,settingSpringAngle,yokeReturnAngle} from './src/features/moonwatch/mechanism.ts';
 const pairs=JSON.parse(process.argv[1]);
 console.log(JSON.stringify(pairs.map(([v,y])=>[settingSpringAngle(-Math.sin(v)*settingPivot[1]/keyless.stemTravel),yokeReturnAngle(y)])));
 """
    angles = json.loads(
        subprocess.check_output(
            ["node", "--input-type=module", "-e", code, json.dumps(vals[0].tolist())]
        )
    )
    group = "yokeSpring"
    axis = scene.graph[group][0][:3, 3]
    parts = []
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != group:
            continue
        matrix, key = scene.graph[node]
        if scene.graph.transforms.edge_data[group, node]["metadata"].get(
            "fixed", False
        ):
            continue
        parts.append(scene.geometry[key].copy().apply_transform(matrix))
    (mesh,) = parts
    poses = [{"rotation": {group: beta}} for a, beta in angles]
    shapes = leaf_shapes(mesh, axis, poses, driver=group)
    return [
        fcl.CollisionObject(
            shape(shapes[beta], mesh.faces), fcl.Transform(turn(beta), axis)
        )
        for a, beta in angles
    ]


def check():
    scene, models, centers, poses = inputs()
    cases = [Lifted(models, centers, p) for p in poses]
    objects = [{} for c in cases]
    for j, g, fixed, obj in neighbours(scene, cases):
        objects[j][g, fixed] = obj
    for j, c in enumerate(cases):
        objects[j]["balanceStop", False] = c.bodies["balanceStop"]
    print("objects", len(objects[0]), [k for k in objects[0] if k[1]])
    moving = {
        "balanceStop",
        "stem",
        "crown",
        "slidingPinion",
        "settingLever",
        "yoke",
        "yokeSpring",
    }
    allpairs = [
        (k, h)
        for k, h in combinations(objects[0], 2)
        if k[0] in moving or h[0] in moving
    ]
    assert len(allpairs) == 892
    req = fcl.CollisionRequest()

    def collide(a, b):
        return fcl.collide(a, b, req, fcl.CollisionResult()) > 0

    (finger,) = [m for m in rawpieces(scene, "settingBridge") if 4 < m.extents[0] < 8]
    unbent = fcl.CollisionObject(shape(finger.vertices, finger.faces))
    frozen = [o["settingBridge", False] for o in objects]
    banks = detents(scene, centers["settingLever"], angle(cases[0].bodies["stud"]))

    def test(label, objs, j, i):
        for k, h in allpairs:
            a, b = objs[k], objs[h]
            assert not collide(a, b), (label, j, i, k, h, gap(a, b))

    def move(k, o):
        xyz = o.getTranslation()
        xyz[0] = k
        o.setTranslation(xyz)

    for j, (c, objs) in enumerate(zip(cases, objects, strict=True)):
        c.seat()
        b = c.bodies
        z = b["outer"].getTranslation()

        def slide(x, b=b, z=z):
            b["outer"].setTranslation(np.r_[x, z[1:]])

        end = seat(b, "outer", "stud", z[0], z[0] + 0.03, slide)
        for i, x in enumerate(np.linspace(z[0], end, 9)):
            for k in ["stem", "crown"]:
                move(x, objs[k, False])
            test("stuck", objs, j, i)
        slide(z[0])
    print("Stuck follower, full-pull bend retained, checks", len(allpairs) * 16 * 9)

    for label, bank in zip(("unbent", "frozen"), banks, strict=True):
        cases = [Lifted(models, centers, p) for p in poses]
        paths = [path(c, np.linspace(0, bank, 17)) for c in cases]
        wire = deflections(scene, paths)
        for j, (rows, objs) in enumerate(zip(paths, objects, strict=True)):
            objs["settingBridge", False] = unbent if label == "unbent" else frozen[j]
            for i, (theta, y, x, z, tr) in enumerate(rows):
                for k in ["stem", "crown"]:
                    move(z, objs[k, False])
                move(x, objs["slidingPinion", False])
                objs["settingLever", False].setRotation(turn(theta))
                objs["yoke", False].setRotation(turn(y))
                objs["yokeSpring", False] = wire[i]
                objs["balanceStop", False].setTransform(tr)
                test(label, objs, j, i)
        print(label, "checks", len(allpairs) * 16 * 17)


if __name__ == "__main__":
    check()
