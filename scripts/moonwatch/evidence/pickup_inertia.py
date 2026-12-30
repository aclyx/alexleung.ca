"""Can rotation alone return the free minute finger?

Run at the repository root in the assembly environment. Units are model
mm, seconds and radians. Assume the finger follows the indicated angle
without impacts and the two straight slot walls carry all drive torque.
"""

import json
import subprocess
from math import atan2, cos, hypot, pi, sin, tau

import numpy as np
import trimesh
from chrono_bridge import MODEL, solids
from pickup_crest import collar_bounds
from pickup_lap import extension
from pickup_seat import reset_stroke, slide_axis

WAVEFORM = """
import {initialClock,push,pose,advance,angles,calibre,impulseWindow,
  rollerPin,pivots,balanceAngle,escapeTeeth}
  from "./src/features/moonwatch/mechanism.ts";
const c=initialClock(36), rate=2*calibre.frequency;
const stop=16*60000+355*1000/rate, start=stop+2000;
push(c,"toggle",0);push(c,"toggle",stop);push(c,"reset",stop+350);
for(let i=0;i<=100;i++){
  advance(c,start-1000+10*i);
  if(pose(c).rotation.finger!==0)throw Error("moving during idle");
}
push(c,"toggle",start);
const waves=[];
for(let beat=1;beat<=6;beat++){
  const pulse=[];
  for(let i=0;i<=5000;i++){
    advance(c,start+(beat-impulseWindow*(1-i/5000))*1000/rate);
    pulse.push(angles(c).runner);
  }
  waves.push(pulse);
}
const span=Math.hypot(pivots.fork[0]-pivots.balance[0],pivots.fork[1]-pivots.balance[1]);
const limits=[impulseWindow,span,rollerPin,Math.abs(angles(initialClock()).fork),
  balanceAngle(0),balanceAngle(0.5-impulseWindow/2),balanceAngle(-0.08*impulseWindow),escapeTeeth];
console.log(JSON.stringify([waves,impulseWindow/rate,1/rate,limits]));
"""


def geometry(scene):
    (bar,) = solids(scene, "finger", "chrome")
    (collar,) = solids(scene, "finger", "silver")
    (staff,) = solids(scene, "runner", "steel", "runnerStaff")
    along = slide_axis(collar, bar)
    lag = collar_bounds(scene, bar)[1]
    extended = extension(scene, collar, along, lag)
    for m in (bar, collar):
        m.merge_vertices()
        assert m.is_volume
    across = along[::-1] * [-1, 1]
    assert abs(bar.center_mass[:2] @ across) < 1e-6
    assert np.linalg.norm(collar.center_mass[:2]) < 1e-6
    radius = np.linalg.norm(collar.vertices[:, :2], axis=1).max()
    x = bar.vertices[:, :2] @ along
    width = np.ptp(bar.vertices[:, :2] @ across)
    assert 0 < x.min() < radius
    # Bound double-counted volume with the box where the two meshes
    # overlap. The entire symmetric collar gives a lower bound on I.
    overlap = (radius - x.min()) * width * bar.extents[2]
    volume = bar.volume + collar.volume
    first = (bar.center_mass[:2] @ along) * bar.volume
    lo = (first - radius * overlap) / volume
    hi = first / (volume - overlap)
    inertia = collar.moment_inertia[2, 2] / volume
    arm = np.linalg.norm(staff.vertices[:, :2], axis=1).max()
    print("Centroid bounds, I/m lower, torque arm upper", lo, hi, inertia, arm)
    print("Illustrative steel mass mg", 7.8 * np.array([volume - overlap, volume]))
    return lo, hi, extended, inertia, arm, volume


def edge_rates(values, speed):
    # Bound |d'| in escapeTravel per unit of progress. For a pin
    # orbit of radius r observed from distance L the bearing derivative
    # is at most r/(L-r). The bank clamp cannot increase the slope.
    window, span, pin, bank, start, amplitude, edge, teeth = values
    def bearing(a):
        return atan2(pin * sin(a), span - pin * cos(a))

    gain = bank / bearing(start)
    assert bank - gain * bearing(edge) > 0.014
    slope = gain * pin / (span - pin) * pi * window * amplitude
    # While draw is clipped at u=edge only the cubic blend varies.
    # Before clipping the blend is zero and only recoil varies.
    # On the trailing edge the nominal term is never blended.
    max_u = 0.00266
    recoil = 0.111125 / (pi / teeth)
    blend = 1.5 * slope / (0.014 - max_u)
    nominal = 6 * 0.08 * 0.92
    entry = max(slope * recoil, nominal + blend * (3 * 0.08**2 + max_u * recoil))
    exit_rate = nominal + max(slope * recoil, blend * max_u * recoil)
    print("Recoil-region speed limits", entry * speed, exit_rate * speed)
    assert entry * speed < 3.1 and exit_rate * speed < 1.4


def release():
    result = subprocess.check_output(["node", "--input-type=module", "-e", WAVEFORM])
    angles, duration, period, limits = json.loads(result)
    angle = np.asarray(angles)
    n = angle.shape[1] - 1
    dt = duration / n
    speed = np.diff(angle, axis=1) / dt
    step = tau * period / 60
    edge_rates(limits, step / duration)
    np.testing.assert_allclose(angle[:, -1], step * np.arange(1, 7), atol=1e-10)
    # The central cubic is shared by the direct and lever releases.
    p = np.arange(n + 1) / n
    middle = (p > 0.08) & (p < 0.92)
    travel = (angle - angle[:, :1]) / step
    error = travel[:, middle] - (p**2 * (3 - 2 * p))[middle]
    assert abs(error).max() < 1e-7
    print("Sampled minimum / maximum speed", speed.min(axis=1), speed.max(axis=1))
    assert abs(speed[:, : int(0.08 * n)]).max() < 3.1
    assert abs(speed[:, int(0.92 * n) :]).max() < 1.4
    return duration, period, step, speed


def free(speed, duration, period, radius):
    # A numerical check of the frictionless case. Freeze speed over
    # each sampled interval and solve r'' = omega^2 r exactly there.
    # Ignore the outer stop until the first crossing.
    v = np.zeros_like(radius)
    r = radius.copy()
    dt = duration / speed.shape[1]
    for pulse in speed:
        r += (period - duration) * v
        for w in pulse:
            c = np.cosh(w * dt)
            s = np.sinh(w * dt)
            r, v = c * r + (s / w if w else dt) * v, c * v + w * s * r
    return r - radius


def check():
    scene = trimesh.load_scene(MODEL, process=False)
    lo, hi, extension_max, inertia, arm, volume = geometry(scene)
    withdrawal = reset_stroke()
    print("Withdrawal, extension", withdrawal, extension_max)
    duration, period, step, speed = release()
    radius = hi + extension_max
    peak = 1.5 * step / duration
    accel = peak**2 * radius
    print("Peak acceleration, fraction of g, nN at 7.8 mg/mm^3",
          accel, accel / 9806.65, accel * volume * 7.8)
    for x in (0, -withdrawal):
        displacement = free(speed, duration, period, np.array([lo, hi]) + x)
        print("One second zero friction, free displacement from", x, displacement)
        # Check convergence with half as many samples.
        coarse = speed.reshape(6, -1, 2).mean(axis=2)
        alternate = free(coarse, duration, period, np.array([lo, hi]) + x)
        np.testing.assert_allclose(displacement, alternate, atol=1e-7, rtol=0)

    # Grant no friction in both recoil regions and near the peak.
    # Over 0.08–0.45 and 0.55–0.92 the cubic's angular acceleration
    # gives two opportunities for the staff to arrest outward travel.
    edge = 0.08 * duration
    head = radius * 3.1**2 * edge
    tail = radius * 1.4**2 * edge
    middle = 0.10 * duration
    center = accel * middle
    speed_bound = tail + accel * duration
    alpha_min = 0.6 * step / duration**2
    moment = inertia * alpha_min - 2 * radius * peak * speed_bound
    for mu in (0.07, 0.07068, 0.27952, 0.28):
        braking = mu * moment / (arm * hypot(1, mu)) - accel
        assert braking > 0 and max(tail + head, center) < braking * 0.37 * duration
        # Speed entering a pulse is at most tail. The previous pulse
        # ended with at most that speed and the intervening lock is free.
        distance = tail * (period - duration)
        distance += edge * (tail + head / 2) + (tail + head)**2 / (2 * braking)
        distance += middle * center / 2 + center**2 / (2 * braking)
        distance += edge * tail / 2
        print("mu, minimum braking, upper return at 1 s and 60 s",
              mu, braking, 6 * distance, 360 * distance)
        assert 360 * distance < withdrawal


if __name__ == "__main__":
    check()
