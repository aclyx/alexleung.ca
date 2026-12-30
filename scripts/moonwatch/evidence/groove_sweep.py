"""Bound shoulder and floor clearance across continuous selector travel.

Run from the repository root. Use the same arc equations as stopAngle and
yokeAngle. The comparison is between the riders and the three groove solids,
independently of pinion rotation. This is a rigid geometric test.
"""

import json
import subprocess
from math import asin, atan2, cos, hypot, sin

import numpy as np
import trimesh
from assembly import MODEL
from keyless_contact import groove_surfaces, pieces
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

# Export precision allowance on the pinion envelopes, in model mm.
EPS = 2e-6


def shoulder(mesh, sign, origin, slope):
    """Enclose the entire surface. Measure the inscribed thrust annulus."""
    x, y, z = (mesh.vertices - origin).T
    depth = sign * x
    radius = np.hypot(y, z)
    flat = depth < depth.min() + EPS
    # Verify a connected flat, including its inner and outer edges.
    triangles = mesh.faces[flat[mesh.faces].all(axis=1)]
    face = unary_union([Polygon(np.c_[y[t], z[t]]) for t in triangles])
    assert face.geom_type == "Polygon" and len(face.interiors) == 1
    assert Polygon(face.interiors[0]).contains(Point(0, 0))
    assert np.ptp(depth[flat]) < 1e-8, "expected a planar thrust annulus"
    inner = np.max(np.linalg.norm(np.asarray(face.interiors[0].coords), axis=1)) + EPS
    outer = face.exterior.distance(Point(0, 0)) - EPS
    # For every pinion triangle, signed X >= base + slope * radius.
    # Convexity of the radial norm extends the vertex bound to the face.
    base = np.min(depth - slope * radius) - EPS
    return depth.min() - EPS, base, slope, radius.max() + EPS, inner, outer


def sweep(mesh, pivot, center, travel, stroke, floor, shoulders):
    v = mesh.vertices - pivot
    x, y, z = v.T
    cx, cy = center
    radius = hypot(cx, cy)
    assert 0 < travel and -radius < cx < cx + travel < radius and cy < 0
    end = asin((cx + travel) / radius) - atan2(cx, -cy)
    delta = 2 * asin(stroke / (2 * radius))
    dist = np.hypot(x, y)
    off = np.hypot(x - cx, y - cy)
    faces = mesh.faces

    def closest(lo, hi):
        return np.maximum(0, np.maximum(lo, -hi))

    def lower(a):
        return a[faces].min(axis=1)

    def upper(a):
        return a[faces].max(axis=1)

    def interval(angle, width):
        # width is the angular half-width. A rotated point moves by at
        # most its arc length. Each triangle stays in its vertex box.
        s, c = sin(angle), cos(angle)
        axial = (x - cx) * c - (y - cy) * s
        lateral = pivot[1] + x * s + y * c
        # Include every free-play angle up to the chord probe. During
        # this extra turn the pinion stays fixed. dY/dAngle is local X.
        # To test separation from the *opposite* shoulder take the turn
        # away from it. The derivative of signed X is then local Y.
        dy = width * dist + delta * (abs(x * c - y * s) + (width + delta) * dist)
        approach = width * off + delta * np.maximum(0, lateral + dy - pivot[1])
        closest_y = closest(lower(lateral - dy), upper(lateral + dy))
        rmin = np.hypot(closest_y, closest(lower(z + pivot[2]), upper(z + pivot[2])))
        gaps = [rmin.min() - floor]
        reaches = []
        for sign, (plane, base, m, extent, inside, outside) in shoulders.items():
            reach = upper(sign * axial + approach)
            bound = np.maximum.reduce(
                [plane - reach, (base + m * rmin - reach) / hypot(1, m), rmin - extent]
            )
            # Where a triangle straddles the end of the flat, use
            # supporting planes through the corner. Every convex blend
            # of the flat and cone inequalities holds inside the rim.
            if np.min(bound) <= 0.005:
                for t in np.linspace(0.05, 1, 20):
                    margin = (
                        (1 - t) * plane
                        + t * (base + m * (lateral - dy))
                        - sign * axial
                        - approach
                    )
                    bound = np.maximum(bound, lower(margin) / hypot(1, t * m))
            gaps.append(bound.min())
            # A single vertex must cross the annular face when the
            # rider rocks towards it, for every angle in this interval.
            # Keep its entire path inside the measured radial limits.
            arc = sign * delta
            trial = sign * (
                x * cos(angle + arc) - y * sin(angle + arc) - cx * c + cy * s
            )
            dx = width * (dist + radius)
            ty = (
                lateral
                + x * (sin(angle + arc / 2) - s)
                + y * (cos(angle + arc / 2) - c)
            )
            span = dist * (width + delta / 2)
            rlo = np.hypot(closest(ty - span, ty + span), z + pivot[2])
            rhi = np.hypot(abs(ty) + span, z + pivot[2])
            reaches.append(
                np.minimum.reduce(
                    [
                        trial - dx - plane - 2 * EPS,
                        plane - sign * axial - width * off,
                        rlo - inside,
                        outside - rhi,
                    ]
                ).max()
            )
        return np.array(gaps + reaches)

    stack = [(0, end)]
    results = []
    while stack:
        lo, hi = stack.pop()
        mid = (lo + hi) / 2
        check = interval(mid, (hi - lo) / 2)
        if np.all(check[:3] > 0.005) and np.all(check[3:] > 0):
            results.append(check)
        else:
            assert hi - lo > 1e-7, (lo, hi, check)
            stack.extend(((lo, mid), (mid, hi)))
    print(
        len(results),
        "intervals. Floor, shoulders, crossing margins",
        np.min(results, axis=0),
    )


def main():
    scene = trimesh.load_scene(MODEL, process=False)
    # Use the live pivots and centring point. Confirm that the GLB axes
    # match the simulation before bounding the two arcs.
    command = """
import {keyless,stopHorn,stopPivot,yokePivot,stopAngle,yokeAngle} from './src/features/moonwatch/mechanism.ts';
console.log(JSON.stringify({keyless,stopHorn,stopPivot,yokePivot,angles:Array.from({length:101},(_,i)=>[yokeAngle(i/100),stopAngle(i/100)])}))
"""
    inputs = json.loads(
        subprocess.check_output(["node", "--input-type=module", "-e", command])
    )
    k = inputs["keyless"]
    origin = np.array([k["slidingAxis"] + k["grooveOffset"], 0, k["stemZ"]])
    travel = k["selectorTravel"]
    np.testing.assert_allclose(
        scene.graph["slidingPinion"][0][:3, 3],
        [k["slidingAxis"], 0, k["stemZ"]],
        rtol=0,
        atol=1e-6,
    )
    wind, setting, bottom = groove_surfaces(pieces(scene, "slidingPinion"))
    floor = np.linalg.norm((bottom.vertices - origin)[:, 1:], axis=1).max() + EPS
    # Bevel slopes in axial / radial units, approximately 0.118/0.334
    # and 0.045/0.045. Recompute both intercepts on the actual solids.
    shoulders = {
        -1: shoulder(wind, -1, origin, 0.35),
        1: shoulder(setting, 1, origin, 1),
    }
    for i, (name, axis, stroke) in enumerate(
        [("yoke", "yokePivot", 0.012), ("balanceStop", "stopPivot", 0.020)]
    ):
        pivot = np.array([*inputs[axis], 0.0])
        np.testing.assert_allclose(
            pivot, scene.graph[name][0][:3, 3], rtol=0, atol=1e-6
        )
        if name == "yoke":
            center = origin[:2] - pivot[:2]
            (rider,) = [
                m
                for m in pieces(scene, name)
                if m.extents[2] > 1 and abs(m.bounds.mean(axis=0)[1]) < 0.5
            ]
        else:
            center = inputs["stopHorn"]
            (rider,) = [m for m in pieces(scene, name) if m.extents[0] > 5]
        cx, cy = center
        assert abs(cx + pivot[0] - origin[0]) < 1e-10
        angles = np.arcsin((cx + np.linspace(0, travel, 101)) / hypot(cx, cy)) - atan2(
            cx, -cy
        )
        np.testing.assert_allclose(
            angles, np.array(inputs["angles"])[:, i], atol=1e-12, rtol=0
        )
        print(name, "radians", angles[-1])
        rider.apply_translation(-origin)
        sweep(rider, pivot - origin, center, travel, stroke, floor, shoulders)


if __name__ == "__main__":
    main()
