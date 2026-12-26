// Replay the axial interpolation block directly, excluding camera framing.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

import { openingDuration, openingOffset, stacks } from "./axial_stack.mjs";

const ts = readFileSync("src/features/moonwatch/viewer.ts", "utf8");
const begin = ts.indexOf(
  "      const offset =",
  ts.indexOf("    if (separating) {")
);
const end = ts.indexOf(
  "      if (!v.spread && !separating && springRelease",
  begin
);
assert(begin > 0 && end > begin);
const frame = Function(
  "nodes",
  "seats",
  "layerOffsets",
  "dt",
  "T",
  "opening",
  "openingOffset",
  `
 let separating=false;
 const reduced={matches:false};
 const v={dial:false, spread:true};
 const winding=()=>false;
 ${ts.slice(begin, end)}
 return separating;`
);
const math = { MathUtils: { lerp: (a, b, t) => (1 - t) * a + t * b } };
let max = 0,
  min = Infinity,
  runs = 0,
  total = 0;
for (const [name, s] of Object.entries(stacks)) {
  const pairs =
    name === "face"
      ? []
      : name === "crown"
        ? [["barrel", "lid"]]
        : [
            ["barrel", "lid"],
            ["upperLever", "bridge"],
            ["buttonScrews", "bridge"],
          ];
  const nodes = Object.fromEntries(
    Object.keys(stacks.back.offsets).map((name) => [
      name,
      { name, position: { z: 2 }, userData: { z: 2 }, visible: false },
    ])
  );
  const seats = pairs.map(([id, seat]) => ({
    mesh: { position: { z: 0 } },
    drive: nodes[id],
    seat: nodes[seat],
  }));
  for (const dt of [8.33, 16.67, 33.33, 60])
    for (let focus = -1; focus < s.layers.length; focus++) {
      const open = Object.fromEntries(
        s.layers.flatMap((l, i) =>
          l.members.map((k) => [
            k,
            s.offsets[k] * 3 + (focus < 0 ? 0 : Math.sign(i - focus) * 24),
          ])
        )
      );
      // Replay the staged overview once per frame rate as well as the
      // existing maximum separation and focused layer checks.
      const sequence =
        name === "back" && focus === -1
          ? [s.offsets, {}, open, {}]
          : [open, {}];
      for (const offsets of sequence) {
        let n = 0;
        for (;;) {
          const opening =
            offsets === s.offsets
              ? Math.min(1, (n * dt) / openingDuration)
              : undefined;
          const more = frame(
            nodes,
            seats,
            offsets,
            dt,
            math,
            opening,
            openingOffset
          );
          let prev = -Infinity;
          for (const layer of s.layers) {
            const z = nodes[layer.members[0]].position.z;
            assert(z >= prev - 1e-10);
            for (const key of layer.members)
              assert(Math.abs(nodes[key].position.z - z) < 1e-10);
            min = Math.min(min, z - prev);
            prev = z;
          }
          for (const { mesh, drive, seat } of seats) {
            const ideal = name === "crown" ? drive.position.z : seat.position.z;
            max = Math.max(
              max,
              Math.abs(mesh.position.z + drive.position.z - ideal)
            );
          }
          n++;
          total++;
          if (!more) break;
          assert(n < 500);
        }
        runs++;
      }
    }
}
assert(max < 1e-10);
console.log({ runs, total, max, min });
