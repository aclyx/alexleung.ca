"""Check the two paths by which the raised rear hammer is supported.

Use archived mesh surfaces and actual live transforms through four presses
and reset. The small positive clearances are model tolerances.
"""

import csv
import json
import subprocess
import sys
from collections import defaultdict

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape
from catch_leg import catch_shapes
from yoke_leaf import leaf_shapes

sequence = """
import{initialClock, push,advance,pose,resetDuration} from "./src/features/moonwatch/mechanism.ts"
const frames=[], c=initialClock();
for (const [step,t] of [['start',0],['stop',17100],['resume',18100],['stop2',59920],['reset',60650]]) {
  push(c,step==='reset'?'reset':'toggle',t)
  const duration=step==='reset'?Math.round(resetDuration*1000):200
  for(let i=0;i<=duration;i++){
    advance(c,t+i);
    const {rotation,translation}=pose(c)
    frames.push({step,i,rotation,translation})
  }
}
console.log(JSON.stringify(frames));
"""
# Start the lower stroke at the earliest permitted instant. The upper
# blade continues its return for another 230 ms. Keep the ordinary,
# separated sequence as the default regression.
if "--overlap" in sys.argv:
    sequence = sequence.replace("60650", "60270")
frames = json.loads(
    subprocess.check_output(["node", "--input-type=module", "-e", sequence])
)
joints = [
    ("hammer", "cam"),
    ("hammer", "hammerBolt"),
    ("hammerFeet", "brake"),
    ("hammer", "hammerSpring"),
    ("hammer", "bridge"),
    ("hammer", "startPivot"),
    ("hammer", "lowerLever"),
    ("hammer", "brake"),
    ("hammerBolt", "bridge"),
    ("hammerBolt", "boltSpring"),
    ("hammer", "buttonScrews"),
    ("hammer", "camPivot"),
    ("hammer", "counter"),
    ("hammer", "minuteHeart"),
    ("hammerFeet", "transfer"),
    ("hammerBolt", "upperLever"),
    ("hammerBolt", "boltGuide"),
    ("upperLever", "lowerLever"),
    ("lowerLever", "tripSpring"),
    ("lowerLever", "resetTrip"),
    ("lowerLever", "startPivot"),
    ("hammerFeet", "heart"),
    ("hammerFeet", "minuteHeart"),
]
needed = {k for pair in joints for k in pair}
scene = trimesh.load_scene(MODEL, process=False)
pieces = defaultdict(list)
origins = {}
for node in scene.graph.nodes_geometry:
    k = scene.graph.transforms.parents[node]
    if k not in needed:
        continue
    transform, key = scene.graph[node]
    origins[k] = scene.graph[k][0][:3, 3]
    fixed = scene.graph.transforms.edge_data[k, node]["metadata"].get("fixed", False)
    pieces[k, fixed].append(scene.geometry[key].copy().apply_transform(transform))
bodies = defaultdict(dict)
for (k, fixed), meshes in pieces.items():
    m = trimesh.util.concatenate(meshes)
    bodies[k][fixed] = fcl.CollisionObject(shape(m.vertices - origins[k], m.faces))


def gap(k, j):
    return min(
        fcl.distance(u, v, fcl.DistanceRequest(), fcl.DistanceResult())
        for u in bodies[k].values()
        for v in bodies[j].values()
    )


# A small gap to the next part is useful only if the working face is
# physically joined to its own arm. Check each solid before batching.
for group in (
    ("hammer", "hammerFeet"),
    ("cam",),
    ("brake",),
    ("upperLever",),
    ("lowerLever",),
    ("buttonScrews",),
):
    connected = []
    shapes = []
    for node in scene.graph.nodes_geometry:
        parent = scene.graph.transforms.parents[node]
        if parent not in group:
            continue
        matrix, key = scene.graph[node]
        mesh = scene.geometry[key].copy().apply_transform(matrix)
        offset = 0
        for n in scene.graph.transforms.edge_data[parent, node]["metadata"][
            "solidFaces"
        ]:
            obj = fcl.CollisionObject(
                shape(mesh.vertices, mesh.faces[offset : offset + n])
            )
            offset += n
            cluster = {len(shapes)}
            for j, prev in enumerate(shapes):
                if (
                    fcl.distance(obj, prev, fcl.DistanceRequest(), fcl.DistanceResult())
                    <= 1e-5
                ):
                    for i, other in enumerate(connected):
                        if j in other:
                            cluster.update(connected.pop(i))
                            break
            connected.append(cluster)
            shapes.append(obj)
        assert offset == len(mesh.faces)
    assert len(connected) == 1, (group, connected)
    print(group, len(shapes), "connected solids", file=sys.stderr)

out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["step", "ms", "angle", "support", *[k + "_" + j for k, j in joints]])
states = defaultdict(set)
prev = {}
cache = {}
legs, leg_faces = catch_shapes(p["rotation"]["boltSpring"] for p in frames)
spring = trimesh.util.concatenate(pieces["hammerSpring", False])
bends = leaf_shapes(spring, origins["hammerSpring"], frames, driver="hammerSpring")
for frame in frames:
    step, ms, r, t = (frame[k] for k in ["step", "i", "rotation", "translation"])
    a = r["hammer"]
    assert a == r["hammerFeet"]
    ts = {k: (r.get(k, 0), *t.get(k, origins[k][:2])) for k in needed}
    for k, (theta, x, y) in ts.items():
        if prev.get(k) == (theta, x, y):
            continue
        if k == "hammerSpring":
            bodies[k][False] = fcl.CollisionObject(shape(bends[theta], spring.faces))
        if k == "boltSpring":
            bodies[k][False] = fcl.CollisionObject(shape(legs[theta], leg_faces))
        c, s = np.cos(theta), np.sin(theta)
        for fixed, b in bodies[k].items():
            if not fixed:
                b.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]))
            b.setTranslation(np.array([x, y, origins[k][2]]))
    prev = ts
    distances = []
    for k, j in joints:
        key = k, j, ts[k], ts[j]
        if key not in cache:
            cache[key] = gap(k, j)
        distances.append(cache[key])
    cam, bolt, brake, leaf = distances[:4]
    support = (
        "reset" if step == "reset" else "cam" if step == "start" or a > 0 else "bolt"
    )
    out.writerow([step, ms, a, support, *distances])
    states[step].add(support)
    assert min(distances[:-2]) > 0, (step, ms, distances)
    assert leaf < 0.007 and distances[8] < 0.009 and distances[9] < 0.007
    if support == "cam":
        assert cam < 0.008, (step, ms, cam)
    if support == "bolt":
        assert bolt < 0.007 and a == 0, (step, ms, bolt)
    if step in ("stop", "resume", "stop2"):
        assert min(distances[-2:]) > 0
    if step == "start" and ms == 0:
        seated = a
    if step == "start" and ms == 200:
        assert 1.02 < np.degrees(a) < 1.14
        assert 14.90 < np.degrees(a - seated) < 15.29
    if step == "reset" and ms == 240:
        assert a == seated
        assert max(distances[-2:]) < 2e-5

assert states == {
    "start": {"cam"},
    "stop": {"cam", "bolt"},
    "stop2": {"cam", "bolt"},
    "resume": {"cam", "bolt"},
    "reset": {"reset"},
}
