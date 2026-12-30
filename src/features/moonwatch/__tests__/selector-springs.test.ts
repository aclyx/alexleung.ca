import { flexSelectorSpring, initialClock, pose } from "../mechanism";

it("shares the angular stroke between both legs and the loop", () => {
  // Material stations at the fixed bend, the two ends of the
  // semicircle and the foot of the long leg in the exported profile.
  const rest = Float32Array.of(
    0.5265,
    -1.058,
    0,
    0.331,
    0,
    0,
    -0.331,
    0,
    0,
    -0.765,
    -3.22,
    0
  );
  const xyz = rest.slice();
  const clock = initialClock();
  for (const lift of [0, 0.5, 1, 0.3, 0.9, 0]) {
    const angle = pose({ ...clock, lift }).rotation.yokeSpring;
    flexSelectorSpring(rest, angle, xyz);
    const right = Math.atan2(xyz[4], xyz[3]);
    const left = Math.atan2(-xyz[7], -xyz[6]);
    // The viewer rotates the whole wire by angle. With rigid legs
    // the first two shares vanish and only the loop stretches.
    const shares = [angle + right, -left, left - right];
    for (const share of shares) expect(share / angle).toBeGreaterThan(0);
    expect(Math.abs((left - right) / Math.PI)).toBeLessThan(0.006);
    expect(xyz.slice(-3)).toEqual(rest.slice(-3));
  }
});
