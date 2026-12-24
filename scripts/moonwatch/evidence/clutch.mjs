// Manual centers in image pixels, y down. See CONTROLS.md for sources.
// A plane through the runner, drive and a third fixed center registers
// each running pick to the upright crop. Heights and viewing angles differ.
const idle = {
  runner: [365.5, 371],
  drive: [537, 371],
  coupling: [455, 476],
  cam: [354, 595],
  brake: [365, 504],
  hammer: [269, 619],
};
const running = {
  runner: [518, 290],
  drive: [436, 431],
  coupling: [391, 314],
  cam: [334, 178],
  brake: [406, 227],
  hammer: [353, 98],
  pin: [323, 140],
};
const vector = ([x, y], [u, v]) => [u - x, v - y];
const cross = ([x, y], [u, v]) => x * v - y * u;
const bearing = ([x, y]) => (Math.atan2(y, x) * 180) / Math.PI;
const shift = ([x, y], dx, dy) => [x + dx, y + dy];
function register(anchor, point) {
  const d = vector(running.runner, running.drive);
  const a = vector(running.runner, running[anchor]);
  const p = vector(running.runner, point);
  const u = cross(p, a) / cross(d, a);
  const v = cross(d, p) / cross(d, a);
  const D = vector(idle.runner, idle.drive);
  const A = vector(idle.runner, idle[anchor]);
  return idle.runner.map((x, i) => x + u * D[i] + v * A[i]);
}
const arm = (p) => bearing(vector(idle.drive, p));
const pinAngle =
  (bearing(vector(running.cam, running.pin)) -
    bearing(vector(running.runner, running.drive)) +
    360) %
  360;
console.log(
  "Running pin relative to the runner–drive axis",
  pinAngle.toFixed(1),
  "degrees"
);
console.log("Resting arm bearing", arm(idle.coupling).toFixed(2), "degrees");
for (const anchor of ["cam", "brake", "hammer"]) {
  const c = register(anchor, running.coupling);
  const delta = arm(c) - arm(idle.coupling);
  // One pixel in any direction on each image, centers picked independently.
  const samples = Array.from({ length: 360 }, (_, i) => (i * Math.PI) / 180);
  const bounds = (points) => [Math.min(...points), Math.max(...points)];
  const perturb = (point, a) => shift(point, Math.cos(a), Math.sin(a));
  const [lo, hi] = bounds(
    samples.map((a) => arm(register(anchor, perturb(running.coupling, a))))
  );
  const [low, high] = bounds(
    samples.map((a) => arm(perturb(idle.coupling, a)))
  );
  console.log(
    anchor,
    c.map((v) => v.toFixed(2)).join(", "),
    "swing",
    delta.toFixed(2),
    "degrees, one-pixel range",
    (lo - high).toFixed(2),
    "to",
    (hi - low).toFixed(2)
  );
}

// webChronosTV j0BzS9nggaw at 3:58–4:07. Manual coordinates in
// a 536 x 373 crop at (220,95) from the 844 x 475 player. Subtract
// the fixed baseline bearing for each pick to remove camera roll.
const sequence = [
  [
    238.55,
    [213, 148],
    [266, 66],
    [297, 135],
    [330, 221],
    [345, 240],
    [217, 172],
  ],
  [241, [213, 148], [266, 66], [294, 136], [330, 221], [337, 243], [188, 190]],
  [
    244.8,
    [214, 148],
    [267, 66],
    [298, 134],
    [331, 220],
    [347, 238],
    [189, 187],
  ],
  [
    246.6,
    [216, 142],
    [269, 62],
    [299, 131],
    [333, 217],
    [348, 236],
    [220, 170],
  ],
];
const measured = sequence.map(([t, runner, drive, coupling, cam, pin, tip]) => {
  const base = bearing(vector(runner, drive));
  const arm = bearing(vector(drive, coupling)) - base;
  const witness = bearing(vector(cam, pin)) - base;
  const nose =
    Math.hypot(...vector(runner, tip)) / Math.hypot(...vector(runner, drive));
  const error = ([x, y]) => (180 / Math.PI) * Math.asin(1 / Math.hypot(x, y));
  const e = error(vector(drive, coupling));
  console.log(
    t,
    "s. Carrier",
    arm.toFixed(2),
    "cam pin",
    witness.toFixed(2),
    "degrees. Nose distance / baseline",
    nose.toFixed(2)
  );
  return { arm, witness, e };
});
const [off, on, stop] = measured;
for (const held of [off, stop]) {
  const delta = on.arm - held.arm;
  const tolerance = on.e + held.e;
  console.log(
    "Running minus disengaged",
    delta.toFixed(2),
    "degrees. Moving just the two coupling picks by 1 px gives",
    (delta - tolerance).toFixed(2),
    "to",
    (delta + tolerance).toFixed(2),
    "degrees. Cam swing",
    (on.witness - held.witness).toFixed(2)
  );
}
