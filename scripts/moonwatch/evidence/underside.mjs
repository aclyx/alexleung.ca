// Original coordinates on DTK's 800 x 450 underside and 800 x 640 setting plate.
// Run from the repository root. Input files are optional for a coordinate replay.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";

import {
  clickArm,
  keyless,
  pivots,
  settingPivot,
  yokePivot,
} from "../../../src/features/moonwatch/mechanism.ts";

const files = [
  "849e7214a42e78740affdfe200b1dad10ec07a15982033e9cd2d761b934c2857",
  "4fd736bf805eb2aa96083470d7b316620030d0224558733e51da7747c6cdfec1",
];
const paths = process.argv.slice(2);
assert(paths.length === 0 || paths.length === 2);
paths.forEach((file, i) =>
  assert.equal(
    createHash("sha256").update(readFileSync(file)).digest("hex"),
    files[i]
  )
);
const asset = readFileSync("public/assets/moonwatch/movement.glb");
const model = JSON.parse(asset.subarray(20, 20 + asset.readUInt32LE(12)));
function node(id) {
  return model.nodes.find((n) => n.name === id);
}
const axis = (name) => node(name).matrix.slice(12, 14);
const add = ([x, y], [u, v]) => [x + u, y + v];
const sub = ([x, y], [u, v]) => [x - u, y - v];
const distance = (x, y) => Math.hypot(...sub(x, y));
const close = (a, b) => assert(distance(a, b) < 1e-6);
const { x, y } = node("windingWheel").extras.fittings[0];
const sleeve = add(axis("windingWheel"), [x, y]);
close(axis("click"), clickArm.axis);
close(axis("clickSpring"), add(clickArm.axis, clickArm.anchor));
close(axis("windingWheel"), keyless.crownAxis);
close(axis("settingLever"), settingPivot);
close(sleeve, axis("counter"));
close(axis("yoke"), yokePivot);

// Neither target sets its own camera. Angles in these underside views
// have positive determinant because the image Y axis points down.
function fit(points) {
  const avg = (list) => list.reduce(add, [0, 0]).map((x) => x / list.length);
  const p = avg(points.map((q) => q[0]));
  const q = avg(points.map((r) => r[1]));
  let a = 0,
    b = 0,
    d = 0;
  for (const [m, s] of points) {
    const [x, y] = sub(m, p),
      [u, v] = sub(s, q);
    a += x * u + y * v;
    b += x * v - y * u;
    d += x * x + y * y;
  }
  const project = (m) => {
    const [x, y] = sub(m, p);
    return add(q, [(a * x - b * y) / d, (b * x + a * y) / d]);
  };
  return project;
}
const under = [
  [pivots.center, [369, 221]],
  [pivots.barrel, [282, 150]],
  [pivots.fourth, [472, 176]],
  [pivots.third, [413, 167]],
];
const setting = [
  [pivots.center, [398, 302]],
  [keyless.settingAxis, [535, 375]],
  [keyless.settingIdlerAxis, [536, 326]],
  [pivots.motion, [475, 264]],
];
const cases = [
  [
    "underside",
    under,
    [
      ["slotted boss", axis("click"), [336, 70]],
      ["round post", axis("clickSpring"), [399, 25]],
      ["crown wheel", axis("windingWheel"), [244, 273]],
      ["right port", sleeve, [262, 266]],
      ["left port", add(keyless.crownAxis, [-x, 0]), [226, 281]],
      ["upper port", add(keyless.crownAxis, [0, -1.16]), [236, 254]],
      ["lower port", add(keyless.crownAxis, [0, 1.16]), [251, 291]],
    ],
  ],
  [
    "setting",
    setting,
    [
      ["setting pivot", axis("settingLever"), [676, 402]],
      ["yoke pivot", axis("yoke"), [668, 280]],
      ["pinion face", axis("windingPinion"), [629, 429]],
    ],
  ],
];
console.log(
  "view,landmark,photo_x,photo_y,projected_x,projected_y,miss_px,leave_two_min,leave_two_max"
);
for (const [view, controls, marks] of cases) {
  const project = fit(controls);
  for (const [name, m, s] of marks) {
    const variations = [];
    for (let i = 0; i < controls.length; i++)
      for (let j = 0; j < i; j++) {
        const pred = fit([controls[i], controls[j]])(m);
        variations.push(distance(pred, s));
      }
    const xy = project(m);
    const values = [
      ...xy,
      distance(xy, s),
      Math.min(...variations),
      Math.max(...variations),
    ];
    console.log(
      [view, name, ...s, ...values.map((v) => v.toFixed(3))].join(",")
    );
  }
}
