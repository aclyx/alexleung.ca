"""Can an elastic bar pass a transfer tooth with the collar stuck?

Run in the assembly environment. This planar equilibrium trial excludes
material identification, stability and any replacement drive.
"""

import sys

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, solids
from gears import rotation
from pickup_crest import collar_bounds
from pickup_drive import drive_faces, friction_limit, stop, wrench
from pickup_fork import reset_strokes
from pickup_lap import static_limit
from pickup_seat import nose_circle, slide_axis
from pickup_shoulder import radius
from scipy.integrate import solve_bvp
from scipy.optimize import brentq, minimize_scalar
from scipy.spatial import ConvexHull


def section(bar, frame):
    # Cut the straight shank 1 mm from the staff. Integrate the bevels too.
    plane = np.r_[frame[:, 0], 0]
    cut = trimesh.intersections.mesh_plane(bar, plane, plane).reshape(-1, 3)
    yz = np.c_[cut[:, :2] @ frame[:, 1], cut[:, 2] - bar.bounds[:, 2].mean()]
    a = yz[ConvexHull(yz).vertices]
    b = np.roll(a, -1, axis=0)
    d = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    area = d.sum() / 2
    first = d @ (a + b) / 6
    np.testing.assert_allclose(first, 0, atol=1e-8)
    moments = d @ (a * a + a * b + b * b) / 12
    print("Bar dimensions, area and moments", np.ptp(a, axis=0), area, moments)
    return area, moments, a[:, 0].max()


def teeth(wheel, center):
    # Find one chord with both corners at the maximum radius. Orient
    # every segment relative to its midpoint, looking towards the staff.
    triangles = wheel.triangles
    floor = triangles[:, :, 2] == wheel.bounds[0, 2]
    row = floor.sum(axis=1) == 2
    e = triangles[row][floor[row]].reshape(-1, 2, 3)[:, :, :2] - center
    e = e[np.linalg.norm(e, axis=2).min(axis=1) > 1]  # exclude central bore
    radial = np.linalg.norm(e, axis=2)
    R = radial.max()
    chords = e[(radial.min(axis=1) > R - 1e-6)]
    assert len(e) == 320 and len(chords) == 20
    normal = chords[0].mean(axis=0)
    n = normal / np.linalg.norm(normal)
    t = np.array([n[1], -n[0]])
    half = np.arcsin(np.max(abs(chords[0] @ t)) / R)
    return e @ np.column_stack((n, t)), R, half


def branch(length, root, C, r, R, half, I_A, faces, segments):
    # u runs from root to tip. k = F L²/(EI). The contact normal
    # n=(-cos b,sin b) acts through the rounded end. Retain both
    # axial compression and bending, ignoring transverse shear.
    grid = np.linspace(0, 1, 33)
    ratio = I_A / length**2

    def solve(load, flat, seed):
        def ode(u, v, p):
            k, b = (p[0], load) if flat else (load, p[0])
            a = v[2] + b
            stretch = 1 - k * ratio * np.cos(a)
            return np.array(
                [
                    length * stretch * np.cos(v[2]),
                    length * stretch * np.sin(v[2]),
                    v[3],
                    -k * stretch * np.sin(a),
                ]
            )

        def ends(v, w, p):
            b = load if flat else p[0]
            n = np.array([-np.cos(b), np.sin(b)])
            contact = w[:2] - C - r * n
            gap = (
                contact @ n - R * np.cos(half) if flat else np.linalg.norm(contact) - R
            )
            return np.r_[v[0] - root, v[1:3], w[3], gap]

        if seed is None:
            v = np.zeros((4, len(grid)))
            v[0] = root + grid * length
            guess = 0.84
        else:
            v = seed[0].sol(grid)
            guess = seed[1] if flat else seed[2]
        sol = solve_bvp(ode, ends, grid, v, p=[guess], tol=1e-8, max_nodes=500)
        assert sol.success, sol.message
        k, b = (sol.p[0], load) if flat else (load, sol.p[0])
        n = np.array([-np.cos(b), np.sin(b)])
        tip = sol.y[:2, -1]
        contact = tip - C - r * n
        phi = np.arctan2(contact[1], -contact[0])
        # Equilibrium about the root gives an independent curvature check.
        M = wrench(tip - [root, 0], n)[2]
        assert abs(sol.y[3, 0] - k * M / length) < 1e-8
        return sol, k, b, phi

    def measure(state, side):
        sol, k, b, phi = state
        angle = phi - side * half if side else b
        normal = np.array([-np.cos(b), np.sin(b)])
        tangent = np.array([np.sin(b), np.cos(b)])
        tip = sol.y[:2, -1]
        gap = distance(tip - C, angle, segments) - r
        assert abs(gap) < 1e-6, (side, k, b, angle, gap)
        # The entire beam behind the cap stays short of every tooth.
        theta = sol.y[2]
        assert np.max(sol.y[0] + r * abs(np.sin(theta))) < C[0] - R
        assert max(abs(theta)) + b < np.pi / 2
        # Mirror local Y into pickup_lap's convention (negative torque).
        load = wrench(tip * [1, -1], normal * [1, -1])
        limit = abs(faces[0][0, 0] / faces[0][0, 1])
        # Above x/y the flats admit self-stress. Only test the range
        # below this degeneracy, where the minimum is well defined.
        X, Y = np.abs(faces[0][0])
        A, B, H = -load
        if Y * B * limit**2 + H * limit - X * A > 0:
            mu = static_limit(faces, load)
            if mu < 0.99 * limit:
                assert abs(mu - friction_limit(faces, load)) < 1e-8
        else:
            mu = limit
        strain = np.max(k * ratio * np.cos(theta + b) + r * np.abs(sol.y[3]) / length)
        return [k, np.degrees(angle), strain, mu, tip[1], (tip - C) @ tangent]

    # Continue through both corners and the straight tooth top. Solve
    # the corner equilibria using dimensionless force as the parameter.
    seed = solve(0, False, None)
    states = []
    for k in np.linspace(0, 2.4, 97):
        seed = solve(k, False, seed)
        states.append(seed)

    def corner(k):
        return solve(k, False, min(states, key=lambda p: abs(p[1] - k)))

    def transition(side):
        def gap(k):
            _, _, b, phi = corner(k)
            return phi - b - side * half

        return corner(brentq(gap, 0.8, 2))

    front, back = transition(1), transition(-1)
    assert front[1] > back[1] and front[2] < back[2]
    path = [measure(st, 1) for st in states if st[1] < front[1]]
    path.append(measure(front, 1))
    seed = front
    for b in np.linspace(front[2], back[2], 33):
        seed = solve(b, True, seed)
        path.append(measure(seed, 0))
    assert abs(seed[1] - back[1]) < 1e-7
    peak = minimize_scalar(
        lambda k: -corner(k)[3], bounds=(back[1], 2.4), method="bounded"
    )
    path.extend(measure(st, -1) for st in states if back[1] < st[1] < peak.x)
    peak_state = corner(peak.x)
    path.append(measure(peak_state, -1))
    after = measure(states[-1], -1)
    data = np.array(path)
    assert np.diff(data[:, 1]).min() > -1e-7
    print("k, wheel angle, strain, friction bound, transverse bend, moment arm")
    print(np.array([path[0], measure(front, 1), measure(back, -1), path[-1], after]))
    print("Peak strain and lateral deflection", data[:, 2].max(), data[:, 4].max())
    assert after[1] < path[-1][1] - 0.01
    assert data[:, 2].max() > 0.009 and data[:, 3].max() > 0.68

    release(length, root, C, r, R, half, ratio, segments, peak_state)


def release(length, root, C, r, R, half, ratio, segments, state):
    # Freeze the wheel at the trailing turning point. Is there a
    # geometrically admissible, descending elastic energy path to rest?
    # A constrained stationary shape is a trial configuration. Its
    # endpoint multipliers are not forces assigned to the real tooth.
    sol, k, b, phi = state
    angle = phi + half
    corner = C + R * np.array([-np.cos(phi), np.sin(phi)])
    u = np.linspace(0, 1, 65)
    z, w = np.polynomial.legendre.leggauss(96)
    w *= 0.5
    z = (z + 1) / 2

    def ode(u, v, p):
        x, y = p
        c, s = np.cos(v[2]), np.sin(v[2])
        stretch = 1 + ratio * (x * c + y * s)
        return np.array(
            [
                length * stretch * c,
                length * stretch * s,
                v[3],
                stretch * (x * s - y * c),
            ]
        )

    def ends(v, q, p):
        return np.r_[v[0] - root, v[1:3], q[3], q[:2] - corner - r * n]

    def free(theta, eps):
        # Reduce tangent angles and axial strains in the same ratio.
        # This also scales curvature and reduces energy quadratically.
        t = np.linspace(1, 0, 257)[:, None]
        measure = length * w * (1 + t * eps)
        X = root + np.sum(measure * np.cos(t * theta), axis=1)
        Y = np.sum(measure * np.sin(t * theta), axis=1)
        tips = np.c_[X, Y]
        gap = distance(tips - C, angle, segments) - r
        assert np.max(X) + r * np.max(abs(np.sin(theta))) < C[0] - R
        return gap[1:].min()

    p = k * np.array([-np.cos(b), np.sin(b)])
    energy = []
    for a in np.linspace(b, b - 0.2, 41):
        n = np.array([-np.cos(a), np.sin(a)])
        sol = solve_bvp(ode, ends, u, sol.sol(u), p=p, tol=1e-9)
        assert sol.success
        p = sol.p
        v = sol.sol(z)
        theta = v[2]
        eps = ratio * (p[0] * np.cos(theta) + p[1] * np.sin(theta))
        energy.append(w @ (v[3] ** 2 + eps**2 / ratio) / 2)
        assert abs(distance(corner + r * n - C, angle, segments) - r) < 1e-6
        assert np.max(sol.y[0] + r * np.abs(np.sin(sol.y[2]))) < C[0] - R
        if len(energy) == 1:
            direct = free(theta, eps)
    bypass = free(theta, eps)
    print(
        "Direct / staged minimum gaps (mm), energy in EI/L",
        direct,
        bypass,
        energy[0],
        energy[-1],
    )
    assert np.all(np.diff(energy) < 0)
    assert direct < -0.0006 and bypass > 0.00001


def distance(point, angle, segments):
    # Shortest distance between an ideal nose center and all 320
    # exported tooth edges. Work in a frame fixed to the chosen tooth.
    a = np.array([-np.cos(angle), np.sin(angle)])
    t = np.array([np.sin(angle), np.cos(angle)])
    p = point @ np.column_stack((a, t))
    base = segments[:, 0]
    d = segments[:, 1] - base
    v = p[..., None, :] - base
    h = np.clip(np.sum(d * v, axis=-1) / np.sum(d * d, axis=-1), 0, 1)
    return np.linalg.norm(v - h[..., None] * d, axis=-1).min(axis=-1)


def check(scene):
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (wheel,) = solids(scene, "transfer", "brass")
    r, tip = nose_circle()
    root = radius(collar)
    L = np.linalg.norm(tip) - root
    u = slide_axis(collar, bar)
    frame = np.column_stack((u, [-u[1], u[0]]))
    stroke = reset_strokes(u)
    area, moments, width = section(bar, frame)
    assert abs(width - r) < 1e-6
    center = axis(scene, "transfer")
    segments, R, half = teeth(wheel, center)
    print(
        "Length, direct compression strain, tooth half angle",
        L,
        stroke / L,
        np.degrees(half),
    )
    # At a radial alignment a tooth corner necessarily enters the tip
    # circle unless an in-plane bend or translation creates clearance.
    _, _, play, _, lateral = collar_bounds(scene, bar)
    held = center @ rotation(np.radians(-5), False)[:2, :2] @ frame
    far = np.linalg.norm(held) - np.linalg.norm(tip)
    side = (
        np.linalg.norm(held) * np.sin(abs(np.arctan2(held[1], held[0])) + play)
        + lateral
    )
    remaining = np.sqrt((R + r - 0.000003) ** 2 - side**2) - far
    print("Minimum axial shortening allowing yaw and lateral play (mm)", remaining)
    assert remaining > 0.0185
    print("Straight cantilever Euler loads / E", np.pi**2 * moments / (4 * L**2))
    for sign in (1, -1):
        mirror = frame * [1, -sign]
        points = staff.vertices[:, :2] @ mirror
        lag = stop(collar, points[ConvexHull(points).vertices], mirror, 1)
        axes = rotation(np.radians(-5) + sign * lag, False)[:2, :2] @ frame
        C = (center @ axes) * [1, sign]
        faces = drive_faces(scene, mirror)
        print("Bend sign, seated angle, transfer center", sign, np.degrees(lag), C)
        branch(L, root, C, r, R, half, moments[0] / area, faces, segments)


if __name__ == "__main__":
    check(
        trimesh.load_scene(sys.argv[1] if len(sys.argv) > 1 else MODEL, process=False)
    )
