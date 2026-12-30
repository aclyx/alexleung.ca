import { LatheGeometry, Path, Shape, Vector2 } from "three";

import {
  bendRadius,
  clickArm,
  dogFace,
  foldFace,
  foldInset,
  hourLink,
  idlerPhase,
  keyless,
  pivots as p,
  pawlPivot,
  pawlPost,
  pawlPostRadius,
  plunger,
  pusherDirection,
  pusherDistance,
  pusherSlope,
  resetFace,
  returnSides,
  selectorFit,
  settingAngle,
  settingJumper,
  settingPhase,
  settingPivot,
  socketRadius,
  stopFold,
  stopHalfThickness,
  stopHorn,
  stopPivot,
  tau,
  yokeAngle,
  yokePivot,
  yokeReturn,
  yokeWire,
} from "../../src/features/moonwatch/mechanism.ts";
import {
  add,
  axial,
  bar,
  disc,
  facePinion,
  fitting,
  fixedHead,
  gear,
  omegaMark,
  part,
  ring,
  screw,
  slab,
  slabGeometry,
} from "./geometry.mjs";
import { housing } from "./housing.mjs";

// DTK 35 and the uncovered plate at 2:52 suggest the wider end
// faces the plate. Continue the existing hub to the dial-side skin.
// Preserve the radial allowance including the 0.008 wall bevel.
const stopJournal = 0.34;
export const stopBore = [...stopPivot, stopJournal + 0.016];
export const stopFloor = -1.864;
// Both skin bevels leave a working radius of 0.144 around the
// 0.140 return-spring post. Its concealed pilot is an inference.
export const returnPostBore = [...yokeReturn.anchor, 0.152];

// Interchangeable teaching sections. A section replaces the covering
// plate and the hidden hardware in that region when selected.
function section(system, name, axis, z, id) {
  const group = part(name, system === "keyless" ? -2.11 : 2.37, axis, z, id);
  group.userData.section = system;
}
function shell() {
  housing();
  // Button collars remain on the case as their plungers descend.
  for (const side of [-1, 1]) {
    const [x, y] = pusherDirection(side);
    const collar = part(
      side === 1 ? "upperSleeve" : "lowerSleeve",
      -0.4,
      [17.81 * x, 17.81 * y],
      plunger.z,
      "rim"
    );
    collar.userData.sleeve = true;
    axial(-side * pusherSlope, () => {
      // The moving neck slides inside this lip during a full press.
      ring(0, 0, -2.17, 1.84, 1.53, 1.62, "polish", 0.07);
      ring(0, 0, -0.55, 1.82, 0.65, 1.79, "steel", 0.17);
      ring(0, 0, -1.33, 1.92, 1.53, 0.25, "chrome");
      ring(0, 0, 1.16, 1.55, 0.65, 0.55, "chrome");
    });
  }
}
// In DTK 0–6 the case is off and the broad ends are still on the
// movement. Retain the estimated engagement depth, with the narrow
// shaft on the case side. The concealed socket is a fit assumption.
function inputHead(z, radius, length, bevel) {
  const section = [
    [0, 0.379],
    [0.362, 0.379],
    [0.377, 0.364],
    [0.377, 0.009],
    [0.386, 0],
    [radius - bevel, 0],
    [radius, bevel],
    [radius, length - bevel],
    [radius - bevel, length],
    [0, length],
  ];
  const head = new LatheGeometry(
    section.map(([r, d]) => new Vector2(r, d)),
    48
  );
  add(head.rotateX(Math.PI / 2), "polish", 0, 0, z);
}

function buttons() {
  for (const side of [-1, 1]) {
    const [x, y] = pusherDirection(side);
    const joint =
      pusherDistance - (side === 1 ? plunger.radius + plunger.length : 16.08);
    const name = side === 1 ? "upperPusher" : "lowerPusher";
    part(name, -0.4, [pusherDistance * x, pusherDistance * y], plunger.z, name);
    axial(-side * pusherSlope, () => {
      // Flat, uninterrupted cap with a polished shoulder over a narrower neck.
      disc(0, 0, -1.32, 2.458, 2.25, "polish", 0.115);
      // A rolled undercut at the edge of each cap surrounds a
      // narrower moving neck. The fixed sleeve is below the shoulder.
      disc(0, 0, 0.89, 2.136, 0.115, "steel", 0.036);
      disc(0, 0, 0.975, 1.81, 0.135, "chrome", 0.036);
      disc(0, 0, 1.05, 1.43, 1.68, "polish");
      disc(0, 0, 2.68, 0.54, joint - 2.68 - 0.009, "chrome", 0.012);
      disc(0, 0, joint - 0.02, 0.362, 0.39, "steel", 0.016);
    });
    if (side === 1) {
      // The stepped end enters the open plate recess. A raised shoe
      // meets the operating lever beneath the blade stud.
      part(
        "upperPusherRod",
        -0.4,
        [pusherDistance * x, pusherDistance * y],
        plunger.z,
        name
      );
      const end = pusherDistance - plunger.radius;
      axial(-pusherSlope, () => {
        // The short polished shoulder remains visible with the case off.
        const edge = end - plunger.length;
        inputHead(edge, plunger.shoulder, 0.833, 0.058);
        disc(0, 0, edge + 0.816, plunger.shoulder - 0.062, 0.126, "dark", 0.01);
        disc(
          0,
          0,
          edge + 0.928,
          plunger.shoulder - 0.018,
          plunger.length - 0.928,
          "chrome",
          0.024
        );
      });
      disc(-end * x, -end * y, -0.26, plunger.tip, 1.59, "polish", 0.027);
      continue;
    }
    section(
      "switching",
      name + "Rod",
      [pusherDistance * x, pusherDistance * y],
      plunger.z,
      name
    );
    axial(-side * pusherSlope, () => {
      // DTK 0, 4 and 6 show a broad end below the dial-side bridge.
      // Its underside and connection to the transfer pin remain estimates.
      inputHead(joint, 0.95, 0.87, 0.055);
    });
    const contact = pusherDistance - hourLink.pin;
    disc(
      -contact * x,
      -contact * y,
      -2.713,
      hourLink.pinRadius,
      2.85,
      "chrome"
    );
  }
}
const rotated = ([x, y], a) => [
  x * Math.cos(a) - y * Math.sin(a),
  x * Math.sin(a) + y * Math.cos(a),
];
function linkage() {
  // The short pentagonal piece at 1:31 has a point facing the yoke,
  // a raised pin behind the point and a straight cam-facing edge.
  // The loose 3861 part has a straight edge and no projecting round foot.
  part("pawl", 2, pawlPivot, 0, "upperLever");
  const face = (along, depth = 0) => {
    const n = dogFace.angle,
      d = dogFace.reach - depth;
    return [
      d * Math.cos(n) - along * Math.sin(n),
      d * Math.sin(n) + along * Math.cos(n),
    ];
  };
  const block = new Shape();
  block.absarc(0, 0, socketRadius, 4.21, 0.91, true);
  // The short step is on the cam nose side. Looking through the
  // caseback, the long straight edge faces the center of the movement.
  // Compare both the assembled plate and the loose part in REVISION-22.
  block.lineTo(1.511, 0.242);
  block.quadraticCurveTo(1.639, 0.242, 1.756, 0.158);
  block.lineTo(...face(dogFace.far, 0.085));
  block.quadraticCurveTo(...face(dogFace.far), ...face(dogFace.far - 0.085));
  block.lineTo(...face(dogFace.near + 0.052));
  block.quadraticCurveTo(...face(dogFace.near), ...face(dogFace.near, 0.052));
  block.lineTo(...face(dogFace.near, 0.87));
  block.quadraticCurveTo(1.947, -2.565, 1.86, -2.571);
  block.lineTo(0.994, -2.593);
  block.quadraticCurveTo(0.795, -2.598, 0.733, -2.395);
  block.closePath();
  // The pin is carried by the plate. The radiused socket clears the
  // yoke at both extremes of the stroke.
  // The projecting pin is visible above the plate in DTK 12 and 13.
  // Its working height follows the underside of the one-piece yoke.
  slab(block, 2.191, 0.255, "brushed", 0, 0, 0, 0, 24);
  // Resolve the working circumference more finely than a decorative pin.
  ring(...pawlPost, 2.219, pawlPostRadius, 0, 0.693, "polish", 0.009, 64);

  // DTK 14 leaves the screw exposed. DTK 15 shows a long stepped
  // pin, and the slot opens under the bridge in DTK 30. Reconstruct
  // the hidden drive as a flat on the lower plunger below that slot.
  // The section ID denotes its inner end, not another lever.
  section("switching", "lowerLever", [0, 0], 0, "lowerPusher");
  const [ux, uy] = pusherDirection(-1);
  const at = (u, v) => [ux * u + uy * v, uy * u - ux * v];
  const end = new Shape();
  end.moveTo(...resetFace[0]);
  for (const edge of resetFace.slice(1)) end.lineTo(...edge);
  end.bezierCurveTo(
    ...at(11.91, 0.32),
    ...at(12.06, -0.21),
    ...at(12.45, -0.21)
  );
  // The rear of the flat seats against the broad end at radius 15.21.
  end.lineTo(...at(15.205, -0.21));
  end.lineTo(...at(15.205, 0.21));
  end.lineTo(...at(12.52, 0.21));
  end.bezierCurveTo(...at(12.22, 0.21), ...at(11.99, 0.76), ...resetFace[0]);
  end.closePath();
  slab(end, 0.263, 0.18, "steel", 0, 0, 0, 0, 20);
  section("reset", "resetScale", [0, 0], 0, "hammer");
  for (const [x, ticks] of [
    [0, 60],
    [p.counter[0], 30],
  ]) {
    ring(x, 0, 2.79, 2.42, 1.5, 0.056, "dark");
    for (let i = 0; i < ticks; i++) {
      const angle = (i * tau) / ticks,
        dx = Math.sin(angle),
        dy = Math.cos(angle);
      const len = i % 5 === 0 ? 1.94 : 2.2;
      bar(
        x + dx * len,
        dy * len,
        x + dx * 2.36,
        dy * 2.36,
        2.848,
        i % 5 === 0 ? 0.084 : 0.036,
        0.022,
        i === 0 ? "ruby" : "chrome"
      );
    }
    slab(
      [
        [x - 0.24, 2.88],
        [x + 0.24, 2.88],
        [x, 2.47],
      ],
      2.83,
      0.11,
      "ruby",
      0.01
    );
  }
}
function winding() {
  part("crown", -0.35, [-21.42, 0], keyless.stemZ);
  axial(0, () => {
    // The side photograph resolves about twelve scallops per half turn.
    // One continuous scalloped rim gives the face the same cut edge.
    const rim = Array.from({ length: 24 * 8 }, (_, i) => {
      const a = (tau * i) / (24 * 8);
      // Straight flanks and flattened crests leave the deep shadows
      // visible between the flutes in the 2:57 crown close-up.
      const r = [3.15, 3.149, 3.088, 2.927, 2.895, 2.927, 3.088, 3.149][i % 8];
      return [r * Math.cos(a), r * Math.sin(a)];
    });
    // The polished end continues to the flutes. A second circular face
    // would add an annular step and bury part of the raised signature.
    // Both catalogue views place the outer edge closer to the case.
    // Preserve the tube, inner shoulder, stem seat and pull travel.
    slab(rim, -1.37, 2.3, "polish", 0.095);
    disc(0, 0, 0.81, 2.48, 0.55, "chrome");
    ring(0, 0, 0.93, 2.685, 2.42, 0.111, "steel", 0.024);
    // Raised signature on the polished end. The crown turns about X.
    omegaMark(1, -1.545, 0.18, "brushed", 0, -tau / 4);
    // The stem terminates inside the crown tube. The buried joint
    // represents the threaded engagement by concentric envelopes.
    disc(0, 0, 1.2, 0.47, 3.42, "polish");
    ring(0, 0, 4.61, 0.47, 0.3, 0.53, "polish", 0.004);
  });
  section("keyless", "stem", [-21.42, 0], keyless.stemZ, "crown");
  axial(0, () => {
    const { squareStart, squareEnd, squareHalf: r } = keyless;
    // DTK 31, 34 and 36 put the outer shank radius near 0.44.
    // Keep the smaller journal through the winding pinion unchanged.
    disc(0, 0, 4.63, 0.29, 0.54, "steel");
    disc(0, 0, 5.148, 0.435, 2.925, "polish", 0.012);
    disc(0, 0, 8.04, 0.316, squareStart + 21.42 - 8.04 + 0.025, "polish");
    slab(
      [
        [-r, -r],
        [r, -r],
        [r, r],
        [-r, r],
      ],
      squareStart + 21.42,
      squareEnd - squareStart,
      "steel",
      0.001
    );
    // Loose stem, 3861 service image 44. The short pilot is smaller
    // than the flats. The wider journal lies outside the lever groove.
    disc(0, 0, squareEnd + 21.41, 0.125, 0.09, "steel", 0.008);
    disc(0, 0, 8.04, 0.498, 0.159, "steel", 0.016);
    disc(0, 0, 8.172, 0.423, 0.509, "polish", 0.012);
    // Trap the setting lever stud in a groove. Both shoulders move
    // with the stem, allowing the stud to rock across the annulus.
    const groove = settingPivot[0] + 21.42;
    for (const d of [
      groove - selectorFit.stemHalf - 0.14,
      groove + selectorFit.stemHalf,
    ])
      disc(0, 0, d, 0.618, 0.14, "steel");
  });
  const {
    windingPair: w,
    settingPair: a,
    stemZ,
    crownRadius,
    crownZ,
    crownDepth,
    slidingLeaves,
    slidingAxis,
    windingLeaves,
  } = keyless;
  const faceX = keyless.crownAxis[0] - crownRadius;
  // Axial dogs on opposite sides of the joint engage only with the
  // crown pushed in. Both halves clear the round stem.
  function dogs(z, offset, radius) {
    const pitch = tau / slidingLeaves;
    for (let i = 0; i < slidingLeaves; i++) {
      const t = (i + offset) * pitch;
      const points = [
        [-0.23, 0.396],
        [-0.23, radius],
        [0.23, radius],
        [0.23, 0.396],
      ].map(([f, r]) => [
        r * Math.cos(t + f * pitch),
        r * Math.sin(t + f * pitch),
      ]);
      slab(points, z, selectorFit.dogLength, "polish", 0.001);
    }
  }
  // DTK 42 locates the clutch seam between the winding leaves and
  // the yoke. Carry the winding end of the slider onto the round
  // shank, with the square socket confined to the original flats.
  const joint = slidingAxis - 1.69;
  // The pinion meets the far side of the wheel. A half turn puts a
  // gap there for odd counts and a tooth for even counts.
  const phase =
    Math.PI +
    (w.teeth % 2 === 0 ? Math.PI / windingLeaves : 0) +
    (keyless.windingPhase * w.teeth) / windingLeaves;
  section("keyless", "windingPinion", [faceX, 0], stemZ, "windingWheel");
  axial(0, () => {
    const root = facePinion(
      0,
      windingLeaves,
      crownRadius,
      w.teeth,
      crownZ - stemZ,
      crownZ + crownDepth - stemZ,
      phase,
      "brass",
      (r) => 0.52 - 0.33 * ((r - 1.011) / 0.096)
    );
    // DTK 44 shows daylight between all fourteen teeth when viewed
    // along the stem. Carry each face tooth back into the scalloped
    // web within the working envelope against the crown wheel.
    const web = new Shape();
    for (let i = 0; i < windingLeaves; ++i) {
      for (const [t, r] of [
        [-0.5, 0.806],
        [-0.416, 0.827],
        [-0.357, 0.889],
        [-0.251, 1.025],
        [-0.159, 1.074],
        [-0.092, 1.103],
        [0.092, 1.103],
        [0.159, 1.074],
        [0.251, 1.025],
        [0.357, 0.889],
        [0.416, 0.827],
      ]) {
        const angle = phase + ((i + t) * tau) / windingLeaves;
        const x = r * Math.cos(angle);
        const y = r * Math.sin(angle);
        if (i === 0 && t === -0.5) web.moveTo(x, y);
        else web.lineTo(x, y);
      }
    }
    web.closePath();
    const bore = new Path();
    bore.absarc(0, 0, 0.356, 0, tau, true);
    web.holes.push(bore);
    slab(web, root - 0.165, 0.17, "brass", 0.004, 0, 0, 0, 24);
    ring(0, 0, root - 0.01, 0.413, 0.35, joint - faceX - root - 0.055, "steel");
    ring(0, 0, joint - faceX - 0.24, 0.763, 0.35, 0.175, "brass");
    dogs(
      joint - faceX + selectorFit.dogReach - selectorFit.dogLength,
      0,
      0.745
    );
  });
  section("keyless", "slidingPinion", [slidingAxis, 0], stemZ, "slidingPinion");
  axial(0, () => {
    const x =
      keyless.settingAxis[0] - a.wheel - slidingAxis - keyless.selectorTravel;
    const root = facePinion(
      x,
      slidingLeaves,
      a.wheel,
      a.teeth,
      stemZ + keyless.settingFace,
      stemZ + keyless.settingFace + 0.087,
      ((Math.PI - settingPhase) * a.teeth + Math.PI) / slidingLeaves,
      "chrome"
    );
    // DTK 44 shows comparable end diameters on the long slider.
    // Retain the working groove planes and the square socket while
    // narrowing the two backings and extending the dog end together.
    const wind = keyless.grooveOffset - selectorFit.grooveHalf;
    const setting = keyless.grooveOffset + selectorFit.grooveHalf;
    ring(0, 0, setting, 0.925, 0.35, root + 0.001 - setting, "chrome");
    ring(0, 0, wind - 0.256, 0.45, 0.35, root + 0.161 - wind, "steel");
    // The stop horn swings across the groove as the slider moves.
    // Leave its original thrust land, then chamfer the outer shoulder
    // clear of the neck at full pull. The angle is a functional fit.
    const flange = new LatheGeometry(
      [
        [0.35, -0.256],
        [0.897, -0.256],
        [0.916, -0.237],
        [0.916, -0.139],
        [0.899, -0.118],
        [selectorFit.windingLand, 0],
        [0.369, 0],
        [0.35, -0.019],
        [0.35, -0.256],
      ].map(([r, x]) => new Vector2(r, wind + x)),
      56
    );
    add(flange.rotateX(Math.PI / 2), "brushed");
    // The sliding pinion is keyed to the square. The adjacent
    // winding pinion retains its circular clearance around the shaft.
    const sleeve = new Shape();
    sleeve.absarc(0, 0, 0.359, 0, tau, false);
    const socket = new Path();
    const f = keyless.socketHalf;
    socket.moveTo(-f, -f);
    socket.lineTo(-f, f);
    socket.lineTo(f, f);
    socket.lineTo(f, -f);
    socket.closePath();
    sleeve.holes.push(socket);
    slab(sleeve, -0.583, root + 0.58, "steel", 0.001);
    const shoulder = joint - slidingAxis + 0.065;
    ring(
      0,
      0,
      shoulder,
      0.916,
      0.35,
      wind - 0.231 - shoulder,
      "brushed",
      0.018
    );
    dogs(joint - slidingAxis - selectorFit.dogReach, 0.5, 0.897);
  });
  section("keyless", "windingWheel", keyless.crownAxis, 0, "windingWheel");
  // The large opposed ports lie roughly along the diameter through
  // the minute-recorder staff. The staff runs through a port to the
  // right of the ring axis, well inside the fixed four-port disc.
  const eccentric = p.counter[0] - keyless.crownAxis[0];
  const ports = [
    [eccentric, 0, 0.582],
    [-eccentric, 0, 0.582],
    [0, -1.16, 0.305],
    [0, 1.16, 0.305],
  ].map(([x, y, r]) => {
    const hole = new Path();
    hole.absarc(x, y, r, 0, tau, true);
    return hole;
  });
  const bore = new Path();
  bore.absarc(0, 0, 2.389, 0, tau, true);
  gear(
    w.wheel,
    w.teeth,
    crownZ,
    crownDepth,
    "silver",
    0,
    keyless.windingPhase,
    {
      windows: [new Path(bore.getPoints(48))],
    }
  );
  ring(0, 0, 0.218, 2.684, 2.389, 0.055, "steel", 0.009);
  fixedHead(() => {
    const core = new Shape();
    core.absarc(0, 0, 2.335, 0, tau, false);
    const hole = new Path();
    hole.absarc(0, 0, 0.298, 0, tau, true);
    core.holes.push(hole, ...ports);
    slab(core, crownZ, crownDepth, "steel", 0.004);
    ring(0, 0, 0.144, 2.37, 2.152, 0.128, "chrome", 0.007);
    // Keep the offset passage clear of the wide section of the
    // minute counter staff in DTK 19, including both end lips.
    ring(eccentric, 0, -0.637, 0.335, 0.29, 0.562, "steel", 0.009, 72);
    ring(eccentric, 0, -0.14, 0.396, 0.291, 0.38, "steel", 0.012, 72);
    ring(eccentric, 0, 0.104, 0.61, 0.292, 0.043, "chrome", 0.006, 72);
    ring(eccentric, 0, 0.229, 0.61, 0.292, 0.082, "chrome", 0.009, 72);
    fitting(
      eccentric,
      0,
      0.229,
      0.61,
      0.082,
      "Crown wheel bearing",
      "The ring turns around a fixed disc. The minute recorder passes through an offset sleeve. The port assignment and sleeve shape are inferred."
    );
  });
  section("keyless", "ratchet", p.barrel, 0, "ratchet");
  const square = new Path();
  square.moveTo(-0.445, -0.445);
  square.lineTo(-0.445, 0.445);
  square.lineTo(0.445, 0.445);
  square.lineTo(0.445, -0.445);
  square.closePath();
  gear(w.pinion, w.leaves, 0.151, 0.074, "steel", 0, keyless.ratchetPhase, {
    windows: [square],
  });
  ring(0, 0, 0.218, 0.91, 0.66, 0.032, "polish", 0.007);

  const {
    axis,
    nose: [nx, ny],
    radius,
    anchor: [ax, ay],
  } = clickArm;
  section("keyless", "click", axis, 0, "ratchet");
  const arm = new Shape();
  arm.moveTo(nx, ny - 0.09);
  arm.quadraticCurveTo(-1.35, -1.39, -0.22, -1.46);
  arm.quadraticCurveTo(0.52, -1.39, 1.03, -0.74);
  arm.lineTo(1.12, -0.13);
  arm.quadraticCurveTo(0.97, 1.38, -0.53, 0.96);
  arm.lineTo(nx, ny + 0.09);
  arm.closePath();
  const pivot = new Path();
  pivot.absarc(0, 0, 0.302, 0, tau, true);
  arm.holes.push(pivot);
  slab(arm, 0.321, 0.125, "steel", 0.011);
  ring(nx, ny, 0.153, radius, 0, 0.308, "polish", 0.005, clickArm.noseSides);
  disc(...clickArm.heel, 0.354, clickArm.heelRadius, 0.165, "brushed", 0.008);
  fixedHead(() => {
    // Slot visible on the underside. Leave room above the barrel lid.
    disc(0, 0, 0.211, 0.793, 0.092, "chrome", 0.02);
    disc(0, 0, 0.193, 0.735, 0.022, "dark", 0.005);
    for (const angle of [0.35, Math.PI + 0.35]) {
      const flat = new Shape();
      flat.absarc(0, 0, 0.693, 0.091, Math.PI - 0.091, false);
      flat.closePath();
      slab(flat, 0.148, 0.051, "polish", 0.009, 0, 0, angle);
    }
    // The underside relief at the pivot moves its seat from
    // 1.046 to 1.189. Maintain the model's 0.004 end clearance.
    // DTK 29 shows the mouth beside the slotted post. Keep the
    // pilot concentric with the click. The hidden section is inferred.
    disc(0, 0, 0.3, 0.27, 0.878, "steel");
    disc(0, 0, 1.1, 0.385, 0.085, "steel", 0.008);
    disc(0, 0, 1.18, 0.247, 0.522, "steel", 0.006);
    fitting(
      0,
      0,
      0.148,
      0.793,
      0.155,
      "Click pivot screw",
      "This slotted head stays still while the click rocks about its shoulder. Its depth and hidden thread are inferred."
    );
  });
  // Reconstruct a tangent blade from the post to the heel. Its
  // short rocking motion represents flexure about the fixed end.
  section("keyless", "clickSpring", [axis[0] + ax, axis[1] + ay], 0, "ratchet");
  ring(0, 0, 0.412, 0.473, 0.201, 0.103, "steel", 0.009);
  const leaf = new Shape();
  const half = clickArm.leafHalfWidth;
  leaf.moveTo(-0.34, 0.19);
  leaf.quadraticCurveTo(-1.81, 0.09, -4.34, half - 0.003);
  leaf.lineTo(-5.67, half - 0.003);
  leaf.quadraticCurveTo(-5.81, 0, -5.67, -half + 0.003);
  leaf.lineTo(-4.34, -half + 0.003);
  leaf.quadraticCurveTo(-2.78, -0.079, -0.34, -0.194);
  leaf.closePath();
  slab(leaf, 0.418, 0.088, "brushed", 0.003);
  fixedHead(() => {
    disc(0, 0, 0.32, 0.55, 0.082, "chrome");
    disc(0, 0, 0.396, 0.174, 1.499, "steel");
    fitting(
      0,
      0,
      0.32,
      0.55,
      0.082,
      "Click spring post",
      "The round end lies under the bridge. The model anchors a return spring here. This attachment is inferred."
    );
  });

  section("keyless", "settingGear", keyless.settingAxis, 0, "settingGear");
  gear(
    a.wheel,
    a.teeth,
    -2.29,
    2.29 - keyless.settingFace,
    "steel",
    0,
    settingPhase,
    { bore: 0.525 }
  );

  section(
    "keyless",
    "settingIdler",
    keyless.settingIdlerAxis,
    0,
    "settingGear"
  );
  gear(a.pinion, a.leaves, -2.29, 0.14, "steel", 0, idlerPhase, {
    bore: 0.525,
  });
  // Shifting the stem out rocks the setting lever and moves the yoke
  // in the opposite direction at the groove of the sliding pinion.
  section("keyless", "settingLever", settingPivot, 0, "slidingPinion");
  disc(
    ...settingJumper.pin,
    -3.188,
    settingJumper.radius,
    0.242,
    "polish",
    0.009
  );
  disc(0, 0, -3.183, 0.164, 0.205, "steel");
  // The loose lever has a continuous outside edge. The yoke spring
  // returns the follower against this flank as the stem is pushed in.
  // Construct the tangent to the stud in the lever's local coordinates.
  const { follower, stud } = yokeReturn;
  // Include the runout of the first flank. The polygonal stud's
  // loaded corner can land below the centreline's first tangent.
  const contact = Array.from({ length: 67 }, (_, i) => {
    const lift = (i - 2) / 64;
    return rotated(
      rotated(follower, yokeAngle(lift)).map(
        (n, j) => n + yokePivot[j] - settingPivot[j]
      ),
      -settingAngle(lift)
    );
  });
  const lever = new Shape();
  lever.moveTo(-0.594, 0.12);
  lever.bezierCurveTo(-0.638, -0.431, -0.592, -1.818, -0.571, -2.194);
  lever.bezierCurveTo(-0.52, -2.85, 0.44, -2.855, 0.558, -2.105);
  lever.bezierCurveTo(0.79, -0.591, 1.438, -0.23, 2.668, 0.194);
  lever.quadraticCurveTo(2.874, 0.275, 2.897, 0.355);
  for (let i = 0; i < contact.length; i++) {
    const [x, y] = contact[i],
      [u, v] = contact[Math.max(0, i - 1)],
      [a, b] = contact[Math.min(contact.length - 1, i + 1)];
    const angle = Math.atan2(b - v, a - u) + Math.PI / 2;
    lever.lineTo(
      x + (stud + selectorFit.followerGap) * Math.cos(angle),
      y + (stud + selectorFit.followerGap) * Math.sin(angle)
    );
  }
  lever.bezierCurveTo(2.76, 1.907, 1.19, 2.393, 0.492, 2.468);
  lever.bezierCurveTo(-0.056, 2.53, -0.358, 1.661, -0.594, 0.12);
  lever.closePath();
  slab(lever, -2.983, 0.16, "steel", selectorFit.flankBevel);
  disc(0, 0, -3.046, 0.435, 0.25, "chrome");
  disc(0, 0, -2.8, 0.173, 0.706, "steel");
  disc(
    0,
    -settingPivot[1],
    -2.91,
    selectorFit.leverStud,
    2.56 + keyless.stemZ,
    "gold"
  );
  section("keyless", "yoke", yokePivot, 0, "slidingPinion");
  const blade = new Shape();
  // DTK 43, registered on the eye and the rounded free end. The
  // shallow waist is on the opposite edge from the broad shoulder.
  blade.moveTo(-0.708, -0.342);
  blade.bezierCurveTo(-0.873, 0.322, -0.462, 0.753, 0, 0.753);
  blade.bezierCurveTo(0.53, 0.749, 0.758, 0.38, 0.626, -0.338);
  blade.bezierCurveTo(0.608, -0.71, 0.875, -1.951, 1.088, -3.135);
  blade.bezierCurveTo(1.129, -3.52, 1.485, -3.736, 1.135, -4.062);
  blade.quadraticCurveTo(0.554, -4.562, 0.672, -5.198);
  // Retain stock around the peg that reaches the sliding groove.
  blade.lineTo(0.904, -6.16);
  blade.quadraticCurveTo(0.784, -6.815, 0.884, -7.269);
  blade.bezierCurveTo(1.012, -7.824, 0.215, -7.858, 0.262, -7.34);
  blade.bezierCurveTo(0.37, -6.6, 0.065, -6.25, 0.195, -5.37);
  blade.bezierCurveTo(0.286, -4.439, 0.053, -3.765, -0.099, -3.26);
  blade.quadraticCurveTo(-0.183, -2.972, 0.047, -2.729);
  blade.bezierCurveTo(0.314, -2.432, -0.182, -1.218, -0.708, -0.342);
  blade.closePath();
  ring(
    ...follower,
    -3.032,
    stud,
    0,
    0.42,
    "gold",
    undefined,
    returnSides(stud)
  );
  // DTK 43 shows an open eye through the loose yoke. Both the web
  // and its annular land clear the fixed post on the dial plate.
  const eye = new Path();
  eye.absarc(0, 0, 0.26, 0, tau, true);
  blade.holes.push(eye);
  // Clock the same loose blank around the eye so the full toe fits
  // under its tongue. The return stud stays at the working flank.
  slab(blade, -2.713, 0.161, "steel", 0.015, 0, 0, -0.06);
  ring(0, 0, -2.779, 0.41, 0.234, 0.216, "silver", 0.009, 72);
  // DTK 42–44 show the yoke and groove, but not how the end is formed.
  // Fit the contact envelope in the groove with 0.008 axial play on
  // each side. Its concealed section is a reconstruction.
  disc(
    keyless.slidingAxis + keyless.grooveOffset - yokePivot[0],
    -yokePivot[1],
    -2.6,
    selectorFit.toe,
    2.143 + keyless.stemZ,
    "gold"
  );
  // DTK 42–43. A single hairpin wraps around a post. The shorter
  // leg sits against the relieved dial plate, the longer one follows
  // the yoke. Bend the loop between those legs in the viewer.
  section("keyless", "yokeSpring", yokeReturn.anchor, 0, "slidingPinion");
  const { outer, inner, bend, bevel } = yokeWire;
  const wire = new Shape();
  wire.moveTo(0.742, -2.244);
  wire.lineTo(0.742, -2.04);
  wire.lineTo(...bend);
  wire.lineTo(outer, 0);
  wire.absarc(0, 0, outer, 0, Math.PI);
  wire.lineTo(-0.607, -1.539);
  wire.lineTo(-0.83, -3.22);
  wire.lineTo(-0.7, -3.22);
  wire.lineTo(-0.48, -1.56);
  wire.lineTo(-inner, 0);
  wire.absarc(0, 0, inner, Math.PI, 0, true);
  wire.lineTo(0.462, -1.068);
  wire.lineTo(0.612, -2.04);
  wire.lineTo(0.612, -2.244);
  wire.closePath();
  slab(wire, -2.785, 0.053, "brushed", bevel, 0, 0, 0, 18);
  ring(
    ...yokeReturn.toe,
    -2.788,
    yokeReturn.radius,
    0,
    0.059,
    "brushed",
    undefined,
    returnSides(yokeReturn.radius)
  );
  fixedHead(() => {
    disc(0, 0, -2.794, 0.249, 0.09, "silver");
    // Carry the fixed post into the first mainplate deck. Stop
    // 0.004 short of the next deck and its offset drilling.
    disc(0, 0, -2.712, 0.14, 0.842, "steel", 0.008);
  });
  // DTK 34–36. The two horns, pivot, long arm and rectangular side tab
  // belong to one bent blank. Only the edge of its narrow horn is seen
  // by the sliding pinion, so its working width is a model fit.
  section("keyless", "balanceStop", stopPivot, 0, "balanceStop");
  const [hx, hy] = stopHorn;
  const [x, y] = stopFold;
  const face = foldFace,
    inset = foldInset;
  const { flare, neck, flareLength, hornBevel } = selectorFit;
  const bottom = -0.92,
    thickness = 2 * stopHalfThickness,
    width = selectorFit.foldWidth,
    tongueWidth = selectorFit.tongueWidth,
    edge = selectorFit.foldBevel,
    halfFlat = width / 2 - edge;
  const sx = halfFlat * Math.sin(face),
    sy = halfFlat * Math.cos(face);
  const rocker = new Shape();
  rocker.moveTo(hx - flare, hy);
  rocker.lineTo(hx + flare, hy);
  // On the loose lever the horn has a nearly parallel neck behind
  // a short flare (DTK 35). Retain the working edge in the groove.
  rocker.lineTo(hx + neck, hy + flareLength);
  rocker.lineTo(hx + neck, -1.03);
  // Register the loose DTK 35 blade on the post and fold of DTK 34.
  // Preserve the flare and the angle of the upright independently.
  rocker.bezierCurveTo(0.074, -0.63, 0.45, -0.22, 0.92, -0.26);
  // The installed upper edge falls near a plate lip. Weight the
  // unobstructed loose view more heavily there (KEYLESS-REVIEW).
  rocker.lineTo(2.77, -0.8);
  rocker.lineTo(4.18, -1.26);
  rocker.lineTo(6.53, -1.82);
  rocker.quadraticCurveTo(6.82, -1.89, 6.98, -1.67);
  rocker.lineTo(x + sx, y - sy);
  rocker.lineTo(x - sx, y + sy);
  rocker.lineTo(6.69, -1.34);
  rocker.quadraticCurveTo(6.56, -1.42, 6.39, -1.39);
  rocker.lineTo(5.11, -1.05);
  rocker.lineTo(5.13, -0.79);
  rocker.quadraticCurveTo(5.14, -0.71, 5.05, -0.69);
  rocker.lineTo(4.71, -0.59);
  rocker.quadraticCurveTo(4.62, -0.56, 4.6, -0.65);
  rocker.lineTo(4.54, -0.93);
  rocker.lineTo(0.98, 0.08);
  rocker.bezierCurveTo(0.57, 0.19, 0.58, 0.59, 0.04, 0.64);
  rocker.bezierCurveTo(-0.45, 0.69, -0.59, 0.41, -0.96, 0.39);
  rocker.lineTo(-1.66, 0.33);
  rocker.bezierCurveTo(-1.97, 0.3, -1.99, -0.11, -1.64, -0.16);
  rocker.lineTo(-0.82, -0.25);
  rocker.bezierCurveTo(-0.59, -0.32, -0.56, -0.6, hx - neck, -1.03);
  rocker.lineTo(hx - neck, hy + flareLength);
  rocker.closePath();
  // Use the same eight corners at the ends of both extrusions. Collapse
  // just the end chamfers onto the plane of the bend. Keep the side
  // bevels and the full thickness, with no overlap or offset in Z.
  const middle = bottom + stopHalfThickness;
  function join(pos, i, side, height, flat) {
    const w = Math.sign(side) * (flat ? halfFlat : width / 2);
    pos.setXYZ(
      i,
      x - w * Math.sin(face),
      y + w * Math.cos(face),
      middle +
        Math.sign(height - middle) * (stopHalfThickness - (flat ? 0 : edge))
    );
  }
  const blank = slabGeometry(rocker, thickness, hornBevel);
  blank.geo.translate(0, 0, bottom + blank.bevel);
  const stock = blank.geo.attributes.position;
  for (let i = 0; i < stock.count; i++) {
    const u = stock.getX(i) - x,
      v = stock.getY(i) - y,
      h = stock.getZ(i);
    if (u * Math.cos(face) + v * Math.sin(face) >= -1e-6) {
      join(
        stock,
        i,
        v,
        h,
        Math.abs(h - middle) > stopHalfThickness - blank.bevel / 2
      );
    }
  }
  blank.geo.computeVertexNormals();
  add(blank.geo, "steel");
  const foot = stopFloor + 0.007;
  ring(0, 0, foot, stopJournal, 0, -0.805 - foot, "steel", 0.009, 72);
  disc(0, 0, -0.805, 0.211, 0.192, "polish", 0.008);
  // Form the return as one continuous sheet. In the radial-height
  // section both arcs have a common centre. Finish with a flat upright
  // tangent to the rim at full pull, in the original contact band.
  const d = stopHalfThickness - edge;
  const z = middle + bendRadius;
  const fold = new Shape();
  fold.moveTo(0, z - bendRadius - d);
  fold.absarc(0, z, bendRadius + d, -Math.PI / 2, 0);
  fold.lineTo(bendRadius + d, 1.693);
  fold.lineTo(bendRadius - d, 1.693);
  fold.lineTo(bendRadius - d, z);
  fold.absarc(0, z, bendRadius - d, 0, -Math.PI / 2, true);
  fold.closePath();
  const { geo } = slabGeometry(fold, width, edge, 12);
  geo.rotateX(Math.PI / 2);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const angle = Math.atan2(
      Math.max(0, pos.getX(i)),
      Math.max(0, z - pos.getZ(i))
    );
    const u = pos.getX(i),
      side = pos.getY(i) + halfFlat;
    if (u <= edge) {
      join(pos, i, side, pos.getZ(i), Math.abs(side) < halfFlat + edge / 2);
    } else {
      // The loose DTK 35 tongue spans about 40 px at 66.6 px/mm.
      // Widen toward the short edge in both views. The flare through
      // the bend is inferred. Preserve the leading rim contact edge.
      const flare = side < 0 ? tongueWidth - width : 0;
      const v = side + ((inset - flare) * angle) / (Math.PI / 2);
      pos.setXY(
        i,
        x + u * Math.cos(face) - v * Math.sin(face),
        y + u * Math.sin(face) + v * Math.cos(face)
      );
    }
  }
  geo.computeVertexNormals();
  add(geo, "steel");
}
export function controls() {
  shell();
  buttons();
  linkage();
  winding();
}
