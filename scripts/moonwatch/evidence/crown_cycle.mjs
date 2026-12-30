// Deliberately straddle pickup, clutch and selector transitions.
// Compare advancing directly to an action with eleven frame slices.
import assert from "node:assert/strict";

import {
  advance,
  clutchDuration,
  crownStage,
  initialClock,
  pose,
  push,
  selectCrown,
  toothEntry,
  turnCrown,
} from "../../../src/features/moonwatch/mechanism.ts";

function play(clock, [action, time, argument], slices) {
  const start = clock.last;
  for (let i = 1; i < slices; i++)
    advance(clock, start + ((time - start) * i) / slices);
  switch (action) {
    case "crown":
      return selectCrown(clock, argument, time);
    case "wind":
      return turnCrown(clock, argument, time);
    case "wait":
      return advance(clock, time);
    default:
      return push(clock, action, time);
  }
}
let seed = 41;
function draw() {
  seed = (1664525 * seed + 1013904223) >>> 0;
  return seed / 2 ** 32;
}
const speeds = [0.01, 0.1, 1, 60, 900];
let actions = 0;
let reversals = 0;
const errors = { counter: 0, runner: 0, balanceStop: 0, recorded: 0 };
for (let i = 0; i < 8000; i++) {
  const speed = speeds[i % speeds.length];
  const start = draw() * 3600000 * 48;
  const direct = initialClock(50),
    sliced = initialClock(50);
  for (const c of [direct, sliced]) {
    advance(c, start);
    c.speed = speed;
  }
  let time = start + draw() * 1000;
  const commands = [["toggle", time]];
  time +=
    1000 *
    ((clutchDuration * toothEntry) / Math.min(speed, 1) +
      (352 + draw() * 9) / 6 / speed);
  for (let j = 0; j < 15; j++) {
    const r = draw();
    const op =
      r < 0.34
        ? "toggle"
        : r < 0.48
          ? "reset"
          : r < 0.76
            ? "crown"
            : r < 0.83
              ? "wind"
              : "wait";
    commands.push([op, time, op === "crown" ? draw() < 0.5 : 1]);
    time += (draw() * (draw() < 0.7 ? 350 : 1300)) / Math.min(speed, 1);
  }
  for (const cmd of commands) {
    const setting = direct.setting;
    play(direct, cmd, 1);
    play(sliced, cmd, 11);
    const x = pose(direct).rotation,
      y = pose(sliced).rotation;
    if (direct.setting !== setting && direct.lift > 0 && direct.lift < 1)
      reversals++;
    assert.equal(direct.status, sliced.status);
    assert.deepEqual(crownStage(direct), crownStage(sliced));
    for (const key of Object.keys(errors)) {
      const d =
        key === "recorded"
          ? Math.abs(direct.recorded - sliced.recorded)
          : Math.abs(x[key] - y[key]);
      assert.ok(d < 1e-7, JSON.stringify({ key, i, cmd, d, speed }));
      errors[key] = Math.max(errors[key], d);
    }
    actions++;
  }
}
assert.equal(actions, 128000);
assert.ok(reversals > 0);
console.log({ actions, reversals, errors });
