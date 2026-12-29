import { readFileSync } from "node:fs";

import {
  flexSelectorSpring,
  freeNotch,
  mountReturnLeaf,
  yokePin,
} from "../../../src/features/moonwatch/mechanism.ts";

const { vertices, angles, selector } = JSON.parse(readFileSync(0, "utf8"));
const rest = Float32Array.from(vertices);
const bend = selector ? null : mountReturnLeaf(rest);
for (const angle of angles) {
  const xyz = new Float32Array(vertices.length);
  if (selector) flexSelectorSpring(rest, angle, xyz);
  else bend(angle === null ? freeNotch : yokePin(angle), xyz);
  process.stdout.write(Buffer.from(xyz.buffer));
}
