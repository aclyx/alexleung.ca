"""Detect detached solids in the fork and supports around the balance.

Quantize near-coincident vertices to 10 nm, then join touching surfaces
within 50 nm in the export. This tests geometric attachment in the model.
Run from the project root with the assembly environment and SciPy.
"""

from itertools import combinations

import fcl
import numpy as np
import trimesh
from assembly import shape
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from supports import is_bridge_insert

s = trimesh.load_scene("public/assets/moonwatch/movement.glb", process=False)
for part in (
    "plate",
    "bridge",
    "centerBridge",
    "escapeBridge",
    "intermediateBridge",
    "balanceCock",
    "fork",
):
    pieces = []
    for node in s.graph.nodes_geometry:
        if s.graph.transforms.parents[node] != part:
            continue
        mat, k = s.graph[node]
        m = s.geometry[k].copy().apply_transform(mat)
        verts, ix = np.unique(np.round(m.vertices, 5), axis=0, return_inverse=True)
        faces = ix.reshape(-1)[m.faces]
        edges = faces[:, [0, 1, 2]].reshape(-1), faces[:, [1, 2, 0]].reshape(-1)
        ct, ids = connected_components(
            coo_matrix((np.ones(len(edges[0])), edges), shape=(len(verts), len(verts))),
            directed=False,
        )
        for j in range(ct):
            v = verts[ids == j]
            f = faces[ids[faces[:, 0]] == j]
            q = np.full(len(ids), -1)
            q[ids == j] = np.arange(len(v))
            mesh = trimesh.Trimesh(v, q[f], process=False)
            assert abs(mesh.volume) > 1e-8, (part, "degenerate piece")
            pieces.append(
                (
                    m.visual.material.name,
                    mesh.bounds,
                    fcl.CollisionObject(shape(mesh.vertices, mesh.faces)),
                )
            )
    n = len(pieces)
    pairs = np.zeros((n, n), dtype=bool)
    for i, j in combinations(range(n), 2):
        _, a, u = pieces[i]
        _, b, v = pieces[j]
        if np.max(np.maximum(a[0], b[0]) - np.minimum(a[1], b[1])) > 0.00005:
            continue
        if fcl.distance(u, v) < 0.00005:
            pairs[i, j] = 1
    ct, ids = connected_components(pairs, directed=False)
    print(part, len(ids), "solids, connected groups", ct)
    for j in range(ct):
        ix = np.flatnonzero(ids == j)
        a = np.array([pieces[i][1] for i in ix])
        print(
            len(ix), pieces[ix[0]][0], a[:, 0].min(0).round(2), a[:, 1].max(0).round(2)
        )

    if part == "bridge":
        # The insert sits clear of its shoulder. It must be the sole
        # isolated island, with everything else still connected at 50 nm.
        assert ct == 2, (part, ct)
        (pin,) = [
            i for i, (material, bounds, _) in enumerate(pieces)
            if material == "steel" and is_bridge_insert(bounds)
        ]
        assert np.count_nonzero(ids == ids[pin]) == 1
        gap = min(fcl.distance(pieces[pin][2], body)
                  for j, (_, _, body) in enumerate(pieces) if j != pin)
        assert 0.00599 <= gap <= 0.00601, (part, gap)
    else:
        assert ct == 1, (part, ct)
