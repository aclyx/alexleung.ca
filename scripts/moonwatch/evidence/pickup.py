"""Contact sweep using exported triangles and the production clock.

Run from the project root. Each row summarizes one stroke. Distances
are numerical clearance in the model, not watchmaker tolerances.
"""

import csv
import json
import math
import subprocess
import sys
from collections import defaultdict

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape

PROGRAM = """
import {initialClock,advance,push,pose,impulseWindow,tau,resetTime} from "./src/features/moonwatch/mechanism.ts";
function point(c,t){
  advance(c,t);
  const {rotation:r,translation:{finger:[x,y]}}=pose(c);
  if (r.minutes!==r.counter || r.minutes!==r.minuteHeart || r.finger!==r.sweep)
    throw Error("Separated indication");
  return [r.finger,r.transfer,r.counter,r.minuteJumper,x,y];
}
const c=initialClock(36);push(c,"toggle",0);
const stroke=[];
for(let beat=350;beat<360;beat++)
  for(let i=0;i<=256;i++)
    stroke.push(point(c,(beat+1-impulseWindow*(1-i/256))*1000/6));
console.log(JSON.stringify(["index",stroke]));
for(let minute=0;minute<30;minute++){
  for(const beat of [333,350,351,352,353,354,355,356,357,358,359]){
    const w=initialClock(36),stop=minute*60000+beat*1000/6;
    push(w,"toggle",0);
    push(w,"toggle",stop);
    const before=point(w,stop+330);
    push(w,"reset",stop+330);
    if (w.pending!=="reset") throw Error("Missing early reset interlock");
    const waiting=point(w,stop+349);
    if (w.status!=="Stopped" || before.some((x,k)=>Math.abs(waiting[k]-x)>1e-7))
      throw Error("Counter moved while reset waited for the upper blade");
    const points=Array.from({length:201},(_,i)=>point(w,stop+350+1000*resetTime(i/200)));
    for (const [k,angle] of before.entries()){
      if(Math.abs(Math.sin((angle-points[0][k])/2))>1e-6)
        throw Error("Reset entry jump at "+[minute,beat,k]);
    }
    if (beat===333 && minute===0){
      const a=points.map(p=>p[0]);
      if(Math.abs(a[0]+tau*.075)>1e-7||a.some((x,i)=>i&&x<a[i-1]-1e-6))
        throw Error("Recheck return from 55.5 seconds");
    }
    console.log(JSON.stringify([minute*360+beat,points]));
  }
}
"""

names = ["finger", "transfer", "counter", "minuteJumper"]
scene = trimesh.load_scene(MODEL, process=False)
pieces = defaultdict(list)
for node in scene.graph.nodes_geometry:
    name = scene.graph.transforms.parents[node]
    if name in names:
        matrix, key = scene.graph[node]
        pieces[name].append(scene.geometry[key].copy().apply_transform(matrix))
objects = []
for name in names:
    mesh = trimesh.util.concatenate(pieces[name])
    center = scene.graph[name][0][:3, 3]
    obj = fcl.CollisionObject(shape(mesh.vertices - center, mesh.faces))
    obj.setTranslation(center)
    objects.append(obj)


def gap(i):
    return fcl.distance(
        objects[i], objects[i + 1], fcl.DistanceRequest(), fcl.DistanceResult()
    )


def measure(point):
    for obj, angle in zip(objects, point[:4], strict=True):
        c, s = math.cos(angle), math.sin(angle)
        obj.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]))
    objects[0].setTranslation(np.array([*point[4:], 0.0]))
    return gap(0), gap(2), math.hypot(*point[4:])


def check(label, points):
    samples = np.array([measure(p) for p in points])
    fingers, springs, travel = samples.T
    assert fingers.min() > 0 and travel.max() <= 0.019001, (label, samples.min(axis=0))
    assert 0 < springs.min() and springs.max() < 0.012, (label, springs.min(), springs.max())
    if label == "index":
        pitch = np.array([r[2] * 30 / math.tau for r in points])
        assert np.all(np.diff(pitch) >= -1e-9) and abs(pitch[-1] - 1) < 1e-8
        loaded = fingers[(pitch > 0) & (pitch <= 0.500001)]
        assert len(loaded) > 900 and loaded.max() < 0.0006 and not travel.any()
        # Exclude recoil only from this additional guard check. On
        # recoil the jumper holds while the runner backs away.
        rising = fingers[(np.diff(pitch, prepend=0) > 0) & (pitch <= 0.500001)]
        assert len(rising) > 900 and np.max(abs(rising - 0.0003)) < 0.000003
        print("Advancing", len(rising), rising.min(), rising.max(), file=sys.stderr)
        print("Loaded", len(loaded), loaded.min(), loaded.max(), file=sys.stderr)
    else:
        assert max(abs(points[-1][i]) for i in (0, 2)) < 1e-8
        assert abs(math.sin(10 * points[-1][1])) < 1e-7
    return [label, len(points), fingers.min(), fingers.max(), springs.min(),
            springs.max(), travel.max(), np.count_nonzero(travel > 1e-6)]


writer = csv.writer(sys.stdout)
writer.writerow(["stop_beat", "samples", "finger_min", "finger_max", "jumper_min",
                 "jumper_max", "withdrawal_max", "yield_samples"])
data = subprocess.check_output(["node", "--input-type=module", "-e", PROGRAM])
rows = [check(*json.loads(line)) for line in data.splitlines()]
assert len(rows) == 331 and max(row[-2] for row in rows) > 0.018
writer.writerows(rows)
