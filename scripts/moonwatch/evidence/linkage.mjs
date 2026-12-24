// Manual pixel picks on the original 1080 px service photographs. Entries
// are features, not independently measured lengths. See REVISION-11.md.
import {
  initialClock,
  jumper,
  jumperTip,
  latch,
  pawlPost,
  pivots,
  pose,
  tripAnchor,
  tripPost,
} from "../../../src/features/moonwatch/mechanism.ts";

const ready = pose(initialClock());
function world([x, y], [u, v], angle) {
  return [
    x + u * Math.cos(angle) - v * Math.sin(angle),
    y + u * Math.sin(angle) + v * Math.cos(angle),
  ];
}
// Reflect when looking through the underside. Photo Y increases downward.
function plate(filename, a, b, axis, reverse = false) {
  const dx = b[0] - a[0],
    dy = b[1] - a[1];
  const u = dx / axis,
    v = dy / axis;
  return (label, [x, y], [px, py], use) => {
    const sign = reverse ? 1 : -1;
    const X = a[0] + u * x - sign * v * y,
      Y = a[1] + v * x + sign * u * y;
    console.log(
      [
        filename,
        label,
        use,
        px,
        py,
        ...[X, Y, Math.hypot(X - px, Y - py)].map((n) => n.toFixed(2)),
      ].join(",")
    );
  };
}
console.log("photo,feature,role,photo_x,photo_y,model_x,model_y,error_px");
const top = plate("513243", [547, 395], [368, 523], pivots.fourth[0]);
top("yoke screw", pivots.resetTrip, [530, 94], "check");
top("spring eye", tripAnchor, [554, 27], "check");
top(
  "spring stud",
  world(pivots.resetTrip, tripPost, ready.rotation.resetTrip),
  [575, 86],
  "check"
);
top(
  "connector post",
  world(ready.translation.pawl, pawlPost, ready.rotation.pawl),
  [538, 176],
  "check"
);
const under = plate("513394", [144, 435], [536, 511], pivots.counter[0], true);
under("jumper bearing", jumper.axis, [700, 345], "fit");
under("leaf root", jumper.root, [523, 82], "fit");
under("third jewel", pivots.transfer, [356, 366], "orientation check");
under(
  "pointed toe",
  world(jumper.axis, jumperTip, ready.rotation.minuteJumper),
  [674, 512],
  "working estimate"
);
const open = plate("513251", [543, 368], [355, 492], pivots.fourth[0]);
open("shoulder", latch.bolt, [725, 135], "working estimate");
open("wire bend", latch.bend, [646, 225], "working estimate");

// Sensitivity only. A third anchor allows for foreshortening. Never
// replace the two-point result or use it as independent confirmation.
for (const [label, [u, v], px, py] of [
  ["screw", pivots.resetTrip, 556, 96],
  ["cam", pivots.cam, 402, 168],
  ["balance", pivots.balance, 620, 621],
]) {
  const dx = (355 - 543) / pivots.fourth[0],
    dy = (492 - 368) / pivots.fourth[0];
  const ex = (px - 543 - dx * u) / v,
    ey = (py - 368 - dy * u) / v;
  for (const [name, [x, y], a, b] of [
    ["shoulder", latch.bolt, 725, 135],
    ["wire bend", latch.bend, 646, 225],
  ]) {
    const X = 543 + x * dx + y * ex,
      Y = 368 + x * dy + y * ey;
    console.log(
      [
        "513251",
        name,
        "affine via " + label,
        a,
        b,
        ...[X, Y, Math.hypot(X - a, Y - b)].map((n) => n.toFixed(2)),
      ].join(",")
    );
  }
}
