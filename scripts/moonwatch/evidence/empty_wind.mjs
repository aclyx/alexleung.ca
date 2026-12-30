// Run at the checkout root. Pass a previous mechanism.ts to test the negative control.
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const file = process.argv[2] || "src/features/moonwatch/mechanism.ts";
const {
  advance,
  initialClock,
  angles,
  push,
  turnCrown,
  reserveSeconds,
  selectCrown,
  tau,
} = await import(pathToFileURL(resolve(file)).href);
const pitch = (c) => (angles(c).counter * 30) / tau;
const held = 60000;
const cases = [
  // Start, time of the full pull, release duration before depletion, expected side.
  [54, 59850, 0, "before"],
  [0, 59850, 0, "crest"],
  [54, held, 0, "after"],
  [54, held - 5, 5, "after"],
  [54, held - 40, 40, "after"],
  [54, held, 30, "after"],
  [54, held + 20, -20, "after"],
  [0, held, 0, "seated"],
];
function run(row, stop, reverse, rate, speed, queue) {
  const [start, t, depletion, side] = row;
  const c = initialClock((t + depletion) / 3600000);
  push(c, "toggle", start);
  selectCrown(c, true, t - 320);
  function step(at) {
    while (rate && c.last + 1000 / rate < at - 1e-7)
      advance(c, c.last + 1000 / rate);
    advance(c, at);
  }
  step(t);
  assert.ok(Math.abs(c.lift - 1) < 1e-12);
  selectCrown(c, false, t);
  if (stop) push(c, "toggle", t);
  c.speed = speed;
  if (queue) turnCrown(c, 1, t);
  const points = [];
  for (const ms of [0, 10, 20, 40, 55, 75, 100, 140, 220, 300, 319]) {
    step(t + ms);
    if (reverse && ms === reverse) selectCrown(c, true, t + ms);
    assert.equal(c.turns, 0);
    const a = angles(c);
    assert.ok(Math.abs(a.counter * 30 + a.transfer * 20) < 1e-9);
    points.push([c.recorded, c.releases, pitch(c)]);
  }
  if (!reverse && queue) {
    assert.equal(c.paused, false);
    step(t + 800);
    assert.ok(c.turns > 0.99 && reserveSeconds(c) > 0);
    assert.ok(c.releases > points.at(-1)[1]);
    if (stop && speed === 1) assert.equal(c.recorded, points.at(-1)[0]);
  } else if (reverse) {
    assert.equal(c.turnsTarget, 0);
    step(t + 800);
    assert.equal(c.turns, 0);
    assert.ok(Math.abs(c.lift - 1) < 1e-12);
  }
  if (speed === 1 && !queue) {
    const last = points.at(-1)[2];
    if (side === "after" || side === "seated")
      assert.ok(Math.abs(last - 1) < 1e-8);
    if (side === "before") assert.ok(last < 0.5);
    if (side === "crest") assert.ok(Math.abs(last - 0.5) < 1e-8);
  }
  return points;
}
let n = 0,
  bad = 0,
  worst = 0,
  split = 0,
  example;
for (const row of cases)
  for (const stop of [false, true])
    for (const reverse of [0, 20, 140])
      for (const speed of [1, 0.01, 0.1, 60, 900]) {
        const ref = run(row, stop, reverse, 0, speed, false);
        const direct = run(row, stop, reverse, 0, speed, true);
        for (const rate of [0, 24, 60, 144]) {
          const trial = rate
            ? run(row, stop, reverse, rate, speed, true)
            : direct;
          const err = Math.max(
            ...trial.map(([recorded, releases, f], i) => {
              const [a, b, g] = ref[i];
              assert.ok(
                Math.max(Math.abs(recorded - a), Math.abs(releases - b)) < 1e-8
              );
              split = Math.max(split, Math.abs(direct[i][2] - f));
              return Math.abs(f - g);
            })
          );
          n++;
          if (err > 1e-8) bad++;
          if (err > worst) {
            example = { row, stop, reverse, rate, speed };
            worst = err;
          }
        }
      }
console.log({ n, bad, worst, split, example });
assert.ok(split < 1e-8 && worst < 1e-8);
