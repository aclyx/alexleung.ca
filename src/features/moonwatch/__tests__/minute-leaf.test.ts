import {
  flexMinuteLeaf,
  initialClock,
  jumper,
  jumperAngle,
  pose,
  tau,
} from "../mechanism";

it("keeps the same material inside the minute spring clamp during indexing and reset", () => {
  const clock = initialClock();
  const seated = pose(clock).rotation.minuteLeaf;
  const { clampEnd, halfWidth: w } = jumper;
  const rest = Float32Array.of(
    -0.18,
    w,
    2.788,
    clampEnd,
    -w,
    2.838,
    clampEnd,
    w,
    2.838,
    clampEnd + 0.001,
    0,
    2.788,
    3.5,
    0,
    2.788,
    6.24,
    0,
    2.788
  );
  const xyz = rest.slice();
  const lift = new Map<number, Float32Array>();
  for (const beat of [0, 358, 359, 359.5, 360, 359.5, 359, 358, 0]) {
    clock.indicated = beat;
    const r = pose(clock).rotation;
    expect(r.minuteLeaf).toBe(seated);
    flexMinuteLeaf(rest, r.minuteJumper, xyz);
    expect(xyz.slice(0, 9)).toEqual(rest.slice(0, 9));
    expect(Math.abs(xyz[10])).toBeLessThan(1e-8);
    if (lift.has(beat)) expect(xyz).toEqual(lift.get(beat));
    lift.set(beat, xyz.slice());
  }
  const crest = lift.get(359)!;
  expect(crest[16]).toBeCloseTo(-0.01059, 5);
  expect(Math.abs(crest[13])).toBeLessThan(Math.abs(crest[16]) / 3);
  expect(Math.abs(xyz[16])).toBeLessThan(1e-8);
});

it("holds the same working clearance along the moving heel in both directions", () => {
  // Project the heel onto the deformed face, independently of the
  // beam formula. Match the 32 free sections of the exported blank.
  const root = pose(initialClock()).rotation.minuteLeaf;
  const stations = Array.from(
    { length: 33 },
    (_, i) => jumper.clampEnd + ((6.24 - jumper.clampEnd) * i) / 32
  );
  const rest = Float32Array.from(
    stations.flatMap((x) => [x, jumper.halfWidth, 0])
  );
  const xyz = rest.slice();
  for (let n = -128; n <= 128; n++) {
    const a = jumperAngle((tau * Math.abs(n)) / (30 * 128));
    flexMinuteLeaf(rest, a, xyz);
    const [x, y] = jumper.heel;
    const dx =
      jumper.axis[0] + x * Math.cos(a) - y * Math.sin(a) - jumper.root[0];
    const dy =
      jumper.axis[1] + x * Math.sin(a) + y * Math.cos(a) - jumper.root[1];
    const u = dx * Math.cos(root) + dy * Math.sin(root);
    const v = dy * Math.cos(root) - dx * Math.sin(root);
    let distance = Infinity;
    for (let i = 3; i < xyz.length; i += 3) {
      const x = xyz[i - 3],
        y = xyz[i - 2],
        sx = xyz[i] - x,
        sy = xyz[i + 1] - y;
      const f = Math.max(
        0,
        Math.min(1, ((u - x) * sx + (v - y) * sy) / (sx * sx + sy * sy))
      );
      distance = Math.min(distance, Math.hypot(u - x - f * sx, v - y - f * sy));
    }
    expect(distance - jumper.heelRadius).toBeCloseTo(0.006, 6);
  }
});
