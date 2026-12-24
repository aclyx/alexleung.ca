import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const load = (path) => import(pathToFileURL(resolve(path)).href);
const { slabGeometry } = await load("scripts/moonwatch/geometry.mjs");
const {
  pivots: p,
  escapeLevels,
  bank,
  initialClock,
  pose,
} = await load("src/features/moonwatch/mechanism.ts");
const dir = Math.atan2(p.escape[1] - p.fork[1], p.escape[0] - p.fork[0]);
const profiles = {
  old: {
    entry: [
      [0.37948, 0.988],
      [0.45814, 1.159],
      [-0.089, 1.205],
      [-0.105, 1.032],
    ],
    exit: [
      [0.39616, -1.033],
      [0.4752, -1.185],
      [0.232, -1.576],
      [0.087, -1.48],
    ],
  },
  revised: {
    entry: [
      [0.3886626, 1.0139407],
      [0.45814, 1.159],
      [-0.089, 1.205],
      [-0.105, 1.032],
      [0.390126, 0.9871389],
      [0.3998401, 1.0095545],
    ],
    exit: [
      [0.39616, -1.033],
      [0.4770157, -1.1927045],
      [0.4872888, -1.1864884],
      [0.4991972, -1.2078194],
      [0.232, -1.576],
      [0.087, -1.48],
    ],
  },
};
const surfaces = {};
for (const [kind, profile] of Object.entries(profiles)) {
  surfaces[kind] = {};
  for (const [tag, points] of Object.entries(profile)) {
    const { geo, bevel } = slabGeometry(
      points.map(([x, y]) => [
        x * Math.cos(dir) - y * Math.sin(dir),
        x * Math.sin(dir) + y * Math.cos(dir),
      ]),
      0.181,
      0.005
    );
    geo.translate(0, 0, escapeLevels.long + 0.009 + bevel);
    surfaces[kind][tag] = Array.from(geo.attributes.position.array);
  }
}
const c = initialClock(36),
  cycles = [],
  beats = [];
for (let beat = 0; beat < 2; beat++)
  for (let i = -50; i <= 1050; i++) {
    c.releases = 0.96 + beat + i / 25000;
    const { escape, fork, roller } = pose(c).rotation;
    beats.push([beat, i / 1000, escape, fork, roller]);
  }
for (let i = 0; i <= 720; i++) {
  c.releases = i / 360;
  const { escape, fork, roller } = pose(c).rotation;
  cycles.push([escape, fork, roller]);
}
console.log(JSON.stringify({ profiles, surfaces, beats, cycles, bank, dir }));
