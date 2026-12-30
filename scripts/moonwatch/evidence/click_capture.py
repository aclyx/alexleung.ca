"""Try reversing a frozen click on both sides of the modeled capture point.

Run beside click.py. That test starts fully seated. Here the nose is still
falling, the wheel is just short of a whole pitch and a small change in
lift can change which space retains the lever.
"""

import json
import math
import subprocess

import fcl
import numpy as np
import trimesh

from click import MODEL, body, rotate


def audit():
    # Sample the winding trajectory directly on each side of the
    # predicted bifurcation. Measure the actual reversal on the GLB.
    rows = json.loads(subprocess.check_output([
        "node", "--input-type=module", "-e", """
        import { clickAngle, clickCapture, tau }
          from './src/features/moonwatch/mechanism.ts';
        console.log(JSON.stringify([-0.0001, 0.0001].map(delta => {
          const fraction = clickCapture + delta;
          const angle = -fraction * tau / 56;
          return [fraction, angle, clickAngle(angle), clickAngle(0)];
        })));
        """,
    ]))
    scene = trimesh.load_scene(MODEL, process=False)
    wheel = body(scene, "ratchet")
    lever = body(scene, "click")
    pitch = math.tau / 56

    def gap(w, a):
        rotate(wheel, w)
        rotate(lever, a)
        return fcl.distance(wheel, lever, fcl.DistanceRequest(), fcl.DistanceResult())

    for direction, (fraction, angle, lift, rest) in zip([1, -1], rows, strict=True):
        moments, drops, takeup = [], [], []
        for i in range(56):
            start = angle - i * pitch
            # Approach the first reverse contact up to a micrometre
            # fraction, leaving enough room for a two-sided derivative.
            lo, hi = start, start + 0.05 * pitch
            assert gap(lo, lift) > 0.006 and gap(hi, lift) <= 0
            for _ in range(20):
                mid = (lo + hi) / 2
                if gap(mid, lift) > 0.00001:
                    lo = mid
                else:
                    hi = mid
            assert 0.000009 < gap(lo, lift) < 0.000011
            eps = 1e-6
            moments.append((gap(lo, lift + eps) - gap(lo, lift - eps)) / (2 * eps))
            if direction < 0:
                # Can the nose reach the usual seat at the attained wheel
                # angle? Can the wheel then finish the pitch without relift?
                drops.extend(gap(start, q) for q in np.linspace(lift, rest, 33))
                takeup.extend(gap(w, rest) for w in np.linspace(start, -(i + 1) * pitch, 17))
        print(f"{fraction:.8f} pitch, 56 reverse arms {min(moments):.7f} to {max(moments):.7f}")
        assert min(direction * m for m in moments) > 0.0005
        for name, gaps in (("drop", drops), ("take-up", takeup)):
            if gaps:
                print(name, len(gaps), min(gaps), max(gaps))
                assert 0.006 < min(gaps) <= max(gaps) < 0.016


if __name__ == "__main__":
    audit()
