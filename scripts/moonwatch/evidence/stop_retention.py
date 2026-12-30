"""Check whether a prescribed stop pose retains its journal against axial lift.

Run as part of all_pairs.py to use its co-installed solids, deforming springs,
fixed mounts and winding phase. This is a diagnostic for an open discrepancy.
"""

import fcl
import numpy as np


def test_lift(stop, body, start, height):
    """Bound the gap for a rigid translation against one stationary mesh."""
    intervals = [(0.0, height)]
    lower = np.inf
    while intervals:
        a, b = intervals.pop()
        m = (a + b) * 0.5
        stop.setTranslation(start + [0, 0, m])
        d = fcl.distance(stop, body, fcl.DistanceRequest(), fcl.DistanceResult())
        if d <= 0:
            return "blocked", m
        # Every point on the stop moves at most half the interval
        # width from its midpoint. Subdivide if that could close the gap.
        bound = d - (b - a) * 0.5
        if bound >= 0.0005:
            lower = min(lower, bound)
        elif b - a > 1e-6:
            intervals.extend([(a, m), (m, b)])
        else:
            return "unresolved", m
    return "clear", lower


def stop_retention(label, objects, pieces):
    """Try to withdraw the post completely while holding the rest still."""
    stop = objects["balanceStop"][False]
    start = stop.getTranslation()
    lowest = min(mesh.bounds[0, 2] for mesh in pieces["balanceStop", False])
    ring = []
    for mesh in pieces["plate", False]:
        radius = np.linalg.norm(mesh.vertices[:, :2] - start[:2], axis=1)
        ring.extend(mesh.vertices[radius < 0.4, 2])
    lip = max(ring)
    depth = lip - lowest
    height = 0.100
    print("Stop retention", label, "lip", lip, "journal depth", depth, flush=True)
    try:
        # Positive interference control. A short stroke into the blind
        # floor must register even though a stroke away from it may pass.
        plate = objects["plate"][False]
        stop.setTranslation(start - [0, 0, 0.008])
        assert fcl.collide(stop, plate, fcl.CollisionRequest(), fcl.CollisionResult())
        if depth > height:
            bridge = objects["centerBridge"][False]
            # Check an actual closed face, even at phases where a spoke
            # or moving wheel would already have stopped the lift.
            z = max(m.bounds[1, 2] for m in pieces["balanceStop", False])
            roof = min(m.bounds[0, 2] for m in pieces["centerBridge", False]
                       if m.extents[0] > 20)
            rise = roof - z
            assert height < rise < depth - 0.001
            for delta in (-0.001, 0.001):
                stop.setTranslation(start + [0, 0, rise + delta])
                hit = fcl.collide(stop, bridge, fcl.CollisionRequest(), fcl.CollisionResult())
                assert bool(hit) == (delta > 0)
            print("Fixed bridge intercepts", label, "by", rise + 0.001,
                  "with engagement", depth - rise - 0.001, flush=True)
            return
        gaps = []
        for group, parts in objects.items():
            if group == "balanceStop":
                continue
            for body in parts.values():
                state, value = test_lift(stop, body, start, height)
                if state != "clear":
                    print(
                        "Stop lift",
                        label,
                        state,
                        "at",
                        value,
                        "against",
                        group,
                        flush=True,
                    )
                    return
                gaps.append((value, group))
        margin, closest = min(gaps)
        print(
            "Unseated",
            label,
            "after",
            height,
            "through",
            len(objects) - 1,
            "groups. Gap lower bound",
            margin,
            "against",
            closest,
            flush=True,
        )
    finally:
        stop.setTranslation(start)
