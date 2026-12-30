"""Runner displacement with fixed seats and one loose-stack counterexample.

Run at the repository root. Test the listed interfaces only.
"""

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from gears import rotation
from pickup_chain import read
from recorder_faces import section, staff_at
from shapely.geometry import Point

PROGRAM = """
import {initialClock,push,advance,pose,resetTime} from "./src/features/moonwatch/mechanism.ts";
const c=initialClock(36),stop=16*60000+355*1000/6;
push(c,"toggle",0);push(c,"toggle",stop);push(c,"reset",stop+350);
advance(c,stop+350+1000*resetTime(617/2000));
const {rotation,translation:{finger}}=pose(c);
console.log(JSON.stringify([rotation,finger]));
"""


def allowance(scene, group, z):
    bores = []
    for m in solids(scene, group):
        a, b = m.bounds
        if a[2] < z < b[2] and np.all((a[:2] < 0) & (b[:2] > 0)):
            _, holes = section(m, [0, 0], z)
            bores.extend(
                max(np.hypot(*h.exterior.xy)) for h in holes if h.contains(Point(0, 0))
            )
    shaft, _ = section(staff_at(scene, "runner", z), [0, 0], z)
    xy = np.asarray(shaft.exterior.coords)
    radii = np.linalg.norm(xy, axis=1)
    R, r = min(bores) + 1e-6, radii.max() - 1e-6
    v = xy[radii >= r]
    angles = np.sort(np.arctan2(v[:, 1], v[:, 0]))
    d = np.diff(angles, append=angles[0] + 2 * np.pi).max() / 2
    # A vertex lies within d of the offset direction. That vertex must
    # fit in the circumscribing disk even at the most favorable clocking.
    gap = np.sqrt(R**2 - (r * np.sin(d)) ** 2) - r * np.cos(d)
    print(
        group, z, "shaft, bore, half angle (deg), allowance", r, R, np.degrees(d), gap
    )
    return gap


def check(scene):
    bottom = allowance(scene, "center", -3.0)
    low = allowance(scene, "center", 1.27)
    high = allowance(scene, "works", 3.84)
    allowance(scene, "minute", -5.66)
    allowance(scene, "sweep", -5.75)
    # Undo an oblique slice by contracting parallel to lean. This leaves
    # the bore within the same disk. The projected separation of the two
    # axis offsets in this plane is dz * sin(lean). Restore the maximal
    # secant factor at each end and interpolate along the straight staff.
    sine = (bottom + high) / (3.84 + 3.0)
    (collar,) = solids(scene, "finger", "silver")
    limit = np.interp(collar.bounds[:, 2], [1.27, 3.84], [low, high]) / np.sqrt(
        1 - sine**2
    )
    print("Fixed center, collar offset limits", limit)
    assert limit.max() < 0.01810

    poses, xy = read(PROGRAM)
    delta = np.r_[xy, 0.0]
    stroke = np.linalg.norm(delta)
    assert 0.01898 < stroke < 0.019 and abs(poses["runner"] + np.radians(5)) < 1e-8
    pivot = np.r_[0.0, 0.0, collar.bounds[:, 2].mean()]
    direction = -delta / stroke
    transverse = np.array([-direction[1], direction[0], 0])
    tilt = trimesh.transformations.rotation_matrix(0.00085, transverse)[:3, :3]
    pairs = "staff/works staff/center staff/minute sweep/minute center/plate center/centerBridge center/third center/barrel cannon/plate cannon/hourWheel cannon/motion minute/hour".split()
    groups = {g for pair in pairs for g in pair.split("/")}
    objects = {}
    for g in groups:
        name = "runner" if g == "staff" else g
        pieces = solids(scene, name, contact="runnerStaff" if g == "staff" else None)
        mesh = trimesh.util.concatenate(list(pieces))
        center = np.r_[axis(scene, name), 0.0]
        R = rotation(poses.get(name, 0), False)
        mesh.vertices = (mesh.vertices - center) @ R.T + center
        objects[g] = body(mesh)
    print("Local pairs", *pairs)

    def probe(offset, side=0):
        for group in ("center", "cannon", "minute", "staff", "sweep"):
            obj = objects[group]
            obj.setRotation(tilt)
            slide = (
                delta
                if group in ("staff", "sweep")
                else side * transverse - offset * direction
            )
            obj.setTranslation(pivot - tilt @ pivot + slide)
        gaps = [
            distance(objects[a], objects[b])
            for a, b in (pair.split("/") for pair in pairs)
        ]
        print("Stack offset and gaps", offset, side, np.round(gaps, 7))
        return gaps

    assert probe(0)[pairs.index("staff/center")] <= 0
    assert probe(0.0014)[pairs.index("center/barrel")] <= 0
    assert min(probe(0.0014, -0.0011)) > 0.0002


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
