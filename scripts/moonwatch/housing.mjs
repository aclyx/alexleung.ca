import Module from "manifold-3d";
import * as T from "three";
import { toCreasedNormals } from "three/addons/utils/BufferGeometryUtils.js";

import {
  keyless,
  pusherDirection,
  pusherSlope,
  tau,
} from "../../src/features/moonwatch/mechanism.ts";
import { add, part, ring } from "./geometry.mjs";

// These operations run once in Node during GLB generation. The site only loads
// the resulting solids. +Z faces the back, so the crown guard is on -X.
const cad = await Module();
cad.setup();
const { Manifold, Mesh, CrossSection } = cad;

const blend = (a, b, x) => a + (b - a) * x;
const ease = (x) => x * x * (3 - 2 * x);
function section(y, side) {
  const t = Math.abs(y);
  const lug = Math.max(0, (t - 12) / 11.75);
  const twist = ease(Math.min(1, Math.max(0, (t - 5) / 17)));
  // Tangent shoulders merge into the two horns. The crown-side shoulder
  // extends farther to protect the recessed controls.
  const width =
    t < 8
      ? 19.84 - 0.022 * t * t
      : 18.432 - 0.352 * (t - 8) - 0.0031 * (t - 8) ** 2;
  const guard =
    side < 0 ? 2.308 * (1 - ease(Math.max(0, Math.min(1, (t - 3.3) / 16)))) : 0;
  // With the crown slot open, the outermost case point lies just
  // above the stem. Round out the opposite flank to retain 42 mm.
  const flank = side > 0 ? 0.248 * (1 - ease(Math.min(1, t / 12))) : 0;
  const x = width + guard + flank;
  const front = -3.08 + 3.67 * lug ** 2.55;
  const rear = 2.35 + 1.94 * lug ** 2.1;
  const facet = 1.02 + 1.84 * Math.sin(twist * Math.PI) + guard * 0.16;
  const drop = 1.41 - 0.67 * twist;
  const line = [];
  function point(dx, z, material) {
    line.push([side * (x - dx), y, z, material]);
  }
  point(facet + 0.18, front, "mirror");
  // The polished bevel changes from convex to concave toward the tip.
  for (let i = 0; i <= 8; i++) {
    const u = i / 8;
    const camber = (2 * twist - 1) * 0.24 * Math.sin(Math.PI * u);
    point(
      facet * (1 - u) + 0.09,
      front + 0.04 + (drop - 0.12) * u + camber,
      "mirror"
    );
  }
  point(0.012, front + drop, "brushed");
  point(0, front + drop + 0.14, "brushed");
  point(0, rear - 0.29, "mirror");
  point(0.045, rear - 0.15, "mirror");
  point(0.2, rear - 0.025, "mirror");
  point(0.33, rear, "brushed");
  return line;
}

function middle() {
  const vertices = [],
    groups = { brushed: [], mirror: [] };
  let count = 0;
  for (let k = 0; k <= 190; k++) {
    const y = (k - 95) * 0.25;
    const right = section(y, 1),
      left = section(y, -1);
    const row = [...right, ...left.slice().reverse()];
    const offset = vertices.length / 3;
    count = row.length;
    for (const [x, y, z] of row) vertices.push(x, y, z);
    if (k > 0)
      for (let i = 0; i < count; i++) {
        const j = (i + 1) % count;
        const face =
          i < right.length ? right[i][3] : j === 0 ? "brushed" : row[j][3];
        const a = offset + i,
          b = offset + j;
        groups[face].push(a - count, a, b, a - count, b, b - count);
      }
    if (!k || k === 190) {
      const cap = T.ShapeUtils.triangulateShape(
        row.map(([x, , z]) => new T.Vector2(x, z)),
        []
      );
      for (const tri of cap)
        groups.mirror.push(...(k ? tri.reverse() : tri).map((i) => i + offset));
    }
  }
  const first = Manifold.reserveIDs(2);
  let solid = new Manifold(
    new Mesh({
      numProp: 3,
      vertProperties: new Float32Array(vertices),
      triVerts: new Uint32Array([...groups.brushed, ...groups.mirror]),
      runIndex: new Uint32Array([
        0,
        groups.brushed.length,
        groups.brushed.length + groups.mirror.length,
      ]),
      runOriginalID: new Uint32Array([first, first + 1]),
    })
  );
  function bore(tool) {
    const next = solid.subtract(tool);
    tool.delete();
    solid.delete();
    solid = next;
  }
  // Shoulder seats, stem tube, and the recessed pair of pusher collars.
  bore(Manifold.cylinder(16, 15.76, 15.76, 200, true));
  for (const sign of [-1, 1]) {
    const edge = [];
    for (let i = 0; i <= 80; i++) {
      const x = sign * (i * 0.25 - 10);
      edge.push([x, sign * Math.sqrt(19.78 ** 2 - x * x)]);
    }
    edge.push([10 * sign, 27 * sign], [-10 * sign, 27 * sign]);
    const slot = new CrossSection([edge], "NonZero");
    bore(slot.extrude(14).translate([0, 0, -6]));
    slot.delete();
    // A blind hole in each inner face leaves both outer flanks intact.
    bore(
      Manifold.cylinder(22.72, 0.53, 0.53, 48, true)
        .rotate([0, 90, 0])
        .translate([0, 21.35 * sign, 1.6])
    );
    const [x, y] = pusherDirection(sign);
    const drill = (r, start) =>
      Manifold.cylinder(12, r, r, 64)
        .rotate([0, 90, 0])
        .rotate([0, 0, 180 - (sign * pusherSlope * 360) / tau])
        .translate([start * x, start * y, -0.38]);
    bore(drill(1.98, 14.2));
    // The straight rear reference shows the fixed collar behind each cap.
    // Open the seat through the back of the shoulder, leaving the lug intact.
    // The cap needs its own relief through the full press. Leave
    // the fixed collar seat and the outer lug faces unchanged.
    bore(drill(2.536, 19.05));
    bore(
      Manifold.cube([9, 5.092, 7], true)
        .rotate([0, 0, 180 - (sign * pusherSlope * 360) / tau])
        .translate([23.55 * x, 23.55 * y, 2.9])
    );
  }
  for (const [start, r] of [
    [14, 0.53],
    [19.83, 3.36],
  ])
    bore(
      Manifold.cylinder(12, r, r, 72)
        .rotate([0, -90, 0])
        .translate([-start, 0, keyless.stemZ])
    );
  bore(Manifold.cube([8, 6.76, 8], true).translate([-23.83, 0, 2.67]));
  // The inner end of each lug extends slightly farther than the outside.
  for (const sx of [-1, 1])
    for (const sy of [-1, 1]) {
      const cut = new CrossSection(
        [
          [
            [sx * 10, sy * 23.75],
            [sx * 15, sy * 21.8],
            [sx * 15, sy * 26],
            [sx * 10, sy * 26],
          ],
        ],
        "NonZero"
      );
      bore(cut.extrude(14).translate([0, 0, -6]));
      cut.delete();
    }
  const mesh = solid.getMesh();
  if (solid.status().value !== 0 || !mesh.triVerts.length)
    throw Error("Case solid failed: " + solid.status().value);
  const faces = { brushed: [], mirror: [], steel: [] };
  for (let run = 0; run < mesh.runOriginalID.length; run++) {
    const target =
      faces[["brushed", "mirror"][mesh.runOriginalID[run] - first] ?? "steel"];
    for (let i = mesh.runIndex[run]; i < mesh.runIndex[run + 1]; i++) {
      const j = mesh.triVerts[i] * 3;
      target.push(...mesh.vertProperties.subarray(j, j + 3));
    }
  }
  solid.delete();
  for (const [finish, coords] of Object.entries(faces)) {
    if (!coords.length) throw Error("Missing metal " + finish);
    const surface = new T.BufferGeometry();
    surface.setAttribute("position", new T.Float32BufferAttribute(coords, 3));
    // Keep the milled flats out of the normal average for the inner wall.
    add(toCreasedNormals(surface, Math.PI / 6), finish);
  }
}

function sapphire(name, layer, profile) {
  part(name, layer, [0, 0], 0, "caseBand");
  // Follow the outline from the rear center towards the edge, then back
  // to the front center. The flipped lathe axis points towards the dial.
  const surface = new T.LatheGeometry(
    profile.map(([r, z]) => new T.Vector2(r, -z)),
    224
  );
  surface.rotateX(-Math.PI / 2);
  add(surface, "sapphire");
}
export function housing() {
  part("caseBand", -1.4);
  middle();
  ring(0, 0, -3.36, 19.76, 17.06, 0.28, "chrome");
  ring(0, 0, 2.34, 19.24, 15.82, 0.29, "mirror", 0.105);
  ring(0, 0, 2.62, 18.27, 15.82, 1.68, "brushed", 0.22);
  ring(0, 0, 4.29, 17.45, 15.76, 0.63, "mirror", 0.16);
  ring(0, 0, 4.83, 17.49, 15.78, 0.085, "dark", 0.025);
  sapphire("frontGlass", -4.2, [
    [0, -6.68],
    [4, -6.64],
    [8, -6.52],
    [12, -6.31],
    [14.6, -6.07],
    [15.14, -5.88],
    [15.49, -5.57],
    [15.63, -5.02],
    [15.63, -4.33],
    [15.76, -4.33],
    [15.76, -4.91],
    [16.83, -4.91],
    [16.83, -5.41],
    [16.78, -5.93],
    [16.67, -6.29],
    [16.48, -6.59],
    [16.18, -6.85],
    [15.69, -7.06],
    [14, -7.25],
    [12, -7.39],
    [10, -7.5],
    [8, -7.59],
    [6, -7.66],
    [4, -7.71],
    [2, -7.74],
    [0, -7.748],
  ]);
  sapphire("rearGlass", 4.1, [
    [0, 5.68],
    [13.09, 5.68],
    [13.33, 5.55],
    [13.33, 4.36],
    [13.18, 4.27],
    [0, 4.27],
  ]);
}
