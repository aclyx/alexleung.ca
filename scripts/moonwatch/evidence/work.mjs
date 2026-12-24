// Run from the project root with Node 24. Work is normalized to one
// barrel revolution under mean torque. These are model checks only.
import assert from "node:assert/strict";

import {
  advance,
  energy,
  fullWind,
  fullyWound,
  impulseWindow,
  initialClock,
  loads,
  pose,
  push,
  reserveSeconds,
  turnCrown,
} from "../../../src/features/moonwatch/mechanism.ts";

const names = [
  "barrel",
  "hour",
  "minute",
  "second",
  "sweep",
  "minutes",
  "hours",
];
const close = (actual, expected, label) =>
  assert.ok(
    Math.abs(actual - expected) < 1e-6,
    label + " " + actual + " vs " + expected
  );
// Independent ratios for the 14-leaf winding pinion, 56-tooth ratchet
// and the 86:12 barrel-to-centre pair. A preloaded demonstration has
// the nominal 50 hours. A wind from empty can retain only whole pitches.
const beatHz = 6;
const releasesPerBarrel = (3600 * beatHz * 86) / 12;
const nominalSeconds = 50 * 3600;
const grossPitches = (nominalSeconds * beatHz * 56) / releasesPerBarrel;
const seatedPitches = Math.floor(grossPitches);
const seatedReleases = (seatedPitches * releasesPerBarrel) / 56;
const stopSeconds = seatedReleases / beatHz;
const fillMs = (1000 * grossPitches) / (14 * 4);
const tau = 2 * Math.PI;
// Integrate the model's linear torque independently over the release.
// The spring already drove the train while the crown was turning.
const capacity = grossPitches / 56;
const spentAtRelease = (fillMs * beatHz) / (1000 * releasesPerBarrel);
const kickback = (grossPitches - seatedPitches) / 56;
const meanTurns = capacity - spentAtRelease - kickback / 2;
const returned =
  kickback * (loads.preload + (loads.rise * meanTurns) / capacity);
const input =
  capacity *
  (loads.preload + (loads.rise * (capacity - spentAtRelease)) / (2 * capacity));
assert.equal(seatedPitches, 390);
close(fullWind * 14, grossPitches, "command length");

// The energy clock counts the entire fractional beat. The train moves
// during only the final 4% of a beat, following a cubic smoothstep.
function checkHands(c, base, releases, timing) {
  const whole = Math.floor(releases);
  const t = Math.max(0, 1 - (1 - (releases - whole)) / impulseWindow);
  const travel = whole + t * t * (3 - 2 * t);
  const seconds = travel / beatHz;
  const elapsed = timing ? seconds : 0;
  // Every checkpoint here is on a completed minute or well outside
  // the runner finger's brief pickup interval before the next minute.
  const expected = [
    -travel / releasesPerBarrel,
    seconds / 43200,
    seconds / 3600,
    seconds / 60,
    elapsed / 60,
    Math.floor(elapsed / 60) / 30,
    elapsed / 43200,
  ];
  const r = pose(c).rotation;
  const angles = names.map((k) => (r[k] - base[k]) / tau);
  angles.forEach((a, i) => close(a, expected[i], names[i]));
  close(c.recorded, timing ? travel : 0, "transmitted travel");
  return angles;
}

function checkWork(c, releases) {
  const e = energy(c);
  const w = c.work;
  close(e.residual, 0, "work");
  assert.ok(e.margin > 0);
  close(c.releases, releases, "releases");
  const output = releases / releasesPerBarrel;
  close(w.train / loads.train, output, "train work");
  close(
    w.recorder / loads.recorder + w.slip / loads.slip,
    output,
    "hour branch work"
  );
  return e;
}

// Control case. A full preload needs no crown turn or terminal rollback.
{
  const c = initialClock(50);
  const base = pose(c).rotation;
  close(reserveSeconds(c), nominalSeconds, "nominal reserve");
  const earlier = structuredClone(c);
  advance(earlier, stopSeconds * 1000);
  assert.ok(!earlier.paused);
  close(
    reserveSeconds(earlier),
    nominalSeconds - stopSeconds,
    "preload still running"
  );
  checkHands(earlier, base, seatedReleases, false);
  advance(c, nominalSeconds * 1000);
  assert.ok(c.paused);
  close(reserveSeconds(c), 0, "preload exhausted");
  close(c.work.input, 0, "unwound crown");
  close(c.work.returned, 0, "no preload return");
  checkWork(c, nominalSeconds * beatHz);
  checkHands(c, base, nominalSeconds * beatHz, false);
}

console.log(
  [
    "timing",
    "speed",
    "seconds",
    "releases",
    "reserve_s",
    "stored",
    "input",
    "returned",
    "train",
    "recorder",
    "slip",
    "impulse",
    "residual",
    "margin",
    "margin_preload_minus10pct",
    "margin_load_plus10pct",
    ...names.map((n) => n + "_turns"),
  ].join(",")
);
for (const timing of [false, true])
  for (const speed of [0.01, 0.1, 1, 60, 900]) {
    const c = initialClock(0);
    if (timing) push(c, "toggle", 0);
    const base = pose(c).rotation;
    // Hold operator speed fixed while winding, then vary playback.
    turnCrown(c, fullWind, 0);
    // One millisecond before release the click is still lifted and
    // the arbor has travelled past the final seat. The command spends
    // its full duration even though the incomplete pitch comes back.
    advance(c, fillMs - 1);
    close(c.turns * 14, grossPitches - (4 * 14) / 1000, "before crown release");
    assert.ok(c.turns * 14 > seatedPitches);
    assert.ok(pose(c).rotation.click > base.click);
    close(c.work.returned, 0, "still winding");
    advance(c, fillMs);
    const seated = pose(c).rotation;
    close(c.turnsTarget, c.turns, "finished command");
    close(c.turns * 14, seatedPitches, "winding pinion");
    for (const k of ["arbor", "ratchet"])
      close(((base[k] - seated[k]) * 56) / tau, seatedPitches, k);
    close(seated.click, base.click, "click seated");
    assert.ok(fullyWound(c));
    close(c.work.input, input, "gross work");
    close(c.work.returned, returned, "work returned on release");
    checkWork(c, (fillMs * beatHz) / 1000);
    close(
      reserveSeconds(c),
      stopSeconds - fillMs / 1000,
      "reserve after release"
    );

    c.speed = speed;
    // Allow a few nanoseconds for division by speed at an exact boundary.
    const timeAt = (seconds) =>
      fillMs + (seconds * 1000 - fillMs + 0.00001) / speed;
    for (let h = 1; h <= 50; h++) {
      const seconds = Math.min(h * 3600, stopSeconds);
      const releases = seconds * beatHz;
      if (h === 50) {
        // Resolve the last moving half-tooth before the spring empties
        // in the stationary part of the following beat.
        const mid = Math.floor(seatedReleases) - impulseWindow / 2;
        advance(c, fillMs + ((mid * 1000) / beatHz - fillMs) / speed);
        assert.ok(!c.paused);
        checkWork(c, mid);
        checkHands(c, base, mid, timing);
      }
      advance(c, timeAt(seconds));
      const e = checkWork(c, releases);
      const w = c.work;
      close(w.returned, returned, "one return");
      close(reserveSeconds(c), stopSeconds - seconds, "reserve");
      assert.equal(c.paused, h === 50);
      const angles = checkHands(c, base, releases, timing);
      console.log(
        [
          Number(timing),
          speed,
          seconds,
          c.releases,
          reserveSeconds(c),
          e.stored,
          w.input,
          w.returned,
          w.train,
          w.recorder,
          w.slip,
          w.impulse,
          e.residual,
          e.margin,
          e.margin - loads.preload * 0.1,
          e.margin - e.load * 0.1,
          ...angles,
        ].join(",")
      );
    }
    const frozen = pose(c).rotation;
    advance(c, c.last + 3600000 / speed);
    checkWork(c, seatedReleases);
    close(reserveSeconds(c), 0, "exhausted");
    for (const k of names)
      close(pose(c).rotation[k], frozen[k], k + " after exhaustion");
  }
