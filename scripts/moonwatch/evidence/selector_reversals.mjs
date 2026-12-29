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
let now = 0;
function travel(setting, steps) {
  const before = pose(clock);
  selectCrown(clock, setting, now);
  const after = pose(clock);
  for (const name of ["yoke", "yokeSpring", "balanceStop", "settingLever"])
    assert.equal(after.rotation[name], before.rotation[name]);
  assert.deepEqual(
    after.translation.slidingPinion,
    before.translation.slidingPinion
  );
  for (let i = 0; i <= steps; i++) {
    if (i) advance(clock, (now += 2.5));
    const { rotation, axial, translation } = pose(clock);
    samples.push({ rotation, axial, translation });
  }
}
travel(true, 103);
travel(false, 78);
travel(true, 103);
assert.equal(clock.lift, 1);
turnCrown(clock, 15, now);
advance(clock, (now += 700));
travel(false, 95);
travel(true, 57);
travel(false, 90);
assert.equal(clock.lift, 0);
console.log(JSON.stringify(samples));
