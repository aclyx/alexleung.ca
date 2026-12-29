"""Check the upper pusher contact and plate clearance on exported triangles.

Run from the Moonwatch worktree using the same packages as assembly.py.
The moving pin is measured separately from the wider cylindrical head.
"""

import csv
import json
import subprocess
import sys

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape

DRIVER = """
import {initialClock,advance,push,pose} from './src/features/moonwatch/mechanism.ts';
const c=initialClock(), out=[];
for(const [name,t] of [["Start",0],["Stop",1200],["Restart",2400],["Stop again",3600],["Reset",4800]]){
  advance(c,t);
  push(c,name==="Reset"?"reset":"toggle",t);
  for(let i=0;i<=256;i++){
    advance(c,t+600*i/256);
    const z=pose(c),v=z.translation;
    out.push([name,i,v.upperPusherRod,v.upperLever,v.upperPusher,z.rotation.upperLever]);
  }
}
console.log(JSON.stringify(out));
"""


def object_for(mesh):
    return fcl.CollisionObject(shape(mesh.vertices, mesh.faces))


def distance(a, b):
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())


def measure():
    scene = trimesh.load_scene(MODEL, process=False)
    solids = {
        k: []
        for k in ("upperPusherRod", "upperLever", "plate", "upperSleeve", "bridge")
    }
    for node in scene.graph.nodes_geometry:
        group = scene.graph.transforms.parents[node]
        if group not in solids:
            continue
        t, key = scene.graph[node]
        mesh = scene.geometry[key].copy().apply_transform(t)
        meta = scene.graph.transforms.edge_data[group, node]["metadata"]
        cursor = 0
        for size in meta["solidFaces"]:
            indices = np.arange(cursor, cursor + size)
            solids[group].append(mesh.submesh([indices], append=True, repair=False))
            cursor += size
    # Identify the raised pin and contact pad by their distinct height bands.
    (pin,) = [s for s in solids["upperPusherRod"] if s.bounds[1, 2] > 0.9]
    (pad,) = [s for s in solids["upperLever"] if abs(s.bounds[0, 2] - 0.58) < 0.0001]
    tip, shoe = object_for(pin), object_for(pad)
    groups = {k: object_for(trimesh.util.concatenate(v)) for k, v in solids.items()}
    rod = groups["upperPusherRod"]
    origin = scene.graph["upperPusherRod"][0][:2, 3]
    foot = scene.graph["upperLever"][0][:2, 3]
    poses = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", DRIVER])
    )
    assert len(poses) == 1285
    out = csv.writer(sys.stdout)
    out.writerow(["action", "frame", "travel", "pin_pad", "plate", "sleeve", "bridge"])
    excursions = {}
    for action, frame, position, lever, cap, angle in poses:
        assert cap == position
        shift = np.array([*(position - origin), 0.0])
        rod.setTranslation(shift)
        tip.setTranslation(shift)
        c, s = np.cos(angle), np.sin(angle)
        rotation = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        shoe.setRotation(rotation)
        shoe.setTranslation(np.r_[lever, 0.0] - rotation @ np.r_[foot, 0.0])
        travel = np.linalg.norm(shift)
        excursions[action] = max(travel, excursions.get(action, 0))
        pad_gap = distance(tip, shoe)
        gaps = [distance(rod, groups[k]) for k in ("plate", "upperSleeve", "bridge")]
        assert 0.005 < pad_gap < 0.012 and min(gaps) > 0.035, (
            action,
            frame,
            pad_gap,
            gaps,
        )
        out.writerow([action, frame, *np.round([travel, pad_gap, *gaps], 7)])
    for action, peak in excursions.items():
        expected = 0 if action == "Reset" else 0.90
        assert abs(peak - expected) < 0.0001, (action, peak)


if __name__ == "__main__":
    measure()
