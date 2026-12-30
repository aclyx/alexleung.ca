"""Follow a released minute across a running lock and the next impulse.

From the repo root, run with the assembly dependencies. Starts on both
impulse types leave the runner partway over the jumper crest. Compare
with a hack at the same lock, then measure the exported tooth clearances.
"""

import json
import subprocess
from math import tau

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from gears import rotation

PROGRAM = """
import {advance,clutchDuration,impulseWindow,initialClock,pose,push,
        selectCrown,tau,toothEntry} from "./src/features/moonwatch/mechanism.ts";
const beat=1000/6, runs=[];
const read=(c,t)=>{
  advance(c,t);
  const {rotation:r, translation:p}=pose(c);
  if(p.finger.some(Boolean) || r.finger!==r.sweep || r.minutes!==r.counter ||
     r.minuteHeart!==r.counter) throw Error("split indication");
  return [r.finger,r.transfer,r.counter,r.minuteJumper];
};
for(const side of [0,1]) for(let i=1;i<64;i++){
  const start=(side+1-impulseWindow*(1-i/64))*beat-1000*clutchDuration*toothEntry;
  const lock=60000+side*beat;
  const c=initialClock(), h=initialClock();
  for(const w of [c,h]) push(w,"toggle",start);
  selectCrown(h,true,lock-320);
  const path=[], held=[];
  for(let j=0;j<=64;j++){
    const t=lock+j*(1-impulseWindow)*beat/64;
    path.push(read(c,t)); held.push(read(h,t));
  }
  // Exclude either side of release within the angular tolerance of a seat.
  if(path[0][2]<=tau/60+1e-8 || path[0][2]>=tau/30-1e-8) continue;
  for(let j=1;j<=128;j++)
    path.push(read(c,lock+(1-impulseWindow*(1-j/128))*beat));
  runs.push([path,held]);
}
console.log(JSON.stringify(runs));
"""


def check():
    raw = subprocess.check_output(["node", "--input-type=module", "-e", PROGRAM])
    runs = json.loads(raw)
    assert len(runs) > 115
    scene = trimesh.load_scene(MODEL, process=False)
    (bar,) = solids(scene, "finger", "chrome")
    (wheel,) = solids(scene, "transfer", "brass")
    center = np.r_[axis(scene, "transfer"), 0]
    nose = body(bar)
    radius = np.linalg.norm(wheel.vertices[:, :2] - center[:2], axis=1).max()
    teeth = body(wheel.apply_translation(-center))
    teeth.setTranslation(center)
    gaps, bounds = [], []
    worst = 0
    completed = 0
    for path, held in runs:
        angles = np.array(path)
        dwell = angles[:len(held)]
        assert np.ptp(dwell[:, 0]) < 1e-10
        worst = max(worst, np.max(abs(dwell[:, 2] - np.array(held)[:, 2])) * 30 / tau)
        completed += abs(dwell[-1, 2] - tau / 30) < 1e-10
        assert np.min(np.diff(angles[:, 2])) >= -1e-10
        assert abs(angles[-1, 2] - tau / 30) < 1e-10
        np.testing.assert_allclose(angles[:, 1] * 20, -angles[:, 2] * 30, atol=1e-9)
        for finger, transfer, *_ in path:
            nose.setRotation(rotation(finger, False))
            teeth.setRotation(rotation(transfer, False))
            gaps.append(distance(nose, teeth))

        # During lock the nose is fixed. Certify every intermediate
        # transfer angle, including positions between sampled frames.
        # Each vertex travels at most R times the angular displacement
        # from the midpoint. Split any inconclusive interval in half.
        nose.setRotation(rotation(dwell[0, 0], False))
        pending = [(dwell[-1, 1], dwell[0, 1])]
        while pending:
            lo, hi = pending.pop()
            assert lo <= hi
            mid = (lo + hi) / 2
            teeth.setRotation(rotation(mid, False))
            margin = distance(nose, teeth) - radius * (hi - lo) / 2
            if margin > 0:
                bounds.append(margin)
            else:
                assert hi - lo > 1e-9, ("obstructed transfer", lo, hi)
                pending.extend([(lo, mid), (mid, hi)])
    print("certified intervals during lock / lower gap bound", len(bounds), min(bounds))
    print("running vs hacked, starts / seated before next impulse / worst pitch error",
          len(runs), completed, worst)
    print("pickup poses / min / max gap", len(gaps), min(gaps), max(gaps))
    assert min(gaps) > 0 and min(gaps) < 0.0006
    for path, held in runs:
        np.testing.assert_allclose(path[:len(held)], held, rtol=0, atol=1e-9)


if __name__ == "__main__":
    check()
