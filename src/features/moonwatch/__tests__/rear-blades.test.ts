import {
  flexCamJumper,
  flexHammerSpring,
  pose,
  primerClock,
  rearLeafProfile,
  rearLeaves,
} from "../mechanism";

it.each<"camJumper" | "hammerSpring">(["camJumper", "hammerSpring"])(
  "clamps %s through both cam seats, restart and reset",
  (name) => {
    const lower = name === "camJumper";
    const toe = lower ? rearLeaves.camToe : rearLeaves.hammerToe;
    const bend = lower ? flexCamJumper : flexHammerSpring;
    const [x, y] = rearLeafProfile(lower)[0];
    const rest = Float32Array.from([
      x,
      y,
      0,
      toe[0] - rearLeaves.root[0],
      toe[1] - rearLeaves.root[1],
      0,
      -6,
      -4,
      0,
      toe[0] - rearLeaves.root[0] + rearLeaves.radius,
      toe[1] - rearLeaves.root[1],
      0,
    ]);
    const xyz = rest.slice();
    const samples = new Map<number, Float32Array>();
    const phases = [0, 0.1, 0.2, 0.25, 0.5, 0.74, 0.85, 1];
    let deflection = 0;
    for (const t of [...phases, ...phases.reverse()]) {
      const a = pose(primerClock(t)).rotation[name];
      bend(rest, a, xyz);
      // Only the circular end follows the angle about the screw.
      expect(xyz[0] * Math.cos(a) - xyz[1] * Math.sin(a)).toBeCloseTo(x, 6);
      expect(xyz[0] * Math.sin(a) + xyz[1] * Math.cos(a)).toBeCloseTo(y, 6);
      expect(xyz[3]).toBe(rest[3]);
      expect(xyz[4]).toBe(rest[4]);
      expect(Math.hypot(xyz[9] - xyz[3], xyz[10] - xyz[4])).toBeCloseTo(
        rearLeaves.radius,
        5
      );
      deflection = Math.max(
        deflection,
        Math.hypot(xyz[6] - rest[6], xyz[7] - rest[7])
      );
      if (samples.has(t)) expect(xyz).toEqual(samples.get(t));
      else samples.set(t, xyz.slice());
    }
    expect(deflection).toBeGreaterThan(0.001);
  }
);
