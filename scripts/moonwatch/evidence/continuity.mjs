// Run from either checkout to compare identical presses on the live clock.
// This larger sweep stays outside the unit suite and build.
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const { advance, initialClock, pose, push, selectCrown, tau } = await import(
  pathToFileURL(resolve("src/features/moonwatch/mechanism.ts"))
);
const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const deg = (a) => (wrap(a) * 360) / tau;

function reset(speed, stop, queued = false) {
  const c = initialClock();
  c.speed = speed;
  push(c, "toggle", 0);
  push(c, "toggle", stop);
  const t = stop + (queued ? 350 : 700);
  if (queued) {
    push(c, "reset", stop + 330);
    assert.equal(c.pending, "reset");
    advance(c, t - 0.0001);
  } else advance(c, t);
  const held = pose(c).rotation;
  if (queued) advance(c, t);
  else push(c, "reset", t);
  assert.equal(c.status, "Ready");
  return { c, held, t };
}
function hours() {
  const jumps = [];
  for (const speed of [1, 900])
    for (const queued of [false, true])
      for (let h = 1; h <= 49; h++) {
        const { c, held } = reset(speed, (h * 3600000) / speed, queued);
        const r = pose(c).rotation;
        assert(Math.abs(deg(r.hourRecorder - held.hourRecorder)) < 1e-6);
        jumps.push(deg(r.hourClutch - held.hourClutch));
      }
  const { c, held } = reset(900, 28000);
  const { c: heart, t } = reset(1, 22200000);
  advance(heart, t + 96.6585);
  const a = pose(heart).rotation;
  advance(heart, t + 96.658501);
  return {
    samples: jumps.length,
    jumps: jumps.filter((x) => Math.abs(x) > 1e-6).length,
    pinionAtReset: deg(pose(c).rotation.hourClutch - held.hourClutch),
    heartAcrossOldJump: deg(pose(heart).rotation.hours - a.hours),
  };
}

function transfer(stop) {
  const { c, held, t } = reset(1, stop);
  let prev = held,
    peak = 0;
  // Include all of the rear hammer's descent in 0.1 ms steps.
  for (let i = 0; i <= 400; i++) {
    advance(c, t + (i ? 40 + i / 10 : 0));
    const r = pose(c).rotation;
    const residual = deg(
      r.transfer - prev.transfer + 1.5 * wrap(r.counter - prev.counter)
    );
    peak = Math.max(peak, Math.abs(residual));
    prev = r;
  }
  return peak;
}
function minutes() {
  const errors = Array.from({ length: 30 }, (_, i) =>
    transfer(i * 60000 + 1200)
  );
  const nearby = [];
  for (const minute of [15, 16, 45, 46, 75, 76])
    for (let beat = -8; beat <= 0; beat++)
      nearby.push(transfer(minute * 60000 + (beat * 1000) / 6));
  return {
    at15: errors[15],
    failingIndexes: errors.flatMap((e, i) => (e > 1e-6 ? [i] : [])),
    nearbyFails: nearby.filter((e) => e > 1e-6).length,
    nearbyStops: nearby.length,
  };
}
function crown(repull) {
  let samples = 0,
    jumps = 0,
    max = 0;
  // One mid-beat start for each of the 1,800 beats in a stem pitch.
  for (const speed of [0.1, 1, 60])
    for (let delay = 40; delay <= 320; delay += 20)
      for (let i = 0; i < 1800; i++) {
        const c = initialClock(36);
        c.speed = speed;
        const t = ((i + 0.5) * 1000) / (6 * speed) + (repull ? 320 : 0);
        if (repull) selectCrown(c, true, t - 320);
        selectCrown(c, !repull, t);
        advance(c, t + delay);
        const a = pose(c);
        selectCrown(c, repull, c.last);
        const b = pose(c);
        assert.equal(a.axial.windingPinion, b.axial.windingPinion);
        assert.deepEqual(
          a.translation.slidingPinion,
          b.translation.slidingPinion
        );
        const delta = Math.abs(deg(b.axial.crown - a.axial.crown));
        max = Math.max(max, delta);
        if (delta > 1e-6) jumps++;
        samples++;
        advance(c, c.last + 400);
        const { axial, rotation } = pose(c);
        const phase = repull
          ? axial.slidingPinion * 12 + rotation.settingGear * 14
          : (axial.slidingPinion - axial.windingPinion) * 12;
        assert(Math.abs(deg(phase)) < 1e-6);
      }
  return { samples, jumps, max };
}

console.log(
  JSON.stringify(
    {
      hours: hours(),
      minutes: minutes(),
      pushBack: crown(false),
      pullAgain: crown(true),
    },
    null,
    2
  )
);
