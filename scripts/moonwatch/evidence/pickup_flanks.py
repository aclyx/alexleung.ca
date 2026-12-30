"""Sample a quasistatic, positive-flank approach. No angular pre-index.

At rest grant the web either extreme of reset play, or zero. A successful
trial must allow the contact torques to press the coupling against the
driving flank during the entire lift. A successful sampled approach does
not guarantee continuity or identify the in-service starting position.
"""

from math import tau

import numpy as np
import trimesh
from chrono_bridge import MODEL, axis, distance, solids
from chrono_states import Surface
from pickup_capture import matrix, polar, profile
from pickup_chain import read, seat
from pickup_crest import collar_bounds
from pickup_drive import stop
from pickup_seat import slide_axis
from scipy.spatial import ConvexHull

PROGRAM = """
import {initialClock,push,advance,pose,angles,couplingCenter,clutchDuration,
 driveRadius,couplingRadius,toothEntry,impulseWindow} from "./src/features/moonwatch/mechanism.ts";
const entry=1000*clutchDuration*toothEntry;
const part=.5-Math.sin(Math.asin(1-2*.375)/3);
const tie=(4-impulseWindow*(1-part))*1000/6-entry;
function trial(press,resume) {
  const c=initialClock(36);
  if(resume) {
    push(c,"toggle",0);
    push(c,"toggle",180000);
    advance(c,180400);
    if(Math.abs(c.recorded-1080)>1e-8) throw Error("not three turns");
    press+=360000;
  }
  push(c,"toggle",press);
  const path=[],faces=[];
  function step(t) {
    advance(c,press+entry+t);
    const a=angles(c);
    path.push([t,...couplingCenter(c.engaged),a.fourth,a.coupling,a.runner]);
    if([-4,0,4,12,36,64,90].includes(t)) {
      const r=pose(c).rotation;
      faces.push([t,r.brake,r.hammerFeet]);
    }
  }
  step(-4);
  for(let i=0;i<=96;i++) {
    step(i/8);
    if(i===36) {step(4.55);step(4.58);}
  }
  for(let i=13;i<=90;i++) step(i);
  advance(c,press+entry+60000);
  const p=pose(c);
  return [path,faces,p.rotation.drive,p.rotation.coupling];
}
console.log(JSON.stringify([couplingCenter(1),driveRadius,couplingRadius,
  [500,tie-.001,tie+.001].map(t=>[t,trial(t,false),trial(t,true)])]));
"""


def cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def dot(a, b):
    return (a * b).sum(axis=-1)


def norm2(a):
    return dot(a, a)


class Pair:
    def __init__(self, a, b):
        self.a = a
        self.b = b
        self.aa = np.sqrt(norm2(a).max())
        self.bb = np.sqrt(norm2(b).max())
        self.pad = max(
            np.max((np.roll(x, -1) - x) % tau)
            for x in [np.arctan2(v[:, 1], v[:, 0]) for v in (a, b)]
        )

    def gap(self, X, a, Y, b):
        # A fixed, B rotated through a small angle about its own centre.
        # In B's local frame keep the arcs within reach, plus a search
        # angle and two extra edges. Contact begins at an edge endpoint.
        t = Y - X
        d = np.linalg.norm(t)
        if d > self.aa + self.bb:
            return None
        assert d**2 > self.aa**2 + self.bb**2
        span = 0.05

        def sector(points, r, other, center, theta):
            bearing = polar(center) - theta
            alpha = np.arccos(
                np.clip((d * d + r * r - other * other) / (2 * d * r), -1, 1)
            )
            v = np.arctan2(points[:, 1], points[:, 0])
            ids = np.flatnonzero(
                abs((v - bearing + np.pi) % tau - np.pi) < alpha + span + 2 * self.pad
            )
            split = np.flatnonzero(np.diff(ids) > 1)
            if len(split):
                ids = np.roll(ids, -split[0] - 1)
            return points[ids] @ matrix(theta).T

        ap = sector(self.a, self.aa, self.bb, t, a)
        bp = sector(self.b, self.bb, self.aa, -t, b)

        def events(vertices, edges, sign):
            # Rotate vertices against edges, or use the inverse rotation if
            # the active vertex belongs to A. Intersect circles with segments.
            p = edges[:-1]
            q = edges[1:]
            z = q - p
            z2 = norm2(z)
            s = -dot(p, z) / z2
            radlow = norm2(p + z * np.clip(s, 0, 1)[:, None])
            radhigh = np.maximum(norm2(p), norm2(q))
            rv = norm2(vertices)
            i, j = np.where((radlow[:, None] <= rv) & (rv <= radhigh[:, None]))
            if len(i) == 0:
                return np.empty((0, 3))
            h = z[i]
            foot = p[i] + s[i, None] * h
            m = np.sqrt(np.maximum(0.0, (rv[j] - norm2(foot)) / z2[i]))
            x = np.r_[s[i] + m, s[i] - m]
            keep = np.flatnonzero((x >= 0) & (x <= 1))
            ix = keep % len(i)
            where = p[i[ix]] + x[keep, None] * h[ix]
            v = vertices[j[ix]]
            theta = np.arctan2(cross(v, where), dot(v, where)) * sign
            use = abs(theta) < span
            h = h[ix[use]] / np.sqrt(z2[i[ix[use]], None])
            normal = sign * np.column_stack((h[:, 1], -h[:, 0]))
            crossing = where[use]
            # The outward edge normal supplies the force on the touching
            # vertex. Return both signed moments per unit contact force.
            if sign == 1:
                arm = crossing + t
            else:
                phi = theta[use]
                arm = crossing + np.column_stack(
                    (
                        t[0] * np.cos(phi) + t[1] * np.sin(phi),
                        -t[0] * np.sin(phi) + t[1] * np.cos(phi),
                    )
                )
            return np.column_stack(
                (theta[use], -cross(arm, normal), cross(crossing, normal))
            )

        candidates = np.vstack((events(bp, ap - t, 1), events(ap - t, bp, -1)))
        if len(candidates) == 0:
            return None
        low = candidates[candidates[:, 0] < 0]
        hi = candidates[candidates[:, 0] >= 0]
        lower = low[np.argmax(low[:, 0])] if len(low) else np.array([-np.inf, 0, 0])
        upper = hi[np.argmin(hi[:, 0])] if len(hi) else np.array([np.inf, 0, 0])
        assert lower[2] >= 0 >= upper[2]
        return np.stack((lower, upper))


def check(scene):
    end, rd, rc, cases = read(PROGRAM)
    fourth = axis(scene, "drive")
    origin = np.zeros(2)
    tips, r, cz = profile(scene, "coupling", "gold", 60)
    rim, _rr, wz = profile(scene, "runner", "brass", 160)
    drive, _outer, dz = profile(scene, "drive", "brass", 80)
    assert min(cz[1], wz[1]) > max(cz[0], wz[0])
    assert min(cz[1], dz[1]) > max(cz[0], dz[0])
    dc = Pair(drive, tips)
    cw = Pair(tips, rim)
    shaft = Surface(scene, "drive", "brass", 80)
    wheel = Surface(scene, "coupling", "gold", 60)
    shoe = Surface(scene, "brake", "dark", contact="brakeShoe")
    feet = Surface(scene, "hammerFeet", "brushed")
    web = Surface(scene, "runner", "brass", 160)
    heart = Surface(scene, "heart", "brushed")
    (bar,) = solids(scene, "finger", "chrome")
    play = collar_bounds(scene, bar)[0]
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    (collar,) = solids(scene, "finger", "silver")
    top = max(solids(scene, "runner", "brass"), key=lambda m: m.extents[0])
    along = slide_axis(collar, bar)
    frame = np.column_stack((along, [-along[1], along[0]]))
    v = staff.vertices[:, :2] @ frame
    reverse = stop(top, v[ConvexHull(v).vertices], frame, 1)

    def bracket(xy, a, c, w):
        # Check the first and last loaded contact independently on
        # the original 3-D surfaces, a microradian on either side.
        p = {
            "rotation": {"drive": a, "coupling": c, "runner": w},
            "coupling": xy,
            "translation": {},
        }
        shaft.place(p)
        for sign in (-1, 1):
            wheel.place(p, sign * 1e-6)
            assert (distance(shaft.mesh, wheel.mesh) > 0) == (sign < 0)
            wheel.place(p)
            web.place(p, sign * 1e-6)
            assert (distance(wheel.mesh, web.mesh) > 0) == (sign > 0)

    def relief(row, side, angle):
        # Move clockwise off the loaded fourth flank. Solve for two
        # web contacts whose torques cancel on the free coupling.
        t, x, y, a, c, _ = row
        xy = np.array([x, y])
        limit = dc.gap(fourth, a, xy, c)
        width = limit[1, 0] - limit[0, 0]

        def witness(delta):
            root = angle + delta * rc / rd
            phase, u, v = cw.gap(xy, side - delta, origin, root)[0]
            return root + phase, u, v

        seated = witness(0)
        lo = 0 if t == 4.55 else np.radians(0.005)
        hi = width
        assert witness(lo)[1] < 0 < witness(hi)[1]
        for _ in range(27):
            mid = (lo + hi) / 2
            if witness(mid)[1] < 0:
                lo = mid
            else:
                hi = mid
        near, far = witness(lo), witness(hi)
        assert abs(near[0] - far[0]) < 1e-10 and 0 < lo < hi < width
        ratio = -near[1] / far[1]
        arm = near[2] + ratio * far[2]
        assert ratio > 0 and arm > 0
        print(
            "Time (ms), unloaded travel/available (deg), moments, force ratio, output arm",
            t,
            np.degrees([lo, width]),
            near[1],
            far[1],
            ratio,
            arm,
        )
        p = {
            "rotation": {"drive": a, "coupling": side - lo, "runner": near[0]},
            "coupling": xy,
            "translation": {},
        }
        wheel.place(p)
        shaft.place(p)
        assert distance(shaft.mesh, wheel.mesh) > 0
        for sign in (-1, 1):
            web.place(p, sign * 1e-6)
            assert (distance(wheel.mesh, web.mesh) > 0) == (sign > 0)
        if t == 4.58:
            # The upper-flank solution exists again, but simply
            # switching to it would pass through a blocked orientation.
            middle = witness(np.radians(0.005))
            assert seated[1] > 0 and seated[0] < near[0] < middle[0]
            print(
                "Two candidate web angles, intervening minimum (deg)",
                np.degrees([seated[0], near[0], middle[0]]),
            )
            wheel.place(p, lo - np.radians(0.005))
            web.place(p)
            assert distance(wheel.mesh, web.mesh) <= 0

    peak = []
    good = 0
    for press, (fresh, ff, lap, lc), (resume, rf, _, _) in cases:
        print("Press (ms)", press, flush=True)
        fresh = np.array(fresh)
        delta = np.array(resume) - fresh
        np.testing.assert_allclose(
            delta,
            np.tile([0, 0, 0, 6 * tau, -8 * tau, 3 * tau], (len(delta), 1)),
            atol=1e-9,
            rtol=0,
        )
        a0 = fresh[1, 3]
        assert abs(lap - a0 - tau) < 1e-9
        # Use only fourth travel and carrier position. The exported sweep
        # and nominal web index are not the constraints in this calculation.
        driven = []
        prev = None
        for t, x, y, a, c, shown in fresh:
            xy = np.array([x, y])
            pair = dc.gap(fourth, a, xy, c)
            assert pair is not None
            bias, arm1, arm2 = pair[1]
            ca = c + bias
            assert prev is None or ca <= prev + 1e-10, (t, np.degrees(ca - prev))
            prev = ca
            assert arm1 < 0 and arm2 < 0
            roll = (
                (polar(xy) - polar(end) - polar(xy - fourth) + polar(end - fourth))
                * (rd + rc)
                / rd
            )
            driven.append((t, xy, ca, a + roll - bias * rc / rd, -arm1, -arm2))
        for initial in [-reverse, 0, play]:
            prev_xy, prev_ca = driven[0][1:3]
            gap = round((initial - driven[1][3]) / web.pitch)
            position = initial
            contact = []
            faces = []
            for j, (t, xy, ca, ref, arm1, arm2) in enumerate(driven):
                angle = ref + gap * web.pitch
                pair = cw.gap(xy, ca, origin, angle)
                if pair is not None:
                    lower, upper = angle + pair[:, 0]
                    if position > upper + 1e-10:
                        print(
                            "reject reverse",
                            np.degrees(initial),
                            t,
                            np.degrees(position - upper),
                        )
                        break
                    if position < lower:
                        _, arm3, arm4 = pair[0]
                        if arm3 < 0:
                            assert press != 500 and initial <= 0 and t == 4.55
                            print(
                                "Reject same-sign coupling torques at", t, -arm2, arm3
                            )
                            # The original 0.125 ms grid straddled this
                            # reversal. Show why a finer probe was needed.
                            t2, xy2, ca2, ref2, *_ = driven[j + 2]
                            assert t2 == 4.625 and driven[j - 1][0] == 4.5
                            next_angle = ref2 + gap * web.pitch
                            lo, lever, _ = cw.gap(xy2, ca2, origin, next_angle)[0]
                            demand = 2 * (next_angle + lo - position)
                            supply = np.linalg.norm(xy2 - prev_xy) + r * abs(
                                ca2 - prev_ca
                            )
                            assert lever > 2 and demand > supply
                            print(
                                "Coarse step, 2 mm arm and available tip travel",
                                demand,
                                supply,
                            )
                            if initial == 0 and press < 553.765:
                                relief(fresh[j], ca, angle)
                                relief(
                                    fresh[j + 1],
                                    driven[j + 1][2],
                                    driven[j + 1][3] + gap * web.pitch,
                                )
                            break
                        # Screen for a jump between unrelated flanks.
                        # The measured arms exceed 2 mm. A 2 mm arm
                        # at the observed advance must still fit the
                        # available translation and coupling tip travel.
                        assert 2 * (lower - position) < np.linalg.norm(
                            xy - prev_xy
                        ) + r * abs(ca - prev_ca)
                        if not contact:
                            bracket(xy, fresh[j, 3], ca, lower)
                        contact.append((t, lower - position, arm1, arm2, arm3, arm4))
                        position = lower
                prev_xy, prev_ca = xy, ca
                if t in [-4, 0, 4, 12, 36, 64, 90]:
                    faces.append([t, position, max(0, position - play)])
            else:
                good += 1
                assert np.linalg.norm(end - xy) < 1e-9
                bracket(xy, fresh[-1, 3], ca, position)
                a = np.array(contact)
                print(
                    "initial, gap, first, min arms, max step, final web and staff",
                    np.degrees(initial),
                    gap,
                    a[0, 0],
                    np.round(a[:, 2:].min(0), 5),
                    np.degrees(a[:, 1].max()),
                    np.degrees([position, max(0, position - play)]),
                    flush=True,
                )
                for times in [ff, rf]:
                    q = []
                    for (t, runner, hand), (tt, brake, hammer) in zip(
                        faces, times, strict=True
                    ):
                        assert t == tt
                        pose = {
                            "rotation": {
                                "runner": runner,
                                "heart": hand,
                                "brake": brake,
                                "hammerFeet": hammer,
                            },
                            "translation": {},
                        }
                        for obj in [shoe, web, heart, feet]:
                            obj.place(pose)
                        q.append(
                            [
                                distance(web.mesh, shoe.mesh),
                                distance(heart.mesh, feet.mesh),
                            ]
                        )
                    peak.append(np.min(q, axis=0))
                assert np.min(a[:, 2:]) > 2
                if initial == 0:
                    assert 1.70 < np.degrees(position) < 1.71 and position < play
                    assert 0.62 < np.degrees(fresh[-1, 5]) < 1.01
                # Compare the endpoint in this same space at one
                # drive lap. This is not a time integration to the lap.
                p = {
                    "rotation": {
                        "drive": lap,
                        "coupling": lc,
                        "runner": lap + gap * web.pitch,
                    },
                    "coupling": end,
                    "translation": {},
                }
                shaft.place(p)
                mid = -seat(shaft, wheel, p, 1) * rc / rd
                endpoint = lap + gap * web.pitch + seat(wheel, web, p, -1, mid) - play
                print(
                    "Conditional seated hand at drive lap (deg)", np.degrees(endpoint)
                )
                continue
            assert (initial == play and press == 500) or (
                initial <= 0 and t == 4.55 and press != 500
            )
    assert good == 4 and np.min(peak) > 0.06
    print("Minimum brake, hammer gaps", np.min(peak, axis=0))


if __name__ == "__main__":
    check(trimesh.load_scene(MODEL, process=False))
