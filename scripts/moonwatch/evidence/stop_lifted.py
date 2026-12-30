"""Alternative rigid, loaded seconds-stop seats. Run from repo root.

The end of the arm can bear on the deck while the journal clears its
blind floor. These local static tests do not predict selection of that
branch or change playback.
"""

import numpy as np
from scipy.spatial.transform import Rotation
from stop_support import (
    contacts,
    gap,
    inputs,
    loaded_bodies,
    project,
    separation,
    torque,
    withdraw,
)

CONTACTS = [
    ("journal", "upper"),
    ("journal", "lower"),
    ("horn", "winding"),
    ("tip", "balance"),
    ("tip", "plate"),
]


class Lifted:
    """One pulled pose with actual backlash taken up at the stem and yoke."""

    def __init__(self, models, centers, pose):
        self.pose = pose
        self.pivot = centers["balanceStop"]
        self.center = self.pivot + [0, 0, -1.03]
        self.axis = centers["balance"]
        self.angle = pose["rotation"]["balanceStop"]
        self.bodies = loaded_bodies(models, centers, pose)
        self.slider = self.bodies["winding"].getTranslation()

    def rot(self, q):
        lean = Rotation.from_rotvec([q[3], q[4], 0])
        return lean * Rotation.from_rotvec([0, 0, self.angle + q[5]])

    def place(self, q):
        r = self.rot(q).as_matrix()
        shift = self.center + q[:3] - r @ (self.center - self.pivot)
        for name in ("horn", "tip", "journal", "balanceStop"):
            self.bodies[name].setRotation(r)
            self.bodies[name].setTranslation(shift)

    def seat(self):
        # A search seed with opposite bearing walls and all pairs clear.
        # Fix the azimuth, solve radius, lift and all three angles.
        az = np.degrees(np.arctan2(-0.0036, 0.006))
        seed = [np.hypot(0.006, 0.0036), 0.09, 0.0089, 0.0126, -0.0029]
        return project(
            self.bodies,
            CONTACTS,
            self.pivot,
            self.center,
            self.angle,
            az,
            deep=True,
            seed=seed,
        )


def lifted_cases():
    _, models, centers, poses = inputs()
    for pose in poses:
        yield Lifted(models, centers, pose)


def trial(case):
    q, r, n = case.seat()
    bodies = case.bodies
    stop = bodies["balanceStop"]
    for name in ("plate", "bridge", "slider", "balance", "setting", "floor"):
        assert gap(stop, bodies[name]) > 0, name
    # Opposed walls and deck support. Do not silently return to the
    # same-side branch with the post on the floor of the hole.
    bed = gap(bodies["journal"], bodies["bed"])
    assert bed > 0 and q[2] > 0 and n[0] @ n[1] < 0 and n[4, 2] > 0.99
    assert abs((r[4] + case.center)[2] + 1) < 1e-6
    velocity = np.cross([1, 0, 0], r[2] + case.center - case.slider)
    slip = velocity - n[2] * (n[2] @ velocity)
    slip /= np.linalg.norm(slip)
    assert slip[2] > 0.99

    # Try signed drag at both ends of an interval. For each torque
    # sign, rescale the witnesses to unit horn load and interpolate.
    # The other cones are convex, giving all intermediate drag ratios.
    witnesses = [
        torque(r, n, case.axis - case.center, 0.45, drag=drag * slip, strict=True)
        for drag in (-0.40, 0.35)
    ]
    # Independent separating twists, allowing full circular cones at
    # the stationary contacts. A lower cap can remove a hold. So can
    # increasing the imposed drag, even at a higher stationary cap.
    weak = separation(r, n, 0.40, drag=-0.30 * slip)
    high = separation(r, n, 0.50, drag=0.40 * slip)
    keep = [0, 1, 3, 4]
    released = separation(r[keep], n[keep], 0.50)
    bank = withdraw(bodies, case.slider)

    # Freeze the stop at full lean. Find the normal on the opposite
    # horn face just short of the bank reached on the return stroke.
    setting = bodies["setting"]
    setting.setTranslation(case.slider + [-bank + 2e-7, 0, 0])
    try:
        d, back, normal = contacts(bodies, [("horn", "setting")], case.center)
        assert d[0] < 3e-7
    finally:
        setting.setTranslation(case.slider)

    # The sign of one applied moment is not a dynamic trajectory.
    # Project each shoulder's normal moment on the solved lean axis,
    # taking the upper journal, lower journal and bend as origins.
    lean = np.linalg.norm(q[3:5])
    direction = np.r_[q[3:5] / lean, 0]
    origins = r[[0, 1, 4]]
    incoming = np.cross(r[2] - origins, n[2]) @ direction
    outgoing = np.cross(back[0] - origins, normal[0]) @ direction
    assert min(incoming) > 0 > max(outgoing)
    assert np.cross(r[2], n[2])[2] > 0 > np.cross(back[0], normal[0])[2]
    return np.r_[
        q[2],
        bed,
        np.degrees(lean),
        np.degrees(q[5]),
        bank,
        *witnesses,
        weak,
        high,
        released,
        incoming,
        outgoing,
    ]


def check():
    rows = np.array([trial(c) for c in lifted_cases()])
    assert rows.shape == (16, 18)
    for name, section in [
        ("Lift, bed gap, lean (deg), yaw correction (deg), return travel", slice(0, 5)),
        ("Rim torque witnesses at drag -0.40, +0.35", slice(5, 9)),
        ("Separation margins at low cap, high drag, withdrawn shoulder", slice(9, 12)),
        (
            "Normal lean moments about upper, lower and deck on pull, return",
            slice(12, 18),
        ),
    ]:
        print(name)
        print("minimum", rows[:, section].min(axis=0))
        print("maximum", rows[:, section].max(axis=0))


if __name__ == "__main__":
    check()
