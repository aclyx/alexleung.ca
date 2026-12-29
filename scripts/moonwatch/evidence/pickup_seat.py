"""Resolve the runner/finger interface inside the assembled groups.

Run from the repository root with the assembly dependencies. Optional GLB
argument for a regression comparison. Heights are model clearances only.
"""

import json
import subprocess
import sys
from math import cos, hypot, tau

import numpy as np
import trimesh
from assembly import MODEL
from chrono_bridge import axis, body, distance, solids
from gears import rotation

PROGRAM = """
import {initialClock,push,pose,advance,resetTime} from "./src/features/moonwatch/mechanism.ts";
function read(c,t) {
  advance(c,t);
  const {rotation:r,translation:{finger}}=pose(c);
  if(r.finger!==r.sweep || r.counter!==r.minuteHeart) throw Error("Indication split");
  return [r.finger,r.transfer,r.counter,r.minuteJumper,...finger];
}
const c=initialClock(36);push(c,"toggle",0);
const recoil=[];
for(let n=353;n<=359;n++)
  recoil.push([0,.96032,.9635].map(dt=>read(c,(n+dt)*1000/6)));
const reset=[];
for (const minute of [0,14,15,16,29]) {
  const w=initialClock(36),stop=minute*60000+355*1000/6;
  push(w,"toggle",0);push(w,"toggle",stop);push(w,"reset",stop+350);
  for(let i=0;i<=200;i++) reset.push(read(w,stop+350+1000*resetTime(i/200)));
}
console.log(JSON.stringify({recoil,reset}));
"""


def support(scene):
    (collar,) = solids(scene, "finger", "silver")
    (bar,) = solids(scene, "finger", "chrome")
    (back,) = solids(scene, "runner", "silver")
    (shaft,) = solids(scene, "runner", "steel", "runnerStaff")
    (fork,) = solids(scene, "levers", "brushed", "runnerSpring")
    ring, stem, plate, spring = map(body, (collar, shaft, back, fork))
    assert distance(ring, body(bar)) <= 0, "nose detached from collar"
    # All the way around the staff, at the maximum allowed reset travel.
    # Turn the ring with its withdrawal direction. The backing disc and
    # shaft also rotate in the watch, so probe their conservative radial
    # envelopes independently of azimuth.
    radii = np.linalg.norm(collar.vertices[:, :2], axis=1)
    bore = radii.min()
    radius = np.linalg.norm(shaft.vertices[:, :2], axis=1).max()
    wall = collar.vertices[abs(radii - bore) < 1e-6, :2]
    angles = np.sort(np.unique(np.arctan2(wall[:, 1], wall[:, 0])))
    step = np.diff(np.r_[angles, angles[0] + tau]).max()
    bound = bore * cos(step / 2) - radius - 0.019
    print("minimum radial guard including chord loss", bound)
    assert bound > 0.0039
    gaps = []
    direction = bar.vertices[:, :2].mean(0)
    withdraw = np.r_[-0.019 * direction / np.linalg.norm(direction), 0]
    for a in np.linspace(0, tau, 181):
        rotate = rotation(a, False)
        ring.setRotation(rotate)
        ring.setTranslation(rotate @ withdraw)
        gaps.append([distance(ring, part) for part in (spring, plate, stem)])
    print(
        "spring, backing, staff at full withdrawal", np.round(np.min(gaps, axis=0), 7)
    )
    np.testing.assert_allclose(np.array(gaps)[:, :2], 0.003, atol=2e-6)
    assert np.min(gaps, axis=0)[2] >= bound - 1e-6
    for delta, obstacle in (
        ([0, 0, 0.004], plate),
        ([0, 0, -0.004], spring),
        ([0.03, 0, 0], stem),
    ):
        ring.setTranslation(np.array(delta, float))
        assert distance(ring, obstacle) <= 0, delta


def engagement(scene):
    (bar,) = solids(scene, "finger", "chrome")
    (wheel,) = solids(scene, "transfer", "brass")
    center = np.r_[axis(scene, "transfer"), 0]
    nose = body(bar)
    teeth = body(wheel.apply_translation(-center))
    teeth.setTranslation(center)

    def gap(point, slip=0, yield_allowed=True):
        finger, drive, _, _, x, y = point
        nose.setRotation(rotation(finger + slip, False))
        nose.setTranslation(np.array([x, y, 0.0]) if yield_allowed else np.zeros(3))
        teeth.setRotation(rotation(drive, False))
        return distance(nose, teeth)

    data = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", PROGRAM])
    )
    retreats = []
    for held, back, resumed in data["recoil"]:
        assert back[0] < held[0] < resumed[0]
        np.testing.assert_allclose(held[1:], back[1:], atol=1e-10, rtol=0)
        assert resumed[2] > held[2]
        a, b, c = map(gap, (held, back, resumed))
        assert 0 < a < b < 0.0006 and c > 0
        assert gap(held, slip=0.002) <= 0, "transfer cannot arrest loaded nose"
        retreats.append(b - a)
    print("recoil gap increase", len(retreats), min(retreats), max(retreats))
    # On reset the two hearts may pass independently. Suppressing the
    # observed offset should jam the same geometry at large excursions.
    rejected = 0
    for point in data["reset"]:
        assert gap(point) > 0
        if hypot(*point[-2:]) > 0.018:
            assert gap(point, yield_allowed=False) <= 0
            rejected += 1
    assert rejected > 0
    print("reset poses, rigid negative controls", len(data["reset"]), rejected)


if __name__ == "__main__":
    model = trimesh.load_scene(
        sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False
    )
    support(model)
    engagement(model)
