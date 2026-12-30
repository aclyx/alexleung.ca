// Compare long frames with millisecond steps when the crown reverses
// while the sliding pinion is free to turn. Pass an earlier mechanism.ts
// to test the control. Use --poses for the separate mesh sweep.
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

import { selectorPose } from "./selector_fixture.mjs";

const capture = process.argv.includes("--poses");
const file =
  process.argv.slice(2).find((arg) => !arg.startsWith("--")) ||
  "src/features/moonwatch/mechanism.ts";
const { advance, initialClock, keyless, pose, selectCrown, tau } = await import(
  pathToFileURL(resolve(file)).href
);
const degrees = 360 / tau;
const pitch = tau / keyless.slidingLeaves;
const views = [];
let mismatch = 0,
  slips = 0,
  jump = 0,
  step = 0,
  count = 0;
const phase = (c) => pose(c).axial.stem;
function reverse(c, t) {
  const before = phase(c);
  selectCrown(c, !c.setting, t);
  jump = Math.max(jump, Math.abs(phase(c) - before));
}
function traverse(c, start, duration) {
  const coarse = { ...c, work: { ...c.work } };
  advance(coarse, start + duration);
  let last = phase(c);
  for (let i = 1; i <= Math.ceil(duration); i++) {
    advance(c, start + Math.min(i, duration));
    const { axial, rotation, translation } =
      capture && process.argv.includes("--centred") ? selectorPose(c) : pose(c);
    assert.equal(axial.stem, axial.slidingPinion);
    assert.equal(axial.stem, axial.crown);
    if (capture) views.push({ axial, rotation, translation });
    step = Math.max(step, Math.abs(axial.stem - last));
    last = axial.stem;
  }
  const err = Math.abs(last - phase(coarse));
  mismatch = Math.max(mismatch, err);
  if (err > 1e-8) slips++;
  count++;
  return last;
}

// A stress case with repeated turns between 106 and 131 ms into
// the stroke. The setting wheel is still following the running train.
const c = initialClock();
c.speed = 900;
selectCrown(c, true, 0);
advance(c, 106);
let peak = 0;
for (let j = 0; j < 40; j++) {
  const t = 106 + 25 * j;
  const angle = traverse(c, t, 25);
  peak = Math.max(peak, Math.abs(angle));
  reverse(c, t + 25);
}
if (capture) {
  console.log(JSON.stringify(views));
} else {
  console.log(
    "Twenty cycles, peak excursion and 1 ms step in degrees",
    peak * degrees,
    step * degrees
  );
  // Stroke times obtained by inverting the cubic at the two departure
  // planes. Include both endpoints and approach from both directions.
  const a = 102.91309877323428;
  const b = 142.09853913642192;
  for (const speed of [0.01, 0.1, 1, 60, 900])
    for (const age of [0, 5, 145, 149, 150, 1200, 5000])
      for (const insert of [false, true])
        for (const inset of [0, 1e-7, 1e-6, 1e-5, 0.001, 0.1, 2, 10]) {
          const clock = initialClock(49);
          clock.speed = speed;
          const start = (age * 1000) / speed;
          if (insert) selectCrown(clock, true, start);
          selectCrown(clock, !insert, start + 320);
          let t = start + 320 + (insert ? 320 - b + inset : a + inset);
          advance(clock, t);
          const coarse = { ...clock, work: { ...clock.work } };
          const span = b - a - 2 * inset;
          for (let i = 0; i < 12; i++) {
            const before = phase(clock);
            const end = traverse(clock, t, span);
            t += span;
            advance(coarse, t);
            mismatch = Math.max(mismatch, Math.abs(end - phase(coarse)));
            // Catch unwinding a stale gap. In the partial stroke the
            // setting side moves by less than another quarter pitch.
            if (Math.abs(end - before) > 0.75 * pitch) slips++;
            reverse(clock, t);
            reverse(coarse, t);
          }
        }
  console.log(
    "Half-strokes, largest frame difference, reversal jump and largest step in degrees",
    count,
    mismatch * degrees,
    jump * degrees,
    step * degrees
  );
  assert.equal(count, 6760);
  assert.ok(jump < 1e-10 && mismatch < 1e-8 && slips === 0);
  assert.ok(peak < pitch / 2);
}
