// Preserve the actual clock state and pinion phase across a partly
// completed pull, return, re-pull, hand setting and second reversal.
import assert from "node:assert/strict";

import {
  advance,
  initialClock,
  pose,
  selectCrown,
  turnCrown,
} from "../../../src/features/moonwatch/mechanism.ts";

const clock = initialClock(36);
const samples = [];
const trace = process.argv.includes("--drive");
// Start the additional phase replay near half a winding pitch.
let now = process.argv.includes("--offset") ? 145000 : 0;
if (now) advance(clock, now);
let segment = 0;
function sample(ms) {
  const { rotation, axial, translation } = pose(clock);
  samples.push({
    rotation,
    axial,
    translation,
    ...(trace ? { segment, ms } : {}),
  });
}
function travel(setting, steps) {
  const before = pose(clock);
  selectCrown(clock, setting, now);
  const after = pose(clock);
  for (const name of [
    "yoke",
    "yokeSpring",
    "balanceStop",
    "settingLever",
    "settingBridge",
  ])
    assert.equal(after.rotation[name], before.rotation[name]);
  assert.deepEqual(
    after.translation.slidingPinion,
    before.translation.slidingPinion
  );
  const coarse = { ...clock, work: { ...clock.work } };
  advance(coarse, now + steps * 2.5);
  for (let i = 0; i <= steps; i++) {
    if (i) {
      const start = clock.releases;
      const held = setting && clock.lift === 1;
      advance(clock, (now += 2.5));
      // The playback halts at the end of the pull and resumes on
      // the first increment of insertion. This is a timing assertion.
      assert.ok(Math.abs(clock.releases - start - (held ? 0 : 0.015)) < 1e-10);
    }
    sample(i * 2.5);
  }
  for (const field of ["releases", "lift"])
    assert.ok(Math.abs(clock[field] - coarse[field]) < 1e-10);
  segment++;
}
travel(true, 103);
travel(false, 78);
travel(true, 103);
assert.equal(clock.lift, 1);
turnCrown(clock, 15, now);
if (trace) {
  const start = clock.releases;
  const held = pose(clock).rotation;
  for (let i = 1; i <= 280; i++) {
    advance(clock, (now += 2.5));
    assert.equal(clock.releases, start);
    const { balance, balanceStop } = pose(clock).rotation;
    assert.equal(balance, held.balance);
    assert.equal(balanceStop, held.balanceStop);
    sample(i * 2.5);
  }
  assert.equal(clock.offset, 15);
  segment++;
} else {
  advance(clock, (now += 700));
}
travel(false, 95);
travel(true, 57);
travel(false, 90);
assert.equal(clock.lift, 0);
console.log(JSON.stringify(samples));
