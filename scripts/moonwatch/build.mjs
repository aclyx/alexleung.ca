// Run with the site's Node version from the project root.
import { writeFile } from "node:fs/promises";

import { BufferAttribute, BufferGeometry, Shape } from "three";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";

import {
  balanceRadius,
  balanceRibbon,
  frictionLeaf,
  frictionWindow,
  hairspring,
  mainspringIndices,
  mainspringRibbon,
  pivots as p,
  pinionPhase,
  recorderMarks,
  ribbonIndices,
  selectorFit,
  springDatum,
  springSpec,
  tau,
  thirdSeatDrop,
  toothFlanks,
  train,
  trainLevels,
  trainPinions,
} from "../../src/features/moonwatch/mechanism.ts";
import { balanceWell, trainPocket, wellFixings } from "./balance-well.mjs";
import { caseback } from "./caseback.mjs";
import { controls, returnPostBore, stopBore, stopFloor } from "./controls.mjs";
import { dial } from "./dial.mjs";
import {
  add,
  assemble,
  bar,
  bed,
  contact,
  disc,
  fitting,
  gear,
  outline,
  part,
  plateHoles,
  registerPostRadius,
  reverseSeats,
  ring,
  seatWith,
  slab,
  trainWheel,
} from "./geometry.mjs";
import {
  bladePilotBore,
  dialBores,
  dialWorks,
  indexWheel,
  regulator,
} from "./internals.mjs";
import { original, writeViewer } from "./pack.mjs";
import { trainReceivers, trainSeats } from "./train-fasteners.mjs";

part("plate", -2);
const bridgeBores = Object.values(trainSeats).map(({ at }) => at);
// A bored mainplate and annular jewel carry the minute counter arbor.
// DTK 34, 36 and 46 to the opposite face in 45. Include landmarks
// near the winding stem when locating the counter-side opening.
const throughBores = [
  ...wellFixings.map(([x, y]) => [x, y, 0.374]),
  ...Object.values(trainSeats).map(({ at }) => [...at, 0.404]),
];
// The two registered openings below continue to the dial screws.
const lowerBores = [...throughBores, ...dialBores];
// Receive the backs of the five settings just inside the plate.
bed(13.47, -2.05, stopFloor + 2.05, "steel", 0, [
  ...lowerBores,
  returnPostBore,
  // The 103 screw narrows below its thread. End its pilot in a
  // blind pocket, leaving the next deck intact.
  bladePilotBore,
  ...reverseSeats.map(([xy, r]) => [...xy, r + 0.026]),
]);
// The mouths are visible in DTK 34, 36 and 46. Do not drill the
// opposite skin on the strength of a dark opening on this side.
// Keep the existing dial screw sockets coaxial with their screws.
const recesses = [
  [10.3, -2.46, 0.65],
  [5.07, -10.39, 0.53],
  [-5.81, 7.97, 0.66],
  [-8.05, 6.06, 0.41],
  [-9.65, 6.36, 0.41],
  [-9.33, -3.89, 0.56],
];
const pilots = recesses.map(([x, y, r]) => [x, y, r * 0.66]);
const seats = [dialBores[1], dialBores[5]].map(([x, y]) => [x, y, 0.515]);
// Counterbore the upper plate only. The floor under the lower
// third pivot stays closed on the dial side.
bed(13.47, -1.866, 0.766, "silver", 0, [
  ...lowerBores,
  ...pilots,
  stopBore,
  [...p.third, 0.94],
]);
// The shallower crescent is visible beside the fourth wheel in 34,
// 36 and 46. The two depths are illustrative.
const crescent = outline([
  [5.77, -3.08],
  [6.85, -3.45, 8.06, -3.02, 8.83, -2.51],
  [9.91, -1.73, 10.25, -0.38, 9.48, 1.07],
  [7.37, -0.11],
  [5.77, -3.08],
]);
const mouths = [...throughBores, ...seats, ...recesses, stopBore];
const pocket = trainPocket();
bed(13.2, -1.12, 0.07, "brushed", 0, mouths, [pocket]);
bed(13.2, -1.064, 0.064, "pearls", 0, mouths, [
  pocket,
  [crescent.getPoints(15).map(({ x, y }) => [x, y])],
]);
balanceWell();
trainReceivers();
// The dial-side setting wheel turns on a pipe under the plate.
// Its bore must leave the independent recorder shaft free.
ring(...p.counter, -3.102, 0.496, 0.154, 1.489, "brass", 0.012, 64);
ring(...p.counter, -1.65, 0.356, 0.154, 0.566, "silver");
ring(...p.counter, -1, 0.308, 0.25, 0.2, "silver", 0.01, 72);
// Leave a flat annulus opposite the reamed winding sleeve. The
// 0.003 axial play is the same as before the stepped staff.
ring(...p.counter, -0.8, 0.308, 0.24, 0.16, "ruby", 0.005, 72);
bed(13.48, -1.115, 0.565, "silver", 12.78, bridgeBores);
bed(13.4, -0.55, 0.07, "chrome", 13.28, bridgeBores);
bed(12.79, -1.005, 0.155, "dark", 12.52, bridgeBores);
for (const [x, y, r] of plateHoles)
  ring(x, y, -1, r + 0.103, r + 0.017, 0.068, "chrome", 0.011);
// The machined barrel recess ends at the upper plate bevel. A separate
// raised ring would have no support inside the measured mouth.
// Open lower jewels and real pivot ends. Center and fourth shafts
// continue into the hand stack. The remaining pivots run in blind seats.
const blindSeats = {
  third: 0.124,
  intermediate: 0.112,
  escape: 0.095,
  fork: 0.076,
};
for (const point of [p.center, p.fourth]) {
  const base = point === p.center ? -1 : -1.11;
  ring(
    ...point,
    base,
    1,
    point === p.center ? 0.414 : 0.289,
    -0.797 - base,
    "silver"
  );
  // The center wheel runs in a replaceable mainplate bushing. The
  // warm finish follows DTK 46. The replacement alloy is unconfirmed.
  ring(
    ...point,
    -0.798,
    point === p.center ? 0.92 : 0.633,
    point === p.center ? 0.408 : 0.286,
    0.197,
    point === p.center ? "bushing" : "ruby",
    0.02,
    80
  );
}
for (const [id, pivot] of Object.entries(blindSeats)) {
  const [x, y] = p[id];
  const size = y > 4 ? 0.72 : 1;
  const trainSeat = id === "third" || id === "intermediate";
  const drop = id === "third" ? thirdSeatDrop : 0;
  const base = id === "third" ? -1.866 : trainSeat ? -1.11 : -1;
  const jewel =
    id === "third" ? 0.62 : id === "intermediate" ? 0.485 : size * 0.52;
  disc(x, y, base, size, -0.8 - drop - base, "silver");
  ring(
    x,
    y,
    -0.804 - drop,
    trainSeat ? 0.91 : size * 0.686,
    jewel - 0.01,
    0.18,
    "chrome",
    0.024,
    64
  );
  ring(x, y, -0.803 - drop, jewel, pivot + 0.018, 0.197, "ruby", 0.017, 64);
  ring(
    x,
    y,
    -0.609 - drop,
    jewel - size * 0.03,
    pivot + 0.086,
    0.014,
    "ruby",
    0.004,
    64
  );
}

part("barrel", -1, p.barrel);
// Behind the mainplate lip, the spring and its screws can rotate
// past the shorter hour staff. The loose pinion projects through the
// smaller aperture. Keep the spring captive with the barrel on lift.
const { backing, screw: springSeat, head, bore, slotHalf } = recorderMarks;
// The dial-side cover has a central passage as well as the two
// mounting holes. Their positions come from the loose parts at
// 2:34–38. The depth and the small support shoulders are inferred.
const frontCover = new Shape();
frontCover.absarc(0, 0, backing, 0, tau, false);
const leaf = outline(frictionLeaf);
leaf.holes.push(outline(frictionWindow));
function opening(shape, y, radius) {
  const hole = new Shape();
  hole.absarc(0, y, radius, 0, tau, false);
  shape.holes.push(hole);
}
opening(frontCover, 0, bore);
for (const sign of [-1, 1]) {
  opening(frontCover, sign * springSeat, 0.237);
  opening(leaf, sign * springSeat, 0.261);
}
slab(frontCover, -1.395, 0.156, "brass", 0, 0, 0, 0, 48);
slab(leaf, -1.669, 0.071, "polish", 0.012, 0, 0, 0, 18);
const flat = new Shape();
const cut = Math.asin(slotHalf / (head * 0.94));
flat.absarc(0, 0, head * 0.94, cut, Math.PI - cut, false);
flat.closePath();
for (const side of [-1, 1]) {
  const y = side * springSeat;
  fitting(
    0,
    y,
    -1.825,
    head,
    0.159,
    "Hour clutch spring screw",
    "The barrel carries the spring on two screws. Its two free tips bear against the pinion flange. Stop holds the pinion while the spring slides."
  );
  // Two separate flats leave the bottom of the driver slot recessed.
  for (const angle of [0, Math.PI])
    slab(flat, -1.825, 0.082, "steel", 0.01, 0, y, angle, 16);
  disc(0, y, -1.747, head * 0.97, 0.016, "dark", 0.005);
  disc(0, y, -1.734, head, 0.069, "steel", 0.009);
  disc(0, y, -1.68, 0.225, 0.448, "steel", 0.007);
  ring(0, y, -1.601, 0.349, 0.237, 0.21, "brass", 0.006, 48);
}
// The cover supports the back of the loose pinion. The two tongues
// press on its other face, leaving the central tube free to turn.
ring(0, 0, -1.398, 1.298, 0.733, 0.017, "brass", 0.003, 96);
seatWith("barrel");
// One chamber from the pierced cover to the ratchet-side floor. The
// cover stays with the clutch. Both courses of wall lift with the rim.
ring(0, 0, -1.239, 5.28, 5.06, 0.879, "brass", 0.007, 192);
// Carry the drum wall up to its lid. The inscribed edge of a coarse
// polygon could cross the spring even with a positive nominal clearance.
ring(0, 0, -0.36, 5.31, 5.06, 0.442, "brass", 0.012, 192);
// The toothed rim belongs to the drum wall. Cut out its center
// so that the wall can lift past the live spring and cover floor.
const rimCut = new Shape();
rimCut.moveTo(5.225, 0);
for (let i = 1; i < 192; i++) {
  const a = (tau * i) / 192;
  rimCut.lineTo(5.225 * Math.cos(a), 5.225 * Math.sin(a));
}
rimCut.closePath();
gear(train[0].wheel, train[0].teeth, trainLevels.barrel, 0.21, "gold", 0, 0, {
  windows: [rimCut],
});
seatWith("lid");

// The concealed inner hook pulls on the leading shoulder of one eye.
// At the other end the trailing shoulder drives a catch on the drum.
function catchSector(tag, r0, r1, a0, a1) {
  const arc = (r) =>
    Array.from({ length: 9 }, (_, i) => {
      const a = a0 + ((a1 - a0) * i) / 8;
      return [r * Math.cos(a), r * Math.sin(a)];
    });
  contact(tag, () => {
    slab([...arc(r0), ...arc(r1).reverse()], -0.725, 0.31, "steel", 0);
    if (tag === "wallCatch") seatWith("lid");
  });
}
catchSector("wallCatch", 5.034, 5.12, -0.069, -0.0242);

// The ratchet has a square through-hole at 3:51. The arbor winds
// inside a bored cover. The smooth lower land meets the ribbon.
part("arbor", -0.85, p.barrel, 0, "ratchet");
// The hour pinion slips on this arbor. Its dial-side running end
// stays with the winding square and enters the hour bridge jewel.
disc(0, 0, -3.208, 0.218, 0.403, "polish", 0.014);
disc(0, 0, -2.816, 0.512, 1.606, "steel", 0.012);
disc(0, 0, -1.216, 0.68, 1.357, "steel");
const hookAngle = -tau * (springSpec.relaxedTurns + springDatum);
catchSector("windingHook", 0.635, 0.706, hookAngle + 0.091, hookAngle + 0.25);
const half = 0.439;
slab(
  [
    [-half, -half],
    [half, -half],
    [half, half],
    [-half, half],
  ],
  0.139,
  0.101,
  "brushed",
  0.004
);
disc(0, 0, 0.231, 0.367, 0.15, "steel");
// DTK 31 and 32 show a round journal emerging above the square.
disc(0, 0, 0.369, 0.218, 1.016, "polish", 0.009);
fitting(
  0,
  0,
  0.231,
  0.367,
  0.15,
  "Barrel arbor shoulder",
  "The ratchet turns the square section of the arbor as you wind. The round end turns in a jewel in the train bridge."
);

part("coil", -0.9, p.barrel, 0, "barrel");
// Initial 36 h wind. The viewer rebuilds this ribbon as the watch runs.
const strip = new BufferGeometry();
strip.setAttribute(
  "position",
  new BufferAttribute(mainspringRibbon(36 / 50), 3)
);
strip.setIndex(mainspringIndices());
strip.computeVertexNormals();
add(strip, "steel");
part("lid", 1, p.barrel, 0, "barrel");
// Legacy group ID retained for saved cameras. It is the drum floor
// on the ratchet side, continuous with the wall and wheel when lifted.
ring(0, 0, 0.082, 5.24, 0.721, 0.036, "brass", 0.005, 192);
ring(0, 0, 0.117, 0.86, 0.729, 0.02, "brass", 0.004);
// DTK 31 shows the center rim over the third, and third over fourth.
// Each entry is shared by a wheel and the pinion it drives.
const depths = [
  trainLevels.barrel,
  trainLevels.center,
  trainLevels.third,
  trainLevels.fourth,
];
for (const [i, id] of ["center", "third", "fourth"].entries()) {
  part(id, -1 + i * 0.23, p[id]);
  const a = train[i],
    b = train[i + 1];
  // DTK 19 and 33. Leave a through passage for the broad section of
  // the runner, including the bore through the toothed shoulder.
  const bore = id === "center" ? 0.228 : 0;
  const radius = id === "center" ? 0.392 : 0.27;
  const [low, high] = trainPinions[id];
  gear(a.pinion, a.leaves, low, high - low, "silver", 0, pinionPhase(a), {
    // Subdivide only the fourth pinion to reduce variation in the angle
    // needed to reach the driving flank of the 75-tooth third wheel.
    flanks: id === "fourth" ? toothFlanks(a.leaves, 14) : undefined,
    // DTK 33 places the start of the flutes near the web. The pipe
    // passes through them, with a narrower runner seat further down.
    bore: id === "center" ? 0.3 : bore,
  });
  trainWheel(
    id,
    b,
    depths[i + 1],
    id === "center" ? 0.12 : 0.15,
    i === 1 ? "brass" : "gold",
    id === "center" ? 0.423 : bore
  );
  // The center and third journals extend through the upper ledge.
  const top = id === "third" ? 2.057 : id === "center" ? 2.145 : 3.526;
  // DTK 31 shows the stepped open pipe. Its narrower lower section
  // still passes through the mainplate and into the cannon pinion.
  const shoulder =
    id === "center" ? 1.25 : id === "fourth" ? high - 0.01 : top - 0.006;
  const journal = id === "third" ? -0.58 - thirdSeatDrop : -0.58;
  if (id === "center")
    ring(0, 0, journal, radius, bore, shoulder - journal, "steel", 0.009, 72);
  else ring(0, 0, journal, radius, bore, shoulder - journal, "steel");
  if (id === "third") {
    disc(0, 0, -0.775 - thirdSeatDrop, blindSeats.third, 0.21, "polish");
    disc(0, 0, 2.038, 0.151, 0.103, "polish");
  } else {
    ring(0, 0, -0.903, radius, bore, 0.352, "steel", 0.009, 72);
  }
  if (id === "center") {
    ring(0, 0, -2.138, 0.389, 0.23, 1.624, "polish", 0.007, 72);
    // The hollow arbor enters the cannon pinion around the chronograph
    // staff. The fit is illustrative. Keep a small tessellation clearance
    // at the friction surface so the two solids can turn independently.
    ring(0, 0, -2.56, 0.375, bore, 0.51, "steel", 0.006, 96);
    // Trim only the projecting end seen in DTK 33. Keep the whole
    // 0.60 friction land and the internal shoulder at the same Z.
    ring(0, 0, -3.39, 0.372, 0.151, 0.846, "steel", 0.006, 96);
    ring(0, 0, -3.23, 0.3836, 0.362, 0.6, "polish", 0.004, 96);
  }
  if (id === "fourth") {
    disc(0, 0, -3.761, registerPostRadius, 3.216, "polish");
    // DTK 33 and the two faces of 022 in DTK 26. One narrow pivot
    // passes through the bridge jewel and the split sleeve. Leave the
    // sleeve with the drive when the layers separate.
    const start = high - 0.026;
    ring(0, 0, start, 0.173, 0, top - 0.055 - start, "steel", 0.008, 96);
    ring(0, 0, top - 0.065, 0.173, 0, 0.065, "chrome", 0.006, 96);
    disc(0, 0, top - 0.021, 0.154, 0.045, "polish", 0.006);
  }
  if (id === "center") {
    // DTK 31 shows an uninterrupted dark opening inside the lip. Clear
    // both gold parts for the pipe. The depth of the step to the
    // smaller dial-side passage and shading inside it are estimates.
    ring(0, 0, 1.224, 0.43, bore, 0.068, "dark", 0.008, 96);
    ring(0, 0, 1.281, 0.43, 0.3, top - 1.281, "steel", 0.006, 96);
    ring(0, 0, 1.837, 0.56, 0.423, 0.052, "brass", 0.004, 96);
    ring(0, 0, 2.004, 0.75, 0.416, 0.024, "dark", 0.005, 96);
    ring(0, 0, 2.024, 0.622, 0.421, 0.022, "steel", 0.004, 96);
  } else {
    ring(0, 0, depths[i + 1] + 0.15, 0.56, 0.255, 0.052, "brass");
    if (id === "third") ring(0, 0, top - 0.065, 0.23, bore, 0.065, "chrome");
  }
}
regulator(blindSeats);
part("balance", 0, p.balance);
// Four inward bosses and radial timing screws, seen from below at 2:40.
const rimShift = balanceRadius - 5.18;
// The tilted rim in DTK 22 puts the four inward adjuster heads at
// radii 4.24–4.48. Keep the existing boss seats and extend the shanks.
const headShift = rimShift - 0.25;
// The stop bears on this band. Bound the sagitta of a flat on the
// exported rim by half the running gap at the folded terminal.
const rimSegments = Math.ceil(
  Math.PI / Math.acos(1 - selectorFit.film / (2 * balanceRadius))
);
ring(
  0,
  0,
  1.43,
  balanceRadius,
  balanceRadius - 0.32,
  0.36,
  "gold",
  0.045,
  rimSegments
);
ring(0, 0, 1.79, balanceRadius - 0.01, balanceRadius - 0.31, 0.07, "brass");
for (let i = 0; i < 4; i++) {
  const a = (i * tau) / 4 - 0.786,
    x = Math.cos(a),
    y = Math.sin(a);
  bar(
    0,
    0,
    x * (balanceRadius - 0.27),
    y * (balanceRadius - 0.27),
    1.45,
    0.415,
    0.22,
    "brass"
  );
  const a0 = a + tau / 8,
    u = Math.cos(a0),
    v = Math.sin(a0);
  const pad = new Shape();
  pad.moveTo(5.03, -0.52);
  pad.bezierCurveTo(4.89, -0.35, 4.58, -0.49, 4.57, -0.22);
  pad.lineTo(4.57, 0.22);
  pad.bezierCurveTo(4.58, 0.49, 4.89, 0.35, 5.03, 0.52);
  pad.closePath();
  slab(pad, 1.448, 0.353, "gold", 0.026, rimShift * u, rimShift * v, a0);
  fitting(
    (4.39 + headShift) * u,
    (4.39 + headShift) * v,
    1.5,
    0.32,
    0.235,
    "Balance timing screw",
    "Moving these masses toward the rim increases the wheel’s inertia and slows its beat. Opposed adjustments help keep the balance poised. They move with the wheel."
  );
  bar(
    u * (4.25 + headShift),
    v * (4.25 + headShift),
    u * (4.69 + rimShift),
    v * (4.69 + rimShift),
    1.54,
    0.145,
    0.13,
    "steel"
  );
  for (const d of [4.23, 4.3, 4.45])
    bar(
      u * (d + headShift) - 0.158 * v,
      v * (d + headShift) + 0.158 * u,
      u * (d + headShift) + 0.158 * v,
      v * (d + headShift) - 0.158 * u,
      1.494,
      0.064,
      0.228,
      d === 4.3 ? "steel" : "polish"
    );
}
// Run the staff through the pierced upper setting. Mirror the estimated
// 0.019 end clearance at the lower pivot, retaining both pivot axes.
disc(0, 0, -0.696, 0.235, 3.565, "steel");
// The lower pivot passes through the pierced jewel to the cap stone.
// The end clearance and length inside the setting are reconstructed.
disc(0, 0, -1.815, 0.095, 1.332, "polish", 0.008);
// The collet follows the staff. Only the outside stud stays on the plate.
disc(0, 0, 1.78, 0.418, 0.32, "silver");
disc(hairspring.inner, 0, 1.894, hairspring.pinRadius, 0.158, "gold");
part("spring", 0, p.balance, 0, "balance");
const ribbon = new BufferGeometry();
ribbon.setAttribute("position", new BufferAttribute(balanceRibbon(0), 3));
ribbon.setIndex(ribbonIndices(hairspring.segments));
ribbon.computeVertexNormals();
add(ribbon, "steel");
disc(hairspring.outer, 0, 1.864, hairspring.studRadius, 0.162, "gold");
caseback();
indexWheel();
dialWorks();
dial();
controls();
// GLTFExporter uses the browser FileReader API for its binary buffer.
globalThis.FileReader = class {
  async readAsArrayBuffer(blob) {
    this.result = await blob.arrayBuffer();
    this.onloadend();
  }
};
const movement = assemble();
const file = await new GLTFExporter().parseAsync(movement, { binary: true });
await writeFile(original, new Uint8Array(file));
await writeViewer();
