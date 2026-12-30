"""Resolve the runner/finger interface inside the assembled groups.

Run from the repository root with the assembly dependencies. Optional GLB
argument for a regression comparison. Heights are model clearances only.
"""

import json
import subprocess
import sys
from math import cos, hypot, radians, tau

import numpy as np
import trimesh
from scipy.spatial import ConvexHull
from assembly import MODEL, POSES
from chrono_bridge import axis, body, distance, solids
from gears import rotation

PROGRAM = """
import {initialClock,push,pose,advance,resetTime,selectCrown,impulseWindow,tau} from "./src/features/moonwatch/mechanism.ts";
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
function returning(minute, intervals) {
  const w=initialClock(36),stop=minute*60000+355*1000/6;
  push(w,"toggle",0);push(w,"toggle",stop);push(w,"reset",stop+350);
  return Array.from({length:intervals+1},(_,i)=>read(w,stop+350+1000*resetTime(i/intervals)));
}
const reset=[0,14,15,16,29].flatMap(minute=>returning(minute,200));
const dense=returning(16,2000);
// Hack at different positions along the final release and keep the
// runner there while the free jumper continues. Start at the crest
// and follow the outgoing tooth. The same positions at exhaustion use the same path.
const held=[];
for(let i=0;i<=64;i++){
  const w=initialClock(),stop=60000-(1-i/64)*1000*impulseWindow/6;
  push(w,"toggle",0);
  selectCrown(w,true,stop-320);
  const path=[];
  for(let j=0;j<=64;j++) path.push(read(w,stop+j*1000/(6*64)));
  if(path[0][2]>tau/60+1e-8 && path[0][2]<tau/30-1e-8) held.push(path);
}
console.log(JSON.stringify({recoil,reset,held,dense}));
"""


def reset_stroke(data=None):
    # With flat tips, withdrawal peaks briefly at the two corners.
    # Preserve all original probes and include intermediate samples
    # from the same reset before evaluating the all-angle bypass.
    if data is None:
        data = json.loads(
            subprocess.check_output(["node", "--input-type=module", "-e", PROGRAM])
        )
    original = np.asarray(data["reset"]).reshape(5, 201, 6)
    dense = np.asarray(data["dense"])
    assert dense.shape == (2001, 6)
    np.testing.assert_allclose(original[3], dense[::10], atol=1e-10, rtol=0)
    return np.linalg.norm(np.vstack((original.reshape(-1, 6), dense))[:, -2:], axis=1).max()


def bore(mesh):
    # Only the central wall lies within .35. Use the exported flats and
    # tessellated end arcs, independent of the construction path.
    xy = mesh.vertices[:, :2]
    wall = xy[np.linalg.norm(xy, axis=1) < 0.35]
    assert len(wall) and np.linalg.norm(wall, axis=1).min() > 0.31
    return ConvexHull(wall).equations


def slide_axis(collar, bar):
    # Take the slot direction from its two parallel walls. The mean of
    # tessellated bar vertices depends on how the end caps are sampled.
    wall = bore(collar)
    flats = wall[wall[:, 2] > -0.27, :2]
    assert len(flats) == 2 and np.linalg.norm(flats.sum(0)) < 1e-10
    along = np.array([-flats[0, 1], flats[0, 0]])
    return along * np.sign(along @ bar.vertices[:, :2].mean(0))


def nose_circle():
    code = """
    import {fingerRadius, fingerTip} from "./src/features/moonwatch/mechanism.ts";
    console.log(JSON.stringify([fingerRadius, fingerTip]));
    """
    radius, tip = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", code])
    )
    return radius, np.array(tip)


def support(scene):
    (collar,) = solids(scene, "finger", "silver")
    (bar,) = solids(scene, "finger", "chrome")
    (back,) = solids(scene, "runner", "silver")
    (shaft,) = solids(scene, "runner", "steel", "runnerStaff")
    (fork,) = solids(scene, "levers", "brushed", "runnerSpring")
    web = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    for part, openings in ((web, 3), (back, 1), (shaft, 0), (collar, 1)):
        part.merge_vertices(merge_norm=True, merge_tex=True)
        assert part.is_volume and part.euler_number == 2 - 2 * openings
    ring, stem, plate, spring, rim = map(body, (collar, shaft, back, fork, web))
    assert distance(ring, body(bar)) <= 0, "nose detached from collar"
    assert distance(plate, rim) <= 0, "backing boss detached from rim"
    np.testing.assert_allclose(back.bounds[:, 2], [2.474, 2.678], atol=1e-6)
    np.testing.assert_allclose(web.bounds[:, 2], [2.678, 2.780], atol=1e-6)
    direction = slide_axis(collar, bar)
    withdraw = np.r_[-0.019 * direction, 0]
    points = shaft.vertices[:, :2]

    def margin(planes, vertices):
        return -(vertices @ planes[:, :2].T + planes[:, 2]).max()

    # Sweep the complete registration allowance. Between samples the
    # largest vertex arc bulges past its chord by less than 0.00000004.
    wall = bore(web)
    sweep = np.linspace(-2.25, 2.25, 91)
    gap = min(
        margin(wall, points @ rotation(radians(a), False)[:2, :2].T)
        for a in sweep
    )
    radius = np.linalg.norm(points, axis=1).max()
    assert gap - radius * (1 - cos(radians(0.025))) > 0.00049
    boss_gap = -bore(back)[:, 2].max() - radius
    assert 0.00124 < boss_gap < 0.00126
    # Only translation parallel to the two flats is permitted. The
    # endpoints of the stroke bound the entire slide in this convex bore.
    slot = bore(collar)
    for offset in (0, withdraw[:2]):
        assert 0.00029 < margin(slot, points - offset) < 0.00031

    samples = json.loads(subprocess.check_output(["node", POSES, "--minute"]))
    phases = set()
    for family in ("frames", "controls", "clutch"):
        for point in samples[family].values():
            a = point["rotation"]
            phase = a["heart"] - a["runner"]
            assert abs(phase) <= radians(2.25) and a["heart"] == a["finger"]
            phases.add(round(phase, 10))
            local = rotation(-a["heart"], False)[:2, :2] @ point["translation"]["finger"]
            assert -0.019001 <= local @ direction <= 1e-7
            assert abs(local @ [-direction[1], direction[0]]) < 1e-7
    assert len(phases) > 50
    for angle in phases:
        stem.setRotation(rotation(angle, False))
        assert distance(stem, rim) > 0.00049 and distance(stem, plate) > 0.00124
    print("rim phases, web and backing margins", len(phases), gap, boss_gap)

    gaps = []
    for a in np.linspace(0, tau, 181):
        rotate = rotation(a, False)
        stem.setRotation(rotate)
        ring.setRotation(rotate)
        ring.setTranslation(rotate @ withdraw)
        gaps.append([distance(ring, part) for part in (spring, plate, stem)])
    print("spring, backing, staff at full withdrawal", np.min(gaps, axis=0))
    np.testing.assert_allclose(gaps, np.tile([0.003, 0.003, 0.0003], (181, 1)), atol=2e-6)
    for delta, obstacle in (
        ([0, 0, 0.004], plate),
        ([0, 0, -0.004], spring),
        (np.r_[0.03 * direction, 0], stem),
    ):
        ring.setTranslation(np.array(delta, float))
        assert distance(ring, obstacle) <= 0, delta
    # Reject a circular free-running bore even if every clearance passes.
    for sign in (-1, 1):
        stem.setRotation(rotation(radians(sign * 2.5), False))
        assert distance(stem, rim) <= 0, "rim bypassed staff"
        stem.setRotation(rotation(radians(sign * 0.15), False))
        for amount in (0, 1):
            ring.setTranslation(amount * withdraw)
            assert distance(ring, stem) <= 0, "pickup spun past drive flat"


def reset_faces(wheel, center):
    # A closest point can be a vertex or a perpendicular projection on
    # an edge. Offset each side by the circular nose and its guard. The
    # farthest point on each parallel segment is one of its endpoints.
    # Use the actual wall edges, excluding the inner bore and cap diagonals.
    radius, tip = nose_circle()
    reach = np.linalg.norm(tip)
    guard = radius + 0.0003
    closest = np.linalg.norm(center) - reach  # withdrawal only increases this
    tri = wheel.triangles
    wall = tri[np.ptp(tri[:, :, 2], axis=1) > 0]
    assert len(wall) and np.all(np.ptp(wall[:, :, 2], axis=1) > 0.1799)
    lower = wall[:, :, 2] == wheel.bounds[0, 2]
    row = lower.sum(axis=1) == 2
    edges = wall[row][lower[row]].reshape(-1, 2, 3)[:, :, :2] - center[:2]
    edges = edges[np.linalg.norm(edges, axis=2).min(axis=1) > 1]
    a, b = edges.transpose(1, 0, 2)
    dx, dy = (b - a).T
    n = np.column_stack((dy, -dx)) / np.linalg.norm(b - a, axis=1)[:, None]
    n *= np.where((n * a).sum(axis=1) < 0, -1, 1)[:, None]
    radial = np.linalg.norm(edges, axis=2)
    tip = radial > radial.max() - 1e-6
    chord = tip.all(axis=1)
    assert len(a) == 320 and chord.sum() == 20 and tip.sum() == 80
    # Exclude every lower vertex even with a full disk. For each edge
    # use the more generous of its two normals (larger radial distance).
    corner = radial[~tip].max() + guard
    flank = np.linalg.norm(edges + guard * n[:, None, :], axis=2)[~chord].max()
    print("closest nose centre, lower corners and flank limits", closest, corner, flank)
    assert closest - max(corner, flank) > 0.0058
    assert radial.max() + guard > closest


def engagement(scene):
    (bar,) = solids(scene, "finger", "chrome")
    (wheel,) = solids(scene, "transfer", "brass")
    center = np.r_[axis(scene, "transfer"), 0]
    reset_faces(wheel, center)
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
    # Once free, the tooth must clear the fixed finger throughout the
    # remaining step. It can pass its point of maximum separation.
    assert len(data["held"]) > 50
    gaps = []
    loaded = 0
    for path in data["held"]:
        angles = np.array(path)
        assert np.ptp(angles[:, 0]) < 1e-10 and not angles[:, 4:].any()
        assert np.all(np.diff(angles[:, 2]) >= -1e-10)
        assert abs(angles[-1, 2] - tau / 30) < 1e-10
        clear = list(map(gap, path))
        assert min(clear) > 0
        if clear[0] < 0.0006:
            # When still on the loaded flank, the transfer must move away.
            assert min(clear[1:]) > clear[0]
            loaded += 1
        gaps.extend(clear)
    assert loaded > 0
    print("Hacked runner poses, loaded starts, min/max gap",
          len(gaps), loaded, min(gaps), max(gaps))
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
    assert 0.01897 < reset_stroke(data) < 0.01901
    # The nominal 0.055 includes the bar bevel. Check the actual
    # tessellated contour at the same guard limits as forward drive.
    for key in ("reset", "dense"):
        margins = []
        for point in data[key]:
            clearance = gap(point)
            assert clearance > 0
            if hypot(*point[-2:]) > 0:
                margins.append(clearance)
        print(key, "withdrawals and gap range", len(margins), min(margins), max(margins))
        assert min(margins) > 0.00025 and max(margins) < 0.0006
        assert np.max(abs(np.array(margins) - 0.0003)) < 0.000003


if __name__ == "__main__":
    model = trimesh.load_scene(
        sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False
    )
    support(model)
    engagement(model)
