import { readFileSync } from "node:fs";

import {
  flexCamJumper,
  flexHammerSpring,
  flexLockSpring,
  flexMinuteLeaf,
  flexSelectorSpring,
  flexSettingFinger,
  freeNotch,
  mountReturnLeaf,
  yokePin,
} from "../../../src/features/moonwatch/mechanism.ts";

const { vertices, angles, driver } = JSON.parse(readFileSync(0, "utf8"));
const rest = Float32Array.from(vertices);
const bend = driver === "resetTrip" ? mountReturnLeaf(rest) : null;
for (const angle of angles) {
  const xyz = new Float32Array(vertices.length);
  if (bend) bend(angle === null ? freeNotch : yokePin(angle), xyz);
  else if (driver === "camJumper") flexCamJumper(rest, angle, xyz);
  else if (driver === "hammerSpring") flexHammerSpring(rest, angle, xyz);
  else if (driver === "minuteJumper") flexMinuteLeaf(rest, angle, xyz);
  else if (driver === "lockSpring") flexLockSpring(rest, angle, xyz);
  else if (driver === "yokeSpring") flexSelectorSpring(rest, angle, xyz);
  else if (driver === "settingLever") flexSettingFinger(rest, angle, xyz);
  else throw Error("Unknown spring driver");
  process.stdout.write(Buffer.from(xyz.buffer));
}
