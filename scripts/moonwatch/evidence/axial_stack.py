"""Sample exported meshes over ordered axial separation in the three stacks.

Run with the repository as the current directory, using Python assertions,
NumPy, trimesh, python-fcl and Node 24. The mainspring eyes have already
lifted. The viewer's interpolation and the release itself are separate tests.
"""

import csv
import hashlib
import json
import math
import subprocess
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import fcl
import numpy as np
import trimesh

sys.path.insert(0, str(Path("scripts/moonwatch/evidence").resolve()))
from assembly import MODEL, SEAT_PLANES, shape
from ribbon import ribbons
from yoke_leaf import REAR_LEAVES, leaf_shapes

scene = trimesh.load_scene(MODEL, process=False)
samples = json.loads(
    subprocess.check_output(["node", Path(__file__).with_suffix(".mjs")])
)
pieces = defaultdict(list)
for node in scene.graph.nodes_geometry:
    name = scene.graph.transforms.parents[node]
    if name == "resetScale":
        continue
    meta = scene.graph.transforms.edge_data[name, node]["metadata"]
    matrix, key = scene.graph[node]
    mesh = scene.geometry[key].copy().apply_transform(matrix)
    if name == "coil" or (
        name == "spring" and len(mesh.faces) == len(samples["faces"]) // 3
    ):
        continue
    pieces[name, meta.get("seat", name)].append((meta, mesh))


leaf, = pieces["tripSpring", "tripSpring"]
bends = leaf_shapes(leaf[1], scene.graph["tripSpring"][0][:3, 3], samples["states"].values())


rear_bends = {
    id(m): leaf_shapes(m, scene.graph[n][0][:3, 3], samples["states"].values(), driver=n)
    for n in REAR_LEAVES for meta, m in pieces[n, n] if not meta.get("fixed")
}
finger, = [m for meta, m in pieces["settingBridge", "settingBridge"] if not meta.get("fixed")]
fingers = leaf_shapes(finger, scene.graph["settingBridge"][0][:3, 3], samples["states"].values(), driver="settingLever")
(_, blade), = pieces["minuteLeaf", "minuteLeaf"]
minute_shapes = leaf_shapes(blade, scene.graph["minuteLeaf"][0][:3, 3],
                            samples["states"].values(), driver="minuteJumper")
hour_leaf, = [m for meta, m in pieces["lockSpring", "lockSpring"]
              if not meta.get("fixed") and m.visual.material.name == "steel"]
hour_bends = leaf_shapes(hour_leaf, scene.graph["lockSpring"][0][:3, 3], samples["states"].values(), driver="lockSpring")
wire, = [m for meta, m in pieces["yokeSpring", "yokeSpring"] if not meta.get("fixed")]
returns = leaf_shapes(wire, scene.graph["yokeSpring"][0][:3, 3], samples["states"].values(), driver="yokeSpring")


# The viewer replaces the entire rigid steel proxy. Its seat is the bridge,
# while hammerBolt translates on the slot and lifts with the cam.
leg = ("boltSpring", "bridge")
guide = ("boltGuide", "bridge")
pin = ("hammerBolt", "hammerBolt")
assert len(pieces[leg]) == 1 and pieces[leg][0][1].visual.material.name == "steel"
catch_faces = np.reshape(samples["catchFaces"], (-1, 3))


def assembled(p, catch_only=False):
    result = {}
    for (name, seat), parts in pieces.items():
        if catch_only and (name, seat) not in (leg, guide, pin):
            continue
        pivot = scene.graph[name][0][:3, 3]
        pos = list(
            p["coupling"]
            if name == "coupling"
            else p["translation"].get(name, pivot[:2])
        ) + [pivot[2]]
        chunks = []
        for meta, mesh in parts:
            angle = p["axial"].get(name, p["rotation"].get(name, 0))
            if meta.get("fixed"):
                angle = 0
            if meta.get("contact") == "windingHook":
                angle += p["hookIndex"]
            if meta.get("contact") == "runnerStaff":
                angle = p["rotation"]["heart"]
            axis = [1, 0, 0] if name in p["axial"] else [0, 0, 1]
            mat = trimesh.transformations.rotation_matrix(angle, axis)
            faces = mesh.faces
            if name == "boltSpring":
                local = np.reshape(p["catchLeg"], (-1, 3))
                faces = catch_faces
            elif id(mesh) in rear_bends:
                local = rear_bends[id(mesh)][angle]
            elif name == "minuteLeaf":
                local = minute_shapes[p["rotation"]["minuteJumper"]]
            elif mesh is hour_leaf:
                local = hour_bends[angle]
            elif name == "yokeSpring" and not meta.get("fixed"):
                local = returns[angle]
            elif name == "settingBridge" and not meta.get("fixed"):
                local = fingers[p["rotation"]["settingLever"]]
            elif name == "tripSpring":
                local = bends[p["rotation"]["resetTrip"]]
            else:
                local = mesh.vertices - pivot
            chunks.append(
                trimesh.Trimesh(
                    vertices=local @ mat[:3, :3].T + pos,
                    faces=faces,
                    process=False,
                )
            )
        if name == "spring":
            chunks.append(
                trimesh.Trimesh(
                    np.reshape(p["spring"], (-1, 3)) + pivot,
                    np.reshape(samples["faces"], (-1, 3)),
                    process=False,
                )
            )
        result[name, seat] = trimesh.util.concatenate(chunks)
    if catch_only:
        return result
    vs, faces, _ = ribbons([p["compaction"]], 1)
    angle = p["rotation"]["coil"]
    vs = vs[0] @ trimesh.transformations.rotation_matrix(angle, [0, 0, 1])[:3, :3].T
    result["coil", "coil"] = trimesh.Trimesh(
        vs + scene.graph["coil"][0][:3, 3], faces, process=False
    )
    return result


# Only the last two faces of the reset hammer may remain in contact over
# positive travel. Prove axial butt joints separately, at exactly zero.
boundary = {
    ("barrel", "barrel", "lid"),
    ("buttonScrews", "bridge", "buttonScrews"),
    ("bridge", "bridge", "arm"),
    ("upperLever", "bridge", "upperLever"),
}


def witness(a, b, lower, upper, u, v, z):
    x, s = a
    y, t = b
    hits = fcl.CollisionResult()
    fcl.collide(
        u, v, fcl.CollisionRequest(num_max_contacts=16384, enable_contact=True), hits
    )
    assert 0 < len(hits.contacts) < 16384, (a, b, z, len(hits.contacts))
    i = [pair.b1 for pair in hits.contacts]
    j = [pair.b2 for pair in hits.contacts]
    p = lower.vertices[lower.faces[i]]
    q = upper.vertices[upper.faces[j]]
    if z == 0 and ((x == y and (x, s, t) in boundary) or (x, y) in SEAT_PLANES):
        # For every touching triangle the lower surface ends exactly
        # where the upper one starts, and the travel separates them.
        assert np.array_equal(p[:, :, 2].max(axis=1), q[:, :, 2].min(axis=1)), (
            a,
            b,
            p[:, :, 2].max(),
            q[:, :, 2].min(),
        )
        return "tangent", len(i), 0.0
    if x not in ("heart", "minuteHeart") or y != "hammerFeet":
        raise ValueError(f"Unexpected intersection: {a} versus {b} at {z:.10f}")
    # Use the normal to the seated rear flat. Every contacted triangle must be
    # on its own side of this same plane and reach the plane itself.
    angle = samples["minuteSeatAngle" if x == "minuteHeart" else "rearSeatAngle"]
    normal = np.array([np.cos(angle), np.sin(angle)])
    plane = scene.graph[x][0][:2, 3] @ normal - samples["rearSeat"]
    depth = np.r_[plane - p[:, :, :2] @ normal, q[:, :, :2] @ normal - plane].max(axis=1)
    assert np.max(np.abs(depth)) < 2e-5, (a, b, z, depth.min(), depth.max())
    return "seat", len(i), max(0.0, depth.max())


def get_body(k, meshes, current):
    if k not in current:
        m = meshes[k]
        current[k] = fcl.CollisionObject(shape(m.vertices, m.faces))
    return current[k]


def sweep(a, b, low, high, z0, z1, meshes, current):
    first = get_body(a, meshes, current)
    second = get_body(b, meshes, current)
    first.setTranslation(np.zeros(3))
    # Measure absolute travel in model mm. Cover both ends and refine
    # the first 0.05 mm, including four near-zero probes.
    points = np.linspace(z0, z1, math.ceil((z1 - z0) / 0.005) + 1)
    fine = np.r_[1e-10, 1e-8, 1e-6, 1e-5, np.arange(1, 101) * 0.0005]
    points = np.unique(np.r_[points, fine[(fine >= z0) & (fine <= z1)]])
    tangent = seats = triangles = 0
    error = 0.0
    clear = False
    for shift in points:
        second.setTranslation(np.array([0.0, 0.0, shift]))
        if not fcl.collide(first, second, req, fcl.CollisionResult()):
            clear = True
            continue
        role, n, err = witness(a, b, low, high, first, second, shift)
        if role == "seat":
            assert not clear, (a, b, shift, "seat recontact")
            seats += 1
        else:
            tangent += 1
        triangles += n
        error = max(error, err)
    return len(points), tangent, seats, triangles, error


def check_catch(p, meshes):
    # Inspect the actual mesh passed to sweep, not a second copy of the input.
    body = meshes[leg]
    v = body.vertices.reshape(-1, 4, 3)
    assert len(v) == 26 and len(body.faces) == 202
    # No root cap. The two end triangles cover all four tip corners.
    tip = len(body.vertices) - 4
    caps = body.faces[np.all(body.faces >= tip, axis=1)]
    assert len(caps) == 2 and len(np.unique(caps)) == 4
    assert not np.any(np.all(body.faces < 4, axis=1))
    fixed = meshes[guide].vertices
    # All four moving root corners must coincide with the rigid guide arc.
    delta = np.linalg.norm(v[0, :, None, :] - fixed, axis=2)
    assert len(np.unique(delta.argmin(axis=1))) == 4
    join_error = delta.min(axis=1).max()
    assert join_error < 1e-6, ("catch root", join_error)
    mid = v.mean(axis=1)
    length = np.linalg.norm(np.diff(mid, axis=0), axis=1).sum()
    direction = mid[-1, :2] - mid[-2, :2]
    overrun = (mid[-1, :2] - p["translation"]["hammerBolt"]) @ direction / np.linalg.norm(direction)
    # Beyond normal pusher travel the end may fall short of the pin centre.
    if p.get("travel", 0) <= samples["pressedTravel"]:
        assert overrun > 0, ("short catch tip", overrun)
    return join_error, length, overrun


def check_slot():
    # Exercise the full slot including travel beyond the modeled pusher.
    # Only the pin moves axially relative to the spring and its fixed arc.
    stack = samples["stacks"]["back"]["offsets"]
    assert stack[pin[1]] > stack[leg[1]] == stack[guide[1]]
    results = []
    tested = 0
    for p in samples["slot"]:
        meshes = assembled(p, catch_only=True)
        values = check_catch(p, meshes)
        bodies = {}
        gap = fcl.distance(
            get_body(leg, meshes, bodies), get_body(pin, meshes, bodies),
            fcl.DistanceRequest(), fcl.DistanceResult(),
        )
        assert 0.005 - 1e-6 <= gap <= 0.007, ("catch to pin", p["travel"], gap)
        low, high = meshes[leg], meshes[pin]
        # Full overlap window, endpoints and near-zero probes included.
        end = low.bounds[1, 2] - high.bounds[0, 2]
        assert 0 < end < 3 * (stack[pin[1]] - stack[leg[1]])
        tested += sweep(leg, pin, low, high, 0, end, meshes, bodies)[0]
        results.append([*values, gap])
    errors, lengths, ends, gaps = np.array(results).T
    used = [p["travel"] <= samples["pressedTravel"] for p in samples["slot"]]
    assert len(ends) == 257 and np.ptp(lengths) < 1e-6
    print(
        f"Catch ribbon: {len(catch_faces)} faces, {len(ends)} slot positions, "
        f"{tested} axial probes. Max root error {max(errors):.9f}, "
        f"length {min(lengths):.9f}–{max(lengths):.9f}, "
        f"pin gap {min(gaps):.9f}–{max(gaps):.9f}, "
        f"min tip overrun in stroke {min(ends[used]):.7f}, "
        f"at slot end {ends[-1]:.7f} model mm.",
        file=sys.stderr,
    )


def order(pair, lookup):
    # Same fallback as the viewer when the lid is absent in Crown.
    drive, seat = pair
    return lookup.get(seat, lookup[drive])


def check(mode, stack, meshes, digests, bodies):
    layers = stack["layers"]
    ix = {id: i for i, layer in enumerate(layers) for id in layer["members"]}
    offsets = stack["offsets"]
    keys = [k for k in meshes if k[0] in ix]
    assert {k[0] for k in keys} == set(ix)
    # A newly exported physical part must be assigned a full-stack layer.
    if mode == "back":
        assert {name for name, _ in meshes} == set(ix)
        assert {seat for _, seat in meshes} <= set(ix)
    keys.sort(key=lambda k: order(k, ix))
    pairs = boxes = tested = tangents = seated = contacts = new = 0
    worst = 0.0
    for a, b in combinations(keys, 2):
        i, j = order(a, ix), order(b, ix)
        dz = order(b, offsets) - order(a, offsets)
        if i == j:
            assert dz == 0
            continue
        assert dz > 0
        pairs += 1
        # Intermediate selected layer widens both sides, an end layer
        # only one. Every smaller nonnegative relative gap is covered.
        limit = 3 * dz + (24 if j == i + 1 else 48)
        x, y = meshes[a], meshes[b]
        lo, hi = x.bounds
        ll, hh = y.bounds
        if np.any(lo[:2] > hh[:2]) or np.any(ll[:2] > hi[:2]):
            continue
        start = max(0.0, lo[2] - hh[2])
        end = min(limit, hi[2] - ll[2])
        if end < start:
            continue
        boxes += 1
        k = (a, b, digests[a], digests[b], start, end)
        if k not in cache:
            cache[k] = sweep(a, b, x, y, start, end, meshes, bodies)
            new += cache[k][0]
        n, f0, ns, tr, e = cache[k]
        if ns:
            assert (
                state["rotation"]["hammerFeet"]
                == samples["states"]["ready"]["rotation"]["hammerFeet"]
                and abs(state["rotation"][a[0]]) < 1e-10
            )
        tested += n
        tangents += f0
        seated += ns
        contacts += tr
        worst = max(e, worst)
    # The split-end fitting leaves its seat on the bridge with the yoke.
    # This adds 95 pairs across layers in the caseback stack.
    # The lower stem section now separates from both upper screw groups.
    assert pairs == {"back": 5491, "face": 25, "crown": 251}[mode]
    return [
        mode,
        len(layers),
        len(keys),
        pairs,
        boxes,
        tested,
        new,
        tangents,
        seated,
        contacts,
        worst,
    ]


if not __debug__:
    raise RuntimeError("Run with Python assertions enabled")
req = fcl.CollisionRequest()
cache = {}
out = csv.writer(sys.stdout)
out.writerow(
    [
        "pose",
        "mode",
        "layers",
        "groups",
        "pairs",
        "box_windows",
        "tested",
        "new",
        "tangent_zero",
        "hammer_samples",
        "triangle_pairs",
        "max_plane_error",
    ]
)
print(hashlib.sha256(MODEL.read_bytes()).hexdigest(), file=sys.stderr)
assert len(samples["states"]) == 10 and set(samples["stacks"]) == {
    "back",
    "face",
    "crown",
}
check_slot()
for label, state in samples["states"].items():
    meshes = assembled(state)
    check_catch(state, meshes)
    current = {}
    digests = {
        k: hashlib.sha256(m.vertices.tobytes() + m.faces.tobytes()).digest()
        for k, m in meshes.items()
    }
    for mode, stack in samples["stacks"].items():
        out.writerow([label, *check(mode, stack, meshes, digests, current)])
        sys.stdout.flush()
