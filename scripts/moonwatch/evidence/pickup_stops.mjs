// Run from the repository root. Supply a second argument for an alternate
// mechanism.ts, e.g. a file extracted from the base of this change.
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const file = process.argv[2] || "src/features/moonwatch/mechanism.ts";
const {
  initialClock,
  advance,
  push,
  angles,
  tau,
  clutchDuration,
  toothEntry,
  selectCrown,
} = await import(pathToFileURL(resolve(file)).href);

const beat = 1000 / 6;
const entry = 1000 * clutchDuration * toothEntry;
const exit = 1000 * clutchDuration - entry;
const cadences = [24, 30, 60, 90, 120, 144];

function trace(hours, fraction, spans, pull, delta, fps) {
  const start = hours * 3600000;
  const c = initialClock();
  advance(c, start);
  let n = 0;
  for (const [i, span] of spans.entries()) {
    const begin = start + (n + fraction) * beat - entry;
    n += span;
    const last = i === spans.length - 1;
    const hack = last && pull;
    const end =
      start + (n + fraction) * beat - (hack ? 320 : exit) + (last ? delta : 0);
    assert.ok(end - begin > 580);
    push(c, "toggle", begin);
    for (let j = 1; fps && begin + (j * 1000) / fps < end; j++)
      advance(c, begin + (j * 1000) / fps);
    if (hack) selectCrown(c, true, end);
    else push(c, "toggle", end);
    advance(c, end + 800);
    n += 7;
  }
  return [c.recorded, (angles(c).counter * 30) / tau];
}

function replay(rows) {
  let cases = 0;
  let changes = 0;
  let maxTravel = 0;
  let maxPitch = 0;
  for (const row of rows) {
    const reference = trace(...row, 0);
    for (const rate of cadences) {
      const [travel, pitch] = trace(...row, rate);
      cases++;
      if (Math.abs(pitch - reference[1]) > 0.1) changes++;
      maxTravel = Math.max(maxTravel, Math.abs(travel - reference[0]));
      maxPitch = Math.max(maxPitch, Math.abs(pitch - reference[1]));
    }
  }
  console.log({ cases, changes, maxTravel, maxPitch });
  return maxPitch;
}

const hours = [1, 4, 8, 12, 20, 30, 36, 41, 45, 49];
const timed = [];
for (const h of [0, ...hours])
  for (let i = 1; i < 20; i++)
    timed.push([h, 0.96 + (i * 0.04) / 20, [359], false, 0]);

const combined = [];
for (const h of hours)
  for (const t of [0.97, 0.98, 0.99])
    for (const pull of [false, true])
      for (const delta of [-0.001, 0, 0.001])
        for (const spans of [[359], [342, 7, 5, 5], [314, ...Array(9).fill(5)]])
          combined.push([h, t, spans, pull, delta]);

const errors = [replay(timed), replay(combined)];
assert.ok(errors.every((e) => e < 1e-8));
