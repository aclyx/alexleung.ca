"""Can the carrier physically choose a different tooth across a partial-beat tie?

Extend pickup_capture.py's third-beat proof to an already moving fourth
wheel. Use the exported gear outlines and the actual closing path. Run
from the repository root in the assembly environment with Shapely 2.
"""

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_capture import matrix, polar, profile
from pickup_chain import read, seat
from pickup_crest import collar_bounds
from pickup_lap import extension
from pickup_seat import slide_axis

PROGRAM = """
import {initialClock, advance, push, pose, angles, clutchDuration, clutchPivot,
        couplingCenter, toothEntry, driveRadius, couplingRadius, impulseWindow,
        escapeTeeth} from "./src/features/moonwatch/mechanism.ts";
const dt = 1000*clutchDuration, entry = dt*toothEntry;
// 3.375 degrees is 1.5 fine pitches. Invert smoothstep at 0.375.
const part = 0.5 - Math.sin(Math.asin(1-2*0.375)/3);
const tie = (4-impulseWindow*(1-part))*1000/6;
function sample(extra) {
  const c = initialClock(36), t = tie+extra;
  push(c, "toggle", t-entry);
  const path = [];
  function at(ms) {
    advance(c,t+ms);
    const a = angles(c);
    path.push([ms,...couplingCenter(c.engaged),a.fourth,a.coupling]);
    if(ms===0 || ms===3.06) return pose(c);
  }
  for(let i=-125;i<0;i++) at(i/250);
  const start = at(0);
  for(let i=1;i<765;i++) at(i/250);
  const split = at(3.06);
  for(let i=766;i<=1000;i++) at(i/250);
  for(let i=1;i<=2150;i++) at(4+i/50);
  advance(c,t+60000);
  const end = pose(c);
  if(Math.abs(end.rotation.drive-start.rotation.drive-2*Math.PI)>1e-9 ||
     Math.abs(end.rotation.sweep-2*Math.PI)>1e-9) throw Error("wrong lap");
  return [extra,path,start,split,end];
}
console.log(JSON.stringify([clutchPivot,couplingCenter(toothEntry),couplingCenter(1),
  driveRadius,couplingRadius,impulseWindow,escapeTeeth,[-.001,.001].map(sample)]));
"""


def inside(gear, radius, points, angle):
    v = points[np.linalg.norm(points, axis=1) < radius] @ matrix(angle)
    inner = v[shapely.contains_xy(gear, *v.T)]
    assert len(inner)
    return shapely.distance(gear.boundary, shapely.points(inner)).max()


def crest_limits(scene):
    # Recheck the two crest angles from pickup_lap.py against the raw
    # working flank. This test only needs the end of the approach.
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    play, lag, *_ = collar_bounds(scene, bar)
    along = slide_axis(collar, bar)
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    pose = {
        "rotation": {"counter": counter.pitch / 2, "transfer": -transfer.pitch / 2},
        "translation": {},
    }
    counter.place(pose)
    seat(counter, transfer, pose, -1)
    extended, centered = np.radians([358.44684, 359.29834])
    for angle in [centered, extended]:
        nose = body(bar)
        for side in (-1, 1):
            nose.setRotation(rotation(angle - lag + side * 1e-5, False))
            assert (distance(nose, transfer.mesh) > 0) == (side < 0)
        if angle == centered:
            bar.apply_translation(
                np.r_[along * extension(scene, collar, along, lag), 0]
            )
    return play, extended + 1e-5, centered - 1e-5


def check(scene):
    pivot, entry, end, rd, rc, window, teeth, paths = read(PROGRAM)
    assert window == 0.04 and teeth == 8
    fourth = axis(scene, "drive")
    pivot = np.array(pivot)
    d = rd + rc
    np.testing.assert_allclose([np.linalg.norm(end), np.linalg.norm(end - fourth)], d)
    arm = entry - pivot
    turn = polar(end - pivot) - polar(arm)
    spoke, rr, z = profile(scene, "runner", "brass", 160)
    tips, r, cz = profile(scene, "coupling", "gold", 60)
    drive, outer, dz = profile(scene, "drive", "brass", 80)
    assert min(z[1], cz[1]) > max(z[0], cz[0])
    assert min(dz[1], cz[1]) > max(dz[0], cz[0])
    web, driver = shapely.Polygon(spoke), shapely.Polygon(drive)
    shapely.prepare(web)
    shapely.prepare(driver)
    shaft = Surface(scene, "drive", "brass", 80)
    wheel = Surface(scene, "coupling", "gold", 60)
    rim = Surface(scene, "runner", "brass", 160)
    brake = Surface(scene, "brake", "dark", contact="brakeShoe")
    feet = Surface(scene, "hammerFeet", "brushed")
    heart = Surface(scene, "heart", "brushed")
    play, early, centered = crest_limits(scene)
    limit = np.radians(0.04)
    # In the last 8% of this odd beat, escapeTravel subtracts at most
    # (.00781227+.294355*.00266)*.00266/(pi/8) beats from smoothstep.
    # Otherwise travel is monotone smoothstep or the following dwell.
    recoil = np.radians(0.00006)
    for extra, path, start, split, last in paths:
        time, x, y, angle, cpl = np.array(path).T
        xy = np.column_stack((x, y))
        u = (np.arctan2(y - pivot[1], x - pivot[0]) - polar(arm)) / turn
        assert -0.1 < u[0] < 0 and np.all(np.diff(u) >= 0) and 0.8 < u[-1] < 1
        assert np.linalg.norm(xy[0]) > rr + r
        assert 3.2 < np.degrees(angle[0]) and np.max(np.degrees(angle)) < 4.000001
        assert np.max(abs(np.degrees(angle[time >= 4]) - 4)) < 1e-9
        # The carrier follows one arc. Bound either centre-line angle
        # change by arc length divided by minimum centre distance.
        arc = np.abs(np.diff(u) * turn) * np.linalg.norm(arm)
        rate = arc / (d - abs(turn) * np.linalg.norm(arm) * 1.1)
        delta = abs(np.diff(angle)) + 2 * recoil * (time[:-1] < 4)
        travel = arc + r * (rate * d / rc + delta * rd / rc)
        roll = np.arctan2(y - fourth[1], x - fourth[0]) - polar(end - fourth)
        advance = np.arctan2(y, x) - polar(end)
        np.testing.assert_allclose(
            cpl - cpl[0],
            ((roll - roll[0]) * d - (angle - angle[0]) * rd) / rc,
            atol=1e-12,
            rtol=0,
        )
        # Reference to the same half-pitch and third-beat drive angle as
        # pickup_capture.py. The wall lies one pitch above the drive-side wall.
        wall = np.radians(1.875) + (angle - np.radians(3)) + (advance - roll) * d / rd
        j = np.flatnonzero(time == 3.06)[0]
        assert 0 < wall[j] < rim.pitch
        driver_slack = []
        clearance = []
        barrier = []
        for i in range(len(arc)):
            for side in (-limit, limit):
                g = tips @ matrix(cpl[i] + side).T + xy[i] - fourth
                depth = inside(driver, outer, g, angle[i])
                driver_slack.append(depth - travel[i] - outer * delta[i])
            g = tips @ matrix(cpl[i]).T + xy[i]
            if i < j:
                if i % 10 == 0:
                    loss = travel[i : min(i + 10, j)].sum()
                    clearance.append(
                        web.distance(shapely.Polygon(g)) - loss - r * limit
                    )
            else:
                depth = inside(web, rr, g, wall[i])
                # Cover the preceding wall too (one pitch of float mesh drift).
                loss = (
                    travel[i]
                    + rr * (delta[i] + 2 * rate[i] * d / rd)
                    + r * limit
                    + 1e-6
                )
                barrier.append(depth - loss)
        margins = [float(min(m)) for m in [driver_slack, clearance, barrier]]
        print(
            "Press offset (ms), drive exclusion, clearance and wall bounds (mm)",
            extra,
            margins,
        )
        assert min(margins) > 0
        print(
            "Fraction of carrier arc, indicated sweep before possible contact",
            u[j],
            np.degrees(split["rotation"]["sweep"]),
        )
        assert np.degrees(split["rotation"]["sweep"]) > 0.58
        for p in (start, split):
            brake.place(p)
            feet.place(p)
            at_rest = {"rotation": {"runner": 0, "heart": 0}, "translation": {}}
            rim.place(at_rest)
            heart.place(at_rest)
            print(
                "Brake and hammer clearances to stationary parts (mm)",
                distance(brake.mesh, rim.mesh),
                distance(feet.mesh, heart.mesh),
            )
            assert (
                distance(brake.mesh, rim.mesh) > 0.06
                and distance(feet.mesh, heart.mesh) > 0
            )
        # From u=.8 the original proof covers all drive phases. After one
        # drive turn re-seat within the trapped interval, then try the other gap.
        a = last["rotation"]
        shaft.place(last)
        stop = np.radians(1.875) + a["drive"] - np.radians(3)
        index = int(np.floor((stop - a["runner"]) / rim.pitch))
        print(
            "Displayed web lead (deg), trapped pitch relative to display",
            np.degrees(a["runner"] - a["sweep"]),
            index,
        )
        assert index == int(extra > 0)
        offset = -seat(shaft, wheel, last, 1) * 2 * rim.pitch / wheel.pitch
        loaded = a["runner"] + seat(wheel, rim, last, -1, offset + index * rim.pitch)
        other = a["runner"] + seat(
            wheel, rim, last, -1, offset + (index - 1) * rim.pitch
        )
        print(
            "Seated sweep in bounded and preceding spaces (deg)",
            np.degrees([loaded - play, other - play]),
        )
        assert stop - 2 * rim.pitch < other < stop - rim.pitch < loaded < stop
        assert other - play < early < loaded - play < centered


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
