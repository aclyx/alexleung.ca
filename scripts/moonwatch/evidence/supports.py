"""Measure gaps between the construction pieces exported in each rigid group.

For every piece find the smallest maximum joint gap needed to get back to
the largest piece of the same group. This only measures proximity. A true
load path may be via other groups and containing geometry can be missed.
"""

from collections import defaultdict
import csv
import sys

import fcl
import numpy as np
import trimesh

from assembly import MODEL, shape


def pieces(scene):
    groups = defaultdict(list)
    for child in scene.graph.nodes_geometry:
        parent = scene.graph.transforms.parents[child]
        matrix, key = scene.graph[child]
        meta = scene.graph.transforms.edge_data[parent, child]["metadata"]
        mesh = scene.geometry[key].copy().apply_transform(matrix)
        start = 0
        for count in meta["solidFaces"]:
            triangles = mesh.triangles[start : start + count]
            xyz = triangles.reshape(-1, 3)
            low, high = xyz.min(0), xyz.max(0)
            body = fcl.CollisionObject(shape(xyz, np.arange(len(xyz)).reshape(-1, 3)))
            groups[parent].append((key, start, body, low, high))
            start += count
        assert start == len(mesh.faces)
    return groups


def is_bridge_insert(bounds):
    """Locate the one stepped insert by its envelope in either mesh partition."""
    # The two partitions use original and 10 nm quantized vertices respectively.
    return np.allclose(
        bounds, [[-12.712, 1.058, 1.056], [-11.428, 2.342, 2.149]],
        rtol=0, atol=1e-5,
    )


def links(items):
    # Prim tree with an axis-aligned box lower bound for pruning.
    lo = np.array([q[3] for q in items])
    hi = np.array([q[4] for q in items])
    best = np.full(len(items), np.inf)
    parent = np.full(len(items), -1)
    chain = np.zeros(len(items))
    root = np.prod(hi - lo, axis=1).argmax()
    best[root] = 0
    pending = np.ones(len(items), bool)
    request = fcl.DistanceRequest()
    for _ in items:
        k = np.argmin(np.where(pending, best, np.inf))
        pending[k] = False
        p = parent[k]
        row = list(items[k][:2])
        if p >= 0:
            chain[k] = max(best[k], chain[p])
        yield [
            *row,
            *(items[p][:2] if p >= 0 else ("", "")),
            round(best[k], 6),
            round(chain[k], 6),
            *np.round((lo[k] + hi[k]) / 2, 4),
        ]
        lower = np.linalg.norm(
            np.maximum(0, np.maximum(lo[k] - hi, lo - hi[k])), axis=1
        )
        for j in np.flatnonzero(pending & (lower < best)):
            gap = max(
                0, fcl.distance(items[k][2], items[j][2], request, fcl.DistanceResult())
            )
            if gap < best[j]:
                best[j] = gap
                parent[j] = k


def runner_links(scene, items):
    # The fine rim indexes relative to the staff. Keep rigid contacts
    # within each set and require exactly one fitted running interface
    # in the spanning tree. pickup_seat checks both bores through motion.
    staff = {
        scene.graph[node][1]
        for node in scene.graph.nodes_geometry
        if scene.graph.transforms.parents[node] == "runner"
        and scene.graph.transforms.edge_data["runner", node]["metadata"].get("contact")
        == "runnerStaff"
    }
    records = list(links(items))
    transitions = 0
    for record in records:
        mesh, _, neighbor, _, gap = record[:5]
        if neighbor and (mesh in staff) != (neighbor in staff):
            transitions += 1
            assert 0.00124 < gap < 0.00126, record
        else:
            assert gap < 1e-5, record
    assert transitions == 1, ("runner staff bearing", transitions)
    return records


if __name__ == "__main__":
    output = csv.writer(sys.stdout)
    output.writerow(
        [
            "assembly",
            "mesh",
            "piece",
            "neighbor",
            "start",
            "joint",
            "path_max",
            "x",
            "y",
            "z",
        ]
    )
    # These nodes collect several separate stationary details or pads.
    # Verify each fixed post separately from the moving part on it.
    exceptions = {"resetScale", "startPivot", "hammerFeet", "levers"}
    scene = trimesh.load_scene(MODEL, process=False)
    bearings = {
        "windingWheel": (0.01, 0.017),
        "click": (0.015, 0.016),
        "clickSpring": (0.009, 0.011),
        # DTK 3 shows loose, pierced parts under separate pivot screws.
        # Each moving web clears its stationary cap by 0.008 mm.
        "hourLock": (0.00799, 0.00801),
        "hourSwitch": (0.00799, 0.00801),
        # Only the moving loop to fixed post may have a running gap.
        # keyless_contact checks the deformed wire and bank throughout travel.
        "yokeSpring": (0.0097, 0.0098),
    }
    fixed = {
        scene.graph[node][1]
        for node in scene.graph.nodes_geometry
        if scene.graph.transforms.parents[node] in bearings
        and scene.graph.transforms.edge_data[scene.graph.transforms.parents[node], node]["metadata"].get("fixed")
    }
    groups = pieces(scene)
    # bridge_landmarks also drives the candidate against the bore in five
    # directions. Require the air gap here only for this single solid.
    (insert,) = [p for p in groups["bridge"] if is_bridge_insert(p[3:5])]
    assert scene.geometry[insert[0]].visual.material.name == "steel"
    # Only the return, bend and anchoring end belong to this half
    # of the wire. The sliding bearing is cut in the bridge itself.
    wire = groups.pop("boltGuide")
    assert len(wire) == 3 and all(p[3][2] > 1.37 for p in wire)
    groups["boltGuide.wire"] = wire
    # DTK 17 shows two independent fixings on the underside of works.
    # A path between them would require the fictitious diagonal strip.
    # Test each at its own axis, including contact with the deck.
    # The fraction of each end that is backed is checked in chrono_bridge.
    mounts = groups.pop("jumperSeat")
    for name, count in (("minuteJumper", 2), ("minuteLeaf", 4)):
        pivot = scene.graph[name][0][:2, 3]
        parts = [
            piece for piece in mounts
            # The clamp lips are offset from the post. Bound the full
            # rectangle of each piece at one seat and test its joints below.
            if np.linalg.norm(np.maximum(abs(piece[3][:2] - pivot), abs(piece[4][:2] - pivot))) < 1.3
        ]
        assert len(parts) == count, (name, len(parts))
        gap = min(
            fcl.distance(a[2], b[2], fcl.DistanceRequest(), fcl.DistanceResult())
            for a in parts for b in groups["works"]
        )
        assert gap == 0, (name, gap)
        print(name, "mount to works", round(gap, 6), file=sys.stderr)
        groups["jumperSeat." + name] = parts
    assert len(mounts) == 6, "Unexpected connection between jumper and spring seats"
    for name, items in groups.items():
        if name == "runner":
            for record in runner_links(scene, items):
                output.writerow([name, *record])
            continue
        if name.startswith("boltGuide."):
            # Check each stationary piece against the actual plate,
            # then check continuity throughout the bent leg below.
            gap = min(
                fcl.distance(a[2], b[2], fcl.DistanceRequest(), fcl.DistanceResult())
                for a in items for b in groups["bridge"]
            )
            assert 0 < gap <= 0.006, (name, gap)
            print(name, "to bridge", round(gap, 6), file=sys.stderr)
        transitions = 0
        for record in links(items):
            output.writerow([name, *record])
            if name in bearings:
                mesh, _, neighbor, _, joint = record[:5]
                if neighbor and (mesh in fixed) != (neighbor in fixed):
                    transitions += 1
                    low, high = bearings[name]
                    assert low <= joint <= high, (name, record)
                else:
                    limit = 0.0041 if name == "windingWheel" and mesh in fixed else 1e-5
                    assert joint <= limit, (name, record)
            elif name == "bridge" and tuple(record[:2]) == insert[:2]:
                assert 0.00599 <= record[4] <= 0.00601, record
            elif name not in exceptions:
                assert record[5] <= 1e-5, (name, record)
        if name in bearings:
            assert transitions == 1, (name, "Expected exactly one running gap", transitions)
