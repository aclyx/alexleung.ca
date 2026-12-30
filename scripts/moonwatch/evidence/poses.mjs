// Generate a repeatable set of transforms from the same functions as WebGL.
import {
  advance,
  balanceRibbon,
  clickAngle,
  clickSpringAngle,
  followerAngle,
  hairspring,
  hookRegistration,
  hourSeatAngle,
  impulseWindow,
  initialClock,
  jumperAngle,
  keyless,
  minuteIndex,
  minutePosition,
  minuteSeatAngle,
  push,
  rearSeat,
  rearSeatAngle,
  resetTime,
  ribbonIndices,
  seat,
  selectCrown,
  switchArc,
  tau,
  turnCrown,
} from "../../../src/features/moonwatch/mechanism.ts";
import { selectorPose as modelPose } from "./selector_fixture.mjs";

function pose(c) {
  const frame = modelPose(c);
  if (process.argv.includes("--mounts")) {
    return { ...frame, hookIndex: hookRegistration(c.preload) };
  }
  return frame;
}
const frames = {};
const clock = initialClock();
function sample(label, ms) {
  advance(clock, ms);
  frames[label] = pose(clock);
}
sample("ready", 0);
sample("free", 1188);
push(clock, "toggle", 1188);
for (let i = 0; i <= 20; i++) sample("enter" + i, 1188 + 10 * i);
for (let i = 0; i < 360; i++) sample("run" + i, 1388 + (i * 1000) / 6);
push(clock, "toggle", 61412);
for (let i = 0; i <= 20; i++) sample("leave" + i, 61412 + 10 * i);
sample("held", 63220);
push(clock, "toggle", 63220);
sample("resume", 63980);
push(clock, "toggle", 64000);
sample("lift", 64250);
push(clock, "reset", 64250);
sample("reset", 64250 + 1000 * resetTime(0.35));
sample("zero", 64850);
for (let i = 0; i < 36; i++) sample("balance" + i, 65000 + (i * 1000) / 108);
for (let i = 0; i < 36; i++) sample("hour" + i, 66000 + 1200000 * i);
// 80/360 repeats its drive tooth alignment every nine beats. Sweep both
// directions from these nine phases at each playback speed.
const clutch = {};
for (const speed of [0.1, 1, 60]) {
  for (let i = 0; i < 9; i++) {
    const c = initialClock();
    const begin = (1000 * i) / 6 + 131;
    advance(c, begin);
    c.speed = speed;
    for (const [name, start] of [
      ["enter", begin],
      ["leave", begin + 1000 / Math.min(speed, 1)],
    ]) {
      push(c, "toggle", start);
      for (let step = 0; step <= 40; step++) {
        advance(c, start + (5 * step) / Math.min(speed, 1));
        clutch[[speed, i, name, step].join("/")] = pose(c);
      }
    }
  }
}
const controls = {};
const demo = initialClock(36);
function movement(name, start, n) {
  for (let i = 0; i <= n; i++) {
    // Assembly landmarks such as zero47 denote fractions of the
    // geometric stroke. Keep the hour hammer seated at that landmark.
    const ms = name === "zero" ? 1000 * resetTime(i / n) : i * 10;
    advance(demo, start + ms);
    controls[name + i] = pose(demo);
  }
}
turnCrown(demo, 1, 0);
movement("wind", 0, 50);
selectCrown(demo, true, 600);
movement("pull", 600, 32);
turnCrown(demo, 15, 1000);
movement("set", 1000, 65);
selectCrown(demo, false, 1700);
movement("in", 1700, 32);
push(demo, "toggle", 2100);
movement("start", 2100, 58);
push(demo, "toggle", 79175);
movement("stop", 79175, 58);
push(demo, "reset", 80150);
movement("zero", 80150, 58);
const contact = Array.from({ length: 401 }, (_, i) => [
  (-switchArc * i) / 400,
  followerAngle(i / 400),
]);
// Sample a full balance oscillation and all 360 positions of the finger
// independently from the assembled snapshots.
const sampling = initialClock();
push(sampling, "toggle", 0);
const clearance = Array.from({ length: 721 }, (_, i) => {
  advance(sampling, 1000 + (i * 1000) / 2160);
  const { fork, escape, roller } = pose(sampling).rotation;
  const finger = (tau * i) / 720;
  return {
    fork,
    escape,
    roller,
    finger,
    transfer: (-minutePosition(finger) * tau) / minuteIndex.leaves,
  };
});
// Resolve the pickup and release, including the reset of a partially
// indexed register. Sample within the short motion of each beat.
if (process.argv.includes("--minute")) {
  const c = initialClock(36);
  push(c, "toggle", 0);
  for (let beat = 350; beat < 360; beat++) {
    const n = beat === 359 ? 64 : 8;
    for (let i = 0; i <= n; i++) {
      advance(c, ((beat + 1 - impulseWindow * (1 - i / n)) * 1000) / 6);
      frames["minuteStep" + beat + "_" + i] = pose(c);
    }
  }
  const stop = 14 * 60000 + (356 * 1000) / 6;
  advance(c, stop);
  push(c, "toggle", stop);
  push(c, "reset", stop + 330);
  for (let i = 0; i <= 64; i++) {
    advance(c, stop + 350 + 1000 * resetTime(i / 64));
    frames["partialReset" + i] = pose(c);
  }
}
const springs = {};
for (const frame of [...Object.values(frames), ...Object.values(controls)]) {
  frame.hair = frame.rotation.balance.toFixed(7);
  springs[frame.hair] ??= Array.from(balanceRibbon(frame.rotation.balance));
}
console.log(
  JSON.stringify({
    frames,
    heartSeat: {
      hourSeatAngle,
      rearSeatAngle,
      minuteSeatAngle,
      rearSeat,
      seat,
    },
    clutch,
    controls,
    contact,
    clearance,
    click: Array.from({ length: 4097 }, (_, i) => {
      const a = (tau * i) / (4096 * keyless.windingPair.leaves);
      const lift = clickAngle(a);
      return [a, lift, clickSpringAngle(lift)];
    }),
    jumper: Array.from({ length: 513 }, (_, i) => {
      const a = (tau * i) / (512 * minuteIndex.teeth);
      return [a, jumperAngle(a)];
    }),
    springs,
    faces: ribbonIndices(hairspring.segments),
  })
);
