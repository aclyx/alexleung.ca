// Preserve the actual clock state and pinion phase across a partly
// completed pull, return, re-pull, hand setting and second reversal.
import assert from "node:assert/strict";

import {
  advance,
  initialClock,
  selectCrown,
  turnCrown,
} from "../../../src/features/moonwatch/mechanism.ts";
import { selectorPose as pose } from "./selector_fixture.mjs";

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
// A separate replay through one pitch of the 12-leaf sliding pinion.
// Reverse the setting turn at full pull, keeping the balance phase fixed.
if (process.argv.includes("--roll")) {
  const trial = { ...clock, work: { ...clock.work } };
  const phases = [pose(trial)];
  const duration = (5 * 1000) / 24;
  let t = now;
  for (const sign of [1, -1]) {
    turnCrown(trial, sign * 5, t);
    for (let i = 1; i <= 15; i++) {
      advance(trial, t + (i * duration) / 15);
      phases.push(pose(trial));
      assert.equal(trial.releases, clock.releases);
    }
    t += duration;
  }
  assert.ok(Math.abs(trial.offset) < 1e-10);
  for (let i = 0; i <= 15; i++) {
    const a = phases[i];
    const b = phases[30 - i];
    const roll = a.axial.slidingPinion;
    assert.ok(Math.abs(roll - b.axial.slidingPinion) < 1e-10);
    assert.ok(
      Math.abs(roll - phases[0].axial.slidingPinion - (i * Math.PI) / 90) <
        1e-10
    );
    assert.ok(
      Math.abs(a.rotation.settingGear - b.rotation.settingGear) < 1e-10
    );
    assert.equal(a.rotation.balance, phases[0].rotation.balance);
    assert.equal(a.rotation.balanceStop, b.rotation.balanceStop);
  }
  console.log(JSON.stringify(phases.slice(0, 16)));
}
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
if (!process.argv.includes("--roll")) console.log(JSON.stringify(samples));
