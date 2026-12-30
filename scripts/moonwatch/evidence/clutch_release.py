"""Can a clamped 025 unload to the closing heel?

Use the exported open profile as the loaded configuration. Solve backwards
for a family of relaxed planar shapes under a frictionless toe force.
No measured preload, material or fixing stiffness is assumed.
"""

import json
import subprocess

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, body, distance, solids
from chronograph_fit import leaf
from recorder_faces import section
from scipy.optimize import brentq, minimize_scalar
from scipy.spatial import cKDTree

POSES = """
import {pose,initialClock,pivots,heelRadius,toeRadius} from "./src/features/moonwatch/mechanism.ts";
console.log(JSON.stringify([pivots.clutchHeel,heelRadius,toeRadius,
[0,1].map(engaged=>{const {arm,clutchSpring}=pose({...initialClock(),engaged}).rotation;return [arm,clutchSpring]})]));
"""


def turn(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s], [s, c]])


def outline(leaf, origin):
    v = leaf.vertices
    cap = v[v[:, 2] == v[:, 2].min(), :2] - origin
    # Follow the two outer edges of the planar cap from the lap. Keep
    # the original mesh edges. The widened end travels with the toe.
    _, nodes = np.unique(np.round(cap, 5), axis=0, return_index=True)
    pts = cap[nodes]
    start = np.array([[-1.21, -2.56], [-0.91, -2.77]])
    inds = cKDTree(pts).query(start)
    assert inds[0].max() < 1e-5
    faces = leaf.faces[np.all(v[leaf.faces, 2] == v[:, 2].min(), axis=1)]
    ring = cKDTree(pts).query(v[faces, :2] - origin)[1]
    edges = np.concatenate([ring[:, [i, (i + 1) % 3]] for i in range(3)])
    edges, count = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    edge = edges[count == 1]
    a, b = inds[1]

    def trace(a, b):
        seq = [a]
        for _ in range(16):
            adj = edge[np.any(edge == a, axis=1)].flatten()
            (n,) = adj[(adj != a) & (adj != b)]
            seq.append(n)
            a, b = n, a
        return pts[seq]

    return trace(a, b), trace(b, a)


def beam(first, second, n, begin):
    def sample(points, t):
        return np.column_stack(
            [np.interp(t, np.arange(len(points)), x) for x in points.T]
        )

    a = np.linspace(0, 16, n + 1)
    u = sample(first, a)
    # Match sections by projecting the opposing edge on the normal of
    # the first. Iterate to use the bisector where the width changes.
    b = a.copy()
    for _ in range(24):
        v = sample(second, b)
        p = (u + v) / 2
        d = np.gradient(p, axis=0)
        shift = ((u - v) * d).sum(axis=1) / (d * d).sum(axis=1)
        b = np.clip(b + shift * 0.3 * 16 / n, 0, 16)
    k = a >= begin
    return p[k], np.linalg.norm(u - v, axis=1)[k]


def trial(beam, tip, h0, h1, radius):
    p, w = beam
    n = (tip - h0) / np.linalg.norm(tip - h0)
    line = np.vstack([p, tip])
    vec = np.diff(line, axis=0)
    station = np.r_[0, np.cumsum(np.linalg.norm(vec[:-1], axis=1))]
    arm = (tip - p) @ np.array([n[1], -n[0]])
    # Invert the bending of each neutral-axis element under the known
    # planar moment. The unknown scalar absorbs load, gauge and modulus.
    curvature = arm / w**3
    mode = np.r_[
        0, np.cumsum((curvature[:-1] + curvature[1:]) * 0.5 * np.diff(station))
    ]
    mode /= np.max(abs(curvature) * w / 2)

    def gap(strain):
        a = -strain * mode
        x = p[0] + (np.cos(a) @ vec + turn(np.pi / 2) @ (np.sin(a) @ vec))
        return np.linalg.norm(x - h1) - radius

    # Include up to 2% trial edge strain. Beyond this window neither
    # linear elasticity nor recovery without permanent set is warranted.
    xs = np.linspace(0, 0.02, 201)
    vals = np.array([gap(x) for x in xs])
    i = vals.argmin()
    assert 1 < i < len(xs) - 2 and np.all(np.diff(vals, 2) > 0)
    fit = minimize_scalar(gap, bounds=(xs[i - 1], xs[i + 1]), method="bounded")
    return fit.x, fit.fun


def check(scene):
    origin = axis(scene, "clutchSpring")
    pivot = axis(scene, "arm")
    foot, blade, pad = leaf(scene, "clutchSpring")
    heel, rh, rt, ((a, s), (b, t)) = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", POSES])
    )
    h0 = pivot + turn(a) @ (heel - pivot) - origin
    h1 = pivot + turn(b) @ (heel - pivot) - origin
    tip = pad.bounds.mean(0)[:2] - origin
    _, eyes = section(foot, origin, foot.bounds[:, 2].mean())
    eye = max((np.array(h.centroid.coords[0]) for h in eyes), key=np.linalg.norm)
    loads = list(solids(scene, "levers", None, "springFixing"))

    def nearest(angle):
        plate = foot.copy()
        plate.vertices[:, :2] = (plate.vertices[:, :2] - origin) @ turn(
            angle
        ).T + origin
        return min(distance(body(plate), body(m)) for m in loads)

    drift = np.linalg.norm((turn(s) - turn(t)) @ eye)
    print(
        "Locating eye and drift",
        eye,
        drift,
        "fixing gaps at both ends",
        nearest(s),
        nearest(t),
    )
    assert 0.035 < drift < 0.037
    edges = outline(blade, origin)
    for film in (0.007, 0):
        radius = rh + rt + film

        def residual(angle, radius=radius):
            return np.linalg.norm(turn(angle) @ tip - h0) - radius

        angle = brentq(residual, -0.02, 0.02)
        if film:
            assert abs(s - angle) < 1e-6
        trials = []
        for n in (48, 96, 192):
            for start in (1.0, 1.5, 2.0):
                p, w = beam(*edges, n, start)
                trials.append(
                    trial((p @ turn(angle).T, w), turn(angle) @ tip, h0, h1, radius)
                )
        print(
            "Film, strain and remaining gap extrema",
            film,
            np.min(trials, axis=0),
            np.max(trials, axis=0),
        )
        assert np.min(trials, axis=0)[1] > 0.06


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
