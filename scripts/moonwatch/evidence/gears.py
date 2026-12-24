"""Audit complete tooth cycles on the exported GLB from the project root.

Run python scripts/moonwatch/evidence/gears.py after building the model.
Uses the same Python dependencies as assembly.py.
"""

import json
import subprocess
from collections import defaultdict
from math import cos, lcm, sin, tau

import fcl
import numpy as np
import trimesh
from assembly import MODEL, POSES, shape

# Independent expected counts, direction (+ for co-rotation), seated pose.
# The sliding clutch is a pair of axial dogs. It transmits 1:1.
PAIRS = [
    ("slidingPinion", "windingPinion", 12, 12, 1, "wind0"),
    ("windingPinion", "windingWheel", 14, 43, 1, "wind0"),
    ("windingWheel", "ratchet", 43, 56, -1, "wind0"),
    ("slidingPinion", "settingGear", 12, 14, -1, "pull32"),
    ("settingGear", "settingIdler", 14, 14, -1, "pull32"),
    ("settingIdler", "motion", 14, 36, -1, "pull32"),
    ("cannon", "motion", 12, 36, -1, "pull32"),
    ("motion", "hourWheel", 12, 48, -1, "pull32"),
    ("barrel", "center", 86, 12, -1, "ready"),
    ("center", "third", 80, 10, -1, "ready"),
    ("third", "fourth", 75, 10, -1, "ready"),
    ("fourth", "intermediate", 60, 16, -1, "ready"),
    ("intermediate", "escape", 78, 13, -1, "ready"),
    ("drive", "coupling", 80, 60, -1, "run0"),
    ("coupling", "runner", 60, 160, -1, "run0"),
    ("transfer", "counter", 20, 30, -1, "ready"),
    ("hourClutch", "hourRecorder", 43, 72, -1, "ready"),
]


# Actual tooth counts above. A coupling point engages every second runner gap.
def gap_step(a, b):
    return 2 if (a, b) == ("coupling", "runner") else 1


STEPS = 16


def rotation(angle, axial):
    c, s = cos(angle), sin(angle)
    return (
        np.array([[1.0, 0.0, 0.0], [0.0, c, -s], [0.0, s, c]])
        if axial
        else np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    )


def check_motion(frames):
    # Compare the simulation's actual angles to the independently specified
    # ratios. A second check in assembly.py covers the moving carrier.
    for a, b, na, nb, direction, state in PAIRS:
        seat = frames[state]
        start = seat["rotation"] | seat["axial"]
        for name, frame in frames.items():
            if a == "slidingPinion" and not name.startswith(
                "wind" if b == "windingPinion" else "set"
            ):
                continue
            if "coupling" in (a, b) and not name.startswith("run"):
                continue
            now = frame["rotation"] | frame["axial"]
            passages = (
                (now[a] - start[a]) * na * gap_step(a, b)
                - direction * (now[b] - start[b]) * nb
            ) / tau
            if abs(passages - round(passages)) > 1e-7:
                raise ValueError(
                    f"Tooth phase error at {a}/{b} during {name}: {passages}"
                )


def audit():
    samples = json.loads(subprocess.check_output(["node", POSES]))
    frames = samples["frames"] | samples["controls"]
    check_motion(frames)
    scene = trimesh.load_scene(MODEL, process=False)
    groups = defaultdict(list)
    required = {k for a, b, *_ in PAIRS for k in (a, b)}
    for node in scene.graph.nodes_geometry:
        parent = scene.graph.transforms.parents[node]
        # The bearing disc remains stationary. A rotating copy of its
        # eccentric sleeve would invalidate both gap and flank checks.
        if parent in required and not scene.graph.transforms.edge_data[parent, node][
            "metadata"
        ].get("fixed"):
            mat, key = scene.graph[node]
            groups[parent].append(scene.geometry[key].copy().apply_transform(mat))
    centers = {k: scene.graph[k][0][:3, 3] for k in required}
    objects = {}
    for k, pieces in groups.items():
        mesh = trimesh.util.concatenate(pieces)
        objects[k] = fcl.CollisionObject(shape(mesh.vertices - centers[k], mesh.faces))
    req = fcl.DistanceRequest()
    probe = fcl.CollisionRequest()
    errors = []
    total = 0
    print(
        "driver / mate     teeth     turns     poses    minimum and maximum gap (model mm)    intersections    missed flank probes",
        flush=True,
    )
    for a, b, na, nb, direction, state in PAIRS:
        seat = frames[state]
        angles = seat["rotation"] | seat["axial"]
        pos = seat["translation"] | {"coupling": seat["coupling"]}
        for k in (a, b):
            xy = pos.get(k, centers[k][:2])
            objects[k].setTranslation(np.array([*xy, centers[k][2]]))
        drive, mate = objects[a], objects[b]
        # LCM visits every tooth combination that recurs for this assembly.
        step = gap_step(a, b)
        # Keep 16 samples per fine gap even when one tooth advances two.
        passages = na * step
        cycle = lcm(passages, nb)
        gaps = []
        misses = 0
        # Start may seat either of the two interleaved sets of fine gaps.
        for index in range(step * cycle * STEPS):
            parity, i = divmod(index, cycle * STEPS)
            phase = tau * i / STEPS
            drive.setRotation(
                rotation(angles[a] + phase / passages, a in seat["axial"])
            )
            angle = angles[b] + (direction * phase + parity * tau) / nb
            mate.setRotation(rotation(angle, b in seat["axial"]))
            gaps.append(fcl.distance(drive, mate, req, fcl.DistanceResult()))
            # A positive gap alone can hide a disconnected gear. The
            # opposite flank must stop a small imposed turn in either
            # direction with the input held. Never use these poses in motion.
            for side in (-1, 1):
                mate.setRotation(
                    rotation(angle + side * 0.06 * tau / nb, b in seat["axial"])
                )
                if not fcl.collide(drive, mate, probe, fcl.CollisionResult()):
                    misses += 1
        hits = sum(g <= 0 for g in gaps)
        total += len(gaps)
        print(
            f"{a}/{b} {na}:{nb} {cycle // passages}:{cycle // nb} {len(gaps)} "
            f"{min(gaps):.7f} {max(gaps):.7f} {hits} {misses}",
            flush=True,
        )
        if hits or misses or max(gaps) > 0.012:
            errors.append((a, b))
    if errors:
        raise ValueError(f"Review mesh or backlash at {errors}")
    print(len(PAIRS), "pairs,", total, "poses,", 2 * total, "flank probes. All passed.")


if __name__ == "__main__":
    audit()
