"""Check contact on the high flanks of 062 with the actual dial-side hammer.

Run at the repository root. Pass a previous GLB as the first argument for
the negative control. Requires the dependencies of assembly.py.
"""

import json
import subprocess
import sys
from math import cos, sin

import fcl
import numpy as np
import trimesh
from assembly import MODEL, shape


def strokes():
    # Start and stop the real clock at one second on either side of the
    # branch change. Do not assume that a whole turn of the recorder
    # corresponds to a whole number of turns of the friction pinion.
    program = """
    import {
      initialClock, advance, pose, push, resetTime
    } from "./src/features/moonwatch/mechanism.ts";
    const trials = [];
    for (const elapsed of [22369, 22371]) {
      const c = initialClock();
      push(c, "toggle", 0);
      push(c, "toggle", elapsed * 1000);
      const reset = elapsed * 1000 + 700;
      push(c, "reset", reset);
      const trial = [];
      for (let i = 0; i <= 256; i++) {
        const t = 0.7271 + 0.0014 * i / 256;
        advance(c, reset + 1000 * resetTime(t));
        const a = pose(c).rotation;
        trial.push([a.hourHammer, a.hourRecorder, a.hourClutch, a.hourLock]);
      }
      trials.push(trial);
    }
    console.log(JSON.stringify(trials));
    """
    return json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", program])
    )


def moving(scene, group):
    pieces = []
    for node in scene.graph.nodes_geometry:
        if scene.graph.transforms.parents[node] != group:
            continue
        if scene.graph.transforms.edge_data[group, node]["metadata"].get("fixed"):
            continue
        transform, key = scene.graph[node]
        pieces.append(scene.geometry[key].copy().apply_transform(transform))
    mesh = trimesh.util.concatenate(pieces)
    center = scene.graph[group][0][:3, 3]
    body = fcl.CollisionObject(shape(mesh.vertices - center, mesh.faces))
    body.setTranslation(center)
    return body


def turn(body, angle):
    c, s = cos(angle), sin(angle)
    body.setRotation(np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]))


def gap(a, b):
    return fcl.distance(a, b, fcl.DistanceRequest(), fcl.DistanceResult())


def main():
    scene = trimesh.load_scene(
        sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False
    )
    hammer = moving(scene, "hourHammer")
    wheel = moving(scene, "hourRecorder")
    lock = moving(scene, "hourLock")
    gaps, clearance = [], []
    missed = 0
    for direction, stroke in zip((-1, 1), strokes(), strict=True):
        moving_count = 0
        for (prev, clutch), (angle, reading, pinion, lift) in zip(
            np.asarray(stroke)[:-1, 1:3], stroke[1:], strict=True
        ):
            if reading == prev:
                continue
            assert (reading - prev) * direction > 0
            assert abs(72 * (reading - prev) + 43 * (pinion - clutch)) < 1e-9
            moving_count += 1
            turn(wheel, reading)
            turn(lock, lift)
            clearance.append(gap(wheel, lock))
            turn(hammer, angle)
            gaps.append(gap(hammer, wheel))
            # Close the face slightly farther against a held cam. Opening
            # it by the same amount must instead separate the surfaces.
            turn(hammer, angle - 1e-6)
            missed += int(gap(hammer, wheel) > 0)
            turn(hammer, angle + 1e-6)
            assert gap(hammer, wheel) > 0
        assert moving_count > 250
    print(
        "Moving poses / maximum gap / missed contacts / minimum lock clearance",
        len(gaps),
        max(gaps),
        missed,
        min(clearance),
    )
    assert missed == 0 and max(gaps) < 0.000002 and min(clearance) > 0.15


if __name__ == "__main__":
    main()
