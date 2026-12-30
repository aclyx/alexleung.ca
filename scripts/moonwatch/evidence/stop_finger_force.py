"""Passive setting finger with no imposed preload. Run in the repo root.

Use the clamped cantilever mode already in flexSettingFinger. Solve only
its rigid lip against the moving stud, with the current stud position
and variable transverse displacement. At every station test this reduction
against the actual full deformation for the prescribed stroke.
"""

import json
import subprocess

import fcl
import numpy as np
from assembly import shape
from keyless_contact import gap, pieces
from scipy.optimize import brentq
from stop_detent import angle
from stop_drive import turn
from stop_lifted import Lifted
from stop_support import contacts, inputs
from yoke_leaf import leaf_shapes


def check():
    scene, models, centers, poses = inputs()
    loaded = Lifted(models, centers, poses[0])
    end = angle(loaded.bodies["stud"])
    # The whole loop of the viewer incl. user reversals uses the same
    # angle function. Include the actual lever position at stem seating.
    path = np.linspace(0, end, 129)
    code = """
    import {settingPivot, settingJumper, settingBeam, keyless, settingSpringAngle} from './src/features/moonwatch/mechanism.ts';
    const bends=JSON.parse(process.argv[1]).map(a=>settingSpringAngle(-Math.sin(a)*settingPivot[1]/keyless.stemTravel))
    console.log(JSON.stringify({beam:settingBeam, pin:settingJumper.pin, bends}));
    """
    info = json.loads(
        subprocess.check_output(
            ["node", "--input-type=module", "-e", code, json.dumps(path.tolist())]
        )
    )
    beam = info["beam"]
    pin = info["pin"]
    station = np.array([beam["dx"], beam["dy"]])
    length = beam["end"] - beam["clamp"]
    L = centers["settingLever"]
    B = scene.graph["settingBridge"][0][:3, 3]
    (stud,) = [m for m in pieces(scene, "settingLever") if m.bounds[0, 1] > 4]
    (finger,) = [m for m in pieces(scene, "settingBridge") if 4 < m.extents[0] < 8]
    np.testing.assert_allclose(stud.bounds.mean(axis=0)[:2] - L[:2], pin, atol=1e-7)
    upper = fcl.CollisionObject(shape(stud.vertices - L, stud.faces))
    upper.setTranslation(L)
    lip = shape(finger.vertices - B, finger.faces)
    shapes = leaf_shapes(
        finger,
        B,
        [{"rotation": {"settingLever": a}} for a in path],
        driver="settingLever",
    )

    def profile(theta, bend):
        # Rigid lip transforms about the current stud with the
        # cantilever slope. Map the stud back to the unbent profile.
        c = L[:2] + turn(theta)[:2, :2] @ pin
        x = turn(-bend)[:2, :2] @ (c - B[:2])
        u = station @ x
        reach = u - beam["clamp"]
        slope = (
            bend
            * u
            * (reach - length / 2)
            / (reach**2 - length * reach + length**2 / 3)
        )
        R = turn(slope)
        return fcl.CollisionObject(lip, fcl.Transform(R, np.r_[c - R[:2, :2] @ x, 0]))

    def distance(theta, bend):
        upper.setRotation(turn(theta))
        return gap(upper, profile(theta, bend))

    def onset(a):
        return distance(a, 0) - 2e-7

    entry = brentq(onset, -0.05, 0)
    leave = brentq(onset, end, -0.25)
    print("Entry and exit for the free profile", entry, leave, "pulled angle", end)
    print(
        "Initial unbent gap on release, return to contact",
        distance(end, 0),
        leave - end,
    )
    assert leave - end > 0.029
    errors = []
    samples = []
    for a, bend in zip(path, info["bends"], strict=True):
        whole = fcl.CollisionObject(
            shape(shapes[a], finger.faces), fcl.Transform(turn(bend), B)
        )
        prescribed = distance(a, bend)
        errors.append(abs(gap(upper, whole) - prescribed))
        assert prescribed > 0
        if onset(a) > 0:
            assert not leave < a < entry
            continue
        assert leave < a < entry

        # The smaller bend seats the real contact without placing
        # the upper finger under any initial load.
        def residual(x, a=a):
            return distance(a, x) - 2e-7

        seated = brentq(residual, bend, 0, xtol=5e-14)
        assert bend < seated < 0
        target = profile(a, seated)
        d, r, n = contacts({"pin": upper, "lip": target}, [("pin", "lip")], L)
        assert abs(d[0] - 2e-7) < 1e-10
        u = (
            station
            @ (target.getRotation().T @ (r[0] + L - target.getTranslation()))[:2]
        )
        assert u > beam["end"] + 0.5
        moment = np.cross(r, n)[0, 2]
        # Decreasing the bend angle separates this contact. A
        # restoring torque toward zero calls for positive pressure.
        assert residual(seated - 1e-6) > 0 > residual(seated + 1e-6)
        samples.append([a, bend, seated, moment, u])
    assert max(errors) < 1e-6
    vals = np.array(samples)
    print("Maximum error against prescribed full mesh", max(errors))
    print(
        "Active samples, prescribed and seated peak bends",
        len(vals),
        min(vals[:, 1]),
        min(vals[:, 2]),
    )
    print(
        "Active normal moment arm range, min station",
        min(vals[:, 3]),
        max(vals[:, 3]),
        min(vals[:, 4]),
    )
    assert min(vals[:, 3]) < 0 < max(vals[:, 3])
    assert vals[0, 3] > 0 > vals[-1, 3]
    switches = np.flatnonzero(np.diff(np.sign(vals[:, 3])))
    print(
        "Sign-change brackets at loaded stations",
        vals[switches, 0],
        vals[switches + 1, 0],
    )


if __name__ == "__main__":
    check()
