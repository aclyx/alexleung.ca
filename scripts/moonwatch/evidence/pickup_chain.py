"""Try transmitting load through the exported teeth and runner flats.

Run at the repo root with the assembly dependencies. Hold the input wheel
and the indicated counter at their displayed angles, bias each intermediate
gear against its load, and measure the remaining pickup gap. This is a
local rigid contact trial, not a torque model or a proposed clutch shift.
"""

import json
import subprocess

import fcl
import numpy as np
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_drive import seating
from pickup_seat import reset_stroke, slide_axis

PROGRAM = """
import {initialClock,advance,push,pose} from "./src/features/moonwatch/mechanism.ts";
const poses=[];
for(let i=0;i<9;i++){
  const c=initialClock(36), t=i*1000/6;
  advance(c,t); push(c,"toggle",t);
  for(let k=353;k<=359;k++) {
    advance(c,t+k*1000/6);
    const {rotation,translation,coupling}=pose(c);
    if (c.engaged!==1 || translation.finger.some(Boolean)) throw Error("off seat");
    poses.push({rotation,translation,coupling});
  }
}
console.log(JSON.stringify(poses));
"""


def seat(fixed, wheel, p, sign, offset=0):
    # Follow a single tooth space from a clear pose. Keep the last
    # clear side of the bracket and verify the adjoining obstruction.
    def hit(delta):
        wheel.place(p, offset + sign * delta)
        return fcl.collide(
            fixed.mesh, wheel.mesh, fcl.CollisionRequest(), fcl.CollisionResult()
        )

    lo, hi = 0, 0.06 * wheel.pitch
    assert not hit(lo) and hit(hi)
    for _ in range(22):
        mid = (lo + hi) / 2
        if hit(mid):
            hi = mid
        else:
            lo = mid
    assert hit(hi) and not hit(lo)
    assert 0 < distance(fixed.mesh, wheel.mesh) < 1e-7
    return offset + sign * lo


def read(code):
    return json.loads(subprocess.check_output(["node", "--input-type=module", "-e", code]))


def check(scene):
    drive = Surface(scene, "drive", "brass", 80)
    coupling = Surface(scene, "coupling", "gold", 60)
    rim = Surface(scene, "runner", "brass", 160)
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    radial = slide_axis(collar, bar)
    frame = np.column_stack((radial, [-radial[1], radial[0]]))
    play = seating(scene, frame, reset_stroke())
    nose = body(bar)
    takes, gaps, forced = [], [], []
    for p in read(PROGRAM):
        w = p["rotation"]
        drive.place(p)
        counter.place(p)
        # Positive drive, negative coupling, positive runner. A resisting
        # load leaves each output trailing its ideal mesh angle. Conversely
        # the negative-going transfer has to lead the stationary counter.
        roll = seat(drive, coupling, p, 1)
        lead = seat(counter, transfer, p, -1)
        # Each coupling pitch advances two fine rim gaps. Re-center
        # in the same gap before testing the flank on the load side.
        mid = -roll * 2 * rim.pitch / coupling.pitch
        target = w["finger"] + play - w["runner"]
        assert 0 < target < 2 * rim.pitch
        rim.place(p, target)
        forced.append(distance(coupling.mesh, rim.mesh))
        row = []
        for k in range(3):
            shift = seat(coupling, rim, p, -1, mid + k * rim.pitch)
            if k == 0:
                takes.append([roll, shift, lead])
            nose.setRotation(rotation(w["runner"] + shift - play, False))
            row.append(distance(nose, transfer.mesh))
        gaps.append(row)

    assert len(gaps) == 63
    angles = np.degrees(takes)
    print("coupling, rim, transfer take-up (deg)", angles.min(0), angles.max(0))
    assert (angles[:, 0] > 0).all() and (angles[:, 1:] < 0).all()
    print("coupling clashes when preserving displayed pickup", sum(x <= 0 for x in forced))
    assert max(forced) <= 0
    for k, group in enumerate(np.array(gaps).reshape(9, 7, 3).transpose(2, 0, 1)):
        # Use the loaded-gap criterion from pickup.py. A small unsigned
        # distance alone cannot distinguish the correct face or torque.
        close = (group > 0) & (group <= 0.0006)
        print("fine gaps advanced, clashes, near, clear, complete strokes",
              k, (group <= 0).sum(), close.sum(), (group > 0.0006).sum(),
              close.all(axis=1).sum())
        assert not close.all(axis=1).any()
        if k == 0:
            print("seated gap on displayed gap selection (mm)", group.min(), group.max())
            assert group.min() > 0.025001  # More than the full outward allowance.


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
