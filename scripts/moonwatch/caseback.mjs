import { difference, intersection, union } from "polyclip-ts";
import {
  BoxGeometry,
  BufferGeometry,
  ExtrudeGeometry,
  Float32BufferAttribute,
  LatheGeometry,
  MathUtils,
  Path,
  Shape,
  ShapeUtils,
  Vector2,
} from "three";

import {
  addendum,
  backOffset,
  balanceRadius,
  bladeStud,
  bladeSwing,
  brakeSwing,
  camOutline,
  camTeeth,
  centerHandRise,
  chronoTeeth,
  chronoTip,
  chronoTooth,
  clickArm,
  clutchAngle,
  clutchPivot,
  clutchSpringRoot,
  clutchSpringToe,
  clutchTravel,
  counterFlanks,
  counterPhase,
  couplingCenter,
  couplingRadius,
  driveRadius,
  hairspring,
  hammerLift,
  hammerSwing,
  rearSeat as heartSeat,
  heelRadius,
  hook,
  innerGuide,
  jumper,
  jumperRest,
  jumperTip,
  latch,
  leverPad,
  lowerCam,
  matePhase,
  minuteIndex,
  minuteSeatAngle,
  minutesEdge,
  notchRadius,
  onBack,
  operatingOffset,
  pivots as p,
  pawlPivot,
  plunger,
  rearLeafProfile,
  rearLeafSteps,
  rearLeaves,
  rearSeatAngle,
  returnShape,
  returnStudRadius,
  secondsEdge,
  shoeShift,
  socketRadius,
  stopTipAt,
  swingRadius,
  switchArc,
  tau,
  toeRadius,
  train,
  tripAnchor,
  tripPost,
  windowScale as unit,
  yokeEdge,
  yokeFace,
  yokePin,
  yokeStudRadius,
  yokeTravel,
} from "../../src/features/moonwatch/mechanism.ts";
import { balanceFoot, palletBridge, supportFixing } from "./balance-well.mjs";
import { brakeLever, brakeNose, brakeRadius } from "./brake.mjs";
import {
  add,
  bar,
  bearing,
  cockMount,
  disc,
  fitting,
  fixedHead,
  gear,
  outline,
  part,
  registerPostRadius,
  ring,
  rotatePart,
  screw,
  seatWith,
  slab,
  slabGeometry,
  slottedHead,
  contact as tagMesh,
  turned,
  wheelWindows,
} from "./geometry.mjs";
import {
  backingPosts,
  faceBacking,
  recorderBore,
  runnerProfile,
  transferSeat,
} from "./runner-drive.mjs";
import {
  boltMouth,
  bridgeBlank,
  slot as bridgeSlot,
  roundHole as circle,
  ledgeSeat,
  outerSeat,
  rimInsert,
} from "./train-bridge.mjs";
import { thread, trainScrew, trainSeats } from "./train-fasteners.mjs";

// The uncovered seats remain visible in DTK 14 and 18 and at 340 s
// in the second service. Keep each pilot concentric with its screw.
// The small running clearances and the concealed depths are inferred.
const seats = {
  cam: { at: p.cam, bore: 0.43, floor: 2.296 },
  brake: { at: p.brake, bore: 0.358, floor: 2.635 },
  outer: { at: p.operating, bore: 0.329, floor: 1.811 },
  inner: { at: innerGuide, bore: 0.294, floor: 1.805 },
  reset: { at: p.resetTrip, bore: 0.256, floor: 2.088 },
};
// DTK 30, two independent circle fits to the visible underside walls.
// Use the same curves to leave a land around each recess on the next level.
function trainRecesses(margin) {
  return [
    circle([-0.09, -0.026], 4.301 + margin),
    circle([3.7735, -1.8725], 1.634 + margin),
  ];
}
function pilot({ bore, floor }, x = 0, y = 0) {
  disc(x, y, 1.084, bore - 0.019, floor - 1.074, "steel", 0.006);
}

// Outlines are measured in the rectified window plane (see README).
// Segments contain an endpoint or two cubic control points and an endpoint.
// Use local coordinates so that moving pieces turn about their own arbors.
function profile(
  points,
  z,
  h,
  metal = "silver",
  origin = [0, 0],
  edge = 0.055,
  { deck = false, holes = [], draw = slab } = {}
) {
  const path = new Shape();
  const at = (x, y) => {
    const [u, v] = onBack(x, y);
    return [u - origin[0], v - origin[1]];
  };
  for (const [i, [x, y, u, v, w, t]] of points.entries()) {
    if (!i) path.moveTo(...at(x, y));
    else if (w === undefined) path.lineTo(...at(x, y));
    else path.bezierCurveTo(...at(x, y), ...at(u, v), ...at(w, t));
  }
  path.closePath();
  if (!deck) {
    path.holes.push(...holes);
    draw(path, z, h, metal, edge);
    return;
  }
  const outer = intersection(
    [path.getPoints(12).map((q) => [q.x, q.y])],
    circle(p.center, 13.35)
  );
  const footprint =
    trainDeck === "broad" ? intersection(outer, bridgeBlank(z)) : outer;
  machineDeck(footprint, z, h, metal, edge, false, (cut) =>
    plateSolids(cut, z, h, metal, edge, draw)
  );
}
function machineDeck(
  outer,
  z,
  h,
  metal,
  edge,
  blank = false,
  draw = plateSolids
) {
  // The bore positions use the same axes as their moving assemblies.
  // Hidden depths and working clearances are model dimensions.
  const cuts = [];
  if (z === 2.21 || z === 2.215) cuts.push(circle(cockMount.screw, 0.563));
  // The coarse arc between the balance and runner is visible on three
  // photographs. Open the bed over the center wheel's rim. Its assignment
  // to that wheel is an inference, documented in TOOTH-COUNTS.md.
  if (z < 2.19 && !blank) {
    const relief = intersection(circle(p.center, 3.712), [
      [
        [-0.91, 1.125],
        [3.82, 1.125],
        [3.82, 3.89],
        [-0.91, 3.89],
      ],
    ]);
    cuts.push(...relief);
  }
  const clear = (xy, r, bottom, top) => {
    if (z < top && z + h > bottom) cuts.push(circle(xy, r + edge + 0.028));
  };
  // Mill the slot swept by the input stud. Its bright wall borders
  // the dark opening just to the right of the operating blade.
  if (z < 2.53 && z + h > 0.58) {
    for (const x of [74, 83, 92, 101])
      clear(photoPoint(x, 243), 0.611, 0.58, 2.53);
  }
  // Sweep the folded terminal of the seconds-stop lever around its post.
  for (let i = 0; i <= 12; i++) clear(stopTipAt(i / 12), 0.25, -0.925, 1.73);
  // The upper pierced jewel now passes through the steel setting.
  // Relieve the cock plate only, maintaining clearance at the bevel.
  if (z === 2.21) clear(p.balance, 0.35, 0, 2.57);
  else clear(p.balance, trainDeck ? 0.72 : 0.26, 0, 2.57);
  // The stepped hole continues through every ledge over the seat.
  // The two bridge layers overlap by .002 at the bearing floor.
  if (trainDeck === "intermediate") {
    // Continue the clearance through the lower support and the milled
    // upper face. The head and bearing land are separate from the shank.
    cuts.push(
      circle(supportFixing, (z < 2 ? 0.395 : 0.865) + Math.min(edge, 0.028))
    );
  }
  if (trainDeck === "broad") {
    // The screw beside the bolt stays on the loose train bridge in DTK 29.
    // The blind depth and radial clearance are estimates.
    if (z >= 1.368) cuts.push(circle(boltScrew, 0.302 + Math.min(edge, 0.028)));
    for (const { at, radius } of Object.values(trainSeats)) {
      const r = z < 1.368 ? 0.515 : radius + 0.038;
      cuts.push(circle(at, r + Math.min(edge, 0.028)));
    }
  }
  // The post seen from below in DTK 30 lines up with the small
  // opening above the long channel in 23, 28 and 29. The shoulder
  // below the visible mouth and the depth of the post are inferred.
  if (trainDeck === "broad") {
    const anchor = clickArm.axis.map((v, i) => v + clickArm.anchor[i]);
    cuts.push(
      circle(anchor, (z < 1.752 ? 0.178 : 0.287) + Math.min(edge, 0.028))
    );
  }
  // DTK 30, underside of the detached train bridge. See bridge_under.py.
  // Both pockets open toward the wheels. Their depths and the margin
  // around the balance rim provide clearance in the axial display.
  if (trainDeck === "broad" && (blank || z === 1.752) && z < 2.066) {
    // The visible arcs in DTK 30 belong to the recess walls. Their
    // fitted centres differ from the pivots. Leave both bores on axis.
    cuts.push(...trainRecesses(edge));
    if (z < 1.36) cuts.push(circle(p.balance, balanceRadius + 0.09 + edge));
    if (z > 1.36)
      cuts.push(circle(p.barrel, 0.864), circle(runnerSpringEye, 0.708));
    if (!blank) cuts.push(circle(p.transfer, 0.6));
  }
  // Cut the actual deck and the thin lands below the exposed collars.
  if (trainDeck && z < 1.8) {
    for (const seat of Object.values(seats)) {
      const radius = seat.bore;
      cuts.push(circle(seat.at, radius + Math.min(edge, 0.028) + 0.005));
    }
  }
  // DTK 7, 14 and 18 expose this socket when the head is absent.
  // Let the recessed lip meet the lower deck under the top bridge.
  if (z < 2.47 && z + h > 1.361) {
    // The outer support has a 0.601 wall and a wider 0.607 lip.
    // Retain its seat below the face of the train bridge.
    const rim = trainDeck === "broad" && z >= 1.752 ? 0.622 : 0.591;
    cuts.push(circle(outerSeat, rim));
  }
  clear(innerGuide, 0.366, 1.81, 3.023);
  clear(p.operating, 0.424, 1.81, 2.78);
  clear(p.balance, balanceRadius + (trainDeck ? 0.09 : 0.03), 1.43, 1.87);
  clear(p.balance, 3.94, 1.88, 2.14);
  clear(p.balance, 1.01, 0.91, 1.411);
  clear(p.fork, 2.47, 0.913, 1.408);
  // Stepped staff ends pass into the two seats beneath the balance.
  for (const pivot of [p.fork, p.escape]) clear(pivot, 0.074, 1.408, 1.434);
  clear(p.escape, 1.9, 0.9, 1.405);
  // Retain the original, slightly larger intermediate wheel clearance.
  const stage = train[4];
  clear(
    p.intermediate,
    stage.wheel * (1 + addendum / stage.teeth),
    0.92,
    1.105
  );
  clear(p.intermediate, 0.24, 1.1, 2.42);
  if (trainDeck) {
    // Allow both pinions to pass the lower deck during axial separation.
    clear(p.third, 0.58, 0.9, 2.055);
    clear(p.center, 1.015, 0.9, 1.876);
    clear(p.center, 4.008, 1.876, 2.055);
  }
  clear(p.center, 0.35, 0, 1.38);
  clear(p.center, 0.34, 1.38, 3.5);
  // The underside setting in DTK 30 fills about half the width
  // of the circular seat. Leave the staff bore unchanged.
  clear(p.fourth, trainDeck === "broad" ? 0.592 : 0.34, 0, 1.38);
  clear(p.fourth, 0.66, 1.38, 2.56);
  clear(p.counter, 0.222, -0.6, 1.54);
  clear(p.counter, 0.31, 1.52, 3.48);
  clear(p.counter, minuteIndex.wheel + 0.14, 2.27, 2.47);
  // The round side port already cut through bridgeBlank clears the
  // entire hour stud stroke. Do not add a second offset drilling.
  if (z !== 3.37) clear(p.transfer, 0.27, 1.4, transferSeat.shoulder);
  // DTK 17 shows the full stones on the underside. Compensate for
  // the inward miter of the 80-sided cut so the walls meet the rubies.
  if (z === 3.37)
    for (const { at, stone } of recorderBearings)
      cuts.push(
        circle(at, stone + Math.min(edge, 0.028) / Math.cos(Math.PI / 80))
      );
  if (trainDeck && z < 1.39 && z + h > 1.03) {
    cuts.push(circle(p.barrel, 0.715), circle(p.transfer, 0.482));
  }
  // Both straight and oblique views show a through-hole beside the
  // runner. The brass below it changes with the wheel orientation.
  clear(onBack(434, 458), 0.515, 3.38, 3.8);
  // The main fixing passes through the detached bridge in DTK 16–17.
  // The receiving bore in the train bridge is visible in DTK 18 and 21.
  clear(onBack(318, 311), 0.52, 3.38, 3.8);
  const deck = cuts.length ? difference(outer, ...cuts) : outer;
  draw(deck, z, h, metal, edge);
}
// On the loose bridge in DTK 30 a curved step runs around the
// barrel and across the fourth-wheel shoulder. Keep the lower land
// beside the centre and third. All depths are illustrative.
function underside(deck, z, h, metal, edge) {
  const shoulder = new Shape();
  shoulder.moveTo(1.78, -5.29);
  shoulder.bezierCurveTo(2.89, -6.09, 5.13, -5.15, 5.94, -4.68);
  shoulder.bezierCurveTo(6.85, -5.54, 7.94, -4.38, 7.67, -3.62);
  shoulder.bezierCurveTo(9.56, -3, 10.63, -2, 10.8, -0.04);
  shoulder.lineTo(11.22, 3.09);
  shoulder.lineTo(3.81, 1.44);
  shoulder.closePath();
  const preserve = [
    ...trainRecesses(0.2),
    ...Object.values(trainSeats).map(({ at }) => circle(at, 0.86)),
  ];
  const recess = difference(
    union(circle(p.barrel, 4.79), [
      shoulder.getPoints(24).map(({ x, y }) => [x, y]),
    ]),
    ...preserve
  );
  const seats = [
    circle(p.barrel, 1.11),
    circle(p.fourth, 1.06),
    // This bore straddles the fourth-wheel step. Carry its lip
    // down to the same level as the jewel recess on the low side.
    circle([7.155, -4.32], 0.536),
    ...difference(circle(p.barrel, 3.39), circle(p.barrel, 3.04), ...preserve),
  ];
  // On the back of the plate the three adjacent mouths share a
  // curved relief. The narrow channel near the click is distinct
  // from the opening on the striped side. DTK 30, pixels 683,77
  // through 683,126 and 454,94 through 539,35 respectively.
  const arc = union(
    bridgeSlot([11.57, -5.43], [11.79, -4.91], 0.484),
    bridgeSlot([11.79, -4.91], [11.759, -4.355], 0.484),
    bridgeSlot([11.759, -4.355], [10.925, -3.705], 0.453)
  );
  // The two ledges meet the outside radius of the blank. They
  // are visible at (227,266) and (406,65) in DTK 30. Keep their
  // steps below the face, without cutting the outer silhouette.
  const stemLedge = new Shape();
  stemLedge.moveTo(-13.5, -6.93);
  stemLedge.lineTo(-10.4, -6.36);
  stemLedge.quadraticCurveTo(-9.81, -6.25, -10.05, -6.76);
  stemLedge.bezierCurveTo(-10.13, -7.6, -9.53, -8.99, -9.24, -9.23);
  stemLedge.lineTo(-8.3, -8.32);
  stemLedge.bezierCurveTo(-8.82, -7.52, -9.1, -6.62, -9.58, -4.58);
  stemLedge.lineTo(-10.28, -2.85);
  stemLedge.lineTo(-14, -3.86);
  stemLedge.closePath();
  const clickLedge = new Shape();
  clickLedge.moveTo(-1.66, -13.71);
  clickLedge.bezierCurveTo(-1.24, -12.62, 0.03, -12.31, 0.62, -11.5);
  clickLedge.quadraticCurveTo(1.76, -11.98, 3.26, -10.81);
  clickLedge.lineTo(5.97, -10.6);
  clickLedge.lineTo(4.39, -9.89);
  clickLedge.lineTo(0.44, -10.47);
  clickLedge.quadraticCurveTo(-1.37, -11.58, -4.43, -11.19);
  clickLedge.lineTo(-4.98, -13.57);
  clickLedge.closePath();
  const ledges = [stemLedge, clickLedge].map((land) => [
    land.getPoints(16).map(({ x, y }) => [x, y]),
  ]);
  const anchor = clickArm.axis.map((v, i) => v + clickArm.anchor[i]);
  const clickBed = union(
    circle(clickArm.axis, 1.406),
    bridgeSlot(clickArm.axis, anchor, 0.621)
  );
  // Counterbores on the underside only. Their widths follow the
  // visible rims. Their floors stay independent of the wheel pockets.
  const mouths = [
    circle(rimInsert, 0.426),
    circle(p.cam, 0.763),
    circle(p.brake, 0.693),
    circle(p.resetTrip, 0.477),
    circle(innerGuide, 0.613),
    circle([9.61, -5.42], 0.774),
    circle([7.155, -4.32], 0.536),
    circle(ledgeSeat, 0.565),
    circle(outerSeat, 0.553),
    // Round impressions on the reverse only, near the side and
    // counter screws. DTK 30 (715,130) and (413,482).
    circle([12.08, -2.82], 0.516),
    circle([-7.05, 6.03], 0.656),
    circle([8.25, -8.25], 0.566),
    circle([-4.914, 5.103], 0.578),
    circle(runnerSpringEye, 0.212),
    circle([2.124, -8.162], 0.423),
    ...arc,
    ...clickBed,
  ];
  // Leave a small land inside the two round seats. Neither mark
  // continues to the opposite face in DTK 29.
  disc(12.08, -2.82, z + 0.018, 0.432, 0.132, "steel", 0.017);
  disc(-7.05, 6.03, z + 0.018, 0.562, 0.132, "steel", 0.017);
  // The dark walls in DTK 30 continue around both wheel pockets.
  // Recess the floors into the blank, leaving the click shoulder and
  // drilled mouths at their original depth. These depths are estimates.
  const wheelFloor = 0.192;
  const jewelSeat = 0.252;
  const socket = 0.143;
  const rim = difference(deck, ...recess, ...ledges);
  plateSolids(
    difference(deck, boltMouth),
    z + jewelSeat,
    h - jewelSeat,
    metal,
    edge
  );
  plateSolids(
    difference(deck, ...seats),
    z + wheelFloor,
    jewelSeat - wheelFloor + 0.002,
    "brushed",
    edge
  );
  plateSolids(rim, z + socket, wheelFloor - socket + 0.002, metal, edge);
  plateSolids(difference(rim, ...mouths), z, socket + 0.002, metal, edge);
}
function plateSolids(deck, z, h, metal, edge, draw = slab) {
  const vectors = (ring) =>
    ring.slice(0, -1).map(([x, y]) => new Vector2(x, y));
  for (const [outline, ...holes] of deck) {
    const solid = new Shape(vectors(outline));
    for (const hole of holes) solid.holes.push(new Path(vectors(hole)));
    draw(solid, z, h, metal, Math.min(edge, 0.028));
  }
}
function drivingWheel(drivePhase) {
  // The loose drive has five openings bounded by parallel spoke sides.
  // Cut them and the bore into a single wheel. Both faces remain clean
  // when the assembly is lifted away from the fourth-wheel arbor.
  const tipRadius = chronoTip("drive");
  const windows = wheelWindows(
    tipRadius * 0.34,
    tipRadius * 0.811,
    tipRadius * 0.073,
    0.073
  );
  const bore = 0.19;
  gear(driveRadius, chronoTeeth.drive, 2.56, 0.096, "brass", 0, drivePhase, {
    bore,
    windows,
    flanks: chronoTooth("drive"),
  });
  // The narrow split is visible from the underside. The slide onto the
  // shaft is illustrative. Both groups keep exactly the same rotation.
  const halfSlot = 0.077,
    sleeve = 0.324;
  const outside = Math.asin(halfSlot / sleeve),
    inside = Math.asin(halfSlot / bore);
  const foot = new Shape();
  foot.absarc(0, 0, sleeve, outside, tau - outside, false);
  foot.absarc(0, 0, bore, tau - inside, inside, true);
  foot.closePath();
  // DTK 26. Fit the offset from each face of the web to its bore
  // separately. The higher hub is opposite the split foot.
  slab(foot, 1.896, 0.505, "gold", 0, 0, 0, -Math.PI / 2, 48);
  ring(0, 0, 2.394, sleeve, bore, 0.124, "gold", 0.004, 96);
  ring(0, 0, 2.485, 0.57, bore, 0.081, "gold", 0.014, 96);
  ring(0, 0, 2.648, 0.78, bore, 0.085, "gold", 0.022, 96);
  ring(0, 0, 2.718, 0.71, bore, 0.378, "brass", 0.025, 96);
  ring(0, 0, 3.081, 0.59, bore, 0.415, "gold", 0.018, 96);
  ring(0, 0, 3.488, 0.31, bore, 0.045, "brass", 0.008, 96);
}

// Pixels in the 730-square crop of the upright assembled view. Register
// on the counter and fourth wheel. Keep the independent oblique controls
// in verify.mjs separate from these traced edges.
function aperture(x, y) {
  return [500 + ((x - 365.5) * 502) / 343, 500 + ((y - 371) * 502) / 343];
}
const runnerSpringEye = [-4.16, -2.17];

// Sample the rise across the neck before bending the spring. The extrusion's
// cap triangles span from the fixed heel into the flat contact face. Moving
// only their corners would cut a diagonal through the bearing surface.
function bendRunnerSpring(geo) {
  const { position } = geo.attributes;
  const start = -3.18,
    span = 2.02;
  // The second derivative of the 0.060 mm cubic in normalized coordinates
  // is bounded by 0.36. Linear interpolation over 1/16 errs by <0.00018 mm.
  const intervals = 16;
  const vertices = [];
  function emit(face) {
    for (let i = 2; i < face.length; i++)
      for (const [x, y, z] of [face[0], face[i - 1], face[i]]) {
        const t = Math.max(0, Math.min(1, (x - start) / span));
        vertices.push(x, y, z + 0.06 * t * t * (3 - 2 * t));
      }
  }
  for (let i = 0; i < position.count; i += 3) {
    let face = [i, i + 1, i + 2].map((j) => [
      position.getX(j),
      position.getY(j),
      position.getZ(j),
    ]);
    const lo = Math.min(...face.map((v) => v[0])),
      hi = Math.max(...face.map((v) => v[0]));
    for (let j = 0; j <= intervals; j++) {
      const x = start + (span * j) / intervals;
      if (x <= lo || x >= hi) continue;
      const left = [],
        right = [];
      for (let k = 0; k < face.length; k++) {
        const a = face[k],
          b = face[(k + 1) % face.length];
        if (a[0] <= x) left.push(a);
        if (a[0] >= x) right.push(a);
        if ((a[0] - x) * (b[0] - x) >= 0) continue;
        // Use the same order on each copy of a shared edge.
        const [p, q] = a[0] < b[0] ? [a, b] : [b, a];
        const f = (x - p[0]) / (q[0] - p[0]);
        const point = [x, p[1] + f * (q[1] - p[1]), p[2] + f * (q[2] - p[2])];
        left.push(point);
        right.push(point);
      }
      emit(left);
      face = right;
    }
    emit(face);
  }
  geo.setAttribute("position", new Float32BufferAttribute(vertices, 3));
  geo.deleteAttribute("uv");
  geo.deleteAttribute("normal");
  geo.computeVertexNormals();
}

const photoPoint = (x, y) => onBack(...aperture(x, y));
// DTK 12, 14, 18, 21, 23 and 29. Use the two operating-guide centers
// to register the screw and the receiving pocket together. Its axis is
// independent of the sliding catch and moves with neither pusher.
const boltScrew = [-10.74, -4.78];
function trace(points, ...args) {
  profile(
    points.map((row) =>
      row.flatMap((x, i) => (i % 2 ? [] : aperture(x, row[i + 1])))
    ),
    ...args
  );
}
function bolt(x, y, z, r, angle, title, role) {
  screw(...onBack(x, y), z, r * unit, angle, title, role);
}
function pin(x, y, z, r, metal = "chrome", surround = r) {
  disc(...onBack(x, y), z, surround * unit, 0.065, "dark");
  disc(...onBack(x, y), z + 0.062, r * unit * 0.74, 0.076, metal);
}
// DTK 23, 28 and 29 show a slotted post that stays on the broad
// bridge. The hidden offset and the stop on the carrier are inferred.
function clutchStop() {
  const [x, y] = photoPoint(421, 579),
    angle = 0.875;
  const u = x - 0.09 * Math.sin(angle),
    v = y + 0.09 * Math.cos(angle);
  tagMesh("bridgeEccentric", () =>
    fixedHead(() => {
      ring(x, y, 1.76, 0.613, 0, 0.168, "steel", 0.019, 96);
      ring(u, v, 1.922, 0.48, 0, 0.682, "brushed", 0.009, 128);
      fitting(
        u,
        v,
        2.552,
        0.48,
        0.185,
        "Clutch adjustment eccentric",
        "The carrier swings toward this slotted post on Start. In this reconstruction the carrier stops beside the post when the wheels mesh. The actual adjustment is unknown."
      );
      slottedHead(u, v, 2.552, 0.48, angle);
    })
  );
}
// Cut the bore, the two jaws and the matching seat about one center.
// The narrow seam above the fork follows its rim all the way to the slot.
const pixel = (unit * 502) / 343;
const forkSeat = [365.5 + clutchPivot[0] / pixel, 371 - clutchPivot[1] / pixel];
function arc(radius, from, to) {
  const count = Math.ceil(Math.abs(to - from) / 5);
  return Array.from({ length: count + 1 }, (_, i) => {
    const a = ((from + ((to - from) * i) / count) * tau) / 360;
    return [
      forkSeat[0] + radius * Math.cos(a),
      forkSeat[1] + radius * Math.sin(a),
    ];
  });
}
const throat = 17.3,
  shoulder = 30.35;
let trainDeck = false;
function bridges() {
  trainDeck = "broad";
  part("bridge", 1.25);
  // The spring eye rests on the same post in the installed and loose
  // views. Keep the post with the deck when the leaf and screw lift.
  disc(...runnerSpringEye, 1.363, 0.673, 0.778, "steel", 0.024);
  // The cam and brake bearings stay on the bridge as their screws lift.
  // Each has a wider foot, a turned wall and a short bevel at the mouth.
  for (const [seat, foot, neck] of [
    [seats.cam, 0.804, 0.71],
    [seats.brake, 0.738, 0.61],
  ]) {
    const { at, floor, bore } = seat;
    ring(...at, 1.363, foot, bore, 0.122, "steel", 0.016, 80);
    ring(...at, 1.477, neck, bore, floor - 1.477, "steel", 0.041, 80);
  }
  // The same hollow shoulder carries the two plates left on the
  // post at 2:14 and 2:16. The installed bearing height is inferred.
  ring(...p.brake, 2.627, 0.532, 0.358, 0.505, "steel", 0.009, 96);
  // Both guides pass through the slotted blade above these short rims.
  for (const [seat, bottom] of [
    [seats.outer, 1.351],
    [seats.inner, 1.758],
  ]) {
    const { at, floor, bore } = seat;
    ring(...at, bottom, 0.573, bore, floor - bottom, "steel", 0.015, 80);
  }
  // The uncovered plate shows a standing hammer post between the cam and
  // the operating yoke screw. Restore its landing across the cut in the train deck.
  // The visible axis is constrained. These seat and shank sizes are estimates.
  disc(...p.hammer, 1.343, 0.587, 0.486, "steel", 0.018);
  // The steel post stays on the deck as the brass bearing lifts off.
  disc(...p.hammer, 1.816, 0.419, 1.321, "steel", 0.011);
  disc(...p.hammer, 3.121, 0.272, 0.311, "steel");
  disc(...p.hammer, 3.409, 0.277, 0.137, "polish");
  // DTK 23, 25 and 29 show a filled circle near the rim. Its
  // projection on 30 is the dark mouth above the barrel pocket.
  // The hidden length and fastening of the post remain uncertain.
  disc(...rimInsert, 1.361, 0.4, 0.768, "steel", 0.013);
  // The same pierced outline supplies both levels. A narrow overlap
  // joins the milled step to its floor without coincident top surfaces.
  machineDeck(
    bridgeBlank(1.046),
    1.046,
    0.324,
    "silver",
    0.012,
    true,
    underside
  );
  machineDeck(bridgeBlank(1.38), 1.368, 0.396, "stripes", 0.009, true);
  // Straight caseback crop in verify.mjs and the oblique .004 photo.
  // The bright edge rolls into a recessed jewel seat. A separate split
  // collar runs down the outside of the driving wheel.
  const drawnBridge = (outline, z, h, finish, edge = 0.024) =>
    trace(outline, z, h, finish, [0, 0], edge, { deck: true });
  // The arbor seats opposite the hour bridge. The transfer runs on the upper ledge.
  ring(...p.barrel, 1.035, 0.803, 0.698, 0.341, "polish", 0.009, 96);
  ring(...p.barrel, 1.047, 0.71, 0.243, 0.325, "ruby", 0.017, 96);
  // DTK 29–30. Retain the visible stone diameter and seat the rim
  // against the upper bore wall. Its depth between the ends of the
  // fourth pinion and split drive is inferred from DTK 33 and 26.
  ring(...p.fourth, 1.62, 0.706, 0.508, 0.25, "polish", 0.012, 96);
  ring(...p.fourth, 1.615, 0.522, 0.191, 0.261, "ruby", 0.008, 96);
  // A round lip remains around the empty pivot in DTK 23 and 28.
  // Keep the whole split shoulder supported at the edge of the well.
  // The exposed radius measures about 0.39 in DTK 21 and 23. Keep the
  // 0.382 running bore formerly set by the bevel on the steel overlay.
  ring(...clutchPivot, 1.832, 0.71, 0.382, 0.243, "steel", 0.009, 96);
  // The split eye runs on the fixed cylindrical shoulder, not the short
  // bevel around a generic screw. The depth of the shoulder is inferred.
  // DTK 20 shows the fitting still in the detached split eye. The
  // open bore in DTK 21 stays on the bridge when the yoke lifts.
  fixedHead(() => {
    const radius = 0.663;
    const seat = 2.075;
    const head = 2.185;
    fitting(
      ...clutchPivot,
      head,
      radius,
      0.185,
      "Coupling yoke pivot",
      "Start the chronograph and watch the slit beside the screw. The fork turns around the smooth shoulder while the slot stays still. The shape below the head is inferred."
    );
    // Keep the stem clear of the intermediate wheel under the bridge.
    disc(...clutchPivot, 1.455, 0.338, 0.62, "steel", 0.008);
    disc(...clutchPivot, seat, radius, 2.152 - seat, "steel", 0.008);
    ring(...clutchPivot, 2.152, radius, 0.603, 0.214, "dark", 0.007, 80);
    disc(...clutchPivot, 2.152, 0.601, 0.061, "black", 0.002);
    slottedHead(...clutchPivot, head, 0.586, -0.748);
  }, "arm");
  // DTK 18, 21, 23 and 29 show the same continuous face past
  // the counter. The higher scallops in the assembled outline
  // disappear with the chronograph parts. Keep the socket itself.
  // The exposed mouth is approximately 36 image pixels across in DTK 7.
  // The inner step, engagement depth and smooth shank are inferred.
  ring(...outerSeat, 1.356, 0.601, 0.376, 0.823, "steel", 0.012, 80);
  ring(...outerSeat, 2.171, 0.607, 0.545, 0.299, "silver", 0.009, 80);
  tagMesh("outerBridgeFastener", () => {
    disc(...outerSeat, 1.358, 0.356, 1.115, "steel", 0.009);
    screw(
      ...outerSeat,
      2.47,
      33 * unit,
      -1.359,
      "Outer bridge screw",
      "The head clamps the outer ledge beside the start lever. The loose movement shows the open socket. The hidden shank and its depth are inferred."
    );
  });
  trainScrew(trainSeats.counter);
  // DTK 28–30. The loose cylinder has a substantial side wall. Fit
  // the existing candidate insert down the existing bridge opening.
  // The internal step, running fit and lower face are inferred. There
  // is no established through path from this insert to the setting lever.
  const insert = new LatheGeometry(
    [
      [0, 1.056],
      [0.572, 1.056],
      [0.581, 1.065],
      [0.581, 1.77],
      [0.633, 1.77],
      [0.642, 1.779],
      [0.642, 2.14],
      [0.633, 2.149],
      [0, 2.149],
    ].map(([r, z]) => new Vector2(r, z)),
    48
  );
  add(insert.rotateX(Math.PI / 2), "steel", -12.07, 1.7, 0);
  // DTK 23, 28 and 29 show one striped face from the centre bushing
  // to the rim, pierced by the same holes as the blank underneath it.
  // DTK 29 and the film at 5:54 show the stripes continuing to
  // the outer edge under the balance cock. Keep the narrow pivot
  // channel on the opposite side below the moving carrier.
  const top = difference(
    bridgeBlank(1.8),
    circle(p.resetTrip, 0.916),
    circle(runnerSpringEye, 0.686),
    circle(p.brake, 0.81),
    circle(p.cam, 0.73),
    circle(p.hammer, 0.45),
    circle(p.barrel, 0.864),
    circle([7.155, -4.32], 0.63),
    circle([9.61, -5.42], 1.185),
    circle(ledgeSeat, 0.81),
    circle([-12.07, 1.7], 0.666),
    circle([2.124, -8.162], 0.713),
    circle(p.counter, 0.39),
    // Keep the deck continuous under the split yoke. Only the round
    // pivot seat breaks the face between the well and the side port.
    circle(clutchPivot, 0.715),
    ...Object.values(seats).map(({ at, bore }) => circle(at, bore + 0.04))
  );
  machineDeck(top, 1.752, 0.314, "silver", 0);
  // Retain the higher shelf under the split pivot. Both channels
  // open through this step wherever it intersects the main outline.
  const shelf = intersection(bridgeBlank(1.78), [
    [
      [5.54, -11],
      [14, -11],
      [14, 5.5],
      [8.65, 4.33],
      [7.78, 1.6],
      [5.54, 1.21],
    ],
  ]);
  machineDeck(shelf, 1.757, 0.093, "stripes", 0.01);
  tagMesh("bridgeRecess", () =>
    screw(
      ...ledgeSeat,
      1.85,
      29 * unit,
      -0.52,
      "Recessed bridge fixing",
      "The curved lever passes over this head. The model seats it on the bridge below. The photographs leave its thread and exact fastening point hidden."
    )
  );
  // DTK 28–30. The slender return follows the long recess and
  // stays with the bridge. Its underside and load are unresolved.
  const strip = new Shape();
  strip.moveTo(1.06, -6.19);
  strip.lineTo(6.19, -8.52);
  strip.bezierCurveTo(7.49, -9.03, 8.07, -7.32, 6.86, -6.84);
  strip.lineTo(3.24, -5.35);
  strip.lineTo(3.18, -5.49);
  strip.lineTo(6.8, -7.0);
  strip.bezierCurveTo(7.8, -7.37, 7.24, -8.75, 6.26, -8.34);
  strip.lineTo(1.13, -6.02);
  strip.closePath();
  slab(strip, 1.719, 0.146, "steel", 0.018);
  // Turned boss visible on both the installed and loose bridge.
  ring(9.61, -5.42, 1.756, 1.16, 0.454, 0.207, "steel", 0.035, 80);
  ring(9.61, -5.42, 1.941, 0.65, 0.418, 0.318, "steel", 0.036, 80);
  ring(7.155, -4.32, 1.752, 0.594, 0.337, 0.37, "steel", 0.033, 80);
  trainScrew(trainSeats.rim);
  trainScrew(trainSeats.drive);
  clutchStop();
  // DTK 23 to 25. The striped support and jewel lift away while the
  // pivot eye remains in the large bridge. The lower relief is estimated.
  trainDeck = "intermediate";
  part("intermediateBridge", 1.25, [0, 0], 0, "bridge");
  drawnBridge(
    [
      [569, 102],
      [604, 118, 660, 184, 675, 239],
      [572, 239],
      [560, 273, 566, 305, 528, 296],
      [505, 279, 520, 255, 542, 251],
      [571, 247, 579, 206, 577, 178],
      [576, 152, 564, 120, 569, 102],
    ],
    1.43,
    0.647,
    "silver",
    0.009
  );
  drawnBridge(
    [
      [569, 102],
      [605, 117, 662, 184, 680, 256],
      [665, 255, 651, 259, 639, 264],
      ...arc(shoulder + 1.24, -35, -201),
      [570, 299],
      [557, 307, 527, 309, 518, 293],
      [506, 273, 518, 253, 541, 250],
      [571, 247, 579, 206, 577, 178],
      [576, 152, 564, 120, 569, 102],
    ],
    2.077,
    0.316,
    "stripes",
    0.009
  );
  drawnBridge(
    [
      [570, 103],
      [572, 119, 578, 150, 582, 179],
      [586, 208, 574, 251, 542, 254],
      [523, 256, 513, 274, 523, 295],
      [516, 295],
      [502, 271, 517, 247, 539, 245],
      [567, 244, 577, 204, 572, 177],
      [568, 143, 562, 115, 570, 103],
    ],
    2.116,
    0.282,
    "chrome",
    0.013
  );
  // The screw has a wide polished countersink. Its reference slot
  // slopes upward a little toward the outer edge.
  // The installed screw and split pivot were located together against
  // the runner and drive in four service views. See REVISION-16.
  const upper = supportFixing;
  // DTK 21–25. The bright countersink surrounds a dark narrow gap.
  // The two shoulders, hidden shank and depth of the step are estimates.
  ring(...upper, 1.415, 0.51, 0.395, 0.067, "silver", 0.008, 96);
  ring(...upper, 2.074, 0.896, 0.395, 0.232, "silver", 0.004, 96);
  ring(...upper, 2.303, 0.898, 0.831, 0.092, "dark", 0.003, 96);
  ring(...upper, 2.39, 0.997, 0.838, 0.056, "chrome", 0.012, 96);
  fitting(
    ...upper,
    2.306,
    0.789,
    0.268,
    "Train bridge screw",
    "This screw holds the intermediate wheel bridge. It passes through the striped support into the plate. The depth of the recess and the length of the shank are estimates."
  );
  tagMesh("intermediateScrew", () => {
    disc(...upper, 0.472, 0.321, 1.85, "steel", 0.006);
    disc(...upper, 2.306, 0.789, 0.12, "steel", 0.008);
    slottedHead(...upper, 2.389, 0.789, 2.501, 0.12);
  });
  ring(...p.intermediate, 2.391, 0.838, 0.707, 0.089, "polish", 0.022);
  ring(...p.intermediate, 2.393, 0.708, 0.538, 0.064, "dark", 0.016);
  ring(...p.intermediate, 2.394, 0.554, 0.175, 0.092, "ruby", 0.035);
  ring(...p.intermediate, 2.481, 0.337, 0.147, 0.027, "ruby", 0.009);
  ring(...p.intermediate, 2.397, 0.21, 0.147, 0.088, "dark", 0.005, 80);

  palletBridge();
  // DTK 29 shows one plate. Retain separate meshes so the underside
  // and the bearing surface can be checked at their common shoulder.
  trainDeck = "broad";
  part("centerBridge", 1.25, [0, 0], 0, "bridge");
  const bearingHoles = [];
  for (const [xy, radius, bore] of [
    [p.transfer, 0.48, 0.074],
    [p.center, 0.79, 0.448],
    [p.third, 0.64, 0.169],
  ]) {
    bearingHoles.push(circle(xy, radius + 0.05));
    ring(
      ...xy,
      2.063,
      radius + 0.104,
      radius - 0.014,
      0.074,
      "polish",
      0.008,
      96
    );
    if (xy === p.center) {
      // The bridge and mainplate both carry center wheel bushings.
      // DTK 23, 28 and 29 show the warm annulus around the bore.
      ring(...xy, 2.067, radius, bore, 0.059, "bushing", 0.006, 96);
      ring(...xy, 2.125, 0.731, 0.59, 0.013, "bushing", 0.004, 96);
      ring(...xy, 2.125, 0.574, 0.519, 0.007, "dark", 0.002, 96);
      ring(...xy, 2.125, 0.522, bore, 0.014, "bushing", 0.004, 96);
    } else {
      ring(...xy, 2.067, radius, bore, 0.066, "ruby", 0.008, 96);
    }
  }
  // The stripe runs to the balance well. Only the circular port has
  // a polished bevel, flush with the surrounding face (DTK 21 and 29).
  const sidePort = [12.16, 1.61];
  const portRadius = 0.861;
  // The lathe rounds local coordinates to Float32 before translation.
  // Match that order so the two walls meet at every vertex.
  const [rim] = circle([0, 0], portRadius);
  const portCut = rim.map(([x, y]) => [
    sidePort[0] + Math.fround(x),
    sidePort[1] + Math.fround(y),
  ]);
  ring(
    ...sidePort,
    2.066,
    portRadius,
    0.792,
    0.055,
    "polish",
    0.021,
    rim.length
  );
  machineDeck(
    difference(top, ...bearingHoles, [portCut]),
    2.066,
    0.055,
    "stripes",
    0,
    true
  );
  trainDeck = false;
  part("balanceCock", 1.25, [0, 0], 0, "bridge");
  // Recess and stud block adjacent to the shock setting.
  trace(
    [
      [464, 162],
      [467, 136],
      [497, 129],
      [506, 154],
      [489, 172],
    ],
    2.146,
    0.114,
    "steel"
  );
  bolt(
    ...aperture(495, 151),
    2.26,
    12,
    -0.33,
    "Hairspring stud carrier",
    "The terminal of the hairspring stays here while its inner coil turns with the balance. This small fixing holds the outer attachment. Its seat is inferred."
  );
  pin(...aperture(485, 171), 2.27, 9, "steel");

  trace(
    [
      [136, 116],
      [213, 118, 295, 132, 364, 197],
      [372, 208],
      [317, 159, 223, 138, 140, 125],
    ],
    2.215,
    0.219,
    "polish",
    [0, 0],
    0.015,
    { deck: true }
  );
  trace(
    [
      [131, 91],
      [181, 42, 277, 16, 330, 24],
      [340, 72, 357, 111, 402, 136],
      [440, 142, 448, 160, 464, 161],
      [482, 155, 499, 162, 499, 181],
      [497, 201, 479, 206, 467, 200],
      [459, 199, 453, 208, 444, 216],
      [422, 234, 393, 228, 374, 208],
      [320, 156, 215, 126, 151, 123],
      [137, 122, 127, 114, 131, 91],
    ],
    2.21,
    0.47,
    "stripes",
    [0, 0],
    0.044,
    { deck: true }
  );
  balanceFoot();
  pin(670, 225, 2.68, 13, "polish");
  trace(
    [
      [457, 173],
      [464, 158, 481, 155, 495, 161],
      [511, 170, 503, 193, 495, 197],
      [481, 203],
      [468, 201, 458, 193, 454, 196],
    ],
    2.499,
    0.163,
    "brushed",
    [0, 0],
    0.033
  );
  // DTK 22 locates the terminal by the dark fitting. Recess the
  // underside of its carrier around the gold stud, above the free
  // ribbon. The attachment and the hidden fit are inferred.
  const stud = [p.balance[0] + hairspring.outer, p.balance[1]];
  ring(...stud, 1.989, 0.174, 0.138, 0.075, "brushed", 0.004, 72);
  disc(...stud, 2.034, 0.174, 0.283, "brushed", 0.005);
  bar(
    p.balance[0] + hairspring.outer,
    p.balance[1],
    ...onBack(699, 197),
    2.235,
    0.282,
    0.127,
    "steel"
  );
  // Slotted end of the stud next to the balance cock.
  bolt(
    699,
    197,
    2.462,
    9,
    1.18,
    "Hairspring stud",
    "This small slot is beside the fixed end of the hairspring. The outer attachment holds still while the balance turns. The fastener shape is an estimate."
  );
  // The .004 macro resolves two opposed spring tongues over the cap
  // jewel, the radial gaps at three and nine, and a stepped outer setting.
  const xy = p.balance;
  // An endstone needs an open path from the pierced jewel. The hidden
  // journal length and the two stepped steel seats are inferred.
  ring(...xy, 2.387, 0.365, 0.254, 0.468, "ruby", 0.008, 80);
  ring(...xy, 2.665, 1.99, 0.365, 0.11, "steel", 0.013, 80);
  ring(...xy, 2.77, 1.96, 1.838, 0.127, "chrome", 0.042);
  ring(...xy, 2.77, 1.84, 1.24, 0.195, "brushed", 0.036);
  ring(...xy, 2.766, 1.266, 1.185, 0.149, "dark");
  ring(...xy, 2.77, 1.191, 0.365, 0.118, "steel", 0.013, 80);
  ring(...xy, 2.885, 1.164, 0.867, 0.178, "polish");
  ring(...xy, 2.888, 0.885, 0.717, 0.185, "dark");
  disc(...xy, 2.888, 0.718, 0.188, "ruby", 0.071);
  ring(...xy, 3.071, 0.72, 0.661, 0.042, "gold");
  const cap = new Shape();
  cap.moveTo(0.861, 0.075);
  cap.bezierCurveTo(0.816, 0.453, 0.527, 0.881, 0.106, 0.884);
  cap.lineTo(0.106, 0.515);
  cap.lineTo(0.232, 0.432);
  cap.lineTo(0.232, 0.358);
  cap.quadraticCurveTo(0, 0.282, -0.232, 0.358);
  cap.lineTo(-0.232, 0.432);
  cap.lineTo(-0.106, 0.515);
  cap.lineTo(-0.106, 0.884);
  cap.bezierCurveTo(-0.527, 0.881, -0.816, 0.453, -0.861, 0.075);
  cap.lineTo(-1.105, 0.075);
  cap.bezierCurveTo(-1, 1.44, 1, 1.44, 1.105, 0.075);
  cap.closePath();
  for (const side of [-1, 1]) {
    slab(
      cap,
      3.111,
      0.088,
      "polish",
      0.018,
      ...xy,
      side === 1 ? 0 : Math.PI,
      14
    );
    bar(
      xy[0] + side * 1.169,
      xy[1],
      xy[0] + side * 1.728,
      xy[1],
      2.97,
      0.308,
      0.048,
      "dark"
    );
    bar(
      xy[0] + side * 1.185,
      xy[1],
      xy[0] + side * 1.52,
      xy[1],
      3.018,
      0.264,
      0.094,
      "chrome"
    );
  }
}
// Retain the lower face and mitered wall from the standard extrusion.
// Moving the top edge can turn diagonals of the old triangulation inside
// out. Triangulate the new face with the original bores and join it to
// the bevel at identical Float32 coordinates.
function beveledPlate(path, z, h, metal, edge, inset, drop, step) {
  const { geo, bevel } = slabGeometry(path, h, edge);
  const { position } = geo.attributes;
  const top = Math.fround(h - bevel);
  const shoulder = Math.fround(h - 2 * bevel);
  const vertices = [];
  for (let i = 0; i < position.count; i += 3) {
    const face = [i, i + 1, i + 2];
    if (face.every((j) => position.getZ(j) === top)) continue;
    // A stepped bore keeps the original hole in the lower bevel.
    // Spread the wall above that bevel and connect each lower edge
    // to its new position with a flat shoulder for the screw head.
    const wide = step && face.every((j) => position.getZ(j) >= 0);
    if (wide) {
      const base = face.filter((j) => position.getZ(j) === 0);
      if (base.length === 2) {
        const [a, b] = base.map((j) => [position.getX(j), position.getY(j)]);
        const c = step(...a),
          d = step(...b);
        if (c && d) {
          if ((c[0] - a[0]) * (d[1] - a[1]) < (c[1] - a[1]) * (d[0] - a[0])) {
            vertices.push(...a, 0, ...d, 0, ...c, 0, ...a, 0, ...b, 0, ...d, 0);
          } else {
            vertices.push(...a, 0, ...c, 0, ...d, 0, ...a, 0, ...d, 0, ...b, 0);
          }
        }
      }
    }
    for (const j of face) {
      const x = position.getX(j),
        y = position.getY(j),
        level = position.getZ(j);
      const enlarged = wide && step(x, y);
      if (enlarged) vertices.push(...enlarged, level);
      else if (level === top) vertices.push(...inset(x, y), level);
      else if (level === shoulder) vertices.push(x, y, level - drop(x, y));
      else vertices.push(x, y, level);
    }
  }
  const { shape, holes } = path.extractPoints(
    geo.parameters.options.curveSegments
  );
  const rim = shape.map(
    ({ x, y }) => new Vector2(...inset(Math.fround(x), Math.fround(y)))
  );
  if (step)
    for (const hole of holes)
      for (const point of hole) {
        const enlarged = step(Math.fround(point.x), Math.fround(point.y));
        if (enlarged) point.set(...enlarged);
      }
  const faces = ShapeUtils.triangulateShape(rim, holes);
  const corners = rim.concat(...holes);
  for (const face of faces)
    for (const j of face) vertices.push(corners[j].x, corners[j].y, top);
  geo.setAttribute("position", new Float32BufferAttribute(vertices, 3));
  geo.deleteAttribute("uv");
  if (step) geo.deleteAttribute("normal");
  geo.computeVertexNormals();
  add(geo, metal, 0, 0, z + bevel);
}

// The lit edge beside the balance narrows in all three views. The far
// side of the dark band is ambiguous, so keep the wall in place. Sample
// the estimated taper on the existing rim between Y = 3 and 6.
function chronographPlate(path, z, h, metal, edge) {
  const taper = (x, y) => {
    if (x < -1.6) return 0;
    const t = Math.max(0, 1 - Math.abs(y - 4.5) / 1.5);
    return 0.12 * t * t * (3 - 2 * t);
  };
  // Between the two large jewels the bright face ends inside the wall.
  // Move only the upper edge. Ease back along 0.65 mm of the perimeter
  // at each end so the bevel clears the central setting (CASEBACK-FIT).
  const rim = path.getPoints();
  const i = rim.findIndex(
    (a, j) => j + 1 < rim.length && a.distanceTo(rim[j + 1]) > 4
  );
  if (i < 0) throw Error("Missing chronograph bridge diagonal");
  const axis = rim[i + 1].clone().sub(rim[i]);
  const normal = new Vector2(-axis.y, axis.x).normalize();
  const offsets = [];
  for (const step of [-1, 1]) {
    let j = step < 0 ? i : i + 1;
    let run = 0;
    while (run < 0.65) {
      const a = rim[j];
      offsets.push({
        x: Math.fround(a.x),
        y: Math.fround(a.y),
        inset: 0.22 * (1 - MathUtils.smoothstep(run, 0, 0.65)),
      });
      j = (j + step + rim.length) % rim.length;
      run += a.distanceTo(rim[j]);
    }
  }
  const inset = (x, y) => {
    const d = offsets.find((p) => p.x === x && p.y === y)?.inset ?? 0;
    return [x - taper(x, y) + d * normal.x, y + d * normal.y];
  };
  // DTK 16 shows a much wider dark mouth than the bore on 17.
  const [fx, fy] = onBack(318, 311);
  const step = (x, y) => {
    const r = Math.hypot(x - fx, y - fy);
    if (r > 0.65) return;
    return [x + (0.34 * (x - fx)) / r, y + (0.34 * (y - fy)) / r];
  };
  beveledPlate(path, z, h, metal, edge, inset, taper, step);
}
const recorderBearings = [
  { at: p.center, stone: 0.623, bore: 0.101, rim: 0.957, top: 4.036 },
  { at: p.counter, stone: 0.623, bore: 0.101, rim: 0.957, top: 4.036 },
  {
    at: p.transfer,
    stone: 0.48,
    bore: 0.074,
    rim: 0.548,
    top: transferSeat.top,
  },
];

// DTK 16 and 17 show the same three pierced rubies from opposite
// sides. Turn each as a single stone. The flared underside clears the
// existing arbor shoulder. Oil sinks and hidden depths are estimates.
function bridgeBearing({ at, stone, bore, rim, top }) {
  const turn = (material, section) => {
    const lathe = new LatheGeometry(
      [...section, section[0]].map(([r, z]) => new Vector2(r, z)),
      80
    );
    add(lathe.rotateX(Math.PI / 2), material, ...at, 0);
  };
  // Both narrow shoulders must land on the jewel face. A bell
  // wide enough to admit the runner shoulder lets the sweep hand
  // hit the minute cap first. Retain both taper stations and the
  // metering bore. The minute counter has its own wider shoulder.
  const narrow = at === p.transfer || at === p.center;
  const underside = at === p.transfer ? transferSeat.underside : 3.42;
  const mouth = narrow ? bore * 1.8 : stone * 0.59;
  const flare = (ratio) =>
    narrow
      ? bore + ((mouth - bore) * (stone * ratio - bore)) / (stone * 0.59 - bore)
      : stone * ratio;
  turn("ruby", [
    [mouth, underside],
    [stone - 0.024, underside],
    [stone, 3.444],
    [stone, top - 0.037],
    [stone - 0.04, top],
    [bore * 1.8, top],
    [bore, top - 0.043],
    [bore, top - 0.23],
    [flare(0.43), 3.579],
    [flare(0.56), 3.503],
  ]);
  // The two large polished surrounds and the much narrower third
  // one are contiguous with the bridge face. No stacked washers.
  turn("chrome", [
    [stone, 3.8],
    [rim, 3.8],
    [rim, 3.824],
    [stone + 0.032, top - 0.065],
    [stone, top - 0.055],
  ]);
}
function chronographBridge() {
  part("works", 2.9, [0, 0], 0, "bridge");
  // DTK 16 and 17 show a broad rounded end over the slot and a
  // shoulder behind the jumper pivot. Keep clear of the recessed screw
  // behind it. The other edge sweeps under the balance into a sharp elbow.
  trace(
    [
      [139, 186],
      [127.8, 163, 143, 153, 166, 158.7],
      [192, 164, 245, 181.5, 286, 196],
      [299, 212, 318, 232, 337.9, 250],
      [342.5, 263, 344, 274, 343.8, 284],
      [342.5, 303, 345.3, 315.5, 355, 326],
      [363, 337, 371, 339, 378, 342],
      [395, 350, 404, 372, 390, 391],
      [377, 408, 353, 404, 341, 397],
      [253, 338],
      [237, 329, 226, 341, 226, 363],
      [230, 389, 216, 403, 194, 403],
      [170, 404, 161, 389, 162, 365],
      [163, 347, 148, 333, 128, 318],
      [116, 306, 116, 286, 133, 278],
      [159, 269.5, 165, 265, 172, 258],
      [185, 242, 178, 234, 139, 186],
    ],
    3.37,
    0.43,
    "stripes",
    [0, 0],
    0.043,
    { deck: true, draw: chronographPlate }
  );
  for (const seat of recorderBearings) bridgeBearing(seat);
  // DTK 17, broad underside land around the screw. Its two concave
  // arcs pass above the transfer and counter. Keep inside the estimated
  // edge near the spring. The step and its running gaps are modeled.
  const land = new Shape();
  land.moveTo(-0.867, 3.332);
  land.lineTo(-1.14, 4.794);
  land.bezierCurveTo(-1.992, 5.545, -2.811, 6.364, -3.769, 7.011);
  land.bezierCurveTo(-4.038, 6.127, -4.899, 5.805, -5.643, 6.074);
  land.lineTo(-7.782, 3.3);
  land.bezierCurveTo(-7.995, 3.09, -7.916, 2.76, -7.628, 2.81);
  land.bezierCurveTo(-6.888, 3.103, -5.894, 2.964, -5.188, 2.579);
  land.bezierCurveTo(-4.821, 3.691, -4.11, 4.136, -3.021, 4.005);
  land.bezierCurveTo(-2.349, 3.919, -1.867, 3.619, -1.397, 3.029);
  land.closePath();
  const fixing = new Path();
  fixing.absarc(...onBack(318, 311), 0.596, 0, tau, true);
  land.holes.push(fixing);
  slab(land, 2.125, 1.245, "brushed", 0.012, 0, 0, 0, 24);
  // DTK 17, 18 and 21. Fit both projections to their receiving
  // openings. Keep the first above the full sweep of the balance.
  disc(-2.16, 4.74, 1.9, 0.475, 0.225, "brushed", 0.009);
  // DTK 17 shows a second raised face with its own round projection.
  // Keep the inner diagonal clear of the leaf. Center the pilot in the
  // elongated opening visible after removal (18, 21). Depth is estimated.
  const end = new Shape();
  end.moveTo(-6.64, 7.973);
  end.lineTo(-8.228, 8.259);
  end.bezierCurveTo(-8.853, 8.337, -9.16, 7.729, -8.958, 7.255);
  end.bezierCurveTo(-8.779, 6.982, -8.571, 6.752, -8.329, 6.517);
  end.lineTo(-7.725, 5.758);
  end.lineTo(-6.667, 6.951);
  end.closePath();
  slab(end, 2.125, 1.245, "brushed", 0.013, 0, 0, 0, 24);
  disc(-8.14, 7.375, 1.81, 0.475, 0.315, "brushed", 0.009);
  // DTK 16 and 17 show a tall cylindrical head and seven full
  // crest intervals. A short plain neck runs up to the shoulder.
  // The depth of the seat and the exposed tip are estimates.
  const [x, y] = onBack(318, 311);
  const seat = 3.398;
  fitting(
    x,
    y,
    seat,
    0.81,
    0.602,
    "Chronograph bridge screw",
    "The head rests in a recess in the chronograph bridge. The threaded shank enters the train bridge. The model leaves the receiving bore smooth for the exploded view."
  );
  tagMesh("chronographScrew", () => {
    disc(x, y, 1.14, 0.377, seat - 1.14, "steel", 0.019);
    thread(x, y, {
      turns: 7.5,
      start: 1.282,
      pitch: 0.248,
      root: 0.365,
      crest: 0.47,
    });
    disc(x, y, 3.244, 0.427, seat - 3.244, "steel", 0.011);
    disc(x, y, seat, 0.81, 0.445, "steel", 0.015);
    // Slot direction and width relative to the installed head on DTK 14.
    slottedHead(x, y, 3.815, 0.81, -1.17, 0.12);
  });
  // DTK 16 shows these ends in the top face. Use the same axes as
  // the much narrower posts meeting the flat underside in DTK 17.
  for (const [axis, metal] of [
    [jumper.axis, "steel"],
    [jumper.root, "brass"],
  ]) {
    disc(...axis, 3.8, 0.35, 0.065, "dark");
    disc(...axis, 3.862, 0.257, 0.076, metal);
  }
  ring(...onBack(434, 458), 3.799, 0.608, 0.562, 0.018, "polish", 0.006);
}
// The long straight side of the cap is a single chord in the trace.
// Subdivide it before extrusion so the upper bevel can taper while
// the outer wall and underside keep their original straight profile.
function couplingCap(path, z, h, metal, edge) {
  const rim = path.getPoints(8);
  const i = rim.findIndex(
    (a, j) => j + 1 < rim.length && a.distanceTo(rim[j + 1]) > 3
  );
  if (i < 0) throw Error("Missing coupling cap diagonal");
  const a = rim[i],
    b = rim[i + 1];
  // Dyadic stations between Float32 endpoints keep the segments
  // collinear when ExtrudeGeometry calculates its miter offsets.
  for (const v of [a, b]) v.set(Math.fround(v.x), Math.fround(v.y));
  const axis = b.clone().sub(a);
  const length = axis.length();
  const normal = new Vector2(axis.y, -axis.x).normalize();
  const steps = 32;
  rim.splice(
    i + 1,
    0,
    ...Array.from({ length: steps - 1 }, (_, j) =>
      a.clone().lerp(b, (j + 1) / steps)
    )
  );
  const plate = new Shape(rim);
  plate.holes = path.holes;

  // The bright edge continues toward the screw through the end of
  // the diagonal. Ease out around the turn, retaining the original
  // wall and bevel depth. The 0.55 mm transition is an estimate.
  const inset = (x, y) => {
    const delta = new Vector2(x, y).sub(a);
    const s = delta.dot(axis) / (length * length);
    const across = delta.dot(normal);
    let d;
    if (Math.abs(across) < 1e-5) d = 0.16 * MathUtils.smoothstep(s, 0.14, 0.75);
    else if (s > 1 && across > 0 && across < 0.55)
      d = 0.16 * (1 - MathUtils.smoothstep(across, 0, 0.55));
    else return [x, y];
    return [x + normal.x * d, y + normal.y * d];
  };
  beveledPlate(plate, z, h, metal, edge, inset, () => 0);
}
function wheels() {
  const [x, y] = couplingCenter(1);
  const contact = Math.atan2(y, x);
  // Set the inner wheel at the middle of a runner gap in the closed pose.
  const couplingPhase =
    contact + Math.PI + (clutchTravel * swingRadius) / couplingRadius;
  const drivePhase = matePhase(
    clutchAngle(0) + Math.PI,
    chronoTeeth.coupling,
    chronoTeeth.drive,
    couplingPhase
  );
  part("drive", 2, p.fourth);
  drivingWheel(drivePhase);

  part("coupling", 2, couplingCenter(0));
  // Both faces show one five-spoke wheel. Its single row of points
  // spans the two working heights. The hidden thickness is inferred.
  const couplingTip = chronoTip("coupling");
  gear(
    couplingRadius,
    chronoTeeth.coupling,
    2.56,
    0.21,
    "gold",
    0,
    couplingPhase,
    {
      windows: [
        recorderBore(0.208),
        ...wheelWindows(0.78, 0.802 * couplingTip, 0.065 * couplingTip, 0.67),
      ],
      flanks: chronoTooth("coupling"),
    }
  );
  // Carry thrust on the lower bushing and the upper ruby in place of
  // the spokes or the underside of the cock. Infer 0.040 endshake
  // each way as on the central runner. The wheel sits on the turned
  // shoulder with its bore matching the 20 sides of the axle.
  const lower = 2.481 + 0.04;
  const upper = 3.234 - 0.04;
  const axleProfile = new LatheGeometry(
    [
      [0, 2.196],
      [0.163, 2.196],
      [0.208, 2.241],
      [0.208, lower],
      [0.32, lower],
      [0.32, 2.56],
      [0.208, 2.56],
      [0.208, upper - 0.045],
      [0.163, upper],
      [0, upper],
    ].map(([r, z]) => new Vector2(r, z)),
    20
  );
  add(axleProfile.rotateX(Math.PI / 2), "silver");
  disc(0, 0, upper, 0.103, 3.413 - upper, "polish", 0.006);
  // Detached yoke at 2:24. The split bearing, curved spine, open
  // shoulder-screw hole, cap foot and cam nose form one rigid carrier.
  part("arm", 2, clutchPivot, 0, "coupling");
  const local = ([x, y]) => [x - clutchPivot[0], y - clutchPivot[1]];
  const axle = local(couplingCenter(0));
  const heel = local(p.clutchHeel);
  const hold = local(onBack(765, 660));
  const bore = ([x, y], radius) => {
    const cut = new Path();
    cut.absarc(x, y, radius, 0, tau, true);
    return cut;
  };
  trace(
    [
      ...arc(throat, -119, -460),
      ...arc(shoulder, -100, 12),
      [637, 307, 631, 322, 645, 322],
      [651, 372, 650, 444, 600, 481],
      [579, 498, 558, 499, 537, 513],
      [507, 540, 508, 564, 487, 567],
      [484, 561, 474, 521, 441, 502],
      [429, 487, 433, 452, 453, 450],
      [462, 448, 477, 448, 479, 459],
      [480, 483, 495, 477, 508, 468],
      [520, 461, 532, 456, 548, 453],
      [627, 432, 640, 350, 588, 315],
      ...arc(shoulder, 124, 241),
    ],
    2.164,
    0.219,
    "brushed",
    clutchPivot,
    0.009,
    { holes: [bore(axle, 0.279), bore(hold, 0.635)] }
  );
  ring(...axle, 2.379, 0.475, 0.235, 0.102, "steel");
  ring(...heel, 2.382, heelRadius, 0, 0.563, "steel", 0.052, 96);
  ring(...heel, 2.797, 0.598, 0.469, 0.122, "chrome");
  // DTK 12, 14 and 18 and the installed carrier in the second service.
  // One curved extension runs from the heel to a rounded cam follower.
  // The inner edge approaches the eccentric as the arm closes. The
  // inferred contact geometry and alternate projections are in REVISION-38.
  const tongue = new Shape();
  const tip = local(follower.toArray());
  tongue.moveTo(tip[0], tip[1] + noseRadius);
  tongue.absarc(...tip, noseRadius, Math.PI / 2, Math.PI * 1.5, false);
  const bend = (a, b, c) =>
    tongue.bezierCurveTo(...local(a), ...local(b), ...local(c));
  bend([2.74, -10.03], [3.49, -9.28], [3.96, -8.62]);
  bend([4.47, -7.94], [4.92, -7.55], [5.18, -7.335]);
  bend([5.32, -7.23], [5.25, -6.59], [4.93, -6.73]);
  bend([4.4, -6.96], [3.96, -7.46], [3.264, -7.918]);
  tongue.bezierCurveTo(
    ...local([2.864, -8.23]),
    ...local([2.532, follower.y + noseRadius]),
    tip[0],
    tip[1] + noseRadius
  );
  tongue.closePath();
  tagMesh("carrierNose", () =>
    slab(tongue, 2.4, 0.19, "brushed", 0.004, 0, 0, 0, 48)
  );
  // The upper cock is a separate thickness from the carrier. Its inner
  // shoulder follows the jewel before the tip sweeps back to the screw.
  trace(
    [
      [436, 466],
      [437, 451, 454, 446, 468, 456],
      [543, 518],
      [549, 524, 539, 537, 533, 543],
      [517, 559, 494, 576, 477, 585],
      [466, 590, 457, 583, 458, 574],
      [467, 532, 458, 499, 449, 493],
      [438, 489, 433, 479, 436, 466],
    ],
    2.91,
    0.3,
    "stripes",
    clutchPivot,
    0.084,
    { holes: [bore(axle, 0.255)], draw: couplingCap }
  );
  ring(...axle, 3.2, 0.866, 0.67, 0.09, "chrome");
  bearing(...axle, 3.21, 0.62, 0.486, 0.121);
  screw(
    ...heel,
    3.21,
    0.55,
    0.012,
    "Coupling bridge screw",
    "This small screw travels with the yoke. It holds the upper jewel bridge over the coupling wheel. The wheel turns between the two bearings."
  );
  // Curved leaf behind the hour yoke. Its narrow end bears on the
  // carrier heel in both positions. Thickness and bends are inferred.
  part("clutchSpring", 2, clutchSpringRoot, 0, "coupling");
  const [rx, ry] = clutchSpringRoot;
  const tipX = clutchSpringToe[0] - rx,
    tipY = clutchSpringToe[1] - ry;
  // The detached spring (DTK 8) has a broad pierced foot and a
  // flared return at the heel. Keep the two round impressions shallow.
  // DTK 9 does not resolve blind marks versus ends of separate pins.
  const couplingFoot = outline([
    [1.17, 0.98],
    [1.03, 1.29, 0.76, 1.31, 0.51, 1.24],
    [-1.22, 0.78],
    [-1.76, 0.6, -1.74, 0.03, -1.39, -0.22],
    [-0.82, -0.66],
    [-0.43, -1.03, -0.48, -1.53, -0.76, -2.02],
    [-1.31, -2.73],
    [-1.08, -2.95],
    [0.67, -1.84, 1.28, -0.5, 1.21, 0.43],
    [1.27, 0.67, 1.27, 0.85, 1.17, 0.98],
  ]);
  for (const [a, b, r] of [
    [0, 0, 0.405],
    [0, -1.15, 0.398],
  ]) {
    const opening = new Path();
    opening.absarc(a, b, r, 0, tau, true);
    couplingFoot.holes.push(opening);
  }
  springFoot(couplingFoot);
  const leaf = outline([
    [-1.21, -2.56],
    [-1.9, -4.01, -2.45, -4.49, -3.06, -4.56],
    [-3.58, -4.65, -4.09, -4.68, -4.68, -4.51],
    [-5.17, -4.44, tipX + 0.45, tipY - 0.37, tipX + 0.1, tipY],
    [tipX - 0.11, tipY - 0.02],
    [tipX - 0.22, tipY - 1.15],
    [tipX - 0.25, -4.7, -5.96, -4.84, -5.57, -4.84],
    [-4.32, -5.0, -3.19, -5.03, -2.65, -4.78],
    [-1.86, -4.41, -1.54, -3.86, -0.91, -2.77],
  ]);
  slab(leaf, 2.457, 0.092, "steel", 0.009);
  ring(tipX, tipY, 2.443, toeRadius, 0, 0.135, "polish", 0.019, 64);
  part("runner", 2);
  // Two openings in the brass web. The eccentric round port and long
  // curved opening also appear in the uncased oblique photograph.
  // Fit the port from the rim center in the plane of the web.
  // The seated hammer at 07:01 suggests 117 degrees from the heart.
  // Turn the openings, rib, backing and pads. Keep both the working
  // tooth phase and the inferred bore fixed. See PICKUP-SEAT.
  const portAngle = Math.atan2(0.39, 1.74);
  const webAngle = rearSeatAngle + (117 * tau) / 360 - portAngle;
  const port = new Path();
  port.absarc(1.74, 0.39, 0.744, 0, tau, true);
  const sector = new Path();
  // Measure clockwise from the port, independent of wheel rotation.
  const nearWall = portAngle - MathUtils.degToRad(35.75);
  // DTK 18. Follow the inward turn in the gold rim before the web
  // returns at the inside of the sector. Depth is unresolved.
  const polar = (a, r) => {
    const angle = portAngle - MathUtils.degToRad(a);
    return [r * Math.cos(angle), r * Math.sin(angle)];
  };
  const farWall = portAngle - MathUtils.degToRad(194.5);
  sector.absarc(
    0,
    0,
    2.48,
    nearWall,
    portAngle - MathUtils.degToRad(164),
    true
  );
  for (let i = 1; i <= 24; i++) {
    const a = (i * Math.PI) / 24;
    sector.lineTo(...polar(172 - 8 * Math.cos(a), 2.48 - 0.325 * Math.sin(a)));
  }
  sector.absarc(0, 0, 2.48, portAngle - MathUtils.degToRad(180), farWall, true);
  sector.absarc(0, 0, 1.605, farWall, nearWall, false);
  // Inferred clearance for the display correction of up to one tooth
  // pitch. The port fit cannot measure the real web-to-staff play.
  const staffBore = new Path(runnerProfile(0.3215, 0.2714, webAngle));
  sector.closePath();
  gear(
    driveRadius,
    chronoTeeth.runner,
    2.678,
    0.102,
    "brass",
    0,
    contact + Math.PI / chronoTeeth.runner - webAngle,
    { windows: [port, sector, staffBore], flanks: chronoTooth("runner") }
  );
  ring(0, 0, 2.779, 2.758, 2.616, 0.041, "gold");
  // Pins and the backing plate are below the web, clear of the indexing
  // finger. Their concealed extents are reconstructed from the openings.
  // Turn the backing and its hub as a single pierced solid. Its raised
  // center meets the underside of the toothed web around the staff.
  const backing = new LatheGeometry(
    [
      [0.3215, 2.474],
      [1.767, 2.474],
      [1.787, 2.494],
      [1.787, 2.505],
      [1.767, 2.525],
      [0.56, 2.525],
      [0.56, 2.678],
      [0.3215, 2.678],
      [0.3215, 2.474],
    ].map(([r, z]) => new Vector2(r, z)),
    80
  );
  add(faceBacking(backing.rotateX(Math.PI / 2)), "silver");
  add(
    faceBacking(turned(1.791, 1.721, 0.044, 0.045, 80)),
    "steel",
    0,
    0,
    2.496
  );
  for (const [u, v] of backingPosts) {
    disc(u, v, 2.494, 0.399, 0.054, "dark");
    disc(u, v, 2.548, 0.319, 0.012, "polish");
  }
  // The rib midpoint lies 117.43° clockwise from the port. Rotate
  // both ends together to retain the width, skew and radial reach.
  const origin = new Vector2();
  const ribTurn = MathUtils.degToRad(-8);
  const inner = new Vector2(-0.178, -1.54).rotateAround(origin, ribTurn);
  const outer = new Vector2(-0.309, -2.545).rotateAround(origin, ribTurn);
  bar(inner.x, inner.y, outer.x, outer.y, 2.56, 0.28, 0.211, "brass");

  rotatePart(webAngle);
  // The hand, heart and staff turn as one. Only the pictured teeth
  // need the small correction that aligns the coupling on engagement.
  tagMesh("runnerStaff", () => {
    // Preserve the shoulder relief at the upper jewel and the lower
    // shoulder. The full flats run only between the two 0.045 bevels.
    const shaft = new ExtrudeGeometry(new Shape(runnerProfile(0.32, 0.264)), {
      depth: 3,
      steps: 3,
      bevelEnabled: false,
    });
    const positions = shaft.attributes.position;
    // Infer the same endshake as the neighboring transfer. Leave
    // the journal end flush with the stone, preserving its full land.
    const shoulder = transferSeat.shoulder;
    const height = shoulder - 2.155;
    const levels = [0, 0.045, height - 0.045, height];
    for (let i = 0; i < positions.count; i++) {
      const level = positions.getZ(i);
      const scale = level === 0 || level === 3 ? 0.275 / 0.32 : 1;
      positions.setXYZ(
        i,
        scale * positions.getX(i),
        scale * positions.getY(i),
        levels[level]
      );
    }
    shaft.computeVertexNormals();
    add(shaft, "steel", 0, 0, 2.155);
    const pivot = shoulder - 0.014;
    disc(0, 0, pivot, 0.083, 4.036 - pivot, "polish", 0.007);
    // DTK 19. Step down near three quarters of the distance from
    // the upper pivot, then again to the existing hand socket.
    ring(0, 0, -2.48, 0.21, 0, 4.663, "polish", 0.009, 64);
    ring(
      0,
      0,
      -4.104 - centerHandRise,
      0.133,
      0,
      1.644 + centerHandRise,
      "polish",
      0.006,
      64
    );
    disc(0, 0, -4.437 - centerHandRise, 0.097, 0.351, "polish", 0.004);
  });

  part("counter", 2, p.counter);
  // In DTK 18, the field opposite the heart is gold throughout.
  // Two dark arcs follow its exposed edges. The hidden extent of each
  // arc is inferred. In DTK 19 the underside has one broad inset.
  function counterWindows() {
    const holes = [recorderBore(0.28)];
    for (const [start, end, radius] of [
      [-10, 46, 1.786],
      [129, 167, 1.545],
    ]) {
      const a = MathUtils.degToRad(start),
        b = MathUtils.degToRad(end);
      const opening = new Path();
      opening.absarc(0, 0, radius, b, a, true);
      opening.absarc(0, 0, 1.103, a, b, false);
      opening.closePath();
      holes.push(opening);
    }
    return holes;
  }
  // DTK 19. The inset spans about 2/3 of the outer diameter. Let
  // the existing deck back the rim and carry it on the central staff.
  const inset = new Path();
  inset.absarc(0, 0, 1.62, 0, tau, true);
  gear(
    minuteIndex.wheel,
    minuteIndex.teeth,
    2.28,
    0.18,
    "gold",
    0,
    counterPhase,
    { windows: [inset], flanks: counterFlanks }
  );
  const web = new Shape();
  // Leave clearance to the jumper web across the full tooth pitch,
  // including between the vertices of the finer deck outline.
  web.absarc(0, 0, 1.996, 0, tau, false);
  web.holes.push(...counterWindows());
  slab(web, 2.46, 0.335, "brass", 0, 0, 0, 0, 24);
  // Seat the existing shoulder between the deck and the heart.
  ring(0, 0, 2.795, 0.485, 0.383, 0.085, "steel", 0.009);
  disc(0, 0, 1.53, 0.28, 1.94, "silver");
  disc(0, 0, 3.456, 0.083, 0.58, "polish", 0.007);
  // The loose minute staff in DTK 19 steps down earlier than the
  // runner. The shoulder clears the rear of the setting-wheel pipe.
  ring(0, 0, -1.026, 0.222, 0, 2.581, "chrome", 0.008, 64);
  disc(0, 0, -3.765, registerPostRadius, 2.758, "chrome", 0.008);

  // Underside of the detached bridge. The rocker pivots outside the
  // teeth. Its separate long leaf bears on a heel, away from the nose.
  part("minuteJumper", 2, jumper.axis, 0, "counter");
  const [jx, jy] = jumperTip;
  const rocker = new Shape();
  // The bent return on the free end is visible from both faces.
  // Leave metal over the contact shoe even at the narrowest section.
  rocker.moveTo(0.86, 1.12);
  rocker.lineTo(-0.39, 0.73);
  rocker.quadraticCurveTo(-0.75, 0.61, -0.75, 0.31);
  rocker.bezierCurveTo(-0.8, -1.38, -0.71, -2.4, -0.39, -2.96);
  rocker.quadraticCurveTo(-0.25, -3.21, -0.1, -3.01);
  rocker.lineTo(0.2, -2.72);
  rocker.quadraticCurveTo(0.32, -2.57, 0.16, -2.39);
  rocker.lineTo(-0.2, -1.87);
  rocker.quadraticCurveTo(-0.25, -1.79, -0.22, -1.67);
  rocker.lineTo(0.02, -0.91);
  rocker.bezierCurveTo(0.1, -0.63, 0.57, -0.79, 0.72, -0.34);
  rocker.bezierCurveTo(0.87, 0.1, 0.68, 0.25, 0.98, 0.71);
  rocker.quadraticCurveTo(1.15, 1.15, 0.86, 1.12);
  rocker.closePath();
  const bearingHole = new Path();
  bearingHole.absarc(0, 0, 0.168, 0, tau, true);
  rocker.holes.push(bearingHole);
  slab(rocker, 2.68, 0.098, "brushed", 0);
  ring(0, 0, 2.588, 0.422, 0.166, 0.098, "gold", 0.024, 32);
  // DTK 16 and 17 show a broad return with no distinct pin at the
  // contact. Bring the end down to tooth height with a tapered shoe.
  // Keep the radius used by the follower on its working arc.
  const shoe = new Shape();
  shoe.absarc(0, 0, jumper.radius, -1.14, 1.14, false);
  // Retain the back of the shoe beneath the registered rocker as
  // the broader working arc moves its local origin away from the gear.
  shoe.lineTo(shoeShift - 0.32, 0.31);
  shoe.quadraticCurveTo(shoeShift - 0.44, 0.42, shoeShift - 0.48, 0.28);
  shoe.lineTo(shoeShift - 0.49, -0.17);
  shoe.quadraticCurveTo(shoeShift - 0.42, -0.41, shoeShift - 0.29, -0.32);
  shoe.closePath();
  slab(
    shoe,
    2.32,
    0.42,
    "polish",
    0,
    jx,
    jy,
    jumper.bearing - jumperRest - Math.PI,
    64
  );
  disc(...jumper.heel, 2.694, jumper.heelRadius, 0.146, "steel");
  part("minuteLeaf", 2, jumper.root, 0, "counter");
  // Keep one rigid bay inside the clamp, then sample both edges of
  // the flexing span. A single extruded rectangle cannot bend.
  const bays = 32;
  const blade = new BoxGeometry(bays + 1, 2 * jumper.halfWidth, 0.05, bays + 1);
  const points = blade.getAttribute("position");
  for (let i = 0; i < points.count; i++) {
    const station = Math.round(points.getX(i) + (bays + 1) / 2) - 1;
    points.setX(
      i,
      station < 0
        ? -0.18
        : jumper.clampEnd + ((6.24 - jumper.clampEnd) * station) / bays
    );
  }
  add(blade, "steel", 0, 0, 2.788 + 0.025);
  // The split oblong at the spring root in DTK 17 is distinct from
  // the jumper pivot. Model a fixed seat and two lips straddling the
  // full spring excursion. The recess depths and post lengths are estimates.
  part("jumperSeat", 2, [0, 0], 0, "bridge");
  // The dark edge around the bright center faces the loose wheel.
  // Infer a shoulder behind the rocker and a retaining lip in front,
  // leaving the narrower steel journal free inside the moving bore.
  const post = new LatheGeometry(
    [
      [0, 2.52],
      [0.134, 2.52],
      [0.146, 2.532],
      [0.146, 2.798],
      [0.219, 2.798],
      [0.23, 2.809],
      [0.23, 3.36],
      [0.22, 3.37],
      [0, 3.37],
    ].map(([radius, z]) => new Vector2(radius, z)),
    32
  );
  add(post.rotateX(Math.PI / 2), "steel", ...jumper.axis);
  ring(...jumper.axis, 2.533, 0.228, 0.139, 0.036, "dark", 0.008);
  disc(...jumper.root, 2.904, 0.179, 0.466, "brass", 0.015);
  const clamp = -2.22;
  const outlines = [
    [-0.175, -0.21],
    [-0.055, -0.324],
    [0.81, -0.324],
    [jumper.clampEnd, -0.21],
  ];
  const base = new Shape(
    [...outlines, ...outlines.map(([x, y]) => [x, -y]).reverse()].map(
      ([x, y]) => new Vector2(x, y)
    )
  );
  slab(base, 2.844, 0.06, "gold", 0.008, ...jumper.root, clamp);
  for (const side of [-1, 1]) {
    const jaw = new Shape();
    jaw.moveTo(-0.175, side * 0.06);
    for (const [x, y] of outlines) jaw.lineTo(x, -side * y);
    jaw.lineTo(jumper.clampEnd, side * 0.06);
    jaw.closePath();
    const mark = new Path();
    mark.absarc(side < 0 ? 0.65 : 0.06, side * 0.137, 0.055, 0, tau, true);
    jaw.holes.push(mark);
    slab(jaw, 2.59, 0.26, "gold", 0.01, ...jumper.root, clamp);
  }

  for (const [name, point, id] of [
    ["heart", [0, 0], "runner"],
    ["minuteHeart", p.counter, "counter"],
  ]) {
    part(name, 2, point, 0, id);
    // The offset circles in DTK 18 are neutral over a gold wheel.
    // Model a shallow blind impression in each cam. Only the center
    // is pierced, with its profile clocked to the co-moving shaft.
    const minute = name === "minuteHeart";
    const angle = minute ? minuteSeatAngle : rearSeatAngle;
    const seat = (rotation = 0) =>
      minute
        ? recorderBore(0.28, rotation)
        : new Path(runnerProfile(0.32, 0.264, rotation));
    const cam = new Shape(camOutline(point).map(([x, y]) => new Vector2(x, y)));
    cam.holes.push(seat(angle));
    const mark = minute ? [0.95, 0.61, 0.3, 0.27] : [1.18, 0.01, 0.31, 0.28];
    recessedPlate(cam, 2.88, 0.23, 0, [mark], 0.045, angle);
    // The radial index is rigidly fixed to the cam and its hand shaft.
    bar(0, 0.33, 0, 0.68, 3.111, 0.13, 0.012, "dark");
    disc(0, 0.657, 3.123, 0.109, 0.013, "lume");
    const hub = new Shape();
    hub.absarc(0, 0, 0.36, 0, tau);
    hub.holes.push(seat());
    slab(hub, 3.11, 0.19, "chrome", 0, 0, 0, 0, 24);
    // Continue the fitted heart boss below the cam, with the same
    // inferred axial freedom as the two faces below the web. Its
    // underside can take thrust without clamping the web to the staff.
    if (!minute) slab(hub, 2.783, 0.097, "steel", 0, 0, 0, 0, 24);
  }
}
// Cut the paired shallow impressions into the upper face. Retain one
// closed piece with a continuous underside and two through holes.
function springFoot(path) {
  recessedPlate(
    path,
    2.449,
    0.112,
    0.008,
    [
      [0.81, 0.67, 0.22, 0.186],
      [-1.04, 0.22, 0.22, 0.186],
    ],
    0.023
  );
}
function recessedPlate(path, z, height, bevelSize, pockets, depth, angle = 0) {
  const { geo, bevel } = slabGeometry(path, height, bevelSize, 16);
  const p = geo.attributes.position;
  const top = Math.fround(height - bevel);
  const floor = top - depth;
  const triangles = [];
  for (let i = 0; i < p.count; i += 3) {
    const face = [i, i + 1, i + 2];
    if (face.every((j) => p.getZ(j) === top)) continue;
    for (const j of face) triangles.push(p.getX(j), p.getY(j), p.getZ(j));
  }
  const { shape, holes } = path.extractPoints(16);
  for (const [x, y, mouth, base] of pockets) {
    const points = (r) =>
      Array.from({ length: 32 }, (_, i) => {
        const a = (tau * i) / 32;
        return new Vector2(x + r * Math.cos(a), y + r * Math.sin(a));
      });
    const outer = points(mouth),
      inner = points(base);
    holes.push(outer);
    for (let i = 0; i < outer.length; i++) {
      const j = (i + 1) % outer.length;
      const a = outer[i],
        b = outer[j],
        c = inner[j],
        d = inner[i];
      triangles.push(
        a.x,
        a.y,
        top,
        b.x,
        b.y,
        top,
        c.x,
        c.y,
        floor,
        c.x,
        c.y,
        floor,
        d.x,
        d.y,
        floor,
        a.x,
        a.y,
        top,
        x,
        y,
        floor,
        d.x,
        d.y,
        floor,
        c.x,
        c.y,
        floor
      );
    }
  }
  const faces = ShapeUtils.triangulateShape(shape, holes);
  const points = shape.concat(...holes);
  for (const face of faces)
    for (const j of face) triangles.push(points[j].x, points[j].y, top);
  geo.setAttribute("position", new Float32BufferAttribute(triangles, 3));
  geo.deleteAttribute("normal");
  geo.computeVertexNormals();
  add(geo, "brushed", 0, 0, z + bevel, angle);
}
// Estimated shoulder bores on the switching cam and hour yoke.
function shoulderBore(radius) {
  const opening = new Path();
  opening.absarc(0, 0, radius, 0, tau, true);
  return [opening];
}
function flatLeaf(length, r, z, h) {
  slab(
    [
      [0, -r],
      [length, -r],
      [length, r],
      [0, r],
    ],
    z,
    h,
    "steel",
    0
  );
}
// The long hour yoke hides the lower clutch contact. Reconstruct the
// working flank in cam coordinates from the two registered stops. The
// spring closes the yoke as this flank recedes and the same surface
// pushes it open on Stop. The hidden contour is a kinematic estimate.
const follower = new Vector2(1.855, -9.64);
const noseRadius = 0.375;

function flank(center, tip, swing, radius) {
  const pivot = new Vector2(...center),
    cam = new Vector2(...p.cam);
  function path(t) {
    return tip
      .clone()
      .rotateAround(pivot, swing * t)
      .sub(cam)
      .rotateAround(new Vector2(), switchArc * t);
  }
  const edge = Array.from({ length: 37 }, (_, i) => {
    const t = (i - 2) / 32;
    const tangent = path(t + 0.001)
      .sub(path(t - 0.001))
      .normalize();
    return path(t)
      .addScaledVector(new Vector2(-tangent.y, tangent.x), radius + 0.006)
      .toArray();
  });
  return edge;
}
function rearSprings() {
  const {
    root: [x, y],
    locator,
    camToe,
    hammerToe,
    radius,
  } = rearLeaves;
  const at = ([a, b]) => [a - x, b - y];
  const all = [[0, 0], at(locator), [-0.111, 1.438]];
  tagMesh("jumperPost", () => {
    // Shoulder under the head, two locating pins and both spring feet. The underside of the stack remains an estimate.
    fixedHead(() => {
      disc(x, y, 2.235, 0.595, 0.347, "steel");
      disc(x, y, 2.404, 0.271, 0.321, "steel");
      for (const [a, b] of all.slice(1)) {
        disc(a + x, b + y, 2.572, 0.117, 0.152, "steel");
        bar(x, y, a + x, b + y, 2.556, 0.33, 0.023, "brushed");
      }
    });
  });
  for (const [name, toe, z] of [
    ["camJumper", camToe, 2.588],
    ["hammerSpring", hammerToe, 2.66],
  ]) {
    part(name, 2, rearLeaves.root, 0, name === "camJumper" ? "cam" : "hammer");
    if (name === "hammerSpring")
      fixedHead(() => {
        ring(0, 0, 2.708, 0.647, 0.386, 0.032, "steel", 0.003);
        screw(
          0,
          0,
          2.731,
          0.734,
          -1.302,
          "Rear spring clamp",
          "One screw and two locating pins hold two curved leaves. The lower one bears on the switching cam. The longer upper one returns the hammer. The seat and spacing are reconstructed."
        );
      });
    // DTK 10 and 13 show two different clamping feet. The strip
    // below has an inward sweep beside the upper locating pin. The
    // long strip has a broader triangular heel and a smooth throat.
    const lower = name === "camJumper";
    const foot = outline(
      lower
        ? [
            [-1.79, -2.56],
            [-0.71, -2.22, -0.33, -2.03, 0.15, -1.66],
            [1.55, -0.69],
            [1.85, -0.48, 1.81, -0.21, 1.66, 0.05],
            [0.43, 2.07],
            [0.11, 2.62, -0.95, 2.59, -1.11, 1.92],
            [-1.64, -0.16],
            [-1.84, -0.81, -1.53, -1.05, -1.18, -1.22],
            [-0.66, -1.6, -1.04, -1.96, -1.82, -2.21],
          ]
        : [
            [-1.94, -2.77],
            [-0.96, -2.37, 0.82, -1.43, 1.79, -0.51],
            [2.01, -0.14, 1.92, 0.12, 1.64, 0.47],
            [0.43, 2.21],
            [-0.02, 2.91, -1.12, 2.65, -1.24, 1.97],
            [-1.75, -0.42],
            [-1.83, -1.02, -0.97, -1.19, -1.19, -1.8],
            [-1.2, -2.09, -1.6, -2.29, -1.99, -2.45],
          ]
    );
    for (const [a, b] of all) {
      const bore = new Path();
      bore.absarc(
        a,
        b,
        b === 0 ? (lower ? 0.471 : 0.551) : 0.213,
        0,
        tau,
        true
      );
      foot.holes.push(bore);
    }
    const h = lower ? 0.062 : 0.065;
    fixedHead(() => slab(foot, z, h, "brushed", 0, 0, 0, 0, 16));
    const [u, v] = at(toe);
    // The widened metal behind each working radius is visible on the
    // tray. Retain the same tangent between that radius and its follower.
    const leaf = outline(rearLeafProfile(lower));
    // Both feet fit under the hour yoke. The longer spring rises to the
    // hammer pin while the jumper stays in the plane of the lower cam.
    const span = new ExtrudeGeometry(leaf, {
      depth: h - 0.016,
      bevelEnabled: false,
      curveSegments: rearLeafSteps,
    });
    const vertices = span.attributes.position;
    // Earcut can span the full curve with a narrow triangle that
    // reverses orientation when the root is held still. Lay the caps
    // across the blade, keeping the outline and the extruded walls.
    const edge = leaf.getPoints(rearLeafSteps);
    if (edge.at(-1).equals(edge[0])) edge.pop();
    const end = edge.length - 1;
    const head = edge.slice(rearLeafSteps, edge.length - rearLeafSteps);
    const cap = ShapeUtils.triangulateShape(head, []).map((face) =>
      face.map((i) => i + rearLeafSteps)
    );
    for (let i = 0; i < rearLeafSteps; i++) {
      const j = end - i;
      cap.push([i, j, i + 1], [i + 1, j, j - 1]);
    }
    if (span.groups[0].count !== 6 * cap.length)
      throw Error("Unexpected rear blade cap");
    const n = cap.length * 3;
    for (const [i, index] of cap.flat().entries()) {
      const { x, y } = edge[index];
      // ExtrudeGeometry writes the reversed bottom, then the top.
      const j = i + 2 - 2 * (i % 3);
      vertices.setXY(j, x, y);
      vertices.setXY(n + i, x, y);
      span.attributes.uv.setXY(j, x, y);
      span.attributes.uv.setXY(n + i, x, y);
    }
    const rise = name === "hammerSpring" ? 0.71 : 0;
    for (let i = 0; i < vertices.count; i++) {
      const k = Math.max(
        0,
        Math.min(1, (vertices.getX(i) + 1.98) / (u + 3.02))
      );
      vertices.setZ(i, vertices.getZ(i) + k * rise);
    }
    span.computeVertexNormals();
    add(span, "polish", 0, 0, z + 0.008);
    ring(u, v, z + rise, radius, 0, h, "steel", 0.004, 96);
  }
}
function controls() {
  part("cam", 2, p.cam);
  // The slotted screw is fixed. Trace the two lobed plates in the rest
  // photograph, using the smaller pin to track their orientation.
  const clutch = flank(clutchPivot, follower, -yokeTravel, noseRadius);
  // The working edge is the envelope of the swinging nose in cam space.
  tagMesh("carrierCam", () =>
    slab(
      [[0.44, -1.325], ...clutch, [0.76, 0.53]],
      2.407,
      0.176,
      "steel",
      0.001
    )
  );
  const brake = flank(p.brake, brakeNose, brakeSwing, brakeRadius).slice(2, -2);
  tagMesh("brakeCam", () =>
    slab([[0.51, 0.68], ...brake, [-0.11, 0.8]], 2.823, 0.053, "steel", 0.003)
  );
  const {
    firstLift: [fx, fy],
    flat,
    length,
    radius,
  } = hammerLift;
  disc(
    p.hammer[0] + fx - p.cam[0],
    p.hammer[1] + fy - p.cam[1],
    3.039,
    radius,
    0.166,
    "steel",
    0.014
  );
  // The loose cam and the uncovered plate at 6:10 in the second
  // service both show two holes. Retain the reconstructed pin axes.
  // Depths, pin seating and clearances remain estimates.
  const hammerPin = [-0.65, -1.53];
  const lowerPin = [0.244, 1.464];
  function camBore([x, y], radius) {
    const path = new Path();
    path.absarc(x, y, radius, 0, tau, true);
    return path;
  }
  // DTK 13. The open central bores measure about 34 px across against
  // 85 px between the brake eyes. The hidden journal and seating ledge
  // are fitted estimates. Both cam plates run on the same shoulder.
  const journal = 0.585;
  // The straight journal wall is the narrowest section. Trace each
  // mouth counterclockwise and allow for the radial bevel offset.
  function camJournal(bevel) {
    const n = 64;
    const mouth = journal + bevel / Math.cos(Math.PI / n);
    return new Path(
      Array.from({ length: n }, (_, i) => {
        const angle = (tau * i) / n;
        return new Vector2(mouth * Math.cos(angle), mouth * Math.sin(angle));
      })
    );
  }
  profile(lowerCam, 2.35, 0.46, "steel", p.cam, camTeeth.bevel, {
    holes: [
      camJournal(camTeeth.bevel),
      camBore(hammerPin, 0.234),
      camBore(lowerPin, 0.193),
    ],
  });
  profile(
    [
      [418, 843],
      [427, 838],
      [429, 808, 445, 787, 463, 783],
      [479, 776, 509, 782, 519, 797],
      [539, 841],
      [541, 861],
      [535, 872],
      [510, 867],
      [495, 865, 495, 889, 483, 895],
      [473, 903, 460, 903, 453, 894],
      [440, 881, 426, 863, 418, 843],
    ],
    2.82,
    0.24,
    "steel",
    p.cam,
    0.036,
    { holes: [camJournal(0.036)] }
  );
  // Shallow register on the common hub couples the upper and lower
  // plates. Keep the bore free for the stationary shoulder screw.
  ring(0, 0, 2.8, 0.704, journal + 0.01, 0.031, "steel", 0.004);
  disc(...hammerPin, 2.36, 0.221, 0.46, "steel", 0.007);
  disc(...hammerPin, 3.06, 0.32, 0.035, "dark");
  disc(...hammerPin, 3.095, 0.26, 0.06, "steel");
  disc(...lowerPin, 2.36, 0.18, 0.45, "steel", 0.007);
  disc(...lowerPin, 2.81, 0.205, 0.01, "dark");
  // Carry the red tracking mark on the cam, clear of the screw head.
  bar(0, 0.94, 0, 1.55, 2.966, 0.21, 0.094, "steel");
  bar(0, 1.25, 0, 1.54, 3.06, 0.14, 0.045, "ruby");
  part("camPivot", 2, p.cam, 0, "supports");
  // The common shoulder supports both cam plates on the train deck.
  pilot(seats.cam);
  disc(0, 0, 2.301, 0.701, 0.042, "steel", 0.006);
  disc(0, 0, 2.321, journal - 0.021, 0.761, "steel");
  screw(
    0,
    0,
    3.066,
    1.01,
    1.52,
    "Switching cam pivot",
    "The two cam plates turn around this stationary screw. Follow the small red mark as the pawl indexes the cam on Start and Stop."
  );

  // Cut the full-height ends from the plate at a shared edge. The
  // mesh split lets us test each contact without a second striking face.
  // DTK 9–10 constrain the slope. Thickness and length are model fits.
  part("hammerFeet", 2, p.hammer, 0, "hammer");
  function forkEnd(x, { angle, end: left, start: right }) {
    const c = Math.cos(angle),
      s = Math.sin(angle);
    const cs = Math.cos(hammerSwing),
      sn = Math.sin(hammerSwing);
    const at = (t, depth) => {
      const u = x - p.hammer[0] - (heartSeat + depth) * c - t * s;
      const v = -p.hammer[1] - (heartSeat + depth) * s + t * c;
      return [u * cs - v * sn, u * sn + v * cs];
    };
    const a = at(left, 0.18),
      b = at(right, 0.18);
    // The seconds foot clears the raised rim through endshake.
    // Keep the top and the entire working height of both hearts.
    const base = x === 0 ? 2.88 : 2.86;
    slab([a, at(left, 0), at(right, 0), b], base, 3.36 - base, "brushed", 0);
    const crop = ([u, v]) => [
      365.5 + ((u + p.hammer[0]) * 343) / (502 * unit),
      371 - ((v + p.hammer[1]) * 343) / (502 * unit),
    ];
    return [crop(a), crop(b)];
  }
  const [minutesLeft, minutesRight] = forkEnd(p.counter[0], minutesEdge);
  const [secondsLeft, secondsRight] = forkEnd(0, secondsEdge);

  part("hammer", 2, p.hammer);
  // Trace both noses, the open crotch and the cut-back left wing. The
  // long lower curve goes around the operating yoke screw rather than over it.
  trace(
    [
      [234, 648],
      [220, 647, 217, 631, 230, 621],
      [266, 597, 261, 568, 228, 535],
      [185, 500, 129, 482, 98, 524],
      [91, 535, 82, 538, 86, 522],
      [88, 503, 96, 481, 102, 476],
      [120, 495, 138, 479, 129, 455],
      [121, 430, 106, 425, ...minutesLeft],
      minutesRight,
      [144, 447, 149, 480, 184, 478],
      [210, 477, 229, 438, 241, 414],
      [252, 389, 263, 374, ...secondsLeft],
      secondsRight,
      [302, 395, 291, 396, 283, 404],
      [272, 415, 268, 435, 260, 449],
      [263, 457, 278, 457, 289, 458],
      [299, 458, 298, 466, 288, 468],
      [245, 474],
      [228, 477, 220, 492, 232, 505],
      [301, 570],
      [302, 590],
      [292, 598],
      [302, 626, 287, 636, 270, 641],
      [250, 647],
    ],
    3.22,
    0.14,
    "brushed",
    p.hammer,
    0,
    { holes: shoulderBore(0.332) }
  );
  // Gold-colored collar with a steel pin at the hammer pivot.
  ring(0, 0, 3.36, 0.65, 0.327, 0.044, "dark");
  ring(0, 0, 3.404, 0.595, 0.367, 0.112, "gold");
  ring(0, 0, 3.49, 0.513, 0.378, 0.047, "brass", 0.014);
  const toe = rearLeaves.hammerPad;
  const sx = toe[0] - p.hammer[0],
    sy = toe[1] - p.hammer[1];
  ring(sx, sy, 3.36, rearLeaves.hammerRadius, 0, 0.05, "steel", 0.018, 96);
  disc(sx, sy, 3.41, 0.302, 0.045, "gold");
  disc(sx, sy, 3.455, 0.148, 0.05, "dark");

  // The plate and spring pad are traced in the held position. Only
  // the reconstructed lifting face below is laid out at zero.
  rotatePart(-hammerSwing);
  // The eccentric lifts this lip from zero past the catch. At Stop
  // the lip follows the eccentric until the catch takes the load.
  const h = radius + 0.006;
  slab(
    [
      [-0.25, h],
      [length + 0.055, h],
      [length + 0.055, h + 0.248],
      [-0.38, h + 0.367],
    ],
    3.106,
    0.136,
    "steel",
    0.002,
    fx,
    fy,
    flat
  );
  bar(0.25, 0.47, fx - 0.31, fy + 0.22, 3.142, 0.39, 0.135, "brushed");
  // Restore the photographed plate angle before adding the catch.
  rotatePart(hammerSwing);
  // The underside of the hook is specified with the hammer raised.
  const [hx, hy] = hook.map((c, i) => c - p.hammer[i]);
  const [rx, ry] = latch.ramp;
  // The entry ramp and straight retaining face meet at a round nose.
  // Construct the actual offset triangle used by the contact calculation.
  const lip = new Shape();
  const slope = Math.atan2(ry, rx) + Math.PI / 2;
  const r = latch.hookRadius;
  lip.absarc(0, 0, r, 0, slope + Math.PI);
  lip.absarc(rx, ry, r, slope + Math.PI, 1.5 * Math.PI);
  lip.absarc(0, ry, r, 1.5 * Math.PI, 2 * Math.PI);
  lip.closePath();
  slab(lip, 3.145, 0.119, "steel", 0, hx, hy, latch.axis, 24);
  bar(hx, hy, hx + 0.57, hy - 0.78, 3.242, 0.225, 0.084, "brushed");

  brakeLever();

  // The loose 3861 lever has one continuous face around both slots.
  // Only the shoe stays below the train bridge when the lever lifts.
  part("upperLever", 2, p.operating, 0, "upperLever");
  const [ox, oy] = p.operating;
  const [shoeX, shoeY] = [leverPad[0] - ox, leverPad[1] - oy];
  const [studX, studY] = [bladeStud[0] - ox, bladeStud[1] - oy];
  disc(shoeX, shoeY, 0.58, plunger.pad, 0.266, "polish", 0.025);
  bar(shoeX, shoeY, studX, studY, 0.586, 0.644, 0.266, "steel");
  seatWith("bridge");
  disc(studX, studY, 0.852, 0.306, 1.678, "steel");

  // The loose lever has short, nearly square slot ends. Round the
  // corners inside the envelope of the two end positions of each guide.
  function guideSlot(x, y, r) {
    const [dx, dy] = operatingOffset(1, [ox + x, oy + y]);
    const slotX = dx * Math.cos(bladeSwing) + dy * Math.sin(bladeSwing);
    const slotY = dy * Math.cos(bladeSwing) - dx * Math.sin(bladeSwing);
    const hole = new Path();
    const angle = Math.atan2(slotY, slotX);
    const corner = 0.125;
    for (let i = 0; i < 4; i++) {
      const end = i < 2 ? 0 : 1;
      const a = angle - (i * Math.PI) / 2;
      const d = (r - corner) * Math.SQRT2;
      hole.absarc(
        x - end * slotX + d * Math.cos(a + Math.PI / 4),
        y - end * slotY + d * Math.sin(a + Math.PI / 4),
        corner,
        a + Math.PI / 2,
        a,
        true
      );
    }
    hole.closePath();
    return hole;
  }

  const [gx, gy] = innerGuide.map((n, i) => n - p.operating[i]);
  const [qx, qy] = pawlPivot.map((n, i) => n - p.operating[i]);
  const local = (x, y) => photoPoint(x, y).map((n, i) => n - p.operating[i]);
  const blade = new Shape();
  blade.moveTo(...local(66, 222));
  blade.bezierCurveTo(...local(73, 217), ...local(100, 225), ...local(96, 240));
  blade.bezierCurveTo(...local(88, 288), ...local(79, 324), ...local(86, 363));
  blade.bezierCurveTo(0.56, 0.42, 1.36, 0.31, 2.05, -0.26);
  blade.lineTo(gx + 0.32, gy + 1.08);
  // Two rounded prongs flank the pawl. Lay them out along the line
  // from the inner guide to the contact, independent of the blade angle.
  const axis = Math.atan2(qy - gy, qx - gx);
  const c = Math.cos(axis),
    s = Math.sin(axis);
  const tip = (u, v) => [qx + u * c - v * s, qy + u * s + v * c];
  blade.lineTo(...tip(0.15, 0.89));
  blade.quadraticCurveTo(...tip(0.44, 0.87), ...tip(0.41, 0.64));
  blade.quadraticCurveTo(...tip(0.39, 0.5), ...tip(0.18, 0.42));
  blade.lineTo(...tip(-0.11, 0.31));
  blade.quadraticCurveTo(...tip(-0.34, 0.22), ...tip(-0.34, 0));
  blade.quadraticCurveTo(...tip(-0.34, -0.22), ...tip(-0.11, -0.31));
  blade.lineTo(...tip(0.18, -0.42));
  blade.quadraticCurveTo(...tip(0.39, -0.5), ...tip(0.41, -0.64));
  blade.quadraticCurveTo(...tip(0.44, -0.87), ...tip(0.15, -0.89));
  blade.lineTo(gx - 0.47, gy - 0.67);
  blade.lineTo(0.05, -1.23);
  blade.quadraticCurveTo(-0.32, -1.1, ...local(48, 424));
  blade.bezierCurveTo(...local(16, 416), ...local(18, 376), ...local(26, 334));
  blade.bezierCurveTo(...local(32, 289), ...local(46, 245), ...local(66, 222));
  blade.closePath();
  const bore = new Path();
  bore.absarc(...local(53, 327), 0.625, 0, tau, true);
  // Keep the bevel offsets. Reversing these paths before extrusion
  // narrows the slots. flush corrects the finished plate.
  blade.holes.push(bore, guideSlot(0, 0, 0.459), guideSlot(gx, gy, 0.384));
  slab(blade, 2.53, 0.23, "brushed", 0.024);
  ring(...local(53, 327), 2.757, 0.629, 0.589, 0.022, "chrome", 0.006);
  disc(studX, studY, 2.76, 0.338, 0.045, "dark");
  disc(studX, studY, 2.805, 0.219, 0.07, "polish");

  // The hidden cup reaches down from the notch to the rounded point
  // of the separate pawl. Keep its working radius through the stroke.
  const cup = new Shape();
  const cupAngle = axis + Math.PI;
  cup.absarc(qx, qy, 0.593, cupAngle - 0.94, cupAngle + 0.94, false);
  cup.absarc(
    qx,
    qy,
    socketRadius + 0.009,
    cupAngle + 0.94,
    cupAngle - 0.94,
    true
  );
  cup.closePath();
  slab(cup, 2.168, 0.375, "steel", 0, 0, 0, 0, 18);

  // Keep the original survey IDs for the operating yoke and return spring.
  // The short lever in the exposed view bears on the connector post.
  part("resetTrip", 2, p.resetTrip, 0, "upperLever");
  const pivotBore = new Path();
  pivotBore.absarc(0, 0, 0.314, 0, tau, true);
  // DTK 11–13 expose a single plate that lifts clear of the spring.
  // The bushing carries the plate between the bridge seat and screw.
  // Its hidden height and the underside of the pin are estimates.
  ring(0, 0, 2.252, 0.55, 0.32, 0.487, "steel", 0.005, 72);
  disc(...tripPost, 2.503, returnStudRadius, 0.263, "steel");
  const cheek = new Shape();
  // Free edge fitted to DTK 11 and 13, the loose layout and two mounted views.
  // Keep the working edge and the pivot independent of this contour.
  cheek.moveTo(1.068, -0.685);
  cheek.bezierCurveTo(0.059, -1.146, -0.43, -1.68, -0.97, -2.01);
  cheek.bezierCurveTo(-1.46, -2.34, -2.06, -1.97, -1.83, -1.32);
  cheek.bezierCurveTo(-1.58, -0.61, -1.45, -0.25, -1.83, 0.15);
  cheek.bezierCurveTo(-2.26, 0.64, -1.88, 1.29, -1.25, 1.15);
  // The pin approaches this inclined edge. The notch and rounded
  // outside of the nose are visible beside the pin seat in DTK 13.
  cheek.bezierCurveTo(-0.91, 1.07, -0.57, 1.09, ...yokeEdge(yokeFace.near));
  cheek.lineTo(...yokeEdge(yokeFace.far));
  cheek.bezierCurveTo(1.78, 2.32, 1.5, 2.62, 1.58, 2.79);
  cheek.bezierCurveTo(1.77, 3.17, 2.13, 3.08, 2.41, 2.96);
  cheek.bezierCurveTo(2.92, 2.69, 2.923, 2.14, 2.704, 1.674);
  cheek.lineTo(1.068, -0.685);
  cheek.closePath();
  cheek.holes.push(pivotBore);
  // The outboard curve passes below the brake arm at rest. Keep the
  // measured outline and allow axial clearance beneath its 2.89 floor.
  // The plate thickness and boss shoulder are estimated.
  const floor = 2.717;
  const top = 2.878;
  slab(cheek, floor, top - floor, "brushed", 0, 0, 0, 0, 24);
  ring(0, 0, top - 0.01, 0.774, 0.32, 3.156 - top, "steel", 0.005, 72);
  disc(...tripPost, top - 0.015, 0.199, 0.035, "polish", 0.006);
  part("tripSpring", 2, tripAnchor, 0, "upperLever");
  buildReturnLeaf();
  // DTK 14, 15 and 23. The narrow shaft runs through the exposed slot.
  // Its shoulder sits above the moving leg. The lower end passes through the
  // bridge to the plunger. Both spring legs stay with the bridge.
  part("hammerBolt", 2, latch.bolt, 0, "lowerPusher");
  // DTK 15, viewed from the hammer end. The collar occupies
  // stations 109–171 along a 329 px shaft. The short pilot clears
  // the widened guide land before it reaches the input flat.
  disc(0, 0, 0.19, latch.radius, 0.27, "steel", 0.004);
  disc(0, 0, 0.46, latch.guideRadius, 1.179, "brushed", 0.008);
  disc(0, 0, 1.639, 0.247, 0.57, "chrome", 0.009);
  disc(0, 0, 2.209, latch.radius, 0.985, "steel", 0.004);
  disc(0, 0, 3.194, 0.083, 0.014, "polish");
  part("boltSpring", 2, latch.bend, 0, "lowerPusher");
  // Rigid contact proxy. The viewer bends its root into the fixed arc.
  flatLeaf(latch.legLength, latch.wire, latch.floor, latch.thickness);
  seatWith("bridge");
  part("boltGuide", 2, [0, 0], 0, "supports");
  const [bendX, bendY] = latch.bend;
  // Bend of the U-wire. The long leg turns about the tangent end.
  const arc = new Shape();
  const bendRadius = 0.606;
  const a = latch.arcStart,
    b = 1.891;
  arc.absarc(0, 0, bendRadius + latch.wire, a, b);
  arc.absarc(0, 0, bendRadius - latch.wire, b, a, true);
  arc.closePath();
  const ux = bendX - bendRadius * Math.cos(a) + latch.join[0],
    uy = bendY - bendRadius * Math.sin(a) + latch.join[1];
  slab(arc, latch.floor, latch.thickness, "steel", 0, ux, uy, 0, 24);
  // Last visible point at the lip in the second service. The short
  // vertical return ends 0.005 above the floor. Its depth is unknown.
  const root = [-9.74, -3.055];
  bar(
    ux + bendRadius * Math.cos(b),
    uy + bendRadius * Math.sin(b),
    ...root,
    latch.floor,
    2 * latch.wire,
    latch.thickness,
    "steel"
  );
  disc(
    ...root,
    1.375,
    latch.wire,
    latch.floor + latch.thickness - 1.377,
    "steel"
  );
  seatWith("bridge");
  part("brakePivot", 2, p.brake, 0, "supports");
  pilot(seats.brake);
  disc(0, 0, 2.622, 0.339, 0.533, "steel", 0.004);
  screw(
    0,
    0,
    3.135,
    0.95,
    -0.168,
    "Brake pivot",
    "The brake rocks on this shoulder. On Stop its shoe holds the central runner. Reset lifts the shoe so the runner can turn back to zero."
  );
  // DTK service photographs 11 and 12 expose both heads together.
  // Their apparent widths agree. The hidden shoulders remain distinct.
  const guideHeadRadius = 35 * unit;
  part("startPivot", 2, p.operating, 0, "supports");
  tagMesh("outerGuide", () => {
    pilot(seats.outer);
    disc(0, 0, 1.816, 0.405, 0.956, "steel", 0.006);
    screw(
      0,
      0,
      2.772,
      guideHeadRadius,
      0.798,
      "Outer yoke guide",
      "The shoulder passes through a slot. The blade slides under this head and the inner guide as the upper pusher moves in."
    );
  });
  tagMesh("innerGuide", () => {
    pilot(seats.inner, gx, gy);
    disc(gx, gy, 1.81, 0.338, 1.214, "steel", 0.006);
    screw(
      gx,
      gy,
      3.024,
      guideHeadRadius,
      -0.47,
      "Inner yoke guide",
      "The second fixed screw is visible with the hammer removed. Its shoulder guides the inner slot near the connecting piece."
    );
  });
  part("buttonScrews", 2, [0, 0], 0, "supports");
  // The two diameters are visible between the hammer post and inner guide.
  ring(
    ...p.resetTrip,
    1.769,
    0.878,
    seats.reset.bore,
    0.123,
    "steel",
    0.02,
    80
  );
  ring(
    ...p.resetTrip,
    1.885,
    0.637,
    seats.reset.bore,
    0.203,
    "steel",
    0.008,
    80
  );
  ring(...p.resetTrip, 2.082, 0.633, 0.322, 0.165, "steel", 0.019, 80);
  // Leave the broad seat on the bridge when the yoke screw lifts.
  seatWith("bridge");
  // The spigot bottoms on the inner step but clears the wall as it lifts.
  pilot(seats.reset, ...p.resetTrip);
  disc(...p.resetTrip, seats.reset.floor, 0.304, 0.161, "steel", 0.006);
  disc(...p.resetTrip, 2.247, 0.261, 0.926, "steel");
  screw(
    ...p.resetTrip,
    3.151,
    0.915,
    -0.979,
    "Operating yoke pivot",
    "The operating yoke rocks about this screw when the upper pusher moves. The separate loop spring returns the yoke."
  );
  part("levers", 2, [0, 0], 0, "supports");
  // The mounted eye in DTK 12 and the exposed post in 14 register
  // with the single circular seat on the bare bridge. The shoulder
  // continues above that insert. Its section is a reconstruction.
  tagMesh("returnPost", () => {
    disc(...tripAnchor, 2.134, 0.4, 0.411, "steel", 0.007);
    disc(...tripAnchor, 2.533, 0.311, 0.158, "polish", 0.006);
  });
  tagMesh("carrierScrew", () => {
    // A stationary shoulder screw retains the plate through a clearance
    // hole. Its shank is narrower than the swept hole. Its head is wider.
    fixedHead(() => {
      disc(...onBack(765, 660), 2.144, 0.324, 0.288, "steel");
      bolt(
        765,
        660,
        2.42,
        30,
        -0.092,
        "Coupling yoke retaining screw",
        "The broad head keeps the yoke down. The hole around its shank is deliberately oversized so the yoke can swing about the split pivot at its other end."
      );
    });
  });
  // DTK 11–14. The slotted blade and the pointed connector lift
  // off their posts. The plate beneath them is clear. Leave the
  // moving solids above as the only copies of these silhouettes.
  tagMesh("bridgeStop", () => {
    disc(...boltScrew, 1.375, 0.275, 0.761, "steel", 0.004);
    screw(
      ...boltScrew,
      2.126,
      24 * unit,
      -0.22,
      "Screw beside the hammer bolt",
      "This screw stays on the train bridge after the bolt and spring come out. The photos leave its function and the depth of its seat uncertain."
    );
    seatWith("bridge");
  });
  // DTK 29 exposes the continuous eye, taper and U. The second service
  // at 5:40 shows the fork aligned with the runner axis. Rise, thickness
  // and the interface under the rotating collar remain estimates.
  tagMesh("runnerSpring", () => {
    const foot = runnerSpringEye;
    const direction = Math.atan2(-foot[1], -foot[0]);
    const root = -Math.hypot(...foot);
    const leaf = new Shape();
    leaf.absarc(root, 0, 0.78, 0.92, tau - 0.92, false);
    leaf.bezierCurveTo(
      root + 0.78,
      -0.35,
      root + 0.87,
      -0.22,
      root + 1.3,
      -0.22
    );
    leaf.lineTo(-1.14, -0.205);
    leaf.bezierCurveTo(-0.65, -0.205, -0.65, -0.6, -0.09, -0.6);
    leaf.quadraticCurveTo(0.124, -0.6, 0.124, -0.487);
    leaf.quadraticCurveTo(0.124, -0.39, 0, -0.39);
    leaf.absarc(0, 0, 0.39, -Math.PI / 2, (-3 * Math.PI) / 2, true);
    leaf.quadraticCurveTo(0.124, 0.39, 0.124, 0.487);
    leaf.quadraticCurveTo(0.124, 0.6, -0.09, 0.6);
    leaf.bezierCurveTo(-0.65, 0.6, -0.65, 0.205, -1.14, 0.205);
    leaf.lineTo(root + 1.3, 0.22);
    leaf.bezierCurveTo(
      root + 0.87,
      0.22,
      root + 0.78,
      0.35,
      root + 0.78 * Math.cos(0.92),
      0.78 * Math.sin(0.92)
    );
    leaf.closePath();
    leaf.holes.push(new Path().absarc(root, 0, 0.353, 0, tau, true));
    const { geo, bevel } = slabGeometry(leaf, 0.056, 0.005, 24);
    bendRunnerSpring(geo);
    add(geo, "brushed", 0, 0, 2.141 + bevel, direction);
    disc(...foot, 2.143, 0.321, 0.057, "steel", 0.004);
    screw(
      ...runnerSpringEye,
      2.196,
      20 * unit,
      0.383,
      "Runner friction spring screw",
      "This screw secures a forked spring beneath the chronograph seconds wheel. The spring steadies the hand as the wheel turns. A separate brake stops it. The bend and contact height are estimates.",
      0.12
    );
    seatWith("bridge");
  });
  // DTK 7–9. The separate curved leaf and its pierced end are
  // already part of clutchSpring. Keep its screw and locating pin.
  tagMesh("springFixing", () => {
    fixedHead(() => {
      disc(...clutchSpringRoot, 2.432, 0.308, 0.162, "steel");
      bolt(
        ...aperture(658, 482),
        2.577,
        24,
        -0.88,
        "Coupling spring screw",
        "The curved leaf presses the coupling yoke toward the central runner. Start lets the spring push it in. Stop pushes the yoke back against the spring. The spring seat and hidden bends are inferred."
      );
    });
    pin(...aperture(658, 511), 2.435, 12);
  });
  tagMesh("camStop", () => {
    // The stop under the raised top cam plate.
    pin(...aperture(363, 556), 2.168, 10, "dark");
    seatWith("bridge");
  });
  rearSprings();
  const tail = p.hourYoke;
  part("switchTail", 2, tail, 0, "switchTail");
  profile(
    [
      [511, 878],
      [536, 882, 552, 901, 594, 875],
      [622, 860, 646, 852, 667, 831],
      [743, 783, 788, 754, 809, 700],
      [824, 660],
      [893, 596, 905, 509, 909, 457],
      [913, 425, 967, 417, 970, 452],
      [972, 474, 955, 473, 948, 505],
      [941, 568, 918, 605, 906, 628],
      [901, 648, 916, 711, 862, 730],
      [821, 730, 786, 775, 759, 817],
      [714, 856, 593, 944, 529, 919],
      [501, 902],
    ],
    2.74,
    0.35,
    "brushed",
    tail,
    0.055,
    { holes: shoulderBore(0.34) }
  );
  const [tx, ty] = p.hourStud;
  // Visible cap and concealed through-pin are concentric. The pin lifts
  // clear of the open switch nose with the rear yoke during disassembly.
  ring(
    tx - tail[0],
    ty - tail[1],
    -2.719,
    yokeStudRadius,
    0,
    5.477,
    "steel",
    0.013,
    96
  );
  disc(tx - tail[0], ty - tail[1], 3.09, 15 * unit, 0.046, "dark");
  disc(tx - tail[0], ty - tail[1], 3.136, 12 * unit, 0.064, "steel");
  part("supports", 2, [0, 0], 0, "supports");
  disc(...tail, 2.727, 0.268, 0.38, "steel");
  bolt(
    855,
    683,
    3.096,
    34,
    -1.405,
    "Hour recorder yoke pivot",
    "The long curved lever rocks on this fixed shoulder. Its nose follows the lower cam. The other end signals the hour lock under the dial. The hidden transfer is inferred."
  );
}
function surround() {
  part("rim", 3.5, [0, 0], 1.2, "rim");
  // Relief in the spacer on the side of the operating rods and reset stem.
  for (const [z, h, outer, inner, finish] of [
    [-1.96, 2.17, 14.62, 13.96, "steel"],
    [0.21, 2.02, 15.6, 14.5, "dark"],
  ]) {
    const seat = new Shape();
    seat.absarc(0, 0, outer, Math.PI + 1.03, Math.PI + tau - 0.6, false);
    seat.absarc(0, 0, inner, Math.PI + tau - 0.6, Math.PI + 1.03, true);
    seat.closePath();
    slab(seat, z, h, finish, 0.035, 0, 0, 0, 96);
  }
  ring(0, 0, 2.23, 15.6, 14.5, 1.5, "steel", 0.14);
  // The reflective inner wall of the window is exposed at a shallow angle.
  ring(0, 0, 2.372, 14.54, 13.545, 1.358, "brushed", 0.058);
  // Six open spanner recesses are milled down to the lower annulus.
  // Build the outline with short tangent arcs at the roots of each cut.
  ring(0, 0, 3.73, 18.095, 13.55, 0.31, "steel", 0.092);
  const shoulder = (outer, inner, z, h, material, edge) => {
    const face = new Shape();
    const w = 1.185,
      floor = 15.627,
      fillet = 0.342;
    const lip = Math.asin(w / outer);
    for (let i = 0; i < 6; i++) {
      const a = (tau * (i + 0.5)) / 6 + Math.PI / 2 - backOffset;
      const at = (x, y) => [
        Math.cos(a) * y - Math.sin(a) * x,
        Math.sin(a) * y + Math.cos(a) * x,
      ];
      if (!i) face.moveTo(...at(-w, Math.sqrt(outer ** 2 - w ** 2)));
      face.lineTo(...at(-w, floor + fillet));
      face.quadraticCurveTo(...at(-w, floor), ...at(-w + fillet, floor));
      face.lineTo(...at(w - fillet, floor));
      face.quadraticCurveTo(...at(w, floor), ...at(w, floor + fillet));
      face.lineTo(...at(w, Math.sqrt(outer ** 2 - w ** 2)));
      face.absarc(0, 0, outer, a + lip, a + tau / 6 - lip, false);
    }
    face.closePath();
    const aperture = new Path();
    aperture.absarc(0, 0, inner, 0, tau, true);
    face.holes.push(aperture);
    slab(face, z, h, material, edge, 0, 0, 0, 42);
  };
  shoulder(18.014, 13.61, 4.04, 0.267, "chrome", 0.056);
  shoulder(17.976, 13.846, 4.307, 0.153, "bezel", 0.029);
  ring(0, 0, 4.306, 13.827, 13.48, 0.24, "chrome", 0.067);
  ring(0, 0, 4.463, 13.574, 13.39, 0.129, "steel", 0.042);
}
export function caseback() {
  bridges();
  wheels();
  controls();
  chronographBridge();
  surround();
}

function buildReturnLeaf() {
  const returnLeaf = new Shape();
  const [eyeX, eyeY] = tripAnchor;
  const leafPin = yokePin(0);
  const span = returnShape(leafPin);
  // Outer and inner edges are the two offsets of the same narrow blade.
  const edges = span.map(({ x, y }, i) => {
    const a = span[Math.max(0, i - 1)],
      b = span[Math.min(i + 1, span.length - 1)];
    const angle = Math.atan2(b.y - a.y, b.x - a.x);
    const dx = -0.14 * Math.sin(angle),
      dy = 0.14 * Math.cos(angle);
    return [
      [x + dx, y + dy],
      [x - dx, y - dy],
    ];
  });
  const lastSection = span.at(-1);
  const c = Math.cos(lastSection.angle),
    s = Math.sin(lastSection.angle);
  const tipPoint = (x, y) => [
    leafPin[0] + x * c - y * s,
    leafPin[1] + x * s + y * c,
  ];
  returnLeaf.moveTo(-6.18, -9.48);
  returnLeaf.bezierCurveTo(-6.17, -10.14, -6.03, -10.62, -6.36, -10.49);
  returnLeaf.quadraticCurveTo(-7.34, -10.14, ...edges[0][0]);
  const jaw = new Shape();
  jaw.moveTo(...edges.at(-1)[0]);
  // The two lips straddle a concave seat. The unloaded terminal is
  // visible in DTK 12, with the same notch on the loose part in 13.
  jaw.bezierCurveTo(
    ...tipPoint(0.48, 1.1),
    ...tipPoint(0.81, 0.6),
    ...tipPoint(0.43, 0.08)
  );
  jaw.quadraticCurveTo(
    ...tipPoint(0.355, -0.012),
    ...tipPoint(notchRadius * Math.cos(0.22), notchRadius * Math.sin(0.22))
  );
  jaw.absarc(
    ...leafPin,
    notchRadius,
    lastSection.angle + 0.22,
    lastSection.angle + 2.54,
    false
  );
  jaw.quadraticCurveTo(...tipPoint(-0.34, 0.13), ...tipPoint(-0.312, 0.37));
  jaw.bezierCurveTo(
    ...tipPoint(-0.31, 0.73),
    ...tipPoint(0.08, 1.03),
    ...edges.at(-1)[1]
  );
  jaw.closePath();
  returnLeaf.lineTo(...edges[0][1]);
  returnLeaf.bezierCurveTo(-7.79, -9.02, -7.6, -8.7, -7.06, -8.67);
  returnLeaf.bezierCurveTo(-6.59, -8.62, -6.18, -8.99, -6.18, -9.48);
  returnLeaf.closePath();
  const eyeBore = new Path();
  eyeBore.absarc(eyeX, eyeY, 0.331, 0, tau, true);
  returnLeaf.holes.push(eyeBore);
  // Keep the long cap triangles out of the flexible span. Every
  // section shares both edges with its neighbours, without internal walls.
  const triangles = [];
  const height = 0.145;
  function wall([x, y], [u, v]) {
    triangles.push(
      x,
      y,
      0,
      x,
      y,
      height,
      u,
      v,
      height,
      x,
      y,
      0,
      u,
      v,
      height,
      u,
      v,
      0
    );
  }
  function face(a, b, c) {
    triangles.push(
      ...a,
      height,
      ...b,
      height,
      ...c,
      height,
      ...c,
      0,
      ...b,
      0,
      ...a,
      0
    );
  }
  function cap(part, [left, right]) {
    const l = new Vector2(...left),
      r = new Vector2(...right);
    const { shape, holes } = part.extractPoints(24);
    const indices = ShapeUtils.triangulateShape(shape, holes);
    const points = [...shape, ...holes.flat()].map((p) => p.toArray());
    for (const [a, b, c] of indices) face(points[a], points[b], points[c]);
    for (const path of [shape, ...holes]) {
      const outer = path === shape;
      if (ShapeUtils.isClockWise(path) !== outer) path.reverse();
      for (const [i, p] of path.entries()) {
        const q = path[(i + 1) % path.length];
        if (
          outer &&
          ((p.equals(l) && q.equals(r)) || (p.equals(r) && q.equals(l)))
        )
          continue;
        wall(p.toArray(), q.toArray());
      }
    }
  }
  cap(returnLeaf, edges[0]);
  cap(jaw, edges.at(-1));
  for (let i = 1; i < edges.length; i++) {
    const [a, b] = edges[i - 1],
      [c, d] = edges[i];
    face(a, b, c);
    face(b, d, c);
    wall(a, c);
    wall(d, b);
  }
  const metal = new BufferGeometry();
  metal.setAttribute("position", new Float32BufferAttribute(triangles, 3));
  metal.computeVertexNormals();
  add(metal, "brushed", -eyeX, -eyeY, 2.55);
}
