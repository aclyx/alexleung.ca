// Run from the repository root. An optional path selects a different revision.
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const file = process.argv[2] || "src/features/moonwatch/mechanism.ts";
const {
  advance,
  angles,
  initialClock,
  push,
  inspectMinute,
  minuteInspection,
  tau,
  toothEntry,
  clutchDuration,
} = await import(pathToFileURL(resolve(file)).href);
const beat = 1000 / 6;
let trials = 0,
  missed = 0,
  unfinished = 0,
  crestError = 0,
  seatError = 0;
for (const speed of [0.01, 0.1, 1, 60, 900]) {
  for (const age of [0.01, 1, 4, 16, 24, 36, 49]) {
    const start = age * 3600000;
    for (let i = 0; i < 200; i++) {
      const c = initialClock();
      advance(c, start);
      const press =
        start + (0.96 + i * 0.0002) * beat - toothEntry * clutchDuration * 1000;
      push(c, "toggle", press);
      const now = press + 1000;
      advance(c, now);
      c.speed = speed;
      inspectMinute(c, now, 1);
      const step = minuteInspection(c);
      if (!step?.halfway || !step.finish) missed++;
      crestError = Math.max(
        crestError,
        Math.abs((angles(c).counter * 30) / tau - 0.5)
      );
      assert.ok(c.paused && c.last === now);
      inspectMinute(c, now, 1);
      const error = Math.abs((angles(c).counter * 30) / tau - 1);
      if (error >= 1e-8) unfinished++;
      seatError = Math.max(seatError, error);
      assert.ok(c.paused && c.last === now);
      trials++;
    }
  }
}
console.log({ trials, missed, unfinished, crestError, seatError });
assert.equal(missed, 0);
assert.equal(unfinished, 0);
