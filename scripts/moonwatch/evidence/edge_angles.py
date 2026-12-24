"""Compare visible connector edge directions against a fixed screw baseline.
All source coordinates in pixels. Points are manually read in the original
frame, at the size in the accompanying table. Times are clip positions.
"""

import json
import subprocess

import numpy as np

# Cam screw, outer operating guide screw, locating pin,
# two points on the connector's straight edge in consistent order.
observations = {
    "DTK 11": [383 + 171j, 793 + 168j, 390 + 127j, 451 + 154j, 453 + 213j],
    "DTK 12": [408 + 153j, 820 + 191j, 420 + 106j, 468 + 148j, 467 + 207j],
    "Bili 118": [214 + 145j, 600 + 401j, 238 + 97j, 296 + 174j, 258 + 226j],
    "Bili 123": [444 + 159j, 832 + 413j, 465 + 112j, 523 + 187j, 484 + 239j],
    "Straight back": [342 + 218j, 64 + 24j, 325 + 256j, 288 + 198j, 310 + 168j],
}


def rel(x, y):
    return np.degrees(np.angle(x / y))


def err(d):
    return np.degrees(np.arcsin(4 / abs(d)))


for label, (c, o, p, a, b) in observations.items():
    base = o - c
    print(
        label,
        "pin and edge ± two-pixel picks",
        np.round(
            [
                rel(p - c, base),
                err(p - c) + err(base),
                rel(b - a, base),
                err(b - a) + err(base),
            ],
            2,
        ),
    )
# Compare the direction of the same straight edge in model coordinates.
# The rear projection reverses orientation. The model local axes and
# rectangular end come from the connector outline in controls.mjs.

poses = json.loads(
    subprocess.check_output(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import {initialClock,advance,push,pose,pivots} from "./src/features/moonwatch/mechanism.ts"
const c=initialClock();
advance(c,0);
const idle=pose(c);
push(c,'toggle',100);
advance(c,750);
console.log(JSON.stringify([pivots,[idle.rotation,pose(c).rotation]]))
""",
        ]
    )
)
pivots, rotations = poses
datum = (complex(*pivots["operating"]) - complex(*pivots["cam"])).conjugate()
for label, rotation in zip(("ready", "running"), rotations, strict=True):
    edge = complex(4.15 - 3.488, -1.35 + 2.621) * np.exp(1j * rotation["pawl"])
    pin = complex(-0.65, -1.53) * np.exp(1j * rotation["cam"])
    print(
        label, np.round([rel(pin.conjugate(), datum), rel(edge.conjugate(), datum)], 2)
    )
# A rigid reorientation of only the straight end would add one number
# to both projected directions. Test compatibility within pick sensitivity.
model = []
for rotation in rotations:
    e = complex(4.15 - 3.488, -1.35 + 2.621) * np.exp(1j * rotation["pawl"])
    model.append(rel(e.conjugate(), datum))
for radius in (2, 3):
    intervals = []
    for label, (c, o, p, a, b) in observations.items():
        frame = int(label.startswith("DTK"))
        correction = rel(b - a, o - c) - model[frame]
        sensitivity = np.degrees(
            np.arcsin(2 * radius / abs(b - a)) + np.arcsin(2 * radius / abs(o - c))
        )
        intervals.append((correction - sensitivity, correction + sensitivity))
    low = max(a for a, b in intervals)
    high = min(b for a, b in intervals)
    print(
        "Uniform rotation test",
        radius,
        "px",
        round(low, 2),
        round(high, 2),
        "compatible" if low <= high else "empty",
    )
