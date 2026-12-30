"""Conditional axial and pivot-moment balance upstream of the lifted stop.

Run from the checkout root. Rockers have ideal fixed axes. The slider
has an ideal axial guide and an externally driven angle. No thrust from
gears, pivot friction, elastic force or applied detent torque is assumed.
The test does not solve the bearing reactions or predict self-locking.
"""

import json
import subprocess
from itertools import product

import fcl
import numpy as np
from assembly import shape
from keyless_contact import pieces
from stop_drive import turn
from stop_lifted import Lifted
from stop_support import contacts, inputs
from yoke_leaf import leaf_shapes


def normal(bodies, name, target, increment):
    # Sample the normal from the free side of the actual seated pair.
    body = bodies[name]
    translation = name == "setting"
    before = body.getTranslation() if translation else body.getRotation()
    try:
        if translation:
            body.setTranslation(before + [increment, 0, 0])
        else:
            body.setRotation(turn(increment) @ before)
        d, r, n = contacts(bodies, [(name, target)], np.zeros(3))
        assert 0 < d[0] < 5e-7
        return r[0], n[0]
    finally:
        if translation:
            body.setTranslation(before)
        else:
            body.setRotation(before)


def arm(x, f, origin):
    return np.cross(x - origin, f)[2]


def springs(scene, case, lever, yoke):
    """Check actual gaps at these solved selector angles."""
    code = """
    import {settingPivot,keyless,settingSpringAngle,yokeReturnAngle} from './src/features/moonwatch/mechanism.ts';
    const [lever,yoke]=JSON.parse(process.argv[1]);
    const lift=-Math.sin(lever)*settingPivot[1]/keyless.stemTravel;
    console.log(JSON.stringify([settingSpringAngle(lift),yokeReturnAngle(yoke)]));
    """
    a, beta = json.loads(
        subprocess.check_output(
            ["node", "--input-type=module", "-e", code, json.dumps([lever, yoke])]
        )
    )
    # keyless_contact checks that the end of this wire transforms rigidly.
    (spring,) = [m for m in pieces(scene, "yokeSpring") if m.bounds[1, 1] < 3]
    (upper,) = [m for m in pieces(scene, "settingLever") if m.bounds[0, 1] > 4]
    (finger,) = [m for m in pieces(scene, "settingBridge") if 4 < m.extents[0] < 8]
    body = {"follower": case.bodies["follower"]}
    for k, m, g, ang in [
        ("spring", spring, "yokeSpring", beta),
        ("finger", finger, "settingBridge", a),
        ("upper", upper, "settingLever", lever),
    ]:
        axis = scene.graph[g][0][:3, 3]
        xyz = m.vertices - axis
        if k == "finger":
            xyz = leaf_shapes(
                m, axis, [{"rotation": {"settingLever": lever}}], driver="settingLever"
            )[lever]
        body[k] = fcl.CollisionObject(
            shape(xyz, m.faces), fcl.Transform(turn(ang), axis)
        )
    d, v, n = contacts(body, [("follower", "spring"), ("upper", "finger")], np.zeros(3))
    assert min(d) > 0
    y, l = (scene.graph[g][0][:3, 3] for g in ("yoke", "settingLever"))
    print("Gaps at yoke return and detent", d)
    print("Moment arms along nearest normals", arm(v[0], n[0], y), arm(v[1], n[1], l))
    return -arm(v[0], n[0], y)


def check():
    scene, models, centers, poses = inputs()
    y, l = centers["yoke"], centers["settingLever"]
    points = []
    extra = []
    for i, p in enumerate(poses):
        case = Lifted(models, centers, p)
        _, r, n = case.seat()
        b = case.bodies
        angles = []
        for k in ("stud", "toe"):
            rot = b[k].getRotation()
            angles.append(np.arctan2(rot[1, 0], rot[0, 0]))
        if i == 0:
            initial = angles
            ret = springs(scene, case, *angles)
            assert ret > 0
        np.testing.assert_allclose(angles, initial, rtol=0, atol=1e-10)

        stud, ns = normal(b, "stud", "inner", -1e-7)
        follower, nf = normal(b, "follower", "flank", 1e-7)
        toe, nt = normal(b, "setting", "toe", 2e-7)
        # nt is into the pinion. The reaction on the toe is opposite.
        np.testing.assert_allclose([ns, nt], [[-1, 0, 0], [1, 0, 0]], rtol=0, atol=1e-6)
        t = np.cross([0, 0, 1], nf)
        t /= np.linalg.norm(t)
        assert abs(nf[2]) < 1e-6
        # Torque arms about the yoke and setting-lever pivots.
        A, B = arm(follower, nf, y), arm(follower, t, y)
        C, D = arm(follower, -nf, l), arm(follower, t, l)
        E, S = arm(toe, nt, y), -arm(stud, ns, l)
        assert min(A, C, D, E, S) > 0
        # Reaction nf+k*t on the yoke. With unit clockwise lever speed
        # the follower must rotate C/A to preserve normal contact.
        lock = C / D
        speed = D + B * C / A
        assert speed > 0 and A + lock * B > 0
        assert abs(arm(follower, -nf - lock * t, l)) < 1e-10
        # A pulling slip therefore gives negative k. Positive k can
        # resist backdrive at rest, cancelling the lever moment at C/D.
        v = np.cross([1, 0, 0], r[2] + case.center - case.slider)
        tangent = v - n[2] * (v @ n[2])
        tangent /= np.linalg.norm(tangent)
        for drag in (-0.40, 0.35):
            force = n[2] + drag * tangent
            T = force[0] / nt[0]
            F = T * E / A
            P = F * C / S
            assert min(T, F, P) > 0
            assert abs(T * nt[0] - force[0]) < 1e-10
            assert abs(A * F - E * T) < 1e-10
            assert abs(C * F - S * P) < 1e-10
            points.append(
                [T, F, -P * ns[0], ret * C / (S * A), lock, A + B * lock, speed]
            )
            # Sensitivity at the same points on flat axial faces. The
            # Z moments depend only on in-plane components. Bound both
            # tangent Y components independently in [-.5,.5].
            for ty, sy in product([-0.5, 0.5], repeat=2):
                e = arm(toe, [1, ty, 0], y)
                s = -arm(stud, [-1, sy, 0], l)
                assert min(e, s) > 0
                extra.append(force[0] * e * C / (s * A))
    assert len(points) == 32
    print("Toe, follower, external tension, added tension per unit return load,")
    print("static threshold, locked yoke arm, follower slip per clockwise radian")
    print("Minimum", np.min(points, axis=0))
    print("Maximum", np.max(points, axis=0))
    print(
        "Tension range with extra toe and stud tangential reactions",
        min(extra),
        max(extra),
    )


if __name__ == "__main__":
    check()
