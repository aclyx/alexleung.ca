"""Can the seated drive reach the crest within its first revolution?

Run from the repository root in the assembly environment. This relaxes
pickup_chain.py's seven counter positions. It grants restraint, a new web
registration and a choice of gap at every start, without changing pose().
"""

from math import tau

import numpy as np
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import read, seat
from pickup_drive import stop
from pickup_seat import bore
from scipy.optimize import brentq
from scipy.spatial import ConvexHull


PROGRAM = """
import {initialClock,advance,push,pose,tau} from "./src/features/moonwatch/mechanism.ts";
const samples=[];
for (let i=0;i<9;i++) {
  const c=initialClock(36), t=i*1000/6;
  advance(c,t);
  const start=pose(c).rotation.drive;
  push(c,"toggle",t); advance(c,t+60000);
  const {rotation,translation,coupling}=pose(c);
  if (c.engaged!==1 || Math.abs(rotation.sweep-tau)>1e-9 ||
      Math.abs(rotation.drive-start-tau)>1e-9)
    throw Error("missed full lap");
  samples.push({rotation,translation,coupling});
}
console.log(JSON.stringify(samples));
"""


def register(scene):
    # At the one-lap deadline choose the flank opposing the load. In this
    # forward quasi-static trial this gives the available web angle, before
    # taking up its angular play against the staff.
    drive = Surface(scene, "drive", "brass", 80)
    coupling = Surface(scene, "coupling", "gold", 60)
    rim = Surface(scene, "runner", "brass", 160)
    leads = []
    for p in read(PROGRAM):
        drive.place(p)
        roll = seat(drive, coupling, p, 1)
        mid = -roll * 2 * rim.pitch / coupling.pitch
        bias = seat(coupling, rim, p, -1, mid)
        leads.append(p["rotation"]["runner"] + bias - tau)
    # Tooth choices add complete pitches. A new common clocking of the
    # fine teeth relative to the web shifts all residues by the same amount.
    # The shortest arc containing all starts drops the largest cyclic gap.
    residues = np.sort(np.array(leads) % rim.pitch)
    span = rim.pitch - np.diff(residues, append=residues[0] + rim.pitch).max()
    print("Loaded web leads (deg)", np.round(np.degrees(leads), 6))
    print("Minimum width covering all starts (deg)", np.degrees(span))
    assert len(leads) == 9 and 1.998 < np.degrees(span) < 2
    return np.array(leads), residues, rim.pitch, span


def collar_bounds(scene, bar):
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (collar,) = solids(scene, "finger", "silver")
    web = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    planes = bore(collar)
    flats = planes[planes[:, 2] > -0.27]
    assert len(flats) == 2 and np.linalg.norm(flats[:, :2].sum(0)) < 1e-10
    along = np.array([-flats[0, 1], flats[0, 0]])
    along *= np.sign(along @ bar.vertices[:, :2].mean(0))
    frame = np.column_stack((along, [-along[1], along[0]]))
    xy = staff.vertices[:, :2] @ frame
    v = xy[ConvexHull(xy).vertices]
    play = stop(web, v, frame, -1)
    lag = stop(collar, v, frame, 1)
    # Allow off-centre collar contact too. Translating cannot reduce the
    # projected width of the staff between the parallel flats. At either
    # 0.1 degree limit two opposite corners are already too far apart.
    bound = np.radians(0.1)
    for sign in (-1, 1):
        turned = v @ rotation(sign * bound, False)[:2, :2].T
        assert np.ptp(turned[:, 1]) > -flats[:, 2].sum()
    # Keep each radial extremity and one corner on each side.
    # Bound the loss of projection inside that angular range.
    inner = collar.vertices[:, :2]
    radius = np.linalg.norm(inner, axis=1)
    extents = (radius[radius < 0.35].max(), -flats[:, 2].min())
    slide, lateral = 0.025001, 0.000625
    for axis, travel in enumerate((slide, lateral)):
        for sign in (-1, 1):
            x, y = sign * v[np.argmax(sign * v[:, axis]), [axis, 1 - axis]]
            assert extents[axis] - x * np.cos(bound) + abs(y) * np.sin(bound) < travel
    return play, lag, bound, np.r_[slide * along, 0], lateral


def exclude(probe, transfer, lo, hi, tolerance):
    # Every point of the swept solid lies within this radius. Bound an
    # interval using the distance at its midpoint minus the maximum arc
    # displacement to either endpoint. Bisect whenever inconclusive.
    radius = np.linalg.norm(probe.vertices[:, :2], axis=1).max()
    mesh = body(probe)
    pending = [np.radians([lo, hi])]
    margins = []
    while pending:
        a, b = pending.pop()
        mid = (a + b) / 2
        mesh.setRotation(rotation(mid, False))
        gap = distance(mesh, transfer.mesh)
        margin = gap - 2 * radius * np.sin((b - a) / 4) - tolerance
        if margin > 0:
            margins.append(margin)
        else:
            assert b - a > 1e-9, (lo, hi, np.degrees(mid), gap)
            pending.extend([(a, mid), (mid, b)])
    print("Excluded interval (deg), subdivisions, lower bound (mm)",
          lo, hi, len(margins), min(margins))


def check(scene):
    leads, residues, pitch, span = register(scene)
    (bar,) = solids(scene, "finger", "chrome")
    play, lag, bound, delta, side = collar_bounds(scene, bar)
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    # A convex hull of both translated bars encloses every intermediate
    # position. Grant every lateral translation as extra distance as well.
    envelope = trimesh.convex.convex_hull(
        np.concatenate((bar.vertices + delta, bar.vertices - delta))
    )
    for fraction in (0, 0.5):
        p = {
            "rotation": {
                "counter": counter.pitch * fraction,
                "transfer": -transfer.pitch * fraction,
            },
            "translation": {},
        }
        counter.place(p)
        shift = seat(counter, transfer, p, -1)
        print("Counter pitch, transfer take-up (deg)", fraction, np.degrees(shift))
        if fraction == 0:
            exclude(envelope, transfer, -0.1, 351, 0.0006 + side)

    def first(probe, tolerance):
        # First lift off the zero seat requires more than 351 degrees.
        # Even swapping flats cannot take the finger back by one degree,
        # so a contact with a previous tooth below 350 cannot help.
        nose = body(probe)

        def gap(angle):
            nose.setRotation(rotation(angle, False))
            return distance(nose, transfer.mesh)

        lo, hi = np.radians([351, 359.3])
        assert gap(lo) > tolerance and gap(hi) <= 0
        trigger = brentq(lambda a: gap(a) - tolerance, lo, hi)
        # Root-finding alone could skip a different, earlier tooth.
        # Exclude the entire approach up to one microradian before it.
        exclude(probe, transfer, 350, np.degrees(trigger - 1e-6), tolerance)
        return trigger

    trigger = first(bar, 1e-7)
    print("Centered crest contact (deg)", np.degrees(trigger))
    centered = first(bar, 0.0006)
    sliding = first(envelope, 0.0006 + side)
    # For a centered and positively driven pickup, web lead x must
    # satisfy trigger + play + lag - tau <= x <= play. Larger advances
    # force the staff past one revolution. These are necessary conditions.
    for k, expected in enumerate(((0, 0, 0), (6, 4, 2), (9, 9, 0))):
        x = leads + k * pitch
        timely = x >= trigger + play + lag - tau
        counts = timely.sum(), (x > play).sum(), (timely & (x <= play)).sum()
        print("Gap, by lap, forcing overrun, timely without overrun", k, *counts)
        assert counts == expected
    # With full slide, also let the finger lead the staff by the
    # angular limit of its slot instead of requiring forward contact.
    for name, angle, allowance, limit in [
        ("centered", centered, -lag, 3),
        ("free collar", sliding, bound, 8),
    ]:
        width = tau - (angle - 1e-6) + allowance
        # Slide the window to the first included start. Enumerate all
        # possible first starts on the circle, including wrap.
        arc = (residues[:, None] - residues) % pitch
        best = np.max(np.sum(arc <= width, axis=0))
        print(name, "window (deg), at most", np.degrees(width), best, "of 9")
        print("Minimum unresolved span (deg)", np.degrees(span - width))
        assert width < span and best <= limit


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
