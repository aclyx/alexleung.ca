// Functional reconstructions. Center distances outside the observed
// chronograph pivots are not service dimensions. See README for the evidence.
import { difference, intersection, union } from "polyclip-ts";
import {
  BufferGeometry,
  Float32BufferAttribute,
  Path,
  Shape,
  ShapeUtils,
  Vector2,
} from "three";

import {
  centerHandRise,
  escapeLevels,
  escapeTeeth,
  fingerRadius,
  fingerTip,
  heartOutline,
  hookRadius,
  hourFlat,
  hourLink,
  hourSeatAngle,
  hourSlideOrigin,
  hourSlidePosition,
  inputAngle,
  keyless,
  lockHeel,
  lockHook,
  lockLeafSteps,
  lockLink,
  lockPort,
  lockProfile,
  lockRamp,
  lockStuds,
  minuteIndex,
  motionWorks,
  pivots as p,
  pinionPhase,
  pusherDirection,
  recorder,
  recorderMarks,
  returnLeaf,
  returnPin,
  returnPinRadius,
  rollerPin,
  seat,
  settingBeam,
  settingJumper,
  settingJumperCenter,
  settingPivot,
  shoeArc,
  shoeRadius,
  switchEdge,
  switchHead,
  switchLand,
  switchPivotRadius,
  switchRadius,
  switchRest,
  tau,
  train,
  trainPinions,
  transferPhase,
  yokePivot,
} from "../../src/features/moonwatch/mechanism.ts";
import { banking } from "./balance-well.mjs";
import { returnPostBore } from "./controls.mjs";
import {
  add,
  bar,
  bed,
  cannonProfile,
  contact,
  disc,
  fitting,
  fixedHead,
  gear,
  hourBearing,
  outline,
  part,
  plateHoles,
  recessedHead,
  registerPostRadius,
  reverseSeats,
  ring,
  slab,
  slabGeometry,
  trainFlanks,
  trainWheel,
  wingPost,
} from "./geometry.mjs";
import { recorderBore, runnerProfile, transferSeat } from "./runner-drive.mjs";
import { thread } from "./train-fasteners.mjs";

export function regulator(blindSeats) {
  // In DTK 25 the steel leaves cover the gold hub and mesh with the
  // fourth wheel. DTK 27 shows the shoulder above those same leaves.
  const { long, short, pinion } = escapeLevels;
  part("intermediate", -0.42, p.intermediate);
  const [start, end] = trainPinions.intermediate;
  gear(
    train[3].pinion,
    train[3].leaves,
    start,
    end - start,
    "steel",
    0,
    pinionPhase(train[3]),
    { flanks: trainFlanks(train[3].leaves) }
  );
  trainWheel("intermediate", train[4], pinion, 0.097, "brass");
  disc(0, 0, -0.58, 0.21, 2.952, "steel");
  disc(0, 0, -0.775, blindSeats.intermediate, 0.21, "polish");
  disc(0, 0, 2.36, 0.128, 0.154, "polish");
  ring(0, 0, pinion + 0.092, 0.475, 0.2, start - pinion - 0.082, "steel");
  ring(0, 0, end - 0.005, 0.354, 0.2, 0.074, "chrome");

  part("escape", -0.3, p.escape);
  // DTK 27 and the open assembly at 5:44 show the steel pinion
  // covering the centre of the gold teeth on the caseback side.
  contact("escapePinion", () =>
    gear(
      train[4].pinion,
      train[4].leaves,
      pinion,
      escapeLevels.pinionFace - pinion,
      "steel",
      0,
      pinionPhase(train[4]),
      { flanks: trainFlanks(train[4].leaves) }
    )
  );
  // A driven pinion and two working levels. The lower star has radial
  // locking faces instead of the symmetric teeth of a train wheel.
  // Eight swept teeth below a shorter eight-point star. Their working
  // faces approach different stones on alternate half-tooth advances.
  const bearingTo = ([x, y], [u, v]) => Math.atan2(v - y, u - x);
  const direct = bearingTo(p.balance, p.escape);
  const pitch = tau / escapeTeeth;
  const profile = (phase, outline) => {
    const points = [];
    for (let i = 0; i < escapeTeeth; i++) {
      for (const [offset, r] of outline) {
        const a = phase + i * pitch + offset;
        points.push([r * Math.cos(a), r * Math.sin(a)]);
      }
    }
    return points;
  };
  const star = profile(direct + Math.PI - pitch / 4, [
    [-0.49, 0.78],
    [-0.29, 1.32],
    [-0.025, 1.844],
    [0.025, 1.844],
    // Keep the last 0.13 of the working flank on its original
    // line. The thinner return follows the long arms in DTK 27.
    [0.0203101213056, 1.7099787072733],
    [-0.034, 1.507],
    [-0.104, 1.25],
    [-0.16, 0.92],
    [-0.08, 0.76],
  ]);
  contact("long", () => slab(star, long, 0.083, "gold", 0.013));
  // Four paired tips at 344 and 346 s put the short points about 6.18°
  // ahead of the long ones. Account for their different starting angles.
  const advance = (7.21114 * Math.PI) / 180;
  const inner = profile(bearingTo(p.escape, p.fork) + pitch / 4 + advance, [
    [-0.32, 0.54],
    [-0.018, 1.17],
    [0.018, 1.17],
    [0.16, 0.59],
  ]);
  contact("short", () => slab(inner, short, 0.077, "brass", 0.009));
  disc(0, 0, long + 0.039, 0.41, 0.11, "chrome");
  disc(0, 0, -0.775, blindSeats.escape, 0.21, "polish");
  disc(0, 0, -0.58, 0.22, 1.968, "steel");
  disc(0, 0, 1.377, 0.076, 0.054, "polish", 0.002);

  // Three lever stones and a fork facing the balance roller.
  part("fork", -0.28, p.fork, 0, "escape");
  // The lever has three distinct directions. The horns point to the
  // balance, and the two pallet arms straddle the lower star.
  const axis =
    (a) =>
    (along, across = 0) => [
      along * Math.cos(a) - across * Math.sin(a),
      along * Math.sin(a) + across * Math.cos(a),
    ];
  const tip = axis(bearingTo(p.fork, p.escape));
  const horn = axis(bearingTo(p.fork, p.balance));
  const pin = axis(bearingTo(p.balance, p.fork));
  const jewel = axis(direct);
  // DTK 27 shows two straight inner walls before the sloping ends.
  // Fit the throat to the pin below, with the guard on its own level.
  const root = new Shape();
  const cheekBevel = 0.00945;
  const seam = 1.75 - cheekBevel;
  const lipRadius = 0.012;
  const halfGap = 0.157 - lipRadius - cheekBevel;
  root.moveTo(...horn(1.26, -0.43));
  root.quadraticCurveTo(...horn(1.25, -0.62), ...horn(1.42, -0.65));
  root.bezierCurveTo(
    ...horn(1.615, -0.662),
    ...horn(seam, -0.531),
    ...horn(seam, -0.3315)
  );
  root.lineTo(...horn(seam, -halfGap));
  root.bezierCurveTo(
    ...horn(1.678, -halfGap),
    ...horn(1.678, halfGap),
    ...horn(seam, halfGap)
  );
  root.lineTo(...horn(seam, 0.364));
  root.bezierCurveTo(
    ...horn(1.43, 0.364),
    ...horn(1.295, 0.205),
    ...horn(1.26, -0.43)
  );
  root.closePath();
  slab(root, long - 0.085, 0.07, "chrome", 0);
  for (const side of [-1, 1]) {
    const cheek = new Shape();
    cheek.moveTo(1.75, -lipRadius);
    cheek.lineTo(1.899, -lipRadius);
    cheek.absarc(1.899, 0, lipRadius, -Math.PI / 2, -0.5);
    cheek.bezierCurveTo(1.952, 0.027, 1.964, 0.082, 1.987, 0.115);
    if (side > 0) {
      cheek.lineTo(1.998, 0.146);
      cheek.quadraticCurveTo(2.003, 0.155, 1.992, 0.162);
      cheek.bezierCurveTo(1.97, 0.1975, 1.916, 0.1975, 1.75, 0.1975);
    } else {
      cheek.lineTo(2.005, 0.133);
      cheek.quadraticCurveTo(2.01, 0.141, 1.997, 0.142);
      cheek.quadraticCurveTo(1.945, 0.153, 1.75, 0.153);
    }
    cheek.closePath();
    const profile = new Shape(
      cheek.getPoints(8).map(({ x, y }) => {
        const [u, v] = horn(x, side * (0.157 + y));
        return new Vector2(u, v);
      })
    );
    contact(side > 0 ? "hornRight" : "hornLeft", () =>
      slab(profile, long - 0.085, 0.07, "chrome", cheekBevel)
    );
  }
  // DTK 27. The two outer stone seats have different angles and
  // lengths. The narrow waist between them supports the middle stone.
  // Both portions of the web meet on one section. Its dividing
  // plane marks the boundary of the contact tag only.
  const neck = axis(banking.direction);
  const near = neck(0.475, -0.25);
  const far = neck(0.475, 0.132);
  const body = new Shape();
  body.moveTo(...near);
  body.bezierCurveTo(
    ...neck(0.246, -0.22),
    ...tip(-0.085, 0.649),
    ...tip(-0.245, 0.857)
  );
  body.quadraticCurveTo(...tip(-0.418, 1.007), ...tip(-0.344, 1.327));
  body.quadraticCurveTo(...tip(-0.296, 1.444), ...tip(0.073, 1.383));
  body.quadraticCurveTo(...tip(0.31, 1.242), ...tip(0.38, 1.17));
  body.quadraticCurveTo(...tip(0.45, 1.05), ...tip(0.193, 0.916));
  body.bezierCurveTo(
    ...tip(-0.088, 0.706),
    ...tip(0.103, 0.389),
    ...tip(0.698, 0.2)
  );
  body.bezierCurveTo(
    ...tip(0.838, 0.132),
    ...tip(0.792, 0.015),
    ...tip(0.797, -0.292)
  );
  body.bezierCurveTo(
    ...tip(0.751, -0.452),
    ...tip(0.095, -0.208),
    ...tip(-0.051, -0.674)
  );
  body.bezierCurveTo(
    ...tip(-0.088, -1.035),
    ...tip(-0.104, -1.481),
    ...tip(0.153, -1.316)
  );
  body.lineTo(...tip(0.402, -1.113));
  body.quadraticCurveTo(...tip(0.522, -1.262), ...tip(0.462, -1.489));
  body.quadraticCurveTo(...tip(0.344, -1.904), ...tip(0.075, -1.876));
  body.quadraticCurveTo(...tip(-0.217, -1.705), ...tip(-0.24, -1.42));
  body.quadraticCurveTo(...tip(-0.293, -0.746), ...tip(-0.355, -0.319));
  body.bezierCurveTo(...tip(-0.37, -0.077), ...neck(0.386, 0.143), ...far);
  body.closePath();
  const heel = new Shape();
  heel.moveTo(...tip(0.28, -1.31));
  heel.quadraticCurveTo(...tip(0.41, -1.32), ...tip(0.46, -1.49));
  heel.quadraticCurveTo(...tip(0.2, -1.75), ...tip(-0.12, -1.56));
  heel.lineTo(...tip(-0.13, -1.38));
  heel.closePath();
  function footprint(geo) {
    const { position, normal } = geo.attributes;
    const top = [];
    for (let i = 0; i < position.count; i += 3) {
      if (normal.getZ(i) <= 0) continue;
      top.push([
        [i, i + 1, i + 2].map((j) => [position.getX(j), position.getY(j)]),
      ]);
    }
    return union(...top);
  }
  const seats = [];
  // DTK 27 resolves the outer ruby outlines but not their locking
  // faces. These two small facets are inferred. At either bank the
  // leading corner of a long tooth must stop on the flat before a
  // short tooth can catch the middle ruby. Keep a small drawing gap.
  function pallet(name, points, z = long + 0.009, height = 0.181) {
    const { geo, bevel } = slabGeometry(
      points.map(([x, y]) => tip(x, y)),
      height,
      0.005
    );
    contact(name, () => add(geo, "ruby", 0, 0, z + bevel));
    // Project the flat and its bevel together. A slot cut from just
    // the top facet would leave metal inside the thick locking wall.
    seats.push(footprint(geo));
  }
  pallet("entry", [
    [0.3886626, 1.0139407],
    [0.45814, 1.159],
    [-0.089, 1.205],
    [-0.105, 1.032],
    [0.390126, 0.9871389],
    [0.3998401, 1.0095545],
  ]);
  pallet("exit", [
    [0.39616, -1.033],
    [0.4770157, -1.1927045],
    [0.4872888, -1.1864884],
    [0.4991972, -1.2078194],
    [0.232, -1.576],
    [0.087, -1.48],
  ]);
  // Fit the visible middle ruby to DTK 27. Shift along its existing
  // working face, keeping its angle, length and backing on the fork.
  const impulseFace = (y) => [0.927 - 0.055 * y, y];
  pallet(
    "middle",
    [
      impulseFace(-0.224),
      impulseFace(-0.048),
      [0.4975, -0.091],
      [0.5195, -0.267],
    ],
    short - 0.004,
    0.092
  );

  // Cut matching channels in the web and the lower heel. The jewel
  // backs and the depth of the seats are functional estimates.
  function slotted(plate, z, height, finish) {
    const cuts = difference(plate, ...seats);
    if (cuts.length !== 1) throw Error("Detached fork seat");
    const points = (path) =>
      path.slice(0, -1).map(([x, y]) => new Vector2(x, y));
    const [rim, ...holes] = cuts[0];
    const face = new Shape(points(rim));
    face.holes.push(...holes.map((h) => new Path(points(h))));
    slab(face, z, height, finish, 0);
  }
  slotted(
    [heel.getPoints(8).map(({ x, y }) => [x, y])],
    long - 0.015,
    short - long + 0.015,
    "steel"
  );

  // DTK 27. Both edges sweep to the same side before the narrower
  // straight lands. Rejoin the existing bank line before either
  // tangency at u ≈ 1.338. The installed pins constrain the end.
  const tail = new Shape();
  const width = banking.halfWidth;
  tail.moveTo(...near);
  tail.bezierCurveTo(
    ...neck(0.575, -0.263),
    ...neck(0.628, -0.29),
    ...neck(0.688, -0.29)
  );
  tail.bezierCurveTo(
    ...neck(0.787, -0.29),
    ...neck(0.817, -0.207),
    ...neck(0.942, -0.185)
  );
  tail.bezierCurveTo(
    ...neck(1.065, -0.15),
    ...neck(1.115, -width),
    ...neck(1.205, -width)
  );
  tail.lineTo(...neck(1.344, -width));
  tail.bezierCurveTo(
    ...neck(1.409, -width),
    ...neck(1.409, width),
    ...neck(1.344, width)
  );
  tail.lineTo(...neck(1.25, width));
  tail.bezierCurveTo(
    ...neck(1.145, width),
    ...neck(1.115, 0.088),
    ...neck(0.982, 0.104)
  );
  tail.bezierCurveTo(...neck(0.79, 0.082), ...neck(0.612, 0.115), ...far);
  tail.closePath();
  // Same twenty flats as the staff. The visible rim at the pivot
  // is roughly 21 px across in DTK 27. The underside is inferred.
  const bore = Array.from({ length: 20 }, (_, i) => axis((i * tau) / 20)(0.16));
  slotted(
    [body.getPoints(12).map(({ x, y }) => [x, y]), bore],
    short,
    0.085,
    "silver"
  );
  contact("forkTail", () => slab(tail, short, 0.085, "silver", 0));
  ring(0, 0, short + 0.085, 0.194, 0.16, 0.038, "chrome", 0.006);
  disc(0, 0, -0.775, blindSeats.fork, 0.21, "polish");
  disc(0, 0, -0.565, 0.16, 1.942, "steel");
  disc(0, 0, 1.377, 0.076, 0.054, "polish", 0.002);

  // A guard projects beneath the impulse pin, through the crescent
  // in the safety roller. The slimmer bar retains the same outer
  // reach, including the semicircular end and its bevel.
  disc(...horn(1.56), long - 0.14, 0.053, 0.055, "steel", 0.004);
  contact("guard", () =>
    bar(...horn(1.56), ...horn(2.2658), long - 0.218, 0.16, 0.078, "gold")
  );
  part("roller", 0, p.balance, 0, "balance");
  const safety = new Shape();
  safety.absarc(0, 0, 0.485, 0.53, tau - 0.53);
  safety.bezierCurveTo(
    0.308,
    -0.204,
    0.308,
    0.204,
    0.485 * Math.cos(0.53),
    0.485 * Math.sin(0.53)
  );
  safety.holes.push(new Path().absarc(0, 0, 0.252, 0, tau, true));
  contact("safety", () =>
    slab(
      safety,
      long - 0.234,
      0.116,
      "brushed",
      0.006,
      0,
      0,
      bearingTo(p.balance, p.fork),
      40
    )
  );
  ring(0, 0, long - 0.121, 0.312, 0.24, 0.327, "steel");
  // Flats and two opposed scallops on the roller in the loose
  // balance photograph. The balance staff passes through its bore.
  const table = new Shape();
  table.moveTo(-0.69, -0.64);
  table.lineTo(0.04, -0.64);
  table.bezierCurveTo(0.2, -0.39, 0.37, -0.39, 0.54, -0.64);
  table.lineTo(0.69, -0.64);
  table.bezierCurveTo(1.058, -0.26, 1.058, 0.26, 0.69, 0.64);
  table.lineTo(-0.04, 0.64);
  table.bezierCurveTo(-0.2, 0.39, -0.37, 0.39, -0.54, 0.64);
  table.lineTo(-0.69, 0.64);
  table.bezierCurveTo(-1.058, 0.26, -1.058, -0.26, -0.69, -0.64);
  table.holes.push(new Path().absarc(0, 0, 0.252, 0, tau, true));
  slab(table, short + 0.096, 0.057, "gold", 0.007, 0, 0, direct, 24);
  ring(0, 0, short + 0.15, 0.311, 0.239, 0.043, "gold");
  disc(...pin(0.594), long - 0.091, 0.134, 0.349, "ruby");
  contact("pin", () => {
    // DTK 22 constrains the outside width only approximately. Keep
    // the radial end at 0.93 + 0.09086 so it clears the long star.
    const nose = new Shape();
    const bevel = 0.012;
    const halfWidth = 0.12508 - bevel;
    const reach = 0.09086 - bevel;
    nose.moveTo(0.594, -halfWidth);
    nose.lineTo(rollerPin, -halfWidth);
    nose.absellipse(rollerPin, 0, reach, halfWidth, -Math.PI / 2, Math.PI / 2);
    nose.lineTo(0.594, halfWidth);
    nose.absellipse(0.594, 0, reach, halfWidth, Math.PI / 2, 1.5 * Math.PI);
    slab(
      nose,
      long - 0.093,
      0.087,
      "ruby",
      bevel,
      0,
      0,
      bearingTo(p.balance, p.fork)
    );
  });
  contact("direct", () =>
    disc(...jewel(0.795), long + 0.004, 0.156, 0.251, "ruby")
  );
}
export function indexWheel() {
  // The small bridge jewel between the two chronograph arbors locates
  // this candidate intermediate wheel. The runner finger reaches its rim.
  part("transfer", 2, p.transfer);
  gear(
    minuteIndex.pinion,
    minuteIndex.leaves,
    2.28,
    0.18,
    "brass",
    0,
    transferPhase,
    // DTK 18 and 19 show the same warm face on both sides of the
    // former raised ring boundary. Fit the wheel directly to its staff.
    { windows: [recorderBore(0.25)] }
  );
  // A reduced pivot enters each of the two independent bridges.
  const pilot = transferSeat.shoulder - 0.015;
  disc(0, 0, 2.162, 0.25, transferSeat.shoulder - 2.162, "chrome");
  disc(0, 0, 2.068, 0.056, 0.112, "polish", 0.006);
  disc(0, 0, pilot, 0.056, transferSeat.top - pilot, "polish", 0.006);
  part("finger", 2, p.center, 0, "transfer");
  // The open collar permits the prescribed radial travel on reset.
  // Between the fork (2.257) and the runner backing (2.474), retain
  // the same 0.003 numerical guard at each face. The seat is inferred.
  const collar = new Shape();
  collar.absarc(0, 0, 0.61, 0, tau);
  collar.holes.push(new Path(runnerProfile(0.345, 0.2643)));
  slab(collar, 2.26, 0.211, "silver", 0, 0, 0, 0, 24);
  // Retain the capsule and bevel. One facet per degree at the nose
  // limits the normal error to half a degree before Float32 rounding.
  // The chord error stays below 1% of the 0.0003 pickup guard. Keep
  // the ordinary bar sampling at the buried end.
  const [x, y] = fingerTip;
  const radius = fingerRadius / 1.18;
  const reach = Math.hypot(x, y);
  const nose = new Shape();
  nose.moveTo(reach * 0.24, -radius);
  for (let degree = -90; degree <= 90; degree++) {
    const a = (degree * tau) / 360;
    nose.lineTo(reach + radius * Math.cos(a), radius * Math.sin(a));
  }
  nose.lineTo(reach * 0.24, radius);
  nose.absarc(reach * 0.24, 0, radius, tau / 4, (3 * tau) / 4);
  slab(nose, 2.29, 0.135, "chrome", radius * 0.18, 0, 0, Math.atan2(y, x));
}

// The loose lock and rocker in DTK 3 have through eyes. Keep the
// shoulders with their fixed heads and put their pilots in bored bosses.
// Sizes and thread runout are fitted to the model, not to a factory print.
const hourPivots = {
  lock: {
    xy: p.hourLock,
    seat: -2.689,
    outer: 0.34,
    bore: 0.22,
    shoulder: 0.59,
    start: -3.136,
    end: -2.21,
    turns: 5,
  },
  rocker: {
    xy: p.hourSwitch,
    seat: -2.52,
    outer: 0.39,
    bore: 0.23,
    shoulder: 0.487,
    start: -2.749,
    end: -2.16,
    turns: 4,
  },
  leaf: {
    xy: p.lockSpring,
    seat: -3.063,
    outer: 0.44,
    bore: 0.238,
    shoulder: 0.324,
    start: -3.199,
    end: -2.26,
    turns: 7,
  },
};

function hourShank({ seat, bore, shoulder, start, end, turns }) {
  ring(0, 0, start, shoulder, 0, seat - 0.005 - start, "steel", 0.009, 72);
  const root = bore - 0.067;
  disc(0, 0, seat - 0.025, root, end - seat + 0.025, "steel", 0.008);
  const pitch = (end - seat - 0.05) / (turns + 1);
  thread(0, 0, {
    turns,
    pitch,
    start: seat + 0.025 + pitch / 2,
    root: root - 0.009,
    crest: bore - 0.014,
  });
}

function roundOpening([x, y], radius) {
  const hole = new Path();
  for (let i = 0; i < 72; i++) {
    const t = (tau * i) / 72;
    const u = x + radius * Math.cos(t),
      v = y + radius * Math.sin(t);
    if (i) hole.lineTo(u, v);
    else hole.moveTo(u, v);
  }
  hole.closePath();
  return hole;
}

function eye(blank, center, radius) {
  blank.holes.push(roundOpening(center, radius));
}

const shelfPin = [p.hourLock[0] + lockPort[0], p.hourLock[1] + lockPort[1]];

export function dialWorks() {
  // Dial-side teeth face -Z. A compound wheel gives 3:1 then 4:1.
  const [a, b] = motionWorks;
  part("cannon", -2.19, p.center, 0, "motion");
  // Keep the inner friction land on the centre arbor.
  // DTK 5 shows axial tooth walls at the broad end. Keep the full
  // overlap with the minute wheel and sink the remainder into the
  // shallow centre recess. The bearing and upper deck stay closed.
  gear(a.pinion, a.leaves, -2.29, 0.406, "steel", 0, pinionPhase(a), {
    // The mouth visible in DTK 5 is wider than the friction bore.
    // End the counterbore at the existing inner sleeve.
    windows: [roundOpening([0, 0], 0.476)],
  });
  // Place the three DTK 5 shoulders at 11.84%, 50.60% and 76.54%
  // from the socket end to the tooth face. Retain the overlap of each
  // annulus at the joints and the original end of the running bore.
  const { forward, waist, rear } = cannonProfile;
  const lip = -4.28 - centerHandRise;
  const [first, second, third] = [0.1184, 0.506, 0.7654].map(
    (fraction) => lip + (-2.29 - lip) * fraction
  );
  const tube = first + 0.024;
  ring(0, 0, tube, waist, 0.384, -2.14 - tube, "chrome", 0.008, 96);
  ring(0, 0, first, forward, 0.452, second - first, "steel", 0.012, 96);
  ring(0, 0, third, rear, 0.46, -2.284 - third, "steel", 0.012, 96);
  ring(0, 0, lip, 0.535, 0.348, tube + 0.009 - lip, "polish", 0.01, 96);
  part("motion", -2.2, p.motion);
  // DTK 43 shows daylight through the pinion (about 14 px radius
  // against 122 px to the wheel tips). The sleeve section is inferred.
  const bearing = { bore: 0.33 };
  gear(a.wheel, a.teeth, -2.29, 0.107, "brass", 0, 0, bearing);
  gear(b.pinion, b.leaves, -2.51, 0.16, "steel", 0, pinionPhase(b), bearing);
  ring(0, 0, -2.495, 0.445, bearing.bore, 0.355, "silver", 0, 96);
  part("hourWheel", -2.27, p.center, 0, "motion");
  // The dial-side pair in the teardown has full webs and a stepped boss.
  // The hour pipe turns outside the two raised bands of the cannon.
  // Its polished lip is wider than the barrel of the pipe.
  // Keep a common passage through all the plates of the wheel. The
  // 16-sided gear opening needs another 0.013 for chord error in
  // addition to the existing ~0.009 running clearance.
  const boreRadius = rear + 0.022;
  gear(b.wheel, b.teeth, -2.51, 0.16, "gold", 0, 0, { bore: boreRadius });
  // DTK 2 and 5 show a broad table stepping down to a narrow
  // shelf. Continue the face to the pipe without an annular trench.
  // The two radii follow the loose wheel. Step depths are estimated.
  ring(0, 0, -2.59, 2.32, boreRadius, 0.085, "brass", 0.003, 96);
  ring(0, 0, -2.79, 2.13, 1.02, 0.215, "polish", 0.018, 96);
  ring(0, 0, -2.837, 1.205, 1.02, 0.061, "gold", 0.012, 96);
  ring(0, 0, -3.05, 1.11, boreRadius, 0.532, "brass", 0.045, 96);
  ring(0, 0, -3.054, 1.065, boreRadius, 0.054, "gold", 0.02, 96);
  ring(
    0,
    0,
    -3.905 - centerHandRise,
    0.978,
    boreRadius,
    0.867 + centerHandRise,
    "brass",
    0.016,
    96
  );
  ring(0, 0, -3.938 - centerHandRise, 1.097, 0.72, 0.101, "gold", 0.012, 96);
  // A separate slipping drive lets the hour recorder stop while the
  // going barrel continues. The pitch follows the two fixed pivots.
  part("hourClutch", -2.39, p.barrel, 0, "hourRecorder");
  const bore = recorderMarks.pinionBore;
  gear(recorder.wheel, recorder.teeth, -2.75, 0.15, "brass", 0, 0, { bore });
  // Hollow on the bench at 2:37. The flange traps the pinion
  // between the bored cover and both tongue ends on the leaf.
  ring(0, 0, -2.777, 0.702, bore, 0.05, "gold", 0.008, 64);
  ring(0, 0, -2.616, 0.595, bore, 1.084, "brass", 0.008, 96);
  ring(0, 0, -1.594, recorderMarks.flange, bore, 0.195, "brass", 0.014, 96);
  ring(
    0,
    0,
    -1.597,
    recorderMarks.flange - 0.016,
    1.071,
    0.023,
    "polish",
    0.005
  );
  part("hourRecorder", -2.39, p.hourRecorder, 0, "hourRecorder");
  // 4:31 and 4:41 show a fine steel rim, a witness hole and a rivet.
  const port = new Path();
  port.absarc(...recorderMarks.port, 0.326, 0, tau, true);
  gear(
    recorder.pinion,
    recorder.leaves,
    -2.75,
    0.107,
    "steel",
    0,
    pinionPhase(recorder),
    { windows: [port] }
  );
  disc(...recorderMarks.rivet, -2.802, 0.31, 0.054, "chrome");
  disc(...recorderMarks.rivet, -2.813, 0.165, 0.031, "steel");
  disc(0, 0, -2.84, 0.24, 0.7, "steel");
  ring(0, 0, -2.81, 0.4, 0.24, 0.075, "chrome");
  slab(heartOutline, -2.98, 0.14, "brushed", 0, 0, 0, hourSeatAngle);
  disc(0, 0, -3.05, 0.2, 0.9, "silver");
  disc(0, 0, -3.761, registerPostRadius, 0.761, "polish");

  // The lock crosses above the hammer. Only the concave shoe drops
  // to the level of the steel teeth. The opposite end bears on a leaf.
  part("hourLock", -2.39, p.hourLock, 0, "hourRecorder");
  const [cx, cy] = [
    p.hourRecorder[0] - p.hourLock[0],
    p.hourRecorder[1] - p.hourLock[1],
  ];
  const rim = shoeRadius;
  const arm = outline(lockProfile);
  const portLock = new Path();
  portLock.absarc(...lockPort, 0.43, 0, tau, true);
  arm.holes.push(portLock);
  eye(arm, [0, 0], 0.625);
  slab(arm, -3.108, 0.101, "steel", 0.019);
  ring(...returnPin, -3.204, returnPinRadius, 0, 0.125, "polish", 0.01, 96);
  const shoe = new Shape();
  shoe.absarc(cx, cy, rim, shoeArc.start, shoeArc.end, false);
  shoe.absarc(cx, cy, rim + shoeArc.width, shoeArc.end, shoeArc.start, true);
  shoe.closePath();
  slab(shoe, -3.074, 0.42, "brushed", 0);
  const { pin, radius, ramp } = lockLink;
  slab(lockRamp, -3.108, 0.101, "steel", 0, 0, 0, ramp);
  fixedHead(() => {
    hourShank(hourPivots.lock);
    fitting(
      0,
      0,
      -3.182,
      0.793,
      0.075,
      "Hour lock pivot",
      "The lock turns about this screw. The post in the smaller opening stays still as the tail pin moves against the curved return spring. The exact contact is estimated."
    );
    recessedHead(0, 0, -3.172, 0.793, 0.056, "silver", {
      axis: [0.49, -0.48],
      width: 0.112,
      depth: 0.024,
    });
  });
  // The lock carries the bearing face. The screw at the tip of
  // the rocker comes away with the rocker in the loose 3861 parts.
  slab(
    [
      switchLand(-0.46, -0.44),
      switchLand(0, -0.44),
      switchLand(0, 0.68),
      switchLand(-0.44, 0.58),
    ],
    -3.047,
    0.29,
    "steel",
    0
  );

  part("hourSwitch", -2.39, p.hourSwitch, 0, "hourRecorder");
  const [u, v] = switchHead;
  // Trace the long outside flank and both waists in the pivot-to-head
  // frame of DTK 3. The working flat at the tip is constrained separately
  // by the pin travelling through the measured rear port.
  const point = (along, across) => [
    u * along - v * across,
    v * along + u * across,
  ];
  const c = Math.cos(inputAngle),
    s = Math.sin(inputAngle);
  const contactAt = (along) => [
    c * along - s * switchEdge,
    s * along + c * switchEdge,
  ];
  const studStation = switchRest[0] * c + switchRest[1] * s;
  const input = new Shape();
  input.moveTo(...point(-0.112, 0.15));
  input.bezierCurveTo(
    ...point(-0.254, -0.012),
    ...point(-0.462, 0.02),
    ...point(-0.631, -0.052)
  );
  // A short flat on the flank, followed by the rounded end. Keep the
  // working interval inside the flat throughout the yoke stroke.
  input.quadraticCurveTo(
    ...point(-0.72, -0.088),
    ...contactAt(studStation - 0.064)
  );
  input.lineTo(...contactAt(studStation + 0.024));
  input.bezierCurveTo(
    ...point(-0.867, -0.132),
    ...point(-0.839, -0.249),
    ...point(-0.759, -0.249)
  );
  input.quadraticCurveTo(...point(-0.283, -0.249), ...point(0.035, -0.233));
  input.lineTo(...point(0.04, -0.08));
  input.closePath();

  const output = new Shape();
  output.moveTo(...point(-0.03, -0.228));
  output.bezierCurveTo(
    ...point(0.317, -0.231),
    ...point(0.38, -0.202),
    ...point(0.793, -0.067)
  );
  output.quadraticCurveTo(...point(0.856, -0.046), ...point(0.914, -0.098));
  output.lineTo(...point(1.098, 0.028));
  output.quadraticCurveTo(...point(1.148, 0.211), ...point(1.04, 0.202));
  output.bezierCurveTo(
    ...point(0.92, 0.179),
    ...point(0.49, -0.006),
    ...point(0.313, 0.035)
  );
  output.quadraticCurveTo(...point(0.238, 0.046), ...point(0.138, 0.147));
  output.lineTo(...point(-0.03, 0.124));
  output.closePath();
  // Union the two limbs before piercing. An annular trim alone would
  // leave both blade roots crossing the center of the photographed eye.
  const path = (shape, steps = 8) => [
    shape.getPoints(steps).map(({ x, y }) => [x, y]),
  ];
  const hub = new Shape();
  hub.absarc(0, 0, 1.225, 0, tau);
  const [[rockerRim]] = union(path(input, 16), path(output, 16), path(hub, 36));
  const rocker = outline(rockerRim.slice(0, -1));
  eye(rocker, [0, 0], 0.509);
  slab(rocker, -2.68, 0.131, "brushed", 0);
  fitting(
    u,
    v,
    -2.921,
    switchRadius,
    0.318,
    "Hour switch end screw",
    "This screw travels with the short switch. Its rounded side lifts the lock to start the hour counter. The hammer pin can lift the same lock during reset. The contact face is reconstructed."
  );
  recessedHead(u, v, -2.891, switchRadius, 0.343, "silver", {
    axis: [0.155, 0.604],
    width: 0.087,
    depth: 0.082,
    // Keep chord loss below 0.00041 mm at the lock contact.
    segments: 96,
    edge: 0.015,
  });
  // The loose switch has a raised annular land around the pivot.
  ring(0, 0, -2.726, 1.12, 0.502, 0.165, "brushed", 0.008, 72);
  fixedHead(() => {
    hourShank(hourPivots.rocker);
    fitting(
      0,
      0,
      -2.822,
      switchPivotRadius,
      0.1,
      "Hour switch pivot",
      "The switch turns on this stationary screw between the rear yoke pin and the screw at its tip. The two ends move in opposite directions. The hidden pin contact is estimated."
    );
    recessedHead(0, 0, -2.81, switchPivotRadius, 0.076, "polish", {
      axis: [0.029, 0.853],
      width: 0.11,
      depth: 0.055,
    });
  });

  // Two locating studs and a pierced heel on the loose 3861 leaf.
  // Keep them fixed as the span follows the lock pin.
  part("lockSpring", -2.39, p.lockSpring, 0, "hourRecorder");
  const [tx, ty] = lockHook;
  // Keep one thickness of stock around the screw. Both locating marks
  // are in the stationary heel. The free span starts beyond the studs.
  // The heel overlaps the clamped first chord of the flexing span.
  const spring = path(outline(returnLeaf), lockLeafSteps);
  const [[free]] = intersection(spring, [
    [
      [-15, -15],
      [2, -15],
      [2, -2.22],
      [-15, -2.22],
    ],
  ]);
  slab(free.slice(0, -1), -3.191, 0.057, "steel", 0.005);
  ring(tx, ty, -3.194, hookRadius, 0, 0.063, "silver", 0.003, 64);
  fixedHead(() => {
    const [[root]] = intersection(union(spring, [lockHeel]), [
      [
        [-2, -2.36],
        [2, -2.36],
        [2, 3],
        [-2, 3],
      ],
    ]);
    const heel = outline(root.slice(0, -1));
    eye(heel, [0, 0], 0.35);
    slab(heel, -3.191, 0.11, "brushed", 0.009);
    hourShank(hourPivots.leaf);
    fitting(
      0,
      0,
      -3.24,
      0.613,
      0.131,
      "Hour lock spring screw",
      "This screw and two studs locate the curved leaf. Its hooked end returns the lock toward the hour recorder wheel. The spring travel is reconstructed."
    );
    recessedHead(0, 0, -3.229, 0.613, 0.038, "chrome", {
      axis: [0.46, 0.29],
      width: 0.102,
      depth: 0.024,
    });
    for (const point of lockStuds)
      disc(...point, -3.206, 0.176, 0.107, "silver");
  });
  // Hooked tail and swept neck of the hammer at 4:31–4:41. The
  // working flat and its matching heart rotate by the same angle.
  const hammer = part("hourHammer", -2.46, p.hourHammer, 0, "hourRecorder");
  hammer.userData.section = "hourReset";
  const x = p.hourRecorder[0] - p.hourHammer[0],
    y = p.hourRecorder[1] - p.hourHammer[1];
  const z = -2.973;
  const neck = new Shape();
  // Loose 3861 hammer registered on its hub and the lock post. The
  // shoulder curls back into a narrow tab above the post. Keep the
  // concealed joint just behind the polished working plane.
  const { length, heelRadius, gap } = hourLink;
  const web = (v) => [
    x - (seat + 0.18) * Math.cos(hourSeatAngle) - v * Math.sin(hourSeatAngle),
    y - (seat + 0.18) * Math.sin(hourSeatAngle) + v * Math.cos(hourSeatAngle),
  ];
  neck.moveTo(-0.89, -0.49);
  neck.bezierCurveTo(-0.52, -1.31, 0.22, -1.31, 1.16, -0.89);
  neck.bezierCurveTo(2.74, -0.32, 3.77, 0.93, 4.52, 1.06);
  neck.bezierCurveTo(5.94, 1.45, 6.09, 0.14, ...web(-1.17));
  neck.lineTo(...web(1.09));
  neck.bezierCurveTo(7.81, 0.75, 6.57, 1.25, 6.39, 2.03);
  neck.quadraticCurveTo(6.31, 2.22, 7.19, 2.67);
  neck.quadraticCurveTo(7.44, 2.8, 7.14, 3.16);
  neck.quadraticCurveTo(7.07, 3.27, 6.11, 2.86);
  neck.bezierCurveTo(5.49, 2.97, 5.34, 2.71, 4.44, 2.31);
  neck.bezierCurveTo(3.23, 1.73, 2.14, 1.19, 1.63, 1.15);
  neck.bezierCurveTo(0.85, 1.09, 0.46, 1.85, 1.06, 2.54);
  neck.bezierCurveTo(1.42, 2.95, 1.13, 3.24, 0.71, 3.08);
  neck.quadraticCurveTo(0.15, 2.97, -0.12, 2.62);
  const start = 2.53;
  neck.quadraticCurveTo(
    -0.25,
    2.49,
    heelRadius * Math.cos(start),
    length + heelRadius * Math.sin(start)
  );
  neck.absarc(0, length, heelRadius, start, 1.5 * Math.PI, false);
  neck.bezierCurveTo(0.04, 1.37, -0.18, 1.05, -0.55, 0.79);
  neck.quadraticCurveTo(-1.18, 0.37, -0.89, -0.49);
  neck.closePath();
  slab(neck, z + 0.004, 0.112, "steel", 0, 0, 0, 0, 25);
  slab(
    [
      [-seat - 0.44, hourFlat.start],
      [-seat, hourFlat.start],
      [-seat, hourFlat.end],
      [-seat - 0.48, 1.32],
    ],
    z,
    0.12,
    "polish",
    0,
    x,
    y,
    hourSeatAngle
  );
  disc(...pin, -3.117, radius, 0.223, "gold", 0.008);
  disc(0, 0, z - 0.045, 0.67, 0.22, "steel");
  // The same post is visible in the fitted bridge and on the loose
  // hammer. Its lower end and the bearing depths remain estimates.
  disc(0, 0, -3.183, 0.563, 0.205, "chrome", 0.012);
  disc(0, 0, -2.86, 0.28, 0.7, "steel", 0.008);
  const origin = hourSlideOrigin;
  const slide = part("hourSlide", -2.5, origin, 0, "hourRecorder");
  slide.userData.section = "hourReset";
  const [dx, dy] = pusherDirection(-1);
  const full = hourSlidePosition(1);
  const rx = p.hourHammer[0] - full[0],
    ry = p.hourHammer[1] + length - full[1];
  const end = rx * dx + ry * dy + heelRadius + gap;
  const offset = ry * dx - rx * dy;
  // One continuous strap with a rolled outer end. The outer end
  // meets the stem after take-up. The end flat stays against the heel.
  const strap = new Shape();
  // The exposed strap runs beside the centre line of the pusher.
  // A short turned foot reaches the heel below it. Do not extend
  // the working face through the heel to match the upper silhouette.
  strap.moveTo(0, -0.47);
  strap.lineTo(0, 0.214);
  strap.quadraticCurveTo(-0.48, -0.096, -1.11, offset + 0.31);
  strap.lineTo(end, offset + 0.29);
  strap.lineTo(end, offset - 0.76);
  strap.lineTo(-1.05, offset - 0.77);
  strap.bezierCurveTo(-0.49, offset - 0.82, -0.09, -1.11, 0, -0.47);
  strap.closePath();
  const slope = Math.atan2(dy, dx);
  slab(strap, -3.057, 0.142, "brushed", 0, 0, 0, slope);
  // Above the driver the loose part has one straight shank that rolls
  // toward the pusher. Form the return in depth. The camera measures
  // the broad face, not the curvature on the underside.
  const bend = new Shape();
  bend.moveTo(-5.02, -3.089);
  bend.lineTo(-2.36, -3.089);
  bend.bezierCurveTo(-1.21, -3.089, -0.33, -3.007, -0.152, -2.658);
  bend.lineTo(-0.326, -2.661);
  bend.bezierCurveTo(-0.579, -2.962, -1.24, -3.034, -2.36, -3.034);
  bend.lineTo(-5.02, -3.034);
  bend.closePath();
  const { foldWidth, foldCenter } = hourLink;
  const { geo, bevel } = slabGeometry(bend, foldWidth, 0.008, 20);
  geo.rotateX(Math.PI / 2);
  geo.translate(0, foldCenter + foldWidth / 2 - bevel, 0);
  add(geo, "steel", 0, 0, 0, slope);
  // The dark return seen outside the guide at 4:31 bends up to
  // the pusher stem. Its hidden depth is a clearance estimate.
  slab(
    [
      [0, -0.47],
      [0, 0.214],
      [-0.22, 0.198],
      [-0.42, 0.105],
      [-0.49, -0.781],
      [-0.2, -0.52],
    ],
    -3.09,
    0.47,
    "steel",
    0,
    0,
    0,
    slope
  );
  slab(
    [
      [-0.51, -0.59],
      [-0.43, 0.085],
      [-0.77, -0.15],
      [-0.87, -0.99],
    ],
    -3.092,
    0.168,
    "steel",
    0.01,
    0,
    0,
    slope
  );
  dialBridges();
  part("dialPlate", -2, p.center, 0, "plate");
  // The large screw beside the spacer leaves a separate open seat in
  // DTK 2. Keep this blind on the dial side of the mainplate.
  bed(13.21, -2.09, 0.038, "silver", 0, [
    ...dialBores,
    returnPostBore,
    [...bladeSeat.feet[0], bladeSeat.bore],
    ...reverseSeats.map(([xy, r]) => [...xy, r + 0.01]),
  ]);
  ring(
    ...bladeSeat.feet[0],
    -3.005,
    0.611,
    bladeSeat.bore,
    0.931,
    "steel",
    0.006,
    72
  );
  // The post remains in the circular seat after the minute wheel
  // comes away (DTK 42–45). Projection and running fit are estimates.
  disc(...p.motion, -2.581, 0.312, 0.51, "polish", 0.008);
  // Fixed idler stud with a shoulder under the wheel and a polished
  // end visible through the setting spring.
  disc(...keyless.settingIdlerAxis, -3.102, 0.496, 1.023, "polish", 0.014);
  disc(...keyless.settingIdlerAxis, -2.146, 0.575, 0.074, "steel", 0.008);
  // The plate wall next to the spring in DTK 42 remains visible
  // after removal in 45. Fit just the exposed edge of the relief.
  // The depth and the contact against this wall are inferred.
  slab(
    [
      [-7.555, 2.59],
      [-7.555, 4.91],
      [-7.217, 4.58],
      [-7.217, 3.18],
      [-7.42, 2.59],
    ],
    -2.807,
    0.737,
    "silver",
    0.008
  );
  // The underside of each recessed seat lifts with the plate. Leave
  // a running fit between its screw and the bored receiver for removal.
  for (const { feet, seat, bore } of dialSeats) {
    for (const xy of feet) {
      const low = seat + 0.075;
      ring(...xy, low, bore + 0.112, bore, -2.07 - low, "steel", 0.009, 64);
    }
  }
  ring(...p.hourHammer, -2.793, 0.563, hourBearing, 0.712, "steel", 0.008, 80);
  for (const { xy, seat, outer, bore } of Object.values(hourPivots))
    ring(...xy, seat, outer, bore, -2.071 - seat, "brushed", 0.009, 72);
  // The post is still visible after the hour bridge lifts in DTK 39,
  // 42 and 45. It passes through the small opening in the loose shelf
  // (DTK 38) and the separate relief in the lock, away from its pivot.
  ring(...shelfPin, -3.103, 0.257, 0, 1.032, "dark", 0.009, 72);
  // The setting lever's dial-side pin turns in the open fork. The
  // plate-side pin previously ended in the rectangular relief. Keep
  // stock around that shaft, tied to the dial plate. Use the existing shoulder
  // footprint and the adjacent yoke post's radial play. The land and
  // depth are inferred. The separate release insert remains unlinked.
  ring(...settingPivot, -2.788, 0.435, 0.188, 0.717, "steel", 0.009, 72);
  // The yoke and forked cover lift from a post that remains in DTK 45.
  ring(...yokePivot, -3.171, 0.219, 0, 1.1, "polish", 0.009, 72);
  // DTK 39 and 42 show the folded slide over a radial seat in the rim.
  // The middle 1.12 is common to the fitted openings. Only relieve the
  // raised lip. The depth and the floor under the seat are unresolved.
  const seatAt = (r, b) => [r * dx - b * dy, r * dy + b * dx];
  bed(13.28, -2.23, 0.177, "silver", 12.52, dialBores, [
    [
      [
        seatAt(12.32, -0.64),
        seatAt(13.6, -0.64),
        seatAt(13.6, 0.48),
        seatAt(12.32, 0.48),
      ],
    ],
  ]);
  for (const [x, y, r] of plateHoles) {
    // Trim the raised lip beside the hour bridge at the actual opening.
    const adjacent = dialBores.filter(
      ([u, v, b]) => Math.hypot(u - x, v - y) < r + 0.098 + b
    );
    if (!adjacent.length) {
      ring(x, y, -2.16, r + 0.098, r + 0.013, 0.08, "steel", 0.012);
      continue;
    }
    const circle = (u, v, radius) => [
      Array.from({ length: 72 }, (_, i) => [
        u + radius * Math.cos((i * tau) / 72),
        v + radius * Math.sin((i * tau) / 72),
      ]),
    ];
    for (const [rim] of difference(
      circle(x, y, r + 0.098),
      circle(x, y, r + 0.013),
      ...adjacent.map(([u, v, b]) => circle(u, v, b))
    ))
      slab(rim.slice(0, -1), -2.16, 0.08, "steel", 0.005);
  }
  // In DTK 45 the two larger faces measure about 14 px radius and
  // the other three about 10 px. These are the backs of the settings.
  for (const [xy, r] of reverseSeats) {
    const bore = xy === p.fourth ? 0.17 : 0.125;
    ring(...xy, -2.117, r + 0.15, r - 0.006, 0.045, "steel", 0.006, 72);
    ring(...xy, -2.139, r, bore, 0.267, "ruby", 0.015, 72);
    // DTK 45 shows the reverse faces of the settings. Only the
    // fourth staff continues through to a hand. Leave the other
    // centres recessed, without separate imitation pivot ends.
  }
  // An annular land follows the dial opening over the loose pinion.
  ring(...recorderMarks.aperture, -2.122, 3.244, 3.17, 0.043, "brushed");
  // A blind bearing at the edge of the recess carries the short staff.
  ring(...p.hourRecorder, -2.388, 0.376, 0.258, 0.313, "brass", 0.009);
}

// Traced from the 0:05, 0:25 and 4:31 dial views. These plates are
// individually removable so they never hide the working parts in a lesson.
// DTK 1, 38 and 41 show the three screw families in profile. Keep the
// head and shaft dimensions common within a set. The depth of the seats,
// pilot diameters and thread runout are reconstruction choices.
const spacerSeats = {
  feet: [
    // DTK 0, 1 and 45. Keep the whole pilot wall in the plate,
    // clear of the long through-window beside the fork.
    [6.91, 7.88],
    [6.07, -4.2],
    [-2.16, 8.7],
  ],
  head: 0.658,
  seat: -2.816,
  bore: 0.394,
  turns: 6,
  end: -1.186,
};
const hourSeats = {
  feet: [
    [1.91, -12.12],
    [-10.46, -6.75],
  ],
  head: 0.643,
  seat: -2.817,
  bore: 0.389,
  turns: 6,
  end: -1.186,
};
const settingSeats = {
  feet: [
    [-6.5, 4.48],
    [-9.85, -2.32],
  ],
  head: 0.603,
  seat: -2.941,
  bore: 0.328,
  turns: 7,
  end: -1.368,
};
const bladeSeat = {
  feet: [[-5.52, 6.855]],
  head: 0.892,
  seat: -3.063,
  bore: 0.369,
  // DTK 1 shows a short broad section and a narrower projecting end.
  // The thread count, pilot depth and fit inside the plate are inferred.
  turns: 3,
  end: -2.293,
  pilot: { radius: 0.218, end: -1.879 },
};
export const bladePilotBore = [...bladeSeat.feet[0], 0.247];
const dialSeats = [spacerSeats, hourSeats, settingSeats];
export const dialBores = dialSeats.flatMap(({ feet, bore }) =>
  feet.map((xy) => [...xy, bore])
);
// Form the two notches around the path of the setting lever stud in
// the spring's frame. Offset the curve along its normal by the pin
// radius and a small running allowance. The stroke and lift are inferred.
function settingFinger() {
  const [rx, ry] = settingJumper.root;
  const radius = settingJumper.radius + settingJumper.gap;
  const centers = Array.from({ length: 65 }, (_, i) =>
    settingJumperCenter(i / 64)
  );
  const lip = new Shape();
  // Keep the traced edges. Pair material stations across the neck so
  // the two sides can flex together between the clamp and the lip.
  const { start, finish, clamp, end, station } = settingBeam;
  function edge(a, b) {
    const lo = station(...a),
      hi = station(...b);
    const row = [new Vector2(a[0] - rx, a[1] - ry)];
    const steps = 12;
    for (let i = 0; i <= steps; i++) {
      const t = (clamp + ((end - clamp) * i) / steps - lo) / (hi - lo);
      row.push(
        new Vector2(
          a[0] - rx + t * (b[0] - a[0]),
          a[1] - ry + t * (b[1] - a[1])
        )
      );
    }
    return row;
  }
  const lower = edge(start, finish);
  // Two installed views constrain the direction. DTK constrains a
  // representative width of 0.313. Taper and thickness remain inferred.
  const upper = edge([-7.19294, 2.38747], [-10.43414, 3.81092]);
  lip.moveTo(finish[0] - rx, finish[1] - ry);
  lip.bezierCurveTo(
    -10.7712 - rx,
    3.6066 - ry,
    -11.0437 - rx,
    3.3622 - ry,
    -11.0898 - rx,
    3.6029 - ry
  );
  lip.quadraticCurveTo(-11.1413 - rx, 3.7031 - ry, -11.176 - rx, 3.803 - ry);
  for (let i = 64; i >= 0; i--) {
    const [x, y] = centers[i],
      [a, b] = centers[Math.max(i - 1, 0)],
      [c, d] = centers[Math.min(i + 1, 64)];
    const angle = Math.atan2(d - b, c - a) + Math.PI / 2;
    if (i === 64) lip.absarc(x, y, radius, -0.542, angle);
    else if (i === 0) lip.absarc(x, y, radius, angle, Math.PI + 0.41);
    else lip.lineTo(x + radius * Math.cos(angle), y + radius * Math.sin(angle));
  }
  lip.bezierCurveTo(
    -12.592 - rx,
    3.915 - ry,
    -12.832 - rx,
    4.487 - ry,
    -12.147 - rx,
    4.731 - ry
  );
  lip.bezierCurveTo(
    -11.4181 - rx,
    5.1476 - ry,
    -10.6668 - rx,
    4.5179 - ry,
    ...upper.at(-1).toArray()
  );

  // Ear clipping across the whole blank could span the neck with a
  // long triangle or invert a collinear sliver under load. Triangulate
  // the formed tip separately and connect each pair of stations.
  const vertices = [];
  const h = 0.051;
  function face(a, b, c, za, zb, zc) {
    vertices.push(a.x, a.y, za, b.x, b.y, zb, c.x, c.y, zc);
  }
  function caps(a, b, c) {
    face(a, b, c, h, h, h);
    face(c, b, a, 0, 0, 0);
  }
  const tip = lip.getPoints(16);
  for (const [a, b, c] of ShapeUtils.triangulateShape(tip, []))
    caps(tip[a], tip[b], tip[c]);
  for (let i = 1; i < lower.length; i++) {
    caps(lower[i - 1], upper[i - 1], upper[i]);
    caps(lower[i - 1], upper[i], lower[i]);
  }
  const rim = [...lower.slice(0, -1), ...tip, ...upper.slice(0, -1).reverse()];
  for (let i = 0; i < rim.length; i++) {
    const a = rim[i],
      b = rim[(i + 1) % rim.length];
    face(a, a, b, 0, h, h);
    face(b, b, a, h, 0, 0);
  }
  const geo = new BufferGeometry();
  geo.setAttribute("position", new Float32BufferAttribute(vertices, 3));
  geo.computeVertexNormals();
  add(geo, "brushed", 0, 0, -3.16);
}

function dialBridges() {
  const bore = (shape, [x, y], r) => {
    const path = new Path();
    path.absarc(x, y, r, 0, tau, true);
    shape.holes.push(path);
  };
  const sockets = (plate, { feet, head, seat, bore: pilot }) => {
    for (const xy of feet) {
      bore(plate, xy, head + 0.027);
      ring(
        ...xy,
        -3.151,
        head + 0.069,
        head + 0.023,
        seat + 3.181,
        "silver",
        0.006,
        72
      );
      ring(...xy, seat, head + 0.067, pilot, 0.069, "steel", 0.005, 72);
    }
  };
  const fastener = (
    { feet, head: r, seat, bore, turns, end, pilot },
    index,
    a,
    title,
    role
  ) => {
    const [x, y] = feet[index];
    const face = -3.221;
    fitting(x, y, face, r + 0.082, seat - face, title, role);
    const pitch = (end - seat - 0.157) / (turns + 1),
      root = bore - 0.092;
    disc(x, y, seat - 0.04, root, end - seat + 0.04, "steel", 0.013);
    thread(x, y, {
      turns,
      pitch,
      root: root - 0.011,
      crest: bore - 0.022,
      start: seat + 0.096 + pitch / 2,
    });
    if (pilot) {
      const start = end - 0.024;
      disc(x, y, start, pilot.radius, pilot.end - start, "steel", 0.012);
    }
    disc(x, y, face + 0.093, r, seat - face - 0.093, "steel", 0.019);
    disc(x, y, face + 0.082, r * 0.972, 0.013, "dark", 0.003);
    const flat = new Shape();
    const radius = r * 0.947,
      cut = Math.asin(0.055 / radius);
    flat.absarc(0, 0, radius, cut, Math.PI - cut, false);
    flat.closePath();
    for (const side of [0, Math.PI])
      slab(flat, face, 0.084, "polish", 0.012, x, y, a + side, 18);
  };
  part("hourBridge", -2.59, p.center, 0, "plate");
  const hours = new Shape();
  // Register the front of the plate to the centre pipe and hour
  // recorder. The thin wing follows the slide, leaving the setting
  // bridge foot independent. Depths are reconstructed.
  hours.moveTo(2.96, -12.8);
  // The diagonal shoulder separates the raised foot from a lower seat.
  // DTK images 36 and 38 show the recess after removal of the lock.
  hours.quadraticCurveTo(3.39, -12.52, 3.11, -11.396);
  hours.lineTo(2.264, -7.328);
  hours.bezierCurveTo(2.12, -6.82, 1.49, -7.68, 0.83, -6.15);
  hours.quadraticCurveTo(0.39, -5.43, -1.62, -5.81);
  hours.bezierCurveTo(-3.5, -4.92, -3.76, -2.87, -4.79, -2.82);
  // Front lip of the hour bridge. The loose cover (DTK 38) and its
  // underside at 204 s both show the shallow saddle above the heel.
  hours.bezierCurveTo(-6.15, -2.84, -7.66, -3.46, -8.62, -3.73);
  hours.quadraticCurveTo(-9.66, -4.04, -10.58, -3.18);
  // The lobe above the folded slide rounds back into the rim in
  // DTK 37 and 38. Join the arc tangentially, past the wing screw.
  hours.bezierCurveTo(-10.99, -2.8, -11.47, -2.49, -12.03, -2.49);
  hours.bezierCurveTo(-12.73, -2.49, -13.2, -2.95, -13.2, -3.63);
  const wingAngle = -Math.PI + 0.486;
  const u = Math.cos(wingAngle);
  const v = Math.sin(wingAngle);
  hours.bezierCurveTo(
    -13.2,
    -4.51,
    13.36 * u + 0.74 * v,
    13.36 * v - 0.74 * u,
    13.36 * u,
    13.36 * v
  );
  hours.absarc(0, 0, 13.36, wingAngle, Math.atan2(-12.8, 2.96), false);
  hours.closePath();
  const shelf = new Shape();
  shelf.moveTo(3.08, -11.396);
  shelf.bezierCurveTo(3.32, -10.85, 3.91, -10.72, 4.31, -11.03);
  shelf.bezierCurveTo(4.93, -11.55, 5.23, -11.65, 5.65, -11.32);
  shelf.lineTo(6.72, -10.56);
  shelf.bezierCurveTo(7.56, -9.54, 6.38, -9.18, 6.32, -8.42);
  shelf.quadraticCurveTo(6.19, -7.61, 5.764, -7.497);
  shelf.quadraticCurveTo(3.942, -7.33, 2.229, -7.328);
  shelf.closePath();
  bore(shelf, p.hourLock, 0.64);
  eye(shelf, shelfPin, 0.302);
  slab(shelf, -2.994, 0.028, "brushed", 0.005);
  slab(
    [
      [3.105, -11.388],
      [2.267, -7.335],
      [2.174, -7.364],
      [3.014, -11.41],
    ],
    -3.139,
    0.161,
    "steel",
    0.003
  );
  bore(hours, p.hourRecorder, 0.36);
  bore(hours, p.barrel, 0.66);
  bore(hours, p.hourHammer, 0.676);
  // DTK 38 shows the flush end next to the wing screw. The other
  // face has a projecting pin. Its depth in the bare plate is inferred.
  bore(hours, wingPost, 0.404);
  ring(...wingPost, -3.164, 0.428, 0.373, 0.051, "dark", 0.003, 72);
  disc(...wingPost, -3.163, 0.382, 0.164, "steel", 0.006);
  disc(...wingPost, -3.011, 0.337, 1.16, "brushed", 0.012);
  sockets(hours, hourSeats);
  slab(hours, -3.161, 0.034, "silver", 0.018);
  ring(...p.hourRecorder, -3.19, 0.53, 0.147, 0.088, "steel");
  ring(...p.barrel, -3.191, 0.71, 0.243, 0.106, "ruby", 0.015);
  ring(...p.hourHammer, -3.187, 0.692, 0.577, 0.164, "dark", 0.007, 96);
  fastener(
    hourSeats,
    0,
    0.62,
    "Hour bridge foot screw",
    "The bridge holds the hour recorder shaft in line with the hand at six. This screw secures its outer foot beside the recorder."
  );
  fastener(
    hourSeats,
    1,
    -0.44,
    "Hour bridge wing screw",
    "This head clamps the long wing over the reset mechanism. The hammer and slide must clear the underside."
  );
  const [rx, ry] = settingJumper.root;
  const cover = part("settingBridge", -2.58, settingJumper.root, 0, "plate");
  fixedHead(() => {
    // Keep the two screws, pivot and guide fork still. Only the thin
    // upper finger rises as the setting pin crosses the ridge.
    const key = new Shape();
    key.moveTo(-2.205, 4.987);
    key.bezierCurveTo(-2.656, 5.05, -4.166, 5.277, -4.74, 5.49);
    // The free edge below the large blade screw appears when the
    // spacer comes away (DTK 2). Leave both fastener lands intact.
    key.bezierCurveTo(-5.574, 5.886, -6.098, 5.638, -6.626, 6.327);
    key.quadraticCurveTo(-6.85, 6.615, -7.234, 6.67);
    key.lineTo(-9.58, 6.966);
    key.bezierCurveTo(-10.532, 7.073, -10.832, 5.707, -9.927, 5.331);
    // Trace the two open corners and carry the straight neck into
    // the cover. Keep this shared part entirely behind the clamp.
    key.quadraticCurveTo(-8.357, 4.35, -7.2281, 3.9128);
    key.bezierCurveTo(-6.0741, 3.3121, -6.809, 2.2104, -7.68736, 2.6046);
    key.lineTo(-7.81322, 2.31802);
    key.bezierCurveTo(-7.0395, 1.9787, -7.5682, 1.1938, -8.021, 1.591);
    key.lineTo(-8.55, 1.996);
    key.quadraticCurveTo(-8.759, 2.161, -8.885, 2.119);
    key.lineTo(-11.606, 2.116);
    key.quadraticCurveTo(-11.861, 2.077, -12.078, 2.437);
    key.bezierCurveTo(-12.285, 2.728, -12.836, 2.672, -12.779, 2.431);
    key.bezierCurveTo(-12.748, 2.254, -12.426, 2.644, -12.241, 2.246);
    key.bezierCurveTo(-12.054, 1.832, -12.528, 1.721, -12.659, 1.685);
    key.bezierCurveTo(-12.947, 1.612, -12.75, 1.365, -12.43, 1.418);
    key.quadraticCurveTo(-12.034, 1.483, -11.781, 1.76);
    key.lineTo(-8.941, 1.78);
    key.lineTo(-7.86, 0.633);
    key.bezierCurveTo(-7.265, 0.031, -8.115, -0.68, -8.594, -0.13);
    key.lineTo(-9.54, 1.02);
    key.quadraticCurveTo(-9.929, 1.515, -11.083, 0.901);
    key.quadraticCurveTo(-11.422, -1.984, -10.52, -3.026);
    // DTK 41 shows a continuous free edge at the lower screw. Preserve
    // the seat and land while trimming the corner facing the hour cover.
    key.quadraticCurveTo(-9.654, -3.87, -8.64, -3.49);
    key.quadraticCurveTo(-7.7, -1.71, -6.308, -0.977);
    key.bezierCurveTo(-5.14, -0.308, -6.18, 0.659, -5.003, 1.238);
    key.bezierCurveTo(-4.095, 1.61, -3.746, 1.163, -3.432, 1.493);
    key.quadraticCurveTo(-3.032, 1.937, -3.56, 2.385);
    key.bezierCurveTo(-4.358, 3.301, -3.403, 4.294, -2.302, 4.016);
    key.bezierCurveTo(-1.832, 3.958, -1.7, 4.826, -2.205, 4.987);
    key.closePath();
    bore(key, p.counter, 0.497);
    bore(key, keyless.settingIdlerAxis, 0.482);
    bore(key, yokePivot, 0.301);
    sockets(key, settingSeats);
    ring(...yokePivot, -3.176, 0.308, 0.248, 0.074, "steel", 0.009, 72);
    slab(key, -3.161, 0.052, "brushed", 0.009);
    fastener(
      settingSeats,
      0,
      0.18,
      "Setting bridge screw",
      "This screw holds the spring plate above the two setting wheels. The raised pin rides between two notches when you pull the crown."
    );
    fastener(
      settingSeats,
      1,
      0.49,
      "Setting bridge foot screw",
      "The foot holds the plate beside the stem. The cutout leaves room for the setting lever to turn."
    );
    // The fixed fasteners and their picking coordinates share a local frame.
    for (const marker of cover.userData.fittings) {
      marker.x -= rx;
      marker.y -= ry;
    }
  });
  for (const mesh of cover.children) mesh.geometry.translate(-rx, -ry, 0);
  settingFinger();
  // DTK 1 shows a separate bowed blade beside the three spacer screws.
  // Trace its pierced heel, narrow spring and wider toe in the detached
  // view. The turn under the spacer, thickness and screw fit are estimates.
  // DTK 2 still shows the hooked lock spring on the other side.
  part("dialBlade", -2.78, p.center, 0, "plate");
  const blade = new Shape();
  blade.moveTo(-0.49, -0.487);
  blade.bezierCurveTo(0.069, -1.034, 0.879, -0.498, 0.715, 0.172);
  blade.bezierCurveTo(0.115, 2.78, 1.776, 5.208, 4.986, 5.539);
  blade.lineTo(5.511, 6.113);
  blade.quadraticCurveTo(5.79, 6.42, 5.261, 6.431);
  blade.bezierCurveTo(4.426, 6.525, 4.56, 5.824, 4.161, 5.659);
  blade.bezierCurveTo(1.879, 5.119, 0.352, 3.409, 0.249, 1.305);
  blade.quadraticCurveTo(0.226, 0.729, -0.418, 0.933);
  blade.lineTo(-1.075, 1.15);
  blade.bezierCurveTo(-1.812, 1.683, -2.251, 1.219, -1.791, 0.835);
  blade.closePath();
  bore(blade, p.center, 0.385);
  slab(
    blade,
    -3.063,
    0.055,
    "brushed",
    0.006,
    ...bladeSeat.feet[0],
    -1.449,
    20
  );
  fastener(
    bladeSeat,
    0,
    0.801,
    "Dial blade screw",
    "The loose screw and curved blade lie beside the dial support in the service photo. The installed angle and what the tip touches remain uncertain."
  );
  part("dialSupport", -2.66, p.center, 0, "plate");
  const top = new Shape();
  top.moveTo(7.1, -5.03);
  top.quadraticCurveTo(6.08, -5.67, 5.03, -4.38);
  top.lineTo(1.13, -1.53);
  top.quadraticCurveTo(-1.98, -1.16, -1.65, 1.26);
  top.bezierCurveTo(-0.87, 4.11, -0.46, 5.98, -3.26, 7.13);
  // DTK 513221. The ledge turns back just above the setting spring.
  // Its upper arc is shallower than the case. Leave a land over the fork.
  top.bezierCurveTo(-4.15, 7.49, -5.23, 7.88, -6.94, 8.16);
  top.bezierCurveTo(-7.64, 8.26, -8.24, 8.85, -7.74, 9.17);
  top.bezierCurveTo(-5.12, 11.04, -0.49, 12.11, 4.01, 10.48);
  // Leave a shoulder outside the relocated screw.
  top.bezierCurveTo(7.21, 9.55, 10.04, 6.44, 11.17, 2.66);
  top.quadraticCurveTo(11.37, 2.05, 10.93, 1.91);
  // DTK 0. Follow the new rocker seat while leaving its full head exposed.
  top.bezierCurveTo(10.62, 1.81, 10.04, 1.74, 9.42, 1.63);
  top.quadraticCurveTo(9.12, 1.56, 9.09, 1.12);
  top.bezierCurveTo(9.14, -1.48, 8.91, -3.71, 7.4, -4.74);
  top.quadraticCurveTo(7.36, -4.95, 7.1, -5.03);
  bore(top, p.center, 1.17);
  // DTK 0 and 1. The openings are larger than the staff ends.
  // Offset the access holes from the recessed settings, keeping the
  // entire width of each setting visible (evidence/dial_blade.py).
  bore(top, [p.fourth[0] - 0.095, p.fourth[1] - 0.038], 0.768);
  bore(top, [p.third[0] - 0.093, p.third[1] - 0.032], 0.757);
  bore(top, [p.intermediate[0] - 0.131, p.intermediate[1] - 0.26], 0.766);
  // DTK 0/1 constrain the lower edge and screw-side turn. The two
  // upper reliefs follow the installed settings. Clear the full balance
  // sleeve (0.919) and both retaining tongues through the bevel, and
  // the 0.600 fork surround, including between tessellated vertices.
  const slot = new Path();
  const [fx, fy] = p.fork;
  const [bx, by] = p.balance;
  const bevel = 0.016;
  const forkLip = 0.61 + bevel;
  const balanceLip = 0.926 + bevel;
  slot.moveTo(0.683, 6.157);
  slot.bezierCurveTo(0.67, 5.52, 0.928, 5.158, 1.93, 4.93);
  slot.bezierCurveTo(3.85, 4.51, 4.42, 4.263, 6.49, 4.66);
  slot.bezierCurveTo(7.25, 4.79, 6.946, 6.334, 6.51, 6.792);
  slot.bezierCurveTo(6.27, 7.11, 5.796, 7.2, 5.591, 7.387);
  slot.bezierCurveTo(5.314, 7.63, fx + forkLip, 8.19, fx + forkLip, fy);
  slot.absarc(fx, fy, forkLip, 0, Math.PI);
  slot.bezierCurveTo(
    fx - forkLip,
    7.42,
    bx + balanceLip,
    7.38,
    bx + balanceLip,
    by
  );
  slot.absarc(bx, by, balanceLip, 0, Math.PI);
  slot.bezierCurveTo(bx - balanceLip, 7.02, 0.684, 7.098, 0.683, 6.157);
  slot.closePath();
  top.holes.push(slot);
  sockets(top, spacerSeats);
  slab(top, -3.163, 0.088, "silver", bevel);
  fastener(
    spacerSeats,
    0,
    -0.67,
    "Dial support screw",
    "One of three screws securing the dial support. The support limits axial play of the hour wheel. Its central opening clears the pipe carrying the hour hand."
  );
  fastener(
    spacerSeats,
    1,
    0.74,
    "Dial support screw",
    "One of three screws securing the dial support. The support limits axial play of the hour wheel. Its central opening clears the pipe carrying the hour hand."
  );
  fastener(
    spacerSeats,
    2,
    -0.78,
    "Dial support screw",
    "One of three screws securing the dial support. The support limits axial play of the hour wheel. Its central opening clears the pipe carrying the hour hand."
  );
}
