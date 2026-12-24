"""Check the exported coupling arm, switch cam and bridge post in viewer poses.

Run from the repository root with the same dependencies as assembly.py.
Distances are model units. A gap checks the geometry, not the force on the arm.
"""

import csv
import json
import subprocess
import sys
from functools import lru_cache

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape


def solid(parts):
    mesh = trimesh.util.concatenate(parts)
    return fcl.CollisionObject(shape(mesh.vertices, mesh.faces))


def gap(a, b):
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())


def rotate(obj, center, theta):
    c, s = np.cos(theta), np.sin(theta)
    rotation = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    obj.setTransform(fcl.Transform(rotation, center - rotation @ center))


def geometry(scene):
    owners = {"carrierNose": "arm", "carrierCam": "cam", "bridgeEccentric": "bridge"}
    tagged = {key: [] for key in owners}
    bulk = {name: [] for name in owners.values()}
    for node in scene.graph.nodes_geometry:
        part = scene.graph.transforms.parents[node]
        tag = scene.graph.transforms.edge_data[part, node]["metadata"].get("contact")
        if part not in bulk and tag not in owners:
            continue
        mat, key = scene.graph[node]
        mesh = scene.geometry[key].copy().apply_transform(mat)
        if tag in owners:
            assert part == owners[tag], (tag, part)
            tagged[tag].append(mesh)
        else:
            bulk[part].append(mesh)
    objects = {}
    for tag, part in owners.items():
        objects[tag] = solid(tagged[tag])
        # The tongue reaches its heel, the flank joins the cam and the base
        # of the eccentric sits on the bridge. Check exported triangles.
        d = gap(objects[tag], solid(bulk[part]))
        assert d <= 1e-6, (tag, "disconnected", d)
    return objects["carrierNose"], objects["carrierCam"], objects["bridgeEccentric"]


def main():
    scene = trimesh.load_scene(MODEL, process=False)
    nose, cam, post = geometry(scene)
    pivot, axis = [scene.graph[k][0][:3, 3] for k in ("arm", "cam")]

    @lru_cache(None)
    def measure(a, c):
        rotate(nose, pivot, a)
        rotate(cam, axis, c)
        return gap(nose, cam), gap(nose, post)

    clock = json.loads(subprocess.check_output(["node", POSES]))["clutch"]
    dense = json.loads(
        subprocess.check_output(
            [
                "node",
                "--input-type=module",
                "-e",
                """
import {initialClock,push,advance,pose} from './src/features/moonwatch/mechanism.ts';
const c=initialClock(), rows={};
for(const [direction,start] of [['enter',0],['leave',1000]]){
  push(c,'toggle',start);
  for(let j=0;j<=256;j++){
    advance(c,start+200*j/256);
    rows['dense/0/'+direction+'/'+j]=pose(c);
  }
}
console.log(JSON.stringify(rows));
""",
            ]
        )
    )
    assert len(clock) == 2214 and len(dense) == 514
    writer = csv.writer(sys.stdout)
    writer.writerow(
        [
            "sample",
            "arm_rad",
            "cam_rad",
            "to_cam",
            "to_post",
            "forced_to_cam",
            "forced_to_post",
        ]
    )
    prev = {}
    for key, frame in (clock | dense).items():
        speed, phase, direction, index = key.split("/")
        a, c = [frame["rotation"][n] for n in ("arm", "cam")]
        dc, dp = measure(a, c)
        # Negative control. Force more travel with the switch fixed.
        fc, fp = measure(a - 0.0005, c)
        assert 0 < dc < 0.003 and dp > 0 and fc <= 0, (key, dc, dp, fc)
        stop = 256 if speed == "dense" else 40
        if int(index) in (0, stop):
            closed = (direction == "enter") == bool(int(index))
            assert (dp <= 0.004 and fp <= 0) if closed else dp > 0.25, (key, dp, fp)
        batch = (speed, phase, direction)
        if int(index):
            change = dp - prev[batch]
            assert (change if direction == "enter" else -change) < 1e-7, (key, change)
        prev[batch] = dp
        writer.writerow([key, a, c, dc, dp, fc, fp])
    assert len(prev) == 56
    print(
        len(clock) + len(dense),
        "poses,",
        measure.cache_info().currsize // 2,
        "distinct angle pairs plus overtravel probes",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
