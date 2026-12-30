// Feed the exported mesh checks actual (unwrapped) motion, in order.
// The hand correction is prescribed. This cannot measure friction torque.
import assert from "node:assert/strict";

import {
  advance,
  initialClock,
  pose,
  push,
  selectCrown,
  tau,
  turnCrown,
} from "../../../src/features/moonwatch/mechanism.ts";

const c = initialClock(36);
const initial = pose(c).rotation;
const samples = [];
function close(a, b) {
  assert(Math.abs(a - b) < 1e-9, [c.last, a, b].join(" "));
}
function sample(time) {
  advance(c, time);
  const r = pose(c).rotation;
  close(r.minute - initial.minute, r.cannon);
  close(r.hour - initial.hour, r.hourWheel);
  close(r.cannon - r.center, (tau * c.offset) / 60);
  close(r.motion * 3, -r.cannon);
  close(r.hourWheel * 12, r.cannon);
  // The staff follows the heart, including while the released rim
  // takes up its separate tooth registration.
  close(r.sweep, r.heart);
  samples.push([r.cannon, r.motion, r.hourWheel]);
  return r;
}
function sweep(ms, intervals) {
  const start = c.last;
  let end;
  for (let i = 1; i <= intervals; i++)
    end = sample(start + (ms * i) / intervals);
  return end;
}

// Follow a complete hour-hand turn. On the return the stem must be
// able to back-drive both pairs while the going train is stationary.
sample(0);
close(sweep(43200000, 720).hourWheel, tau);
selectCrown(c, true, c.last);
const held = sweep(320, 32);
for (const minutes of [720, -720, 11.25, -2.5]) {
  const start = c.offset;
  turnCrown(c, minutes, c.last);
  const end = sweep((1000 * Math.abs(minutes)) / 24, 720);
  close(end.center, held.center);
  close(end.fourth, held.fourth);
  close(c.offset - start, minutes);
}
// Interrupt a setting turn and reverse the selector halfway through.
turnCrown(c, -60, c.last);
sweep(125, 12);
const offset = c.offset;
for (const [pulled, ms] of [
  [false, 160],
  [true, 160],
  [false, 320],
]) {
  selectCrown(c, pulled, c.last);
  sweep(ms, ms / 10);
  close(c.offset, offset);
}
const released = sweep(2000, 60);
assert(released.center > held.center);
for (const elapsed of [27500, 41800]) {
  push(c, "toggle", c.last);
  sweep(elapsed, 100);
  push(c, "toggle", c.last);
  sweep(500, 50);
  const stop = sample(c.last);
  assert(Math.abs(stop.sweep) > 1);
  push(c, "reset", c.last);
  const reset = sweep(700, 140);
  close(reset.sweep, 0);
  close(c.offset, offset);
  assert(reset.cannon > stop.cannon);
}
console.log(JSON.stringify(samples));
