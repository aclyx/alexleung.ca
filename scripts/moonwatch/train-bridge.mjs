import { difference, intersection } from "polyclip-ts";
import { Shape } from "three";

import {
  clickArm,
  clutchPivot,
  latch,
  pivots as p,
  tau,
  tripAnchor,
} from "../../src/features/moonwatch/mechanism.ts";
import { wellOpening } from "./balance-well.mjs";

// DTK 28, registered at the five train axes. DTK 29 shows which
// openings go through and which have a second, shallower pocket.
// These are model millimetres. See evidence/train-bridge.csv for picks.
function contour() {
  const path = new Shape();
  path.moveTo(13.42, 4.48);
  path.bezierCurveTo(14.86, -0.96, 12.18, -7.48, 7.72, -10.68);
  // DTK 23, 25 and 28 with the barrel installed and 29 with the
  // bridge loose. A five-axis affine fit shortens the arc over the
  // barrel by about one unit. The peripheral fit and withheld sector
  // are in evidence/barrel_edge.py. Continue the same round blank
  // through this sector, retaining the notch at the stem end.
  path.bezierCurveTo(6.53, -11.53, 5.58, -12.2, 4.28, -12.83);
  path.bezierCurveTo(-1.1, -14.64, -6.37, -13.82, -10.86, -8.57);
  path.bezierCurveTo(-12.12, -7.02, -12.89, -4.95, -12.25, -3.03);
  path.bezierCurveTo(-12.03, -2.25, -12.45, -1.93, -12.76, -1.5);
  path.bezierCurveTo(-13.33, 0.81, -12.93, 3.16, -12.43, 4.66);
  path.lineTo(-11.02, 4.03);
  path.bezierCurveTo(-10.15, 3.64, -9.63, 5.29, -10.16, 5.48);
  path.lineTo(-11.75, 6.32);
  path.lineTo(-10.52, 8.82);
  path.bezierCurveTo(-8.73, 8.81, -6.17, 8.22, -4.24, 7.82);
  path.lineTo(0, 8.6);
  path.lineTo(8.5, 7.8);
  // Leave stock beyond the balance well so its curve alone sets the
  // edge from the side port to the split pivot (DTK 21 and 29).
  path.lineTo(11.02, 4.12);
  path.closePath();
  return [path.getPoints(16).map(({ x, y }) => [x, y])];
}
export function slot([x, y], [u, v], r) {
  const a = Math.atan2(v - y, u - x) - Math.PI / 2;
  const arc = (cx, cy, start) =>
    Array.from({ length: 25 }, (_, i) => {
      const t = start + (Math.PI * i) / 24;
      return [cx + r * Math.cos(t), cy + r * Math.sin(t)];
    });
  return [[...arc(u, v, a), ...arc(x, y, a + Math.PI)]];
}
export function roundHole([x, y], r) {
  return [
    Array.from({ length: 80 }, (_, i) => [
      x + r * Math.cos((i * tau) / 80),
      y + r * Math.sin((i * tau) / 80),
    ]),
  ];
}
const blank = difference(
  intersection(contour(), roundHole(p.center, 13.35)),
  wellOpening()
);
// Register each side socket with its visible head and avoid
// breaking through the rim of the blank. See bridge_faces.py.
export const ledgeSeat = [10.62, -6.76];
export const outerSeat = [-10.37, 7.318];
// Only one circular post is visible above the yoke pivot through
// DTK 12, 14 and 23. Use the exposed eye for its lateral position.
export const rimInsert = tripAnchor;
const long = [6.55, -7.66],
  short = [-9.61, -3.81];
const holes = [
  roundHole(clutchPivot, 0.406),
  roundHole(ledgeSeat, 0.46),
  roundHole(outerSeat, 0.416),
  slot(long, [4.69, -6.71], 0.71),
  slot([3.13, -9.74], [2.49, -10.25], 0.4),
  slot([2.49, -10.25], [1.73, -10.53], 0.4),
  slot([-7.965, 7.2], [-8.315, 7.55], 0.51),
  ...[
    // DTK 23, 28, 29 and the reverse in 30. The side port also
    // contains the full travel of the hour recorder stud.
    [12.16, 1.61, 0.792],
    [11.57, -5.43, 0.323],
    [11.759, -4.355, 0.405],
    [10.925, -3.705, 0.269],
    [-10.561, 0.723, 0.74],
    [-2.16, 4.74, 0.52],
    // The chronograph screw passes through here on DTK 18.
    // Represent the tapped wall by its envelope so axial lift is possible.
    [-4.914, 5.103, 0.5],
    [-12.07, 1.7, 0.61],
    [7.155, -4.32, 0.355],
    [9.61, -5.42, 0.43],
    [...clickArm.axis, 0.265],
    [8.25, -8.25, 0.41],
    [7.94, -9.64, 0.27],
    [8.34, -6.66, 0.295],
    [-7.73, -1.17, 0.27],
    [-8.79, 0.036, 0.338],
    [-7.78, 1.196, 0.279],
    [-3.596, -3.145, 0.37],
  ].map(([x, y, r]) => roundHole([x, y], r)),
];
const pockets = [
  slot(long, [1.78, -5.54], 0.925),
  slot(short, [-6.47, -2.61], 0.836),
];
// The depth of the milled floors and the clearances on the underside
// cannot be measured from these photographs.
// The long opening is visible from both faces in DTK 29–30.
// Keep a bearing land in the lower step of the bridge. No separate
// liner appears on the tray with the bolt and U-shaped spring.
function boltChannel(radius) {
  return slot(
    latch.bolt,
    [
      latch.bolt[0] - Math.sin(latch.axis) * latch.slotLength,
      latch.bolt[1] + Math.cos(latch.axis) * latch.slotLength,
    ],
    radius
  );
}
export const boltMouth = boltChannel(0.451);
// The .012 bevel rolls into the slot. Leave .007 to the round pin.
const floor = difference(
  blank,
  ...holes,
  boltChannel(latch.guideRadius + 0.019)
);
const face = difference(
  floor,
  boltMouth,
  ...pockets,
  roundHole(rimInsert, 0.424)
);
export function bridgeBlank(z) {
  return z > 1.37 ? face : floor;
}
