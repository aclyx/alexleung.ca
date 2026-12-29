import { difference, intersection } from "polyclip-ts";
import { Path, Shape, Vector2 } from "three";

import {
  bank,
  escapeLevels,
  pivots as p,
  registerRegulator,
  regulatorTurn,
  stopTipAt,
  tau,
} from "../../src/features/moonwatch/mechanism.ts";
import {
  cockMount,
  contact,
  disc,
  fitting,
  outline,
  palletWindows,
  part,
  plateDrills,
  plateHoles,
  ring,
  settingWindow,
  slab,
  slottedHead,
} from "./geometry.mjs";
import { thread } from "./train-fasteners.mjs";

function circle([x, y], r) {
  return [
    Array.from({ length: 96 }, (_, i) => [
      x + r * Math.cos((i * tau) / 96),
      y + r * Math.sin((i * tau) / 96),
    ]),
  ];
}

function faceOf([rim, ...holes]) {
  const vec = (arr) => arr.slice(0, -1).map(([x, y]) => new Vector2(x, y));
  const face = new Shape(vec(rim));
  face.holes.push(...holes.map((h) => new Path(vec(h))));
  return face;
}

// Lower edge of the train bridge from DTK 28, checked against the
// detached plate in 29. Coordinates run from the cock side to the drive.
export function wellOpening() {
  const edge = new Shape();
  edge.moveTo(-8.5, 10.4);
  edge.lineTo(-4.24, 7.82);
  edge.bezierCurveTo(-3.15, 6.97, -1.85, 5.54, -1.24, 4.84);
  edge.bezierCurveTo(-0.83, 3.33, -0.95, 1.58, 0.69, 1.32);
  edge.bezierCurveTo(2.3, 1.12, 4.06, 1.43, 5.1, 2.17);
  edge.bezierCurveTo(5.62, 2.21, 6.52, 1.39, 7.33, 1.51);
  edge.bezierCurveTo(8.19, 1.67, 9.02, 2.43, 9.1, 3.69);
  edge.bezierCurveTo(9.13, 4.35, 9.86, 4.57, 10.45, 4.18);
  edge.bezierCurveTo(11.31, 3.7, 12.68, 4.03, 13.8, 4.7);
  edge.lineTo(14, 15);
  edge.lineTo(-8.5, 15);
  edge.closePath();
  return [edge.getPoints(12).map((v) => [v.x, v.y])];
}

// DTK 28, 31, 34, 36, 46 and the second service at 5:44 and 5:46.
// The distance from a pin centre to the straight side of the tail
// at either limit is the pin radius plus a small rendering clearance.
export const banking = {
  // Median line to the midpoint of the two fixed stops, measured
  // from the fork pivot in DTK 28, 31, 34, 36 and 46, then carried
  // with the pallet assembly to preserve the working stop angles.
  direction: 1.224 + regulatorTurn,
  along: 1.272,
  halfWidth: 0.115,
};
function bankingPins() {
  const { direction, halfWidth, along } = banking;
  const radius = 0.303;
  const across =
    (radius + halfWidth + 0.001 + along * Math.sin(bank)) / Math.cos(bank);
  const c = Math.cos(direction);
  const s = Math.sin(direction);
  for (const side of [-1, 1]) {
    const x = p.fork[0] + along * c - side * across * s;
    const y = p.fork[1] + along * s + side * across * c;
    contact(side < 0 ? "bankNegative" : "bankPositive", () => {
      ring(x, y, -1.01, radius, 0, 2.103, "steel", 0.012, 96);
      disc(x, y, 1.091, 0.238, 0.018, "polish", 0.006);
    });
  }
}

// Caseback face of the bare mainplate, DTK 46. The broad curve goes
// around the third, fourth and intermediate bearings. It continues
// under the raised edge of the well. See train_bed.py for 34 and 36.
export function trainPocket() {
  const path = outline([
    [5.77, -3.08],
    [4.92, -3.69, 4.16, -3.71, 3.38, -3.3],
    [2.62, -2.89, 2.16, -1.77, 2.88, -0.69],
    [3.56, 0.12, 3.9, 0.61, 3.93, 1.19],
    [3.93, 2.38, 3.63, 3.03, 3.74, 4.62],
    [4.35, 4.37, 5.96, 4.32, 7.09, 7.1],
    [8.02, 6.88, 9.06, 6.2, 9.74, 5.52],
    [10.41, 4.68, 10.61, 3.53, 10.22, 2.53],
    [9.76, 1.41, 9.27, 0.66, 9.01, 0.23],
    [8.65, -0.84, 8.39, -1.46, 7.64, -1.79],
    [6.67, -2.37, 6.12, -2.83, 5.77, -3.08],
  ]);
  return [path.getPoints(15).map(({ x, y }) => [x, y])];
}

export function balanceWell() {
  bankingPins();
  lowerSetting();
  cockLanding();
  // The drilled seats remain exposed in 25, 28 and 31. Recess the
  // lower pivot field and preserve the apertures through the base plate.
  const outer = intersection(wellOpening(), circle(p.center, 13.17));
  const cuts = [...plateHoles, ...plateDrills].map(([x, y, r]) =>
    circle([x, y], r + 0.14)
  );
  cuts.push(
    trainPocket(),
    circle(p.balance, 1.02),
    circle(settingWindow, 0.38)
  );
  for (const point of [p.escape, p.fork]) cuts.push(circle(point, 0.89));
  cuts.push(
    circle(p.intermediate, 1.02),
    circle(p.fourth, 3.31),
    circle(p.third, 3.31),
    circle(p.center, 1.15)
  );
  // The bent end of the seconds-stop lever sweeps through this recess.
  for (let i = 0; i <= 12; i++) cuts.push(circle(stopTipAt(i / 12), 0.3));
  // Leave the bearing field low, following the scallop in 25 and
  // 28. The pillar follows the upper landing, clear of the window.
  const recess = new Shape();
  recess.moveTo(6.87, 5.16);
  recess.bezierCurveTo(5.88, 4.57, 4.06, 4.67, 3.34, 5.55);
  recess.bezierCurveTo(2.89, 6, 1.13, 6.12, 0.55, 7.08);
  recess.bezierCurveTo(-0.45, 8.97, 0.01, 10.39, 1.39, 11.37);
  recess.lineTo(1.13, 13.7);
  recess.lineTo(3.09, 13.11);
  recess.bezierCurveTo(3.22, 11.22, 4.18, 10.43, 5.11, 10.39);
  recess.bezierCurveTo(6.84, 9.46, 7.9, 6.32, 6.87, 5.16);
  recess.closePath();
  cuts.push([recess.getPoints(13).map((v) => [v.x, v.y])], ...palletWindows());
  const posts = wellFixings;
  for (const point of posts) cuts.push(circle(point, 0.378));
  // Retain the photographed edge of the recess. Its unmeasured
  // height must clear both the long teeth and the intermediate rim.
  const floor = -0.748;
  const lip = escapeLevels.long - 0.068;
  for (const polygon of difference(outer, ...cuts)) {
    slab(faceOf(polygon), floor, lip - floor, "pearls", 0.009);
  }
  for (const [x, y] of posts) {
    const smallBridge = x > 9;
    const top = smallBridge ? 1.415 : 1.125;
    const radius = smallBridge ? 0.541 : 0.721;
    ring(x, y, -1.01, radius, 0.366, top + 1.01, "steel", 0.009, 96);
  }
}

// DTK 23, 25 and 28. Each fit uses the wheel pivots and bearings,
// excluding the two fixing centers. DTK 31 is reserved for validation.
// Orient the visible slots as in the uncased photograph. Their angle
// varies after service. All heights and thread clearances are inferred.
// DTK 24. Both loose heads measured across the shank give a median
// radius of 0.726 at the local bridge scale. Keep their identity open.
const palletHead = 0.726;
const escapeSeats = [
  [...registerRegulator(2.1738222, 4.9845372), palletHead, 1.18],
  [...registerRegulator(3.9773993, 11.4895232), palletHead, 1.283],
];
// Midpoint of the installed and bare-seat registrations. The screw,
// both bridge steps and both plate skins use this axis. See REVISION-53.
export const supportFixing = [10.17, 6.53];
export const wellFixings = [...escapeSeats, supportFixing];

// Register the loose bridge in DTK 24 using both jewels and screw bores.
function palletContour() {
  const path = new Shape();
  const map = (x, y) => [
    10.62358335 - 0.0074097315 * x - 0.0125606781 * y,
    11.42239047 - 0.0110168979 * x + 0.0073496736 * y,
  ];
  path.moveTo(...map(159, 396));
  for (const [x, y, u, v, w, t] of [
    [155, 350, 201, 324, 220, 286],
    [279, 96, 436, 1, 605, 17],
    [796, 29, 896, 131, 943, 257],
    [957, 301, 922, 332, 876, 324],
    [835, 318, 737, 301, 711, 296],
    [661, 286, 668, 220, 605, 200],
    [555, 181, 518, 190, 495, 229],
    [448, 263, 446, 286, 425, 333],
    [405, 382, 339, 407, 280, 448],
    [231, 476, 160, 454, 159, 396],
  ])
    path.bezierCurveTo(...map(x, y), ...map(u, v), ...map(w, t));
  return path.getPoints(16).map((v) => registerRegulator(v.x, v.y));
}
export function palletBridge() {
  part("escapeBridge", 1.19, [0, 0], 0, "bridge");
  const outer = intersection([palletContour()], circle(p.center, 13.36));
  const cuts = [
    circle(registerRegulator(5.751101, 8.055648), 0.43),
    circle(registerRegulator(4.710022, 7.574785), 0.312),
    // End mouth centred on the rim (882, 270.75) in 24. The bright
    // patch below it shifts with the viewing angle and wall depth.
    circle(registerRegulator(0.58271, 3.759671), 0.425),
  ];
  // A slot beside the fork and three round holes. Keep the slot open
  // to both faces when the bridge is lifted out in the exploded view.
  const slot = new Shape();
  const a = Math.atan2(-0.1470696, 0.513721);
  slot.absarc(5.491104, 9.881212, 0.3, a - Math.PI / 2, a + Math.PI / 2, false);
  slot.absarc(
    4.977383,
    10.028282,
    0.3,
    a + Math.PI / 2,
    a + Math.PI * 1.5,
    false
  );
  slot.closePath();
  cuts.push([slot.getPoints(32).map((v) => registerRegulator(v.x, v.y))]);
  for (const seat of escapeSeats) cuts.push(circle(seat, 0.822));
  for (const seat of [p.fork, p.escape]) cuts.push(circle(seat, 0.346));
  const pieces = difference(outer, ...cuts);
  if (pieces.length !== 1 || pieces[0].length !== 9)
    throw Error("Escapement bridge openings: " + pieces.map((v) => v.length));
  // The loose part in DTK 24 shows a side wall and a dark band in
  // each bore. Mill the underside around the moving parts. The relief
  // depths and outlines are inferred, not visible in the top view.
  const underside = 1.127;
  slab(faceOf(pieces[0]), underside, 1.421 - underside, "silver", 0.002);
  const feet = difference(
    pieces,
    circle(p.escape, 1.89),
    circle(p.fork, 1.76),
    circle(p.balance, 1.35),
    // Clearance for the rim driving the visible escape pinion.
    circle(p.intermediate, 3.22)
  );
  for (const foot of feet)
    slab(faceOf(foot), 0.946, underside - 0.946, "silver", 0.002);
  for (const [x, y, r, angle] of escapeSeats) {
    // DTK 24 separates the loose bridge from both screws. Each clear
    // opening spans about 82 pixels against a 76 px/mm major scale.
    // Its lower plate receiver is narrower than this clearance hole.
    ring(x, y, 1.125, 0.86, 0.55, 0.135, "silver", 0.004, 96);
    ring(x, y, 1.257, 0.849, 0.774, 0.144, "silver", 0.004, 96);
    ring(x, y, 1.4, 0.816, 0.779, 0.022, "chrome", 0.003, 96);
    fitting(
      x,
      y,
      1.26,
      r,
      0.157,
      y < 8 ? "Lower escapement bridge screw" : "Upper escapement bridge screw",
      "The recessed head clamps the curved bridge. The shank enters the mainplate below. Thread engagement and seat depths are estimated."
    );
    // DTK 24 shows four exposed crests on the clearer of the two
    // screws. Both use the same estimate. The tapped wall is unresolved.
    contact("palletScrew", () => {
      disc(x, y, 0.456, 0.301, 0.808, "steel", 0.004);
      thread(x, y, {
        turns: 3,
        start: 0.552,
        pitch: 0.18,
        root: 0.29,
        crest: 0.357,
      });
      slottedHead(x, y, 1.232, r, angle, 0.135);
    });
  }
  for (const [x, y] of [p.fork, p.escape]) {
    ring(x, y, 1.395, 0.434, 0.318, 0.029, "chrome", 0.002);
    ring(x, y, 1.396, 0.321, 0.094, 0.032, "ruby", 0.002);
  }
}

// The same lower setting appears from the train side in DTK 23–36
// and 46 and from the dial side in 39, 42 and 45. The film at 5:44
// distinguishes the two turned steps. Internal section depths are inferred.
function lowerSetting() {
  const xy = p.balance;
  // One sleeve through both plate faces, with a shoulder on the well floor.
  ring(...xy, -2.101, 0.919, 0.774, 1.156, "steel", 0.011, 96);
  ring(...xy, -1.014, 0.986, 0.754, 0.173, "silver", 0.013, 96);
  ring(...xy, -1.885, 0.803, 0.265, 1.054, "brass", 0.012, 96);
  // The two shadow lines are distinct in the second service at
  // 5:44, 5:46 and 5:54. Cut back both lips to expose the steps.
  // The depth and the contrast of the reveals are estimates.
  // The lowered roller passes above the setting. Recess its upper
  // lips without moving the dial-side endstone or the in-plane radii.
  const recess = 0.11;
  ring(...xy, -0.858 - recess, 0.951, 0.878, 0.148, "dark", 0.009, 96);
  ring(...xy, -0.866 - recess, 0.899, 0.672, 0.196, "brass", 0.014, 96);
  ring(...xy, -0.783 - recess, 0.712, 0.628, 0.128, "dark", 0.006, 96);
  ring(...xy, -0.783 - recess, 0.648, 0.278, 0.151, "gold", 0.011, 96);
  ring(...xy, -1.843, 0.281, 0.113, 1.225 - recess, "ruby", 0.011, 80);
  // The closed endstone is visible between the two retaining tongues.
  ring(...xy, -2.114, 0.792, 0.54, 0.243, "dark", 0.01, 96);
  disc(...xy, -2.12, 0.551, 0.286, "ruby", 0.04);
  ring(...xy, -2.123, 0.581, 0.531, 0.062, "brass", 0.009, 96);
  const spring = new Shape();
  spring.moveTo(0.061, 0.709);
  spring.bezierCurveTo(0.37, 0.691, 0.67, 0.45, 0.692, 0.088);
  spring.lineTo(0.396, 0.088);
  spring.lineTo(0.346, 0.18);
  spring.lineTo(0.282, 0.18);
  spring.quadraticCurveTo(0.223, 0, 0.282, -0.18);
  spring.lineTo(0.346, -0.18);
  spring.lineTo(0.396, -0.088);
  spring.lineTo(0.692, -0.088);
  spring.bezierCurveTo(0.67, -0.45, 0.37, -0.691, 0.061, -0.709);
  spring.lineTo(0.061, -0.862);
  spring.bezierCurveTo(1.15, -0.78, 1.15, 0.78, 0.061, 0.862);
  spring.closePath();
  for (const phase of [0, Math.PI])
    slab(spring, -2.157, 0.061, "polish", 0.006, ...xy, phase - 0.44, 18);
}

// The smooth ledge in DTK 23, 46 and the film at 5:44. Keep the bore
// beside the heel open. The mounting plane is a reconstruction.
function cockLanding() {
  const land = new Shape();
  land.moveTo(-8.62, 9.67);
  land.lineTo(-8.15, 9.21);
  land.lineTo(-4.39, 9.21);
  land.bezierCurveTo(-3.76, 9.38, -3.69, 9.51, -3.57, 10.06);
  land.bezierCurveTo(-3.52, 10.66, -2.5, 11.21, -2.39, 11.97);
  land.lineTo(-1.06, 12.38);
  land.lineTo(-1.06, 13.8);
  land.lineTo(-8.62, 13.8);
  land.closePath();
  const rim = intersection(
    [land.getPoints(14).map((v) => [v.x, v.y])],
    circle(p.center, 13.31)
  );
  const holes = plateHoles.map(([x, y, r]) => circle([x, y], r + 0.016));
  for (const polygon of difference(rim, ...holes))
    slab(faceOf(polygon), -0.749, cockMount.landing + 0.749, "silver", 0.008);
}

// Map the underside in DTK 22 onto the three plate bores. The adjacent
// edge runs outside the balance sweep. The pins lift with the cock.
export function balanceFoot() {
  const { near, far, screw, landing } = cockMount;
  const heel = new Shape();
  heel.moveTo(-1.58, 12.63);
  heel.lineTo(-2.02, 13.54);
  heel.bezierCurveTo(-4.4, 12.76, -6.88, 11.51, -8.58, 10.17);
  heel.quadraticCurveTo(-8.32, 9.72, -7.84, 9.61);
  heel.lineTo(-4.25, 9.19);
  heel.bezierCurveTo(-3.85, 10.48, -2.58, 11.99, -1.58, 12.63);
  heel.closePath();
  const rim = intersection(
    [heel.getPoints(16).map((v) => [v.x, v.y])],
    circle(p.center, 13.3)
  );
  const [x, y] = screw;
  for (const polygon of difference(
    rim,
    circle(screw, 0.559),
    circle(p.balance, 5.658)
  ))
    slab(faceOf(polygon), landing, 2.224 - landing, "brushed", 0.012);
  for (const [u, v, r] of [near, far]) {
    ring(u, v, 0.334, r - 0.04, 0, 0.661, "steel", 0.029, 64);
    disc(u, v, 0.892, r - 0.019, 0.09, "polish", 0.008);
  }
  // Model the exposed thread form. Pitch and engagement cannot be
  // read off a single oblique view of the loose screw.
  ring(x, y, 0.402, 0.302, 0, 2.296, "steel", 0.016, 80);
  thread(x, y, {
    turns: 9,
    start: 0.55,
    pitch: 0.211,
    root: 0.293,
    crest: 0.378,
  });
  ring(x, y, 2.665, 0.835, 0, 0.061, "steel", 0.012, 96);
  slottedHead(x, y, 2.68, 0.87, 0.644);
  fitting(
    x,
    y,
    2.68,
    0.87,
    0.185,
    "Balance cock screw",
    "The screw clamps the foot to the mainplate. Two pins locate the foot so that the upper jewel sits over the lower balance pivot."
  );
}
