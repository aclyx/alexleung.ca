// Run from the repository root. Compare single display frames with short
// frames spanning the same lock, recoil and release at every viewer rate.
import assert from "node:assert/strict";

import {
  advance,
  angles,
  clutchDuration,
  impulseWindow,
  initialClock,
  push,
  tau,
  toothEntry,
} from "../../../src/features/moonwatch/mechanism.ts";

const beat = 1000 / 6;
const engagement = 1000 * clutchDuration * toothEntry;
const copy = (c) => ({ ...c, work: { ...c.work } });
let cases = 0;
let pairs = 0;
let worst = 0;
for (let phase = 0; phase < 9; phase++) {
  for (let step = 1; step < 50; step++) {
    const entry = (phase + 1 - impulseWindow * (1 - step / 50)) * beat;
    for (const speed of [0.01, 0.1, 1, 60, 900]) {
      const c = initialClock(36);
      push(c, "toggle", entry - engagement);
      // Complete the start at normal speed. Keep exactly the same
      // starting phase when changing the rate on the running train.
      const change = 1800;
      advance(c, change);
      assert.equal(c.engaged, 1);
      c.speed = speed;
      const at = (time) => change + (time - change) / speed;
      const lock = (phase + 360) * beat;
      advance(c, at(lock - 2 * beat));
      const start = copy(c);
      for (let n = -10; n <= 120; n++) {
        const t = at(lock + (n * beat) / 100);
        const single = copy(start);
        advance(single, t);
        advance(c, t);
        const fine = angles(c);
        const coarse = angles(single);
        for (const part of ["runner", "counter", "transfer", "runnerRim"]) {
          const error = Math.abs(fine[part] - coarse[part]);
          worst = Math.max(worst, error);
          assert.ok(
            error < 1e-7,
            JSON.stringify({ phase, step, speed, n, part, error })
          );
        }
        pairs++;
      }
      // A complete lap ends at the original engagement point inside
      // the impulse. Check the full register and the 12-hour rollover.
      for (const lap of [1, 2, 30, 719, 720]) {
        const check = copy(start);
        advance(check, at(entry + lap * 60000));
        const r = angles(check);
        assert.ok(Math.abs(r.runner / tau - lap) < 1e-7);
        assert.ok(Math.abs((r.counter * 30) / tau - lap) < 1e-7);
        assert.ok(Math.abs((-r.transfer * 20) / tau - lap) < 1e-7);
      }
      cases++;
    }
  }
}
console.log({ cases, pairs, worst });
