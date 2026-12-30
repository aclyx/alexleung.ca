"""Replay group 045 in its own frame, exactly as mountRibbon does."""

import json
import subprocess

import fcl
import numpy as np


def catch_shapes(angles, *, closed=False):
    angles = sorted(set(angles))
    program = """
    import {readFileSync} from "node:fs";
    import {catchRibbon, ribbonIndices, latch} from "./src/features/moonwatch/mechanism.ts";
    const angles = JSON.parse(readFileSync(0, "utf8"));
    const points = angles.map(a => [...catchRibbon(a)]);
    console.log(JSON.stringify([points, ribbonIndices(latch.flexSegments + 1)]));
    """
    stream = subprocess.check_output(
        ["node", "--input-type=module", "-e", program], input=json.dumps(angles).encode()
    )
    points, faces = json.loads(stream)
    vertices = np.asarray(points).reshape(len(angles), -1, 3)
    assert vertices.shape[1:] == (104, 3) and np.isfinite(vertices).all()
    # The stationary bend closes the root. Retain its cap only when
    # testing containment by parity on the isolated moving leg.
    if not closed:
        del faces[-12:-6]
    faces = np.reshape(faces, (-1, 3))
    assert len(faces) == (204 if closed else 202)
    return dict(zip(angles, vertices, strict=True)), faces


JOINT = ("boltGuide", "boltSpring")


def check_join(fixed, moving, guide, vertices, faces):
    """Only the end of the stationary bend may touch the open leg."""
    xyz = vertices @ moving.getRotation().T + moving.getTranslation()
    root = xyz[:4]
    delta = np.linalg.norm(root[:, None] - guide.vertices, axis=2)
    assert len(np.unique(delta.argmin(axis=1))) == 4
    error = delta.min(axis=1).max()
    assert error < 1e-6, ("disconnected catch", error)
    # Both halves meet on the rectangle spanned by the first four corners.
    # Project the actual colliding triangles. Neither may cross that plane.
    normal = np.cross(root[2] - root[1], root[1] - root[0])
    normal /= np.linalg.norm(normal)
    depth = (xyz - root[0]) @ normal
    assert max(abs(depth[:4])) < 1e-6 and min(depth[4:]) > 0.05
    hits = fcl.CollisionResult()
    limit = 1024
    fcl.collide(fixed, moving, fcl.CollisionRequest(num_max_contacts=limit, enable_contact=True), hits)
    assert len(hits.contacts) < limit
    if hits.contacts:
        legs = faces[[c.b2 for c in hits.contacts]]
        assert np.all(np.min(legs, axis=1) < 4), "catch collision beyond root"
        stationary = guide.vertices[guide.faces[[c.b1 for c in hits.contacts]]]
        assert np.max((stationary - root[0]) @ normal) < 1e-6
    return error
