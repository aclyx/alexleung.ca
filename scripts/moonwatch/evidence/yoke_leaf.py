"""Bind the actual GLB spring to the same solver that renders each stroke."""

import json
import subprocess
from pathlib import Path

import numpy as np


def leaf_shapes(mesh, origin, poses, *, free=False, selector=False):
    key = "yokeSpring" if selector else "resetTrip"
    angles = sorted({pose["rotation"][key] for pose in poses})
    if free:
        angles.append(None)
    data = {"vertices": (mesh.vertices - origin).ravel().tolist(), "angles": angles, "selector": selector}
    stream = subprocess.check_output(
        ["node", Path(__file__).with_suffix(".mjs")], input=json.dumps(data).encode()
    )
    xyz = np.frombuffer(stream, dtype="<f4").reshape(len(angles), -1, 3)
    assert xyz.shape[1] == len(mesh.vertices) and np.isfinite(xyz).all()
    return dict(zip(angles, xyz.astype(float)))
