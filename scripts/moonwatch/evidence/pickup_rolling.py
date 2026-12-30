"""Bound the forward loaded flank continuously after full engagement.

Use the actual vertical walls of 022, 023 and 026. Angles are radians.
A fixed-journal, frictionless-tooth test, independent of the counter law.
"""

import numpy as np
import shapely
import trimesh
from chrono_bridge import MODEL, axis, solids
from pickup_capture import matrix, profile
from pickup_chain import PROGRAM, read
from pickup_flanks import cross
from pickup_lap import trial


class Wheel:
    def __init__(self, scene, name, color, teeth, center, phase, rate):
        self.points, self.r, self.z = profile(scene, name, color, teeth)
        self.center, self.angle, self.rate = center, phase, rate
        # Register every tooth to the first. This also covers either
        # of the runner's two fine gaps per coupling tooth.
        self.e = max(
            np.linalg.norm(
                self.points @ matrix(i * 2 * np.pi / teeth).T
                - np.roll(self.points, -26 * i, axis=0),
                axis=1,
            ).max()
            for i in range(teeth)
        )
        lengths = np.linalg.norm(np.roll(self.points, -1, axis=0) - self.points, axis=1)
        self.short, self.long = min(lengths), max(lengths)
        assert self.e < 5e-7 and self.short > 0.006

    def strip(self, t, phase, other):
        # Retain both endpoints even if only one enters the wider disk.
        # check_pair bounds the chords omitted here.
        V = self.center + self.points @ matrix(self.angle + self.rate * t + phase).T
        d = np.linalg.norm(V - other.center, axis=1)
        keep = d < other.r + 0.003
        near = keep | np.roll(keep, -1)
        return V, keep, near


def wrong(P, Q, p, q, dP, dQ, sign):
    # Edge of P against vertex of Q. Include the exact outward normal
    # only if both rays leaving that vertex can lie outside the edge.
    V, _, near = p
    W, keep, _ = q
    A = V[near]
    v = (np.roll(V, -1, axis=0) - V)[near]
    n = np.column_stack((v[:, 1], -v[:, 0])) / np.linalg.norm(v, axis=1)[:, None]
    a = np.sign(P.rate) * cross(A - P.center, n)
    b = np.sign(Q.rate) * cross(A - Q.center, n)
    # If P is the input, force -n must resist it and +n drive Q.
    # If Q is the input, both signs reverse.
    # Bound changes in both moments from angle and tooth repeat
    # error. Normalizing an edge magnifies its vector error by at
    # most twice the inverse length.
    reach = P.r + np.linalg.norm(Q.center - P.center)
    drift = P.e + P.r * dP + reach * (dP + 4 * P.e / P.short)
    assert drift < 0.01
    # The torque varies linearly along the segment. Include both ends.
    a1 = np.sign(P.rate) * cross(A + v - P.center, n)
    b1 = np.sign(Q.rate) * cross(A + v - Q.center, n)
    bad = np.minimum.reduce([sign * a, sign * b, sign * a1, sign * b1]) < 1
    A, v, n = A[bad], v[bad], n[bad]
    u = W[keep]
    diff = u[:, None] - A
    f = np.clip((diff * v).sum(axis=2) / (v * v).sum(axis=1), 0, 1)
    r2 = ((diff - f[:, :, None] * v) ** 2).sum(axis=2)
    left = (np.roll(W, -1, axis=0) - W)[keep]
    right = (np.roll(W, 1, axis=0) - W)[keep]
    err = 2 * Q.e + Q.long * (dP + dQ + 4 * P.e / P.short)
    valid = np.minimum(left @ n.T, right @ n.T) >= -err
    return np.sqrt(np.min(r2[valid], initial=np.inf))


def check_pair(A, B, interval):
    a, b = np.radians(interval)
    mid = (a + b) / 2
    n = 900
    step = np.radians(4.5) / n
    da = abs(A.rate) * step / 2
    db = abs(B.rate) * step / 2
    edge = A.e + B.e + A.r * da + B.r * db
    db += (b - a) / 2
    maxdist = A.e + B.e + A.r * da + B.r * db
    for P, Q in ((A, B), (B, A)):
        # Squared radius along a chord differs from the linear
        # interpolation of the endpoint squares by t(1-t) times
        # chord length squared. An omitted edge cannot touch.
        assert (Q.r + 0.003) ** 2 - P.long**2 / 4 > (Q.r + 0.002) ** 2
        assert np.linalg.norm(P.center - Q.center) > Q.r + 0.9 * P.r
    assert maxdist < 0.001

    def local(strip):
        V, _, near = strip
        seg = np.stack((V[near], np.roll(V, -1, axis=0)[near]), axis=1)
        return shapely.multilinestrings(seg)

    rows = []
    for t in (np.arange(n) + 0.5) * step:
        p = A.strip(t, 0, B)
        q = B.strip(t, mid, A)
        margins = [wrong(A, B, p, q, da, db, 1), wrong(B, A, q, p, db, da, -1)]
        first = shapely.Polygon(p[0])
        outer = B.strip(t, a if B.rate > 0 else b, A)
        inner = B.strip(t, b if B.rate > 0 else a, A)
        on = shapely.Polygon(outer[0])
        # Test both directions for a vertex sufficiently far inside.
        depth = 0
        for (V, keep, _), shape in ((p, on), (outer, first)):
            points = V[keep]
            inside = points[shapely.contains_xy(shape, *points.T)]
            if len(inside):
                depth = max(
                    depth,
                    shapely.distance(shape.boundary, shapely.points(inside)).max(),
                )
        # Start disjoint. The remaining positive boundary separation
        # prevents the first intersection over this whole pitch and
        # under any interpolation to a repeated set of teeth.
        if not rows:
            assert shapely.disjoint(first, shapely.Polygon(inner[0]))
        clear = min(0.002, shapely.distance(local(p), local(inner)))
        rows.append([*margins, depth, clear])
    margins = np.min(rows, axis=0) - [maxdist, maxdist, edge, edge]
    print(
        "Offset (degrees), separation of rejected contacts, overlap and clearance (mm)",
        interval,
        margins,
    )
    assert min(margins[:2]) > 0.0008 and min(margins[2:]) > 0.0002


def check(scene):
    p = read(PROGRAM)[0]
    x = axis(scene, "drive")
    y = np.array(p["coupling"])
    z = np.zeros(2)
    a, b, c = [p["rotation"][k] for k in ["drive", "coupling", "runner"]]
    drive = Wheel(scene, "drive", "brass", 80, x, a, 1)
    coupling = Wheel(scene, "coupling", "gold", 60, y, b, -4 / 3)
    rim = Wheel(scene, "runner", "brass", 160, z, c, 1)
    # Lift the web to the top of the thrust path. The vertical walls
    # used here still overlap the coupling at its lower stop.
    assert min(drive.z[1], coupling.z[1] - 0.04) > max(drive.z[0], coupling.z[0] + 0.04)
    assert coupling.z[1] - 0.04 - rim.z[0] - 0.043 > 0.00899
    check_pair(drive, coupling, [0.02, 0.05])
    check_pair(coupling, rim, [-0.028, -0.007])
    # Repeat the counter-independent lap with the collar raised to
    # close the thrust path. The nose now projects above the transfer.
    raised = scene.graph["finger"][0].copy()
    raised[2, 3] += 0.046
    scene.graph.update(frame_to="finger", matrix=raised)
    (bar,) = solids(scene, "finger", "chrome")
    assert abs(bar.bounds[0, 2] - 2.336) < 1e-7
    _, crest = trial(scene, 128, True)
    assert abs(np.degrees(crest) - 358.44684) < 1e-5


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
