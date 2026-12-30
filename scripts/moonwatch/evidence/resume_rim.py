"""Hold the rim while the brake is parked on Resume.

Run at the repo root. Optionally pass a previous mechanism.ts for the
negative control. The clock sweep covers 630 restarts. The triangle
check covers all nine drive phases at the crest, at normal speed.
"""

import json
import subprocess
import sys

import numpy as np
import trimesh
from chrono_bridge import MODEL, distance
from chrono_states import Surface, brake_clear

PROGRAM = """
import assert from "node:assert/strict";
import {resolve} from "node:path";
import {pathToFileURL} from "node:url";
const {initialClock, push, advance, selectCrown, pose, tau, transmitting} =
    await import(pathToFileURL(resolve(process.argv[1])).href);
const beat = 1000/6, rows = [], drifts = [];
let held = 0, missed = 0;
for (const speed of [0.01, 0.1, 1, 60, 900]) for (const hack of [false, true])
  for (let n = 353; n <= 359; n++) for (let phase = 0; phase < 9; phase++) {
    const stop = n*beat, t = stop + 1000 + phase*beat;
    const c = initialClock();
    push(c, "toggle", 0);
    push(c, "toggle", stop);
    if (hack) selectCrown(c, true, t-320);
    advance(c, t);
    c.speed = speed;
    const start = pose(c).rotation;
    assert.equal(start.brake, 0);
    assert.ok(Math.abs(start.sweep*360/tau-n) < 1e-8);
    assert.ok(start.counter > 0 && start.counter <= tau/60+1e-9);
    push(c, "toggle", t);
    const once = {...c, work: {...c.work}};
    let drift = 0;
    for (let i = 0; i <= 100; i++) {
      const time = t + 2*i/Math.min(speed,1);
      advance(c, time);
      const {rotation:r, coupling} = pose(c);
      if (!r.brake) {
        held++;
        assert.ok(r.arm === 0);
        drift = Math.max(drift, Math.abs(r.runner-start.runner)*360/tau);
      }
      if (hack || !transmitting(c))
        for (const part of ["heart","sweep","finger","minutes","counter","transfer"])
          assert.ok(Math.abs(r[part]-start[part]) < 1e-10, part);
      if (speed === 1 && !hack && n === 359)
        rows.push([r.runner, r.brake, r.coupling, coupling]);
      if (i === 100) {
        advance(once, time);
        missed += Math.abs(pose(once).rotation.runner-r.runner) > 1e-10;
      }
    }
    drifts.push(drift);
  }
console.log(JSON.stringify({rows, drifts, held, missed}));
"""


def check(source):
    data = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", PROGRAM, source])
    )
    drift = np.array(data["drifts"])
    print(
        "Restarts, parked samples, slips, maximum degrees, frame disagreements",
        len(drift),
        data["held"],
        np.sum(drift > 1e-8),
        drift.max(),
        data["missed"],
    )
    assert len(drift) == 630 and data["held"] >= 12 * len(drift)
    assert data["missed"] == 0

    scene = trimesh.load_scene(MODEL, process=False)
    rim = Surface(scene, "runner", "brass", 160)
    shoe = Surface(scene, "brake", "dark", contact="brakeShoe")
    gear = Surface(scene, "coupling", "gold", 60)
    held, engaged, clearance = [], [], []
    for a, b, c, xy in data["rows"]:
        p = {
            "rotation": {"runner": a, "brake": b, "coupling": c},
            "translation": {},
            "coupling": xy,
        }
        for surface in (rim, shoe, gear):
            surface.place(p)
        gap = distance(shoe.mesh, rim.mesh)
        assert gap > 0 and brake_clear(gear, rim, gap)
        if not b:
            held.append(gap)
        if np.linalg.norm(xy) < gear.radius + rim.radius:
            engaged.append(gap)
        clearance.append(distance(gear.mesh, rim.mesh))
    print(
        "Poses, min/max parked shoe gap, min shoe gap in mesh, min gear gap",
        len(clearance),
        min(held),
        max(held),
        min(engaged),
        min(clearance),
    )
    assert len(clearance) == 909 and max(held) < 0.002 and min(clearance) > 0
    assert drift.max() < 1e-8, "runner turned under stationary brake"


if __name__ == "__main__":
    check(sys.argv[1] if len(sys.argv) > 1 else "src/features/moonwatch/mechanism.ts")
