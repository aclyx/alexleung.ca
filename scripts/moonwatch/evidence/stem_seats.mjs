// Half pitches at the three possible interruptions of a 15-minute turn.
// Check exact ties, both neighboring choices and the unwrapped travel
// through six strokes on a paused train. Pass the old module as a control.
// With --poses emit a millisecond replay of one round trip for FCL.
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const m = await import(
  pathToFileURL(
    resolve(
      process.argv.slice(2).find((arg) => !arg.startsWith("--")) ||
        "src/features/moonwatch/mechanism.ts"
    )
  ).href
);
const poses = process.argv.includes("--poses");
const pitch = m.tau / m.keyless.slidingLeaves;
const samples = [];
let attempts = 0,
  slips = 0,
  maxerr = 0,
  maxjump = 0,
  maxstep = 0,
  pitchCases = 0,
  nonTies = 0,
  held = 0,
  peakTravel = 0,
  mismatches = 0;
for (const start of poses ? [0] : [0, 48 * 3600 * 1000])
  for (const sign of [-1, 1])
    for (const part of [2.5, 7.5, 12.5])
      for (const d of poses ? [0] : [-1e-8, 0, 1e-8])
        for (const hz of poses ? [120] : [0, 24, 60, 90, 120, 144, 240, 1000]) {
          const c = m.initialClock();
          c.paused = true;
          m.selectCrown(c, true, start);
          const initial = start + 320;
          m.turnCrown(c, sign * 15, initial);
          const end = initial + ((part + 5 * d) * 1000) / 24;
          if (hz)
            for (let i = 1; initial + (i * 1000) / hz < end; i++)
              m.advance(c, initial + (i * 1000) / hz);
          m.advance(c, end);
          const first = m.pose(c);
          const offset = (sign * (part + 5 * d)) / 5;
          const home = sign * (Math.floor(part / 5) + Number(d > 0));
          maxerr = Math.max(
            maxerr,
            Math.abs(first.axial.stem / pitch - offset)
          );
          let last = first.axial.stem;
          const dt = poses ? 1 : 40;
          const prior = [];
          for (let j = 0; j < (poses ? 2 : 6); j++) {
            const out = Boolean(j % 2);
            const t = end + 320 * j;
            m.selectCrown(c, out, t);
            maxjump = Math.max(maxjump, Math.abs(m.pose(c).axial.stem - last));
            const previous = last;
            for (let i = dt; i <= 320; i += dt) {
              m.advance(c, t + i);
              const { rotation, translation, axial } = m.pose(c);
              if (poses) samples.push({ rotation, translation, axial });
              assert.equal(axial.stem, axial.slidingPinion);
              assert.equal(axial.stem, axial.crown);
              assert.equal(c.releases, 0);
              assert.equal(c.offset, c.offsetTarget);
              assert.equal(c.turns, 0);
              const k = out ? 320 - i : i;
              if (j === 0) prior[k] = axial.stem;
              if (k !== 0 && Math.abs(prior[k] - axial.stem) > 1e-9)
                mismatches++;
              maxstep = Math.max(maxstep, Math.abs(axial.stem - last));
              last = axial.stem;
            }
            peakTravel = Math.max(peakTravel, Math.abs(last - previous));
            if (Math.abs(last / pitch - (out ? offset : home)) > 1e-9) slips++;
            if (m.crownStage(c).held) held++;
            attempts++;
            if (!d) pitchCases++;
            else nonTies++;
          }
        }
if (poses) console.log(JSON.stringify(samples));
else {
  console.log({
    attempts,
    pitchCases,
    nonTies,
    slips,
    held,
    maxerr,
    maxjump,
    maxstep,
    mismatches,
    peakTravel,
  });
  assert(maxerr < 1e-9);
  assert.equal(attempts, 1728);
  assert.equal(held, attempts / 2);
  assert.equal(slips, 0);
  assert.equal(mismatches, 0);
  assert(maxjump < 1e-9);
  assert(peakTravel < pitch / 2 + 1e-9);
}
