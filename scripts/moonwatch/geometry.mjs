import { difference, intersection } from "polyclip-ts";
import * as T from "three";
import {
  mergeGeometries,
  mergeVertices,
} from "three/addons/utils/BufferGeometryUtils.js";

import {
  addendum,
  dedendum,
  gearOutline,
  halfTooth,
  keyless,
  pivots as p,
  plunger,
  pusherDirection,
  recorderMarks,
  registerRegulator,
  startTravel,
  tau,
  toothFlanks,
} from "../../src/features/moonwatch/mechanism.ts";

const finishes = {
  steel: 0x92959d,
  silver: 0xd4d5d8,
  dark: 0x414957,
  chrome: 0xe6e8ee,
  gold: 0xdeb05e,
  brass: 0xf3ce87,
  bushing: 0xbc7852,
  slot: 0x90949a,
  ruby: 0x9a1645,
  black: 0x141a24,
  stripes: 0xcdd0d5,
  bezel: 0xd6d7db,
  polish: 0xd7d8da,
  pearls: 0x858994,
  ivory: 0xf7f5e7,
  red: 0xf5503b,
  lacquer: 0x08090b,
  white: 0xfafafa,
  rhodium: 0xd7d6d5,
  lume: 0xf5f7ed,
  ceramic: 0x101114,
  brushed: 0xbac0c7,
  mirror: 0xe6e8ea,
  sapphire: 0xc7e6fc,
};
const materials = Object.fromEntries(
  Object.entries(finishes).map(([name, color]) => [
    name,
    new T.MeshStandardMaterial({
      name,
      color,
      metalness: name === "ivory" ? 0 : 0.79,
      roughness: 0.32,
    }),
  ])
);
materials.sapphire.transparent = true;
materials.sapphire.opacity = 0.12;
materials.sapphire.metalness = 0;
materials.sapphire.roughness = 0.04;
materials.sapphire.depthWrite = false;
materials.mirror.roughness = 0.11;
materials.brushed.roughness = 0.45;
const movement = new T.Group();
let group;
const batches = new Map();
export function part(name, layer, [x, y] = [0, 0], z = 0, id = name) {
  group = new T.Group();
  group.name = name;
  group.position.set(x, y, z);
  group.userData = { part: id, layer };
  batches.set(group, new Map());
  movement.add(group);
  return group;
}
// Author shafts and fluted buttons along their local Z axis, then align
// their complete profiles with the stem or an inward pusher direction.
let axialFrame;
export function axial(angle, draw) {
  axialFrame = angle;
  try {
    draw();
  } finally {
    axialFrame = undefined;
  }
}
export function add(geometry, material, x = 0, y = 0, z = 0, angle = 0) {
  const bucket = batches.get(group);
  if (!bucket.has(material)) bucket.set(material, []);
  const geo = geometry.index ? geometry.toNonIndexed() : geometry;
  // Normalize each jewel or slot floor before batching. Slot UVs rotate
  // with the cut, so the shadow follows its walls in every view.
  if (material === "ruby" || material === "slot") {
    geo.computeBoundingBox();
    const box = geo.boundingBox,
      p = geo.attributes.position;
    const coords = new T.BufferAttribute(new Float32Array(p.count * 2), 2);
    const size = box.getSize(new T.Vector3());
    for (let i = 0; i < p.count; i++) {
      coords.setXY(
        i,
        (p.getX(i) - box.min.x) / Math.max(0.001, size.x),
        (p.getY(i) - box.min.y) / Math.max(0.001, size.y)
      );
    }
    geo.setAttribute("uv", coords);
  } else geo.deleteAttribute("uv");
  geo.rotateZ(angle);
  geo.translate(x, y, z);
  if (axialFrame !== undefined) geo.rotateY(Math.PI / 2).rotateZ(axialFrame);
  bucket.get(material).push(geo);
}
// Put the solids drawn so far into their reference pose around the local arbor.
export function rotatePart(angle) {
  for (const surfaces of batches.get(group).values())
    for (const surface of surfaces) surface.rotateZ(angle);
}
// ExtrudeGeometry reverses clockwise holes only when it also reverses
// the rim. Reversing the paths ourselves would alter the bevel offsets.
// Keep the original positions and turn the finished walls toward the bore.
function orientBores(geometry, items) {
  const { position, normal } = geometry.attributes;
  const indices = geometry.index.array;
  const reversed = new Set();
  let start = 0;
  for (const item of items) {
    const end = start + item.attributes.position.count;
    const { shapes, options } = item.parameters ?? {};
    if (shapes?.holes?.length) {
      const { shape, holes } = shapes.extractPoints(options.curveSegments);
      if (
        T.ShapeUtils.isClockWise(shape) &&
        holes.some(T.ShapeUtils.isClockWise)
      ) {
        const faces = indices.subarray(start, end);
        for (const [t, change] of orientPlate(faces, position, normal)) {
          if (change) reversed.add(start + 3 * t);
        }
      }
    }
    start = end;
  }
  if (!reversed.size) return;
  // Indices can share a normal within this material batch, even across
  // solids. Reject a mixed sign rather than changing a neighbour's finish.
  const signs = new Map();
  for (let t = 0; t < indices.length; t += 3) {
    const flip = reversed.has(t);
    const face = indices.subarray(t, t + 3);
    if (flip) [face[0], face[1]] = [face[1], face[0]];
    for (const i of face) {
      if (signs.has(i) && signs.get(i) !== flip)
        throw Error("Shared normal across bore crease");
      signs.set(i, flip);
    }
  }
  for (const [i, flip] of signs) {
    if (flip)
      normal.setXYZ(i, -normal.getX(i), -normal.getY(i), -normal.getZ(i));
  }
}

// Match positions across sharp normal seams within one solid only.
function orientPlate(indices, position, normal) {
  const ids = new Map();
  const vertex = Array.from({ length: position.count }, (_, i) => {
    const key = [position.getX(i), position.getY(i), position.getZ(i)].join();
    if (!ids.has(key)) ids.set(key, i);
    return ids.get(key);
  });
  const edges = new Map();
  const adjacent = Array.from({ length: indices.length / 3 }, () => []);
  let lid;
  for (let t = 0; t < adjacent.length; t++) {
    const face = indices.subarray(3 * t, 3 * t + 3);
    if (face.every((i) => normal.getZ(i) === 1)) lid = t;
    for (let j = 0; j < 3; j++) {
      const a = vertex[face[j]],
        b = vertex[face[(j + 1) % 3]];
      const key = Math.min(a, b) * position.count + Math.max(a, b);
      if (a === b || edges.get(key) === null)
        throw Error("Non-manifold pierced plate");
      if (!edges.has(key)) edges.set(key, [t, a]);
      else {
        const [other, start] = edges.get(key);
        adjacent[t].push([other, start === a]);
        adjacent[other].push([t, start === a]);
        edges.set(key, null);
      }
    }
  }
  if ([...edges.values()].some(Boolean) || lid === undefined)
    throw Error("Open pierced plate");

  // Start at the top face. Neighbors must traverse a shared edge in
  // opposite directions, including at the junctions with both bevels.
  const flip = new Map([[lid, false]]);
  for (const [t, reversed] of flip) {
    for (const [other, same] of adjacent[t]) {
      const change = same !== reversed;
      if (flip.has(other) && flip.get(other) !== change)
        throw Error("Inconsistent pierced plate");
      flip.set(other, change);
    }
  }
  if (flip.size !== adjacent.length) throw Error("Disconnected pierced plate");
  return flip;
}

function flush(node, batch, seat, fixed = false) {
  for (const [name, items] of batch) {
    const shape = mergeVertices(mergeGeometries(items), 1e-5);
    orientBores(shape, items);
    if (!materials[name]) throw Error(name);
    const mesh = new T.Mesh(shape, materials[name]);
    // Batching by material should not erase the construction boundaries.
    // Preserve triangle spans so the audit can inspect enclosed parts.
    mesh.userData.solidFaces = items.map(
      (g) => g.attributes.position.count / 3
    );
    if (seat) mesh.userData.seat = seat;
    if (fixed) mesh.userData.fixed = true;
    node.add(mesh);
  }
  batch.clear();
}
// A captive piece can travel with another support in the exploded view
// while following its own parent in the assembled movement.
export function seatWith(name) {
  flush(group, batches.get(group), name);
}
// Keep the working faces individually identifiable through the GLB
// export. The regulator lesson and the contact sweep share these tags.
export function contact(face, draw) {
  const batch = batches.get(group);
  flush(group, batch);
  const start = group.children.length;
  draw();
  flush(group, batch);
  for (const mesh of group.children.slice(start)) mesh.userData.contact = face;
}
// The head stays still in use. A captive fitting can lift with its
// moving carrier when the viewer separates the layers.
export function fixedHead(draw, seat) {
  flush(group, batches.get(group));
  draw();
  flush(group, batches.get(group), seat, true);
}
export function assemble() {
  for (const [node, batch] of batches) flush(node, batch);
  return movement;
}
// Lathed solids have sloping, polished shoulders on both sides.
export function ring(
  x,
  y,
  z,
  outer,
  inner,
  h,
  finish = "silver",
  edge = 0.045,
  segments,
  angle = 0
) {
  add(turned(outer, inner, h, edge, segments), finish, x, y, z, angle);
}

function turned(
  outer,
  inner,
  h,
  edge,
  segments = Math.max(20, Math.ceil(36 * Math.sqrt(outer))),
  openFace = false
) {
  const b = Math.min(edge, h * 0.4, (outer - inner) * 0.35);
  const profile = [
    [inner, 0],
    [outer - b, 0],
    [outer, b],
    [outer, h - b],
    [outer - b, h],
    [inner ? inner + b : 0, h],
  ];
  if (inner) profile.push([inner, h - b], [inner, 0]);
  // A recessed head supplies its own pierced dial-side face.
  if (openFace) profile.shift();
  const geo = new T.LatheGeometry(
    profile.map(([r, d]) => new T.Vector2(r, d)),
    segments
  );
  // A lathed shoulder spans very different radii. Keep both edges of
  // each flat annulus normal to the axis, even at the closing seam.
  const normals = geo.getAttribute("normal");
  for (let i = 0; i < normals.count; i++) {
    const edge = (i % profile.length) + Number(openFace);
    if (edge < 2) normals.setXYZ(i, 0, -1, 0);
    else if (edge === 4 || edge === 5) normals.setXYZ(i, 0, 1, 0);
    else {
      const sign = edge >= 6 ? -1 : 1;
      const a =
        (2 * Math.PI * Math.floor(i / profile.length)) /
        geo.parameters.segments;
      normals.setXYZ(i, sign * Math.sin(a), 0, sign * Math.cos(a));
    }
  }
  geo.rotateX(Math.PI / 2);
  return geo;
}

// The four dial-side caps have different amounts of metal above their
// posts. Keep the turned shoulders and contact diameters intact, and
// close the cut at both ends before it reaches the outer bevel.
export function recessedHead(
  x,
  y,
  z,
  r,
  h,
  finish,
  { axis, width, depth, edge = 0.045, segments }
) {
  const body = turned(r, 0, h, edge, segments, true);
  const rim = [];
  const { position } = body.attributes;
  for (let i = 0; i < body.parameters.segments; i++) {
    const j = i * body.parameters.points.length;
    rim.push(new T.Vector2(position.getX(j), position.getY(j)));
  }
  const angle = Math.atan2(axis[1], axis[0]);
  const halfWidth = width / 2;
  const length = Math.min(Math.hypot(...axis), r - 0.065 - halfWidth);
  const slot = [],
    inward = [];
  for (const sign of [1, -1]) {
    const center = new T.Vector2(...axis).setLength(length * sign);
    for (let i = 0; i <= 12; i++) {
      const a = angle + (i / 12 - 0.5) * Math.PI;
      const radial = new T.Vector2(sign * Math.cos(a), sign * Math.sin(a));
      slot.push(center.clone().addScaledVector(radial, halfWidth));
      inward.push(radial.negate());
    }
  }

  // Sharp edges at the face and bottom, smooth normals around each end.
  const vertices = [],
    normals = [];
  function face(outline, holes, height) {
    const points = outline.concat(...holes);
    for (const triangle of T.ShapeUtils.triangulateShape(outline, holes)) {
      for (const i of triangle.reverse()) {
        vertices.push(points[i].x, points[i].y, height);
        normals.push(0, 0, -1);
      }
    }
  }
  const bottom = depth + 0.005;
  face(rim, [slot], 0);
  face(slot, [], bottom);
  function wall(i, height) {
    vertices.push(slot[i].x, slot[i].y, height);
    normals.push(inward[i].x, inward[i].y, 0);
  }
  for (let i = 0; i < slot.length; i++) {
    const next = (i + 1) % slot.length;
    wall(i, 0);
    wall(i, bottom);
    wall(next, bottom);
    wall(i, 0);
    wall(next, bottom);
    wall(next, 0);
  }
  const cut = new T.BufferGeometry();
  cut.setAttribute("position", new T.Float32BufferAttribute(vertices, 3));
  cut.setAttribute("normal", new T.Float32BufferAttribute(normals, 3));
  body.deleteAttribute("uv");
  add(mergeGeometries([body.toNonIndexed(), cut]), finish, x, y, z);
  slab(new T.Shape(slot), z + depth, bottom - depth, "dark", 0, x, y);
}

export function disc(x, y, z, r, h, finish, edge) {
  ring(x, y, z, r, 0, h, finish, edge);
}
// The 5:17 bare plate has an open stem channel, a pierced barrel
// pocket and irregular drilling. The small through holes follow visible
// fasteners, not a decorative, regularly spaced bolt circle.
// DTK 21, 22 and 23 identify the fixing between a close and a far pin.
// The same bores pass through both skins and the raised landing.
export const cockMount = {
  screw: [-4.35, 11.58, 0.41],
  near: [-2.84, 12.59, 0.405],
  far: [-7.55, 10.24, 0.39],
  landing: 0.96,
};
export const settingWindow = [3.05, 7.025];
export const plateHoles = [
  [7.86, -7.11, 0.72],
  // Balance side. The intermediate bridge fixing has a stepped
  // receiver of its own, visible with the other bores in DTK 28.
  [11.55, 5.52, 0.435],
  [8.72, 9.29, 0.454],
  [7.08, 10.04, 0.35],
  [0.13, 12.02, 0.824],
  [-1.88, 10.65, 0.325],
  [-4.13, 10.11, 0.396],
  cockMount.screw,
  cockMount.near,
  cockMount.far,
  [1.49, -11.41, 0.46],
  [4.3, -8.65, 0.4],
  [9.51, -4.73, 0.46],
  [2.28, -11.29, 0.23],
];
// The same bores show on both faces of the stripped mainplate in
// DTK 45 and 46. The first two pierce the thin floor below the barrel.
// Their upper ends open into the barrel recess. Adding raised collars
// here would put them in the path of the rotating cover.
export const hourBearing = 0.294;
// The covered dial-side aperture in DTK 39, 42 and 45 aligns with
// the filled circle on the loose hour bridge. A post projects from
// the underside at 203.5–205 s. The clearance is reconstructed.
export const wingPost = [-9.79, -8.2];
export const plateDrills = [
  [...wingPost, 0.419],
  [-2.88, -10.86, 0.7],
  // DTK 39 to 42 locates this opening under the hammer post.
  // Use the dial-side bearing axis and its running bore on both skins.
  [...p.hourHammer, hourBearing],
  [-11.3, -3.09, 0.75],
  [8.9, 2.5, 0.35],
  [-6.38, 5.93, 0.49],
  [-10.44, 7.4, 0.29],
  [-7.77, 8.55, 0.34],
];

// DTK 36 and 46 expose the floor. The dial side in 42 and 45 shows
// both windows. With the barrel installed in 4 they reveal its cover.
// Fit the floor openings independently of the higher mouth of the
// recess. The cover edge must still show through both cuts.
function barrelWindows(windowEdge) {
  const [x, y] = p.barrel;
  // The broad cut runs farther out than the narrow slot. Register the
  // opening on the plate seats, leaving the barrel and both lips out
  // of the fit. Keep a land before the 5.84 pocket wall on the back.
  const a = (65.5 * tau) / 360;
  const c = Math.cos(a);
  const s = Math.sin(a);
  const lens = new T.Shape();
  const edge = 5.735;
  const end = (29.5 * tau) / 360;
  lens.absarc(0, 0, edge, -end, end, false);
  lens.quadraticCurveTo(4.89, 2.93, 4.73, 2.7);
  lens.bezierCurveTo(4.02, 1.18, 4.02, -1.18, 4.73, -2.7);
  lens.quadraticCurveTo(
    4.89,
    -2.93,
    edge * Math.cos(end),
    -edge * Math.sin(end)
  );
  const wide = lens
    .getPoints(22)
    .map(({ x: u, y: v }) => [x + u * c - v * s, y + u * s + v * c]);
  // The second opening narrows towards the centre window.
  const arc = [];
  for (let i = 0; i <= 48; i++) {
    const t = i / 48;
    const angle = ((103 + 44 * t) * tau) / 360;
    const r = 5.03 - 0.4 * t + 0.14 * Math.pow(2 * t - 1, 18);
    arc.push([x + r * Math.cos(angle), y + r * Math.sin(angle)]);
  }
  for (const deg of [147, 125, 103]) {
    const angle = (deg * tau) / 360;
    arc.push([x + 6 * Math.cos(angle), y + 6 * Math.sin(angle)]);
  }
  return [[wide], ...intersection([arc], windowEdge)];
}

// Two pierced windows flank the lower pallet bearing in DTK 28 and
// the bare plate in 31. Each remains open through the dial-side face.
export function palletWindows() {
  const left = new T.Shape();
  left.moveTo(6.81, 6.63);
  left.bezierCurveTo(6.72, 6.38, 6.45, 6.41, 6.37, 6.68);
  left.bezierCurveTo(6.15, 7.34, 5.75, 7.64, 5.52, 7.95);
  left.bezierCurveTo(5.31, 8.28, 5.99, 8.58, 6.28, 8.23);
  left.bezierCurveTo(6.62, 7.77, 6.98, 7.04, 6.81, 6.63);
  const right = new T.Shape();
  right.moveTo(4.74, 7.48);
  right.bezierCurveTo(4.37, 7.26, 3.87, 7.29, 3.75, 7.53);
  right.bezierCurveTo(3.55, 7.83, 3.32, 8.12, 3.52, 8.28);
  right.bezierCurveTo(3.71, 8.47, 4.23, 8.01, 4.66, 7.86);
  right.bezierCurveTo(4.87, 7.77, 4.94, 7.6, 4.74, 7.48);
  return [left, right].map((path) => [
    path.getPoints(16).map((v) => registerRegulator(v.x, v.y)),
  ]);
}
// DTK 45. Two broad reverse settings and three narrower ones on
// the same plate. The shoulder on the hidden side is reconstructed.
export const reverseSeats = [
  [p.fourth, 0.633],
  [p.third, 0.62],
  [p.intermediate, 0.45],
  [p.escape, 0.45],
  [p.fork, 0.45],
];

export function bed(
  outer,
  z,
  height,
  finish,
  inner = 0,
  sockets = [],
  reliefs = []
) {
  const circle = ([x, y], r, n = 40) => [
    Array.from({ length: n }, (_, i) => [
      x + r * Math.cos((tau * i) / n),
      y + r * Math.sin((tau * i) / n),
    ]),
  ];
  // DTK 46 and 36, rim radii relative to the barrel axis after fitting
  // the fixed plate bearings and seats. Wall slope is unresolved.
  const pocket = circle(p.barrel, 5.84, 160);
  const cuts = [
    [
      [
        [-16, -1.07],
        [-7, -1.07],
        [-7, 1.07],
        [-16, 1.07],
      ],
    ],
    [
      [
        [-14.2, 1.8],
        [-11.43, 1.8],
        [-11.43, 4.62],
        [-14.2, 4.62],
      ],
    ],
    circle([keyless.crownAxis[0] - keyless.crownRadius, 0], 1.635, 64),
    // The underside retains the small opening. The broad pocket on the
    // train face lets the spring swing behind the lip of the opening.
    z >= -1.88 ? pocket : circle(recorderMarks.aperture, 3.16, 120),
    circle(p.balance, 0.944, 96),
    circle(settingWindow, 0.36, 72),
    // DTK 4, 6 and 37. A plain through-opening around the moving hour
    // stud. There is no visible raised washer on either plate face.
    circle([12.01, 1.4], 0.71, 72),
    // Clearance for the broad cannon teeth in the two dial-side
    // skins. Keep the original shaft bore beyond the recess floor.
    circle(p.center, z < -1.88 ? 1.13 : 0.424, 96),
    circle(p.fourth, 0.23),
    // The tall setting wheel meets the face pinion at its upper edge.
    // Relieve the plate at the tooth tips. Preserve the upper bearing.
    circle(
      p.counter,
      z <= -keyless.settingFace ? keyless.settingPair.wheel + 0.21 : 0.26
    ),
    ...reliefs,
    ...sockets.map(([x, y, r = 0.508]) => circle([x, y], r, 72)),
    ...palletWindows(),
    ...plateDrills.map(([x, y, r]) => circle([x, y], r, 64)),
    ...plateHoles.map(([x, y, r]) => circle([x, y], r, 24)),
  ];
  if (z < -1.88 && !inner)
    cuts.push(...barrelWindows(circle(p.barrel, 5.39, 120)));
  // The uncased plate after the operating lever comes off shows the
  // radial mouth at the edge. Clamp its hidden depth to the swept end
  // of the upper plunger. Leave the floor on the dial side intact.
  // At full travel the wide shoulder now passes over the floor.
  // Carry the side cut down to the next bed where the shoulder
  // would have less than the 0.035 running clearance.
  if (z + height > plunger.z - plunger.shoulder - 0.035) {
    const [u, v] = pusherDirection(1);
    const seat = plunger.radius - startTravel;
    const reach = plunger.shoulder + 0.054;
    const at = (a, b) => [a * u - b * v, a * v + b * u];
    cuts.push(
      [[at(seat, -reach), at(16, -reach), at(16, reach), at(seat, reach)]],
      circle(at(seat, 0), reach)
    );
  }
  if (inner) cuts.push(circle([0, 0], inner, 128));

  for (const [outline, ...holes] of difference(
    circle([0, 0], outer, 144),
    ...cuts
  )) {
    const vectors = (path) =>
      path.slice(0, -1).map(([x, y]) => new T.Vector2(x, y));
    const face = new T.Shape(vectors(outline));
    for (const path of holes) face.holes.push(new T.Path(vectors(path)));
    slab(face, z, height, finish, 0.008);
  }
}
export function outline(profile) {
  const arm = new T.Shape();
  for (const [i, segment] of profile.entries()) {
    const [x, y, a, b, c, d] = segment;
    if (!i) arm.moveTo(x, y);
    else if (segment.length === 2) arm.lineTo(x, y);
    else if (segment.length === 4) arm.quadraticCurveTo(x, y, a, b);
    else arm.bezierCurveTo(x, y, a, b, c, d);
  }
  arm.closePath();
  return arm;
}

export function slab(
  points,
  z,
  h,
  finish = "stripes",
  b = 0.06,
  x = 0,
  y = 0,
  angle = 0,
  curveSegments = 8
) {
  const { geo, bevel } = slabGeometry(points, h, b, curveSegments);
  add(geo, finish, x, y, z + bevel, angle);
}
export function slabGeometry(points, h, b, curveSegments = 8) {
  const path =
    points instanceof T.Shape
      ? points
      : new T.Shape(points.map(([u, v]) => new T.Vector2(u, v)));
  const bevel = Math.min(b, h * 0.3);
  const geo = new T.ExtrudeGeometry(path, {
    depth: h - 2 * bevel,
    bevelEnabled: bevel > 0,
    bevelThickness: bevel,
    bevelSize: bevel,
    bevelSegments: 1,
    curveSegments,
  });
  return { geo, bevel };
}
export function bar(x, y, u, v, z, w, h, finish = "silver") {
  const length = Math.hypot(u - x, v - y);
  const r = w / 2;
  const s = new T.Shape();
  s.moveTo(0, -r);
  s.lineTo(length, -r);
  s.absarc(length, 0, r, -Math.PI / 2, Math.PI / 2);
  s.lineTo(0, r);
  s.absarc(0, 0, r, Math.PI / 2, Math.PI * 1.5);
  slab(
    s,
    z,
    h,
    finish,
    Math.min(w * 0.09, 0.055),
    x,
    y,
    Math.atan2(v - y, u - x)
  );
}
// Store the working envelope in the same local frame as the triangles.
// The viewer can identify a moving screw even after meshes are batched
// by finish, or a layer is pulled out of the movement.
export function fitting(x, y, z, r, height, title, role) {
  if (!title || !role) throw Error("Unidentified fitting on " + group.name);
  (group.userData.fittings ??= []).push({ x, y, z, r, height, title, role });
}
export function screw(x, y, z, r, angle, title, role, slotWidth) {
  fitting(x, y, z, r * 1.14, 0.185, title, role);
  // One recessed slot, with independent polished flats and cut walls.
  // The slot runs to the edge of the head and its floor sits below the flats.
  disc(x, y, z, 1.14 * r, 0.028, "dark");
  ring(x, y, z + 0.024, 1.115 * r, 1.018 * r, 0.059, "chrome", 0.022);
  slottedHead(x, y, z, r, angle, slotWidth);
}
// slotWidth is the nominal gap as a fraction of the head diameter.
export function slottedHead(x, y, z, r, angle, slotWidth) {
  disc(x, y, z + 0.028, r, 0.061, "steel", 0.023);
  if (slotWidth)
    ring(x, y, z + 0.089, r * 0.968, 0, 0.009, "slot", 0.003, 64, angle);
  else disc(x, y, z + 0.089, r * 0.968, 0.009, "black", 0.003);
  const bevel = Math.min(0.022, r * 0.044);
  const radius = 0.933 * r,
    gap = slotWidth ? slotWidth * r + bevel : 0.105 * r,
    cut = Math.asin(gap / radius);
  const flat = new T.Shape();
  flat.absarc(0, 0, radius, cut, Math.PI - cut, false);
  flat.closePath();
  for (const side of [0, Math.PI]) {
    slab(flat, z + 0.098, 0.087, "polish", bevel, x, y, angle + side, 15);
  }
}
// The three 3861 subdial hands use the same fitting. The absolute
// diameter is an estimate. Retain the previous hour recorder size.
export const registerPostRadius = 0.129;
// DTK 5 loose-part length fit (STACK-HEIGHT). The three receivers
// retain their relative heights, so the hour pipe and central runner
// share the extra reach of the cannon toward the crystal (-Z).
export const centerHandRise = 1.35;
// DTK 5 radii, from the hand end towards the teeth.
export const cannonProfile = { forward: 0.65, waist: 0.578, rear: 0.658 };

// DTK 16 and 17 show light through all three bearings. The support
// carries only the setting and jewel. Each pivot belongs to its wheel.
export function bearing(x, y, z, radius, stone, bore) {
  ring(x, y, z, radius, stone - 0.009, 0.041, "steel", 0.008, 96);
  ring(
    x,
    y,
    z + 0.039,
    radius * 0.98,
    stone - 0.007,
    0.137,
    "chrome",
    0.025,
    96
  );
  ring(x, y, z + 0.024, stone, bore, 0.163, "ruby", 0.026, 96);
  // The wider opening at the outer face represents the oil sink.
  ring(x, y, z + 0.182, stone * 0.91, bore * 1.8, 0.02, "ruby", 0.008, 96);
}
// A face pinion has teeth on the end of the stem, not the cylindrical
// wall. For each section along a tooth, roll the mating wheel through
// its useful depth. Limit each side to the nearest swept flank.
export function facePinion(
  x,
  leaves,
  wheel,
  teeth,
  inner,
  outer,
  phase,
  finish,
  landWidth = () => 0.74
) {
  const step = wheel / teeth;
  const root = x - dedendum * step;
  const geometry = [];
  function surface(r, depth, angle) {
    const target = wheel - depth;
    let limit = Infinity;
    // y is the tangential offset from the center line of the stem.
    const end = Math.sqrt(Math.max(0, r * r - (inner - 0.018) ** 2));
    for (let i = 0; i <= 96; i++) {
      const y = end * (i / 48 - 1);
      const rho = Math.hypot(target, y);
      if (rho > wheel + (addendum + 0.08) * step) continue;
      const space = Math.PI / teeth - halfTooth(teeth, rho / wheel);
      limit = Math.min(
        limit,
        Math.asin(y / r) + ((space - Math.atan2(y, target)) * teeth) / leaves
      );
    }
    // The working envelope limits flank width. The back of a
    // tapered radial land can be narrower still (DTK 44).
    const half = Math.min(limit - 0.008, (Math.PI / leaves) * landWidth(r));
    if (half <= 0) throw Error("Face tooth tapers to zero");
    return [-half, half].map((a) => [
      r * Math.cos(angle + a),
      r * Math.sin(angle + a),
      x + depth,
    ]);
  }
  const quad = (a, b, c, d) =>
    geometry.push(...a, ...b, ...c, ...a, ...c, ...d);
  for (let n = 0; n < leaves; n++) {
    const angle = phase + (tau * n) / leaves;
    const rows = [];
    for (let i = 0; i <= 6; i++) {
      const r = inner - 0.005 + ((outer - inner + 0.022) * i) / 6;
      const row = [];
      for (let j = 0; j <= 8; j++) {
        const u =
          (j === 0 ? -dedendum : -addendum + (2 * addendum * (j - 1)) / 7) *
          step;
        const [l, h] = surface(r, u, angle);
        row.push([l, h]);
        if (j) {
          const [a, b] = row[j - 1];
          if (!i) quad(a, l, h, b);
          if (i === 6) quad(a, b, h, l);
          if (i) {
            const [c, d] = rows[i - 1][j - 1],
              [e, f] = rows[i - 1][j];
            quad(c, a, l, e);
            quad(d, f, h, b);
          }
        }
        if (i && (j === 0 || j === 8)) {
          const [c, d] = rows[i - 1][j];
          if (j === 0) quad(c, d, h, l);
          else quad(c, l, h, d);
        }
      }
      rows.push(row);
    }
  }
  const geo = new T.BufferGeometry();
  geo.setAttribute("position", new T.Float32BufferAttribute(geometry, 3));
  geo.computeVertexNormals();
  add(geo, finish);
  return root;
}
export function wheelWindows(hub, rim, halfWidth, spokePhase) {
  return Array.from({ length: 5 }, (_, i) => {
    const a = spokePhase + (i * tau) / 5,
      b = a + tau / 5;
    const outer = Math.asin(halfWidth / rim),
      inner = Math.asin(halfWidth / hub);
    const window = new T.Path();
    window.absarc(0, 0, rim, a + outer, b - outer, false);
    window.absarc(0, 0, hub, b - inner, a + inner, true);
    window.closePath();
    return window;
  });
}

// DTK 31, 25 and 27. Hub, inside rim and spoke half-width as fractions
// of the outer tooth radius. The five windows span the full web depth.
const webs = {
  center: [0.32, 0.8, 0.06],
  // DTK 33 isolates the third spokes from the overlapping mounted
  // train. Use the spoke across the long axis of the projected rim.
  third: [0.36, 0.75, 0.075],
  fourth: [0.27, 0.77, 0.065],
  intermediate: [0.36, 0.79, 0.06],
};
// At fixed centers and speeds both members need the same pressure
// angle. Fit the pinion on its own staff, then set the adjacent wheel
// for more than one base pitch of active flank before tip relief.
const meshProfiles = {
  60: [14, 0.95],
  16: [14, 1.18],
  78: [17, 1.2],
  13: [17, 1.13],
};
export function trainFlanks(teeth) {
  const [angle, height] = meshProfiles[teeth];
  const profile = toothFlanks(teeth, 6, height - 0.07, (angle * tau) / 360);
  const half = halfTooth(teeth, 1 + addendum / teeth);
  const tip = 1 + height / teeth;
  profile.splice(profile.length / 2, 0, [-half, tip], [half, tip]);
  return profile;
}

export function trainWheel(id, { wheel, teeth }, z, h, finish, bore = 0) {
  const fitted = id === "fourth" || id === "intermediate";
  const tip =
    wheel * (1 + (fitted ? meshProfiles[teeth][1] : addendum) / teeth);
  const [hub, rim, halfWidth] = webs[id];
  gear(wheel, teeth, z, h, finish, 0, 0, {
    bore,
    flanks: fitted ? trainFlanks(teeth) : undefined,
    windows: wheelWindows(tip * hub, tip * rim, tip * halfWidth, 0),
  });
}

export function gear(
  r,
  teeth,
  z,
  h,
  finish = "gold",
  spokes = 5,
  phase = 0,
  options = {}
) {
  const bore = options.bore ?? 0;
  const coords = gearOutline(r, teeth, phase, options.flanks);
  const shape = new T.Shape(coords.map(([x, y]) => new T.Vector2(x, y)));
  if (bore && !spokes) {
    const hole = new T.Path();
    hole.absarc(0, 0, bore, 0, tau, true);
    shape.holes.push(hole);
  }
  if (options.windows) shape.holes.push(...options.windows);
  if (spokes) {
    const hole = new T.Path();
    hole.absarc(0, 0, r * 0.82, 0, tau, true);
    shape.holes.push(hole);
  }
  slab(shape, z, h, finish, 0);
  if (spokes) {
    ring(0, 0, z + 0.01, r * 0.86, r * 0.8, h, finish);
    for (let i = 0; i < spokes; i++) {
      const a = (i * tau) / spokes + (options.spokePhase ?? phase);
      const start = bore ? bore + r * 0.079 : 0;
      bar(
        start * Math.cos(a),
        start * Math.sin(a),
        r * 0.81 * Math.cos(a),
        r * 0.81 * Math.sin(a),
        z + 0.01,
        r * (options.spokeWidth ?? 0.115),
        h,
        finish
      );
    }
    ring(0, 0, z, options.hubRadius ?? r * 0.22, bore, h + 0.045, finish);
  }
}
// Shared applied signature, with its face towards -Z before mounting.
export function omegaMark(
  scale,
  z,
  height,
  finish,
  y = 0,
  angle = 0,
  dialMark = false
) {
  // Dial and crown use separate photographed bow profiles. Keep
  // the foot span and rise independent of the widths of the two arcs.
  const [outerSide, outerTop, innerSide, innerTop, toe, ledge, sideY] = dialMark
    ? [2.12, 1.35, 1.54, 0.9, 0.37, -0.81, -0.02]
    : [2.1, 1.54, 1.65, 1.1, 0.45, -0.87, 0.2];
  const mark = new T.Shape();
  mark.moveTo(-1.58, ledge);
  mark.lineTo(-0.82, ledge);
  mark.bezierCurveTo(-outerSide, sideY, -outerTop, 1.53, 0, 1.53);
  mark.bezierCurveTo(outerTop, 1.53, outerSide, sideY, 0.82, ledge);
  mark.lineTo(1.58, ledge);
  mark.lineTo(1.39, -1.13);
  mark.lineTo(toe, -1.13);
  mark.lineTo(toe, ledge);
  mark.bezierCurveTo(innerSide, sideY - 0.04, innerTop, 1.28, 0, 1.28);
  mark.bezierCurveTo(-innerTop, 1.28, -innerSide, sideY - 0.04, -toe, ledge);
  mark.lineTo(-toe, -1.13);
  mark.lineTo(-1.39, -1.13);
  mark.closePath();
  const outline = mark.getPoints(18).map((p) => [p.x * scale, p.y * scale]);
  slab(outline, z, height, finish, 0.036 * scale, 0, y, angle);
}
