import { readFileSync } from "node:fs";

import {
  freeNotch,
  mountReturnLeaf,
  yokePin,
} from "../../../src/features/moonwatch/mechanism.ts";

const { vertices, angles } = JSON.parse(readFileSync(0, "utf8"));
const bend = mountReturnLeaf(Float32Array.from(vertices));
for (const angle of angles) {
  const xyz = new Float32Array(vertices.length);
  bend(angle === null ? freeNotch : yokePin(angle), xyz);
  process.stdout.write(Buffer.from(xyz.buffer));
}
