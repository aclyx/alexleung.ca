// Dismantled 3861, DTK 13. Register the upper lever and the lower yoke
// independently at their pivot and common stud. The service at 2:16
// exposes the yoke with the lever removed. See REVISION-45.md.
import { Path, Shape, Vector2 } from "three";

import { pivots, tau } from "../../src/features/moonwatch/mechanism.ts";
import { contact, disc, part, slab } from "./geometry.mjs";

const brakeBore = 0.55;
const pitch = 2.98;
const angle = 0.2789534;
const stud = [-pitch * Math.cos(angle), pitch * Math.sin(angle)];

function fit(x, y, u, v) {
  const size = pitch / Math.hypot(u - x, v - y);
  const rotation = Math.PI - angle + Math.atan2(v - y, u - x);
  const c = size * Math.cos(rotation),
    s = size * Math.sin(rotation);
  return (px, py) => [(px - x) * c + (py - y) * s, (px - x) * s - (py - y) * c];
}
const lever = fit(385, 390, 492, 413);
const yoke = fit(311, 507.2, 422.5, 534.5);
const toe = yoke(265, 452);
export const brakeNose = new Vector2(...toe).add(new Vector2(...pivots.brake));
export const brakeRadius = 0.24;
function pivotHole(plate) {
  plate.holes.push(new Path().absarc(0, 0, brakeBore + 0.005, 0, tau, true));
}
function bottom() {
  const arm = new Shape();
  const P = yoke;
  arm.moveTo(...P(252, 429));
  arm.quadraticCurveTo(...P(254, 428), ...P(257, 434));
  // Round the flank where the hook approaches the cam. This small
  // contact arc and the underside depths are reconstructed.
  const a = Math.atan2(stud[1], stud[0]) + Math.atan2(27.3, 111.5);
  const r = brakeRadius - 0.005;
  arm.lineTo(toe[0] + r * Math.cos(a + 1.2), toe[1] + r * Math.sin(a + 1.2));
  arm.absarc(...toe, r, a + 1.2, a + 0.28, true);
  arm.bezierCurveTo(...P(279, 465), ...P(284, 470), ...P(296, 466));
  arm.quadraticCurveTo(...P(311, 461), ...P(328, 468));
  arm.lineTo(...P(430, 507));
  arm.bezierCurveTo(...P(468, 522), ...P(447, 582), ...P(406, 560));
  arm.bezierCurveTo(...P(389, 541), ...P(352, 542), ...P(316, 548));
  arm.bezierCurveTo(...P(281, 552), ...P(261, 531), ...P(267, 498));
  arm.bezierCurveTo(...P(270, 483), ...P(261, 480), ...P(250, 478));
  arm.bezierCurveTo(...P(229, 472), ...P(237, 437), ...P(252, 429));
  arm.closePath();
  pivotHole(arm);
  arm.holes.push(new Path().absarc(...stud, 0.253, 0, tau, true));
  slab(arm, 2.64, 0.247, "steel", 0.005, 0, 0, 0, 20);
}
function top(shoe) {
  const arm = new Shape(),
    P = lever;
  arm.moveTo(...P(519, 475));
  arm.bezierCurveTo(...P(518, 512), ...P(523, 523), ...P(524, 546));
  arm.bezierCurveTo(...P(525, 559), ...P(511, 562), ...P(507, 551));
  arm.quadraticCurveTo(...P(501, 533), ...P(489, 513));
  arm.bezierCurveTo(...P(484, 505), ...P(496, 501), ...P(490, 481));
  if (!shoe) {
    arm.lineTo(...P(476, 439));
    arm.bezierCurveTo(...P(470, 414), ...P(431, 420), ...P(399, 429));
    arm.bezierCurveTo(...P(376, 436), ...P(356, 428), ...P(347, 406));
    arm.bezierCurveTo(...P(336, 382), ...P(329, 377), ...P(320, 364));
    arm.bezierCurveTo(...P(314, 354), ...P(320, 342), ...P(333, 344));
    arm.lineTo(...P(389, 346));
    arm.lineTo(...P(497, 386));
    arm.bezierCurveTo(...P(523, 394), ...P(522, 408), ...P(520, 432));
    pivotHole(arm);
  }
  arm.closePath();
  // Continue the same curved nose down to the level of the teeth.
  slab(
    arm,
    shoe ? 2.66 : 2.89,
    shoe ? 0.244 : 0.24,
    shoe ? "dark" : "brushed",
    0.005,
    0,
    0,
    0,
    24
  );
}
export function brakeLever() {
  part("brake", 2, pivots.brake);
  contact("brakeYoke", bottom);
  contact("brakeLever", () => top(false));
  contact("brakeShoe", () => top(true));
  contact("brakeStud", () => {
    disc(...stud, 2.651, 0.253, 0.493, "steel", 0.009);
    disc(...stud, 3.13, 0.301, 0.042, "dark");
    disc(...stud, 3.172, 0.238, 0.036, "chrome");
  });
}
