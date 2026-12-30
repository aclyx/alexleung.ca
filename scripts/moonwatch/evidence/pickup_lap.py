"""Can a loaded pickup finish a step if the hand may move off its marks?

Run at the repository root with the assembly environment and SciPy. Solve
one counter pitch in the raw GLB without using the animation's minute
positions. The witness grants radial restraint and a change of driver at
the jumper crest. Neither the choice of gap nor the collar return follows
from static equilibrium alone.
"""

from math import tau

import fcl
import numpy as np
import trimesh
from chrono_bridge import MODEL, body, distance, solids
from chrono_states import Surface
from gears import rotation
from pickup_chain import seat
from pickup_crest import collar_bounds, exclude, register
from pickup_drive import drive_faces, friction_limit, wrench
from pickup_seat import bore, slide_axis
from scipy.optimize import brentq


def load_at(a, b):
    """Point and unit reaction on a, followed by the point on b."""
    request = fcl.DistanceRequest(enable_nearest_points=True)
    result = fcl.DistanceResult()
    gap = fcl.distance(a, b, request, result)
    assert 0 < gap <= 1.01e-7
    x, y = result.nearest_points
    normal = (x - y)[:2] / gap
    assert abs(np.linalg.norm(normal) - 1) < 1e-4
    return x[:2], normal, y[:2]


def static_limit(faces, load):
    # The loaded corners are (x,y) and (-x,-y) with normals (0,±1).
    # In this frame the necessary reactions are outward R, tangential
    # S and moment M. For respective shear forces u,v and normal loads
    # A,B: u+v=R, A-B=S, x(A+B)-y(u-v)=M. At any coefficient mu < x/y
    # the two constraints u<=mu*A and v<=mu*B bound u-v from above and
    # below. They first overlap at u=mu*A and v=mu*B. Substitution gives
    # y*S*mu^2 + M*mu - x*R=0. Check both reactions are compressive.
    points, normals = faces
    i = np.argmax(normals[:, 1])
    x, y = points[i]
    np.testing.assert_allclose(points.sum(0), 0, atol=1e-12)
    np.testing.assert_allclose(normals[[i, 1 - i]], [[0, 1], [0, -1]], atol=1e-12)
    r, s, m = -load
    assert min(r, s, m, x, y) > 0
    mu = 2 * x * r / (m + np.sqrt(m * m + 4 * x * y * r * s))
    assert 0 < mu < x / y
    a, b = (r / mu + s) / 2, (r / mu - s) / 2
    assert a > b > 0
    supported = a * wrench(points[i], (mu, 1)) + b * wrench(points[1 - i], (mu, -1))
    np.testing.assert_allclose(supported, -load, atol=1e-10)
    return mu


def extension(scene, collar, along, lag):
    # In the collar frame the loaded staff leads by lag. Translate the
    # collar until a vertex meets the rounded end. The two parallel
    # flats still carry torque, but the end can only push INWARD.
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    points = staff.vertices[:, :2] @ rotation(lag, False)[:2, :2].T
    planes = bore(collar)
    normal = planes[:, :2] @ along
    slack = points @ planes[:, :2].T + planes[:, 2]
    ends = normal < -1e-6
    stop = np.min(slack[:, ends] / normal[ends])
    assert 0.02498 < stop < 0.025
    assert np.max(slack - stop * normal) < 1e-10
    assert np.max(slack - (stop + 1e-5) * normal) > 1e-6
    return stop


def trial(scene, samples, extended, *, observe=None):
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    along = slide_axis(collar, bar)
    frame = np.column_stack((along, [-along[1], along[0]]))
    faces = drive_faces(scene, frame)
    play, lag, *_ = collar_bounds(scene, bar)
    slide = extension(scene, collar, along, lag) if extended else 0
    print("Loaded slide (mm)", slide)
    bar.apply_translation(np.r_[along * slide, 0])
    nose = body(bar)
    transfer = Surface(scene, "transfer", "brass", 20)
    counter = Surface(scene, "counter", "gold", 30)
    arms = []

    def seated(fraction, sign):
        # Positive progress for both wheels. Transfer turns clockwise.
        p = {
            "rotation": {
                "counter": fraction * counter.pitch,
                "transfer": -fraction * transfer.pitch,
            },
            "translation": {},
        }
        counter.place(p)
        bias = seat(counter, transfer, p, sign)
        # Back off forty nanoradians for a stable nearest-point normal.
        transfer.place(p, bias - sign * 4e-8)
        a, normal, b = load_at(counter.mesh, transfer.mesh)
        transfer.place(p, bias)
        # With transfer driving, counter receives positive torque and
        # transfer sees a positive resisting reaction. Both reverse on
        # the return flank when the counter drives the transfer.
        arms.append(
            [
                -sign * wrench(a - counter.center[:2], normal)[2],
                -sign * wrench(b - transfer.center[:2], -normal)[2],
            ]
        )
        return fraction * transfer.pitch - bias

    def clearance(angle):
        nose.setRotation(rotation(angle, False))
        return distance(nose, transfer.mesh)

    # Start where a preceding spring-driven step would have left the
    # transfer with the jumper in a valley. Take up the opposite flank
    # at a stationary counter, then let the counter climb to half pitch.
    free = seated(0, 1)
    exclude(bar, transfer, -0.1, 351, 0.0006)
    loaded = seated(0, -1)
    takeup = np.linspace(free, loaded, 16, endpoint=False)
    for angle in takeup:
        transfer.mesh.setRotation(rotation(-angle, False))
        assert distance(counter.mesh, transfer.mesh) > 0
    angles = np.r_[
        takeup,
        [seated(f, -1) for f in np.linspace(0, 0.5, samples + 1)],
    ]
    assert np.min(np.diff(angles)) > 0
    sweep, loads = [], []
    root = np.radians(351)
    for advance in angles:
        transfer.mesh.setRotation(rotation(-advance, False))
        # Continue from the previous contact, not the outgoing corner.
        assert clearance(root) > 0
        hi = root
        while clearance(hi) > 0:
            hi += np.radians(0.05)
            assert hi < tau
        root = brentq(lambda a: clearance(a) - 1e-7, root, hi)
        assert clearance(root + 1e-5) <= 0
        clearance(root)
        a, normal, b = load_at(nose, transfer.mesh)
        local = rotation(root, False)[:2, :2] @ frame
        load = wrench(a @ local, normal @ local)
        arm = wrench(b - transfer.center[:2], -normal)[2]
        if observe is not None:
            # Both angles and the actual nose reaction about the staff.
            observe(root, advance, load)
        sweep.append(root + lag)
        mu = static_limit(faces, load)
        if not extended:
            assert abs(mu - friction_limit(faces, load)) < 1e-8
        loads.append([arm, load[2], -load[0], mu])
        if len(sweep) == 1:
            exclude(bar, transfer, 351, np.degrees(root - 1e-6), 0.0)
    assert np.min(np.diff(sweep)) > 0
    assert 0.31 < np.degrees(loaded - free) < 0.32
    print("Transfer backlash (deg)", np.degrees(loaded - free))
    print(
        "Sweep at first touch, counter lift and crest (deg)",
        np.degrees([sweep[0], sweep[16], sweep[-1]]),
    )
    print("Nose reaction, arms on transfer and bar, inward fraction, static limit")
    values = np.array(loads)
    print(values.min(0), values.max(0))
    assert np.max(values[:, :2]) < -0.60
    assert np.min(values[:, 2]) > 0.43
    if extended:
        assert np.max(values[:, 3]) < 0.08
    else:
        # The most radial reaction here requires more friction than
        # any of the seven centered playback poses in pickup_drive.py.
        assert 0.27 < np.max(values[:, 3]) < 0.28

    # Grant the spring forward torque just beyond its dead center.
    # Hold the finger absolutely still. Let the counter cross backlash
    # without transfer motion, then back-drive it on the opposite flank.
    start = angles[-1]
    previous = start
    waits = 0
    for f in np.linspace(0.5, 1, samples + 1):
        turn = seated(f, 1)
        if turn < start:
            waits += 1
            assert previous == start
            turn = start
            transfer.mesh.setRotation(rotation(-turn, False))
            assert distance(counter.mesh, transfer.mesh) > 0
        else:
            assert turn > previous
        assert clearance(root) > 0
        previous = turn
    print("Counter and transfer resisting arms (mm)", np.min(arms, axis=0))
    assert np.min(arms) > 1
    assert 0 < waits < samples / 10
    print("Samples before transfer reverses load", waits, "of", samples + 1)
    np.testing.assert_allclose(previous, free + transfer.pitch, atol=1e-6, rtol=0)
    # The whole departing arc must clear the following tooth. The dwell
    # above checks the rest of the sweep to the next incoming contact.
    exclude(bar, transfer, np.degrees(root), 360, 0.05 if extended else 0.07)
    return play, sweep[-1]


def check(scene):
    play, crest = trial(scene, 128, False)
    _, early = trial(scene, 128, True)
    leads, _, pitch, span = register(scene)
    # At one full drive revolution, choose the fine gap minimizing the
    # absolute hand error with the web loaded against both staff flats.
    offsets = (leads - play + pitch / 2) % pitch - pitch / 2
    print("Hand error at one drive lap (deg)", np.degrees(offsets))
    print("Sweep available past the crest (deg)", np.degrees(tau + offsets - crest))
    assert np.max(abs(np.degrees(offsets))) < 1.04
    assert np.count_nonzero(tau + offsets >= crest) == 7
    assert np.count_nonzero(tau + offsets >= early) == 9
    assert np.count_nonzero(abs(np.degrees(offsets)) <= 1) == 8
    # Permit any common clocking, arbitrary choice of gap per start and
    # up to one beat of hand lead, retaining the same centered collar.
    available = tau - crest + np.radians(1)
    print(
        "Uncovered arc with one beat of hand lead (deg)", np.degrees(span - available)
    )
    assert np.degrees(span - available) > 0.29

    # Try exactly one further fine gap at every start, maintaining
    # one registration throughout the lap. This also keeps the jump
    # smaller than a whole beat on the early side in the trial.
    single = leads + pitch - play
    print("One gap, hand error (deg)", np.degrees(single))
    print("One gap, sweep past extended crest (deg)", np.degrees(tau + single - early))
    assert np.count_nonzero(tau + leads - play >= early) == 1
    assert np.count_nonzero(tau + single >= crest) == 6
    assert np.count_nonzero(tau + single >= early) == 9
    assert np.degrees(tau + single.min() - early) > 0.33
    assert np.degrees(single.max()) < 0.79
    assert np.degrees(single.min()) < -1.21


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
