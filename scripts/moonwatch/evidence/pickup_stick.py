"""Can face friction drive a partly seated runner at the seven loaded beats?

Keep the display's fourth-wheel and counter angles, close the axial stack
and seat the three gear pairs. The forces below are local, quasi-static
trials during forward movement, with no in-service coefficient assumed.
"""

from itertools import pairwise

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import PROGRAM, read, seat
from pickup_crest import collar_bounds
from pickup_drive import wrench
from pickup_flanks import cross
from pickup_fork import axial_face
from pickup_lap import load_at
from pickup_sliding import Trial
from runner_load import Pressure
from scipy.optimize import brentq
from shapely.affinity import rotate


def counter_rates():
    # The prescribed index as a function of forward drive angle. Approach
    # each sample from below, particularly the last one at the crest.
    script = """
    import {minutePosition} from "./src/features/moonwatch/mechanism.ts";
    const result=[];
    const f=x=>minutePosition(x)*2*Math.PI/30;
    for(let i=353;i<=359;i++){
      const a=i*Math.PI/180;
      result.push([f(a), ...[1e-5,1e-6].map(h=>
        (3*f(a)-4*f(a-h)+f(a-2*h))/(2*h))]);
    }
    console.log(JSON.stringify(result));
    """
    a, coarse, rate = np.array(read(script)).T
    assert abs(coarse - rate).max() < 1e-5
    return a, rate


def ratio(a, b, p, offset, sign):
    # Infer the instantaneous angular ratio from equality of the normal
    # velocities at the two gear contacts. Back away only for the normal.
    b.place(p, offset - sign * 2e-8)
    x, n, y = load_at(a.mesh, b.mesh)
    ra = cross(x - a.mesh.getTranslation()[:2], n)
    rb = cross(y - b.mesh.getTranslation()[:2], n)
    b.place(p, offset)
    assert ra * rb < 0 and min(abs(ra), abs(rb)) > 1
    return ra / rb


def faces(scene, play):
    (ring,) = solids(scene, "finger", "silver")
    (back,) = solids(scene, "runner", "silver")
    (hub,) = solids(scene, "heart", "steel")
    (fork,) = solids(scene, "levers", "brushed", "runnerSpring")
    web = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    stack = [fork, ring, back, web, hub]
    gaps = [b.bounds[0, 2] - a.bounds[1, 2] for a, b in pairwise(stack)]
    np.testing.assert_allclose(gaps, [0.003, 0.003, 0, 0.003], atol=1e-7)
    top = axial_face(web, 1)
    boss = axial_face(hub, 0)
    radius = np.linalg.norm(shapely.get_coordinates(boss), axis=1).max()
    areas = [
        boss.intersection(rotate(top, a, (0, 0), use_radians=True)).area
        for a in [-play, 0, play]
    ]
    print("Gaps, boss radius, overlap at limits and neutral", gaps, radius, areas)
    assert min(areas) > 0.1048 and abs(radius - 0.36) < 1e-7
    return radius


def local_window(gap, angle, lead, s):
    # Follow the incoming contact, with all other gears seated. Return
    # the local range of web lead from first contact to the gap limit.
    lo, hi = angle + np.radians([-1.2, 0.4])
    assert gap(lo, s) > 0.0006 and gap(hi, s) <= 0

    def solve(eps):
        return brentq(lambda a: gap(a, s) - eps, lo, hi, xtol=1e-14)

    a, b = solve(0.0006), solve(1e-7)
    assert a < b and gap(b + 1e-6, s) <= 0
    return [lead - b, lead - a]


def trial(model, angle, slide, v, load, mu, back, radius):
    # Mid-height lateral reactions, co-rotating backing. Sole torque
    # path into the staff is the heart boss. Backing shear is separate.
    c, drag = model.field(angle, slide)
    w = 0.20 * drag(v)
    shear = -np.sign(v) * back
    center = c + model.h / 2 * (w[:2] - [shear, 0])
    assert np.linalg.norm(center) < model.support
    w += [shear, 0, -shear * center[1]]
    A = np.column_stack((model.reaction(mu * np.sign(v)), load))
    force = np.linalg.solve(A, -w)
    assert np.linalg.norm(A @ force + w) < 1e-8
    torque = -w[2] - load[2] * force[2]
    return [min(force[:2]), force[2], torque / radius]


def check(scene):
    drive = Surface(scene, "drive", "brass", 80)
    coupling = Surface(scene, "coupling", "gold", 60)
    rim = Surface(scene, "runner", "brass", 160)
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    (bar,) = solids(scene, "finger", "chrome")
    play, lag, *_ = collar_bounds(scene, bar)
    radius = faces(scene, play)
    model = Trial(scene)
    graded = Pressure(scene)
    # The closed path raises the collar .046 and web .043. The gear
    # flanks are vertical. Require the same loaded mesh when raised.
    assert coupling.z[1] - rim.z[0] > 0.043
    nose = body(bar.apply_translation([0, 0, 0.046]))

    def gap(a, s):
        R = rotation(a, False)
        nose.setRotation(R)
        nose.setTranslation(np.r_[R[:2, :2] @ model.frame[:, 0] * s, 0])
        return distance(nose, transfer.mesh)

    beats, rates = counter_rates()
    fixed, slides, forces, rest, unloaded = [], [], [], [], []
    for i, p in enumerate(read(PROGRAM)):
        w = p["rotation"]
        k = i % 7
        assert abs(w["counter"] - beats[k]) < 1e-8
        drive.place(p)
        counter.place(p)
        roll = seat(drive, coupling, p, 1)
        tc = seat(counter, transfer, p, -1)
        shift = seat(coupling, rim, p, -1, -roll * 2 * rim.pitch / coupling.pitch)
        rim.mesh.setTranslation(np.array([0.0, 0.0, 0.043]))
        assert 0 < distance(coupling.mesh, rim.mesh) < 1e-7
        wc = ratio(drive, coupling, p, roll, 1)
        wr = wc * ratio(coupling, rim, p, shift, -1)
        wt = rates[k] * ratio(counter, transfer, p, tc, -1)
        lead = w["runner"] + shift - lag
        fixed.append([local_window(gap, w["finger"], lead, s) for s in (0, model.end)])
        # Freeze one granted registration for each start. The staff
        # advances with the actual web, lagging the display by -shift.
        delta = w["runner"] - w["finger"]
        rest.append(delta)
        a = lead - delta
        s = brentq(lambda s, a=a: gap(a, s) - 1e-7, 0, model.end, xtol=1e-14)
        assert gap(a, s + 1e-6) <= 0
        gap(a, s)
        x, n, y = load_at(nose, transfer.mesh)
        local = rotation(a, False)[:2, :2] @ model.frame
        load = wrench(x @ local, n @ local)
        arm = cross(y - transfer.center[:2], -n)
        assert load[0] < 0 and load[2] < 0 and arm < 0
        # Normal velocities agree. v is d(slide)/d(finger angle).
        v = (-arm * wt / wr - load[2]) / load[0]
        slides.append([s, v])
        unloaded.append(
            [-0.20 * m.field(a, s)[1](0)[2] / radius for m in (model, graded)]
        )
        forces.append(
            [
                trial(m, a, s, v, load, mu, b, radius)
                for m in (model, graded)
                for b in (0, 0.02)
                for mu in (0.04, 0.10)
            ]
        )
    rest = np.array(rest).reshape(9, 7)
    assert np.ptp(rest, axis=1).max() < 1e-10 and abs(rest).max() < play
    windows = np.degrees(np.array(fixed).reshape(9, 7, 2, 2))
    assert np.max(abs(windows)) < np.degrees(play)
    centered, extended = windows.transpose(2, 0, 1, 3)
    drop = centered[:, 1, 0] - centered[:, -1, 1]
    rise = extended[:, -1, 0] - extended[:, 0, 1]
    print(
        "Web leads by slide, min/max contact (deg)",
        windows[:, :, :, 0].min((0, 1)),
        windows[:, :, :, 0].max((0, 1)),
    )
    print("Minimum centered fall and extended rise (deg)", min(drop), min(rise))
    assert min(drop) > 0.0367 and min(rise) > 0.3739
    print("Granted leads (deg)", np.degrees(rest[:, 0]))
    z = np.array(slides).reshape(9, 7, 2)
    print(
        "Slide and local derivative by beat, min/max",
        np.column_stack((z.min(0), z.max(0))),
    )
    print(
        "Unloaded uniform and graded, minimum hub coefficient",
        np.min(unloaded, axis=0),
        np.max(unloaded, axis=0),
    )
    assert np.min(unloaded) > 0.276
    print(
        "Pressure, backing, flat, compressive count, min/max reactions on flat, nose and minimum hub coefficient"
    )
    for j, row in enumerate(np.array(forces).transpose(1, 0, 2)):
        ok = row[:, 0] > 0
        ok &= row[:, 1] > 0
        print(
            j // 4,
            (j // 2 % 2) * 0.02,
            [0.04, 0.10][j % 2],
            ok.sum(),
            row[ok].min(0),
            row[ok].max(0),
        )
        if j % 2:
            assert row[1::7, 1].max() < 0
        else:
            print("Feasible starts by beat", ok.reshape(9, 7).sum(0))
            print("Beat 354 range", row[1::7].min(0), row[1::7].max(0))
            assert row[1::7, 2].min() > 5.8
            assert ok.sum() == (54 if j == 6 else 63)


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
