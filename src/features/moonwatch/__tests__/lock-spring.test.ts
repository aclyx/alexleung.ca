import {
  flexLockSpring,
  lockHook,
  lockLeafPath,
  lockLeafSteps,
  pose,
  primerClock,
} from "../mechanism";

it("clamps the hour return through the lap and carries its hook on both lifts", () => {
  const rest = lockLeafPath(0);
  const span = rest.slice(0, lockLeafSteps + 1);
  const vertex = Float32Array.from(
    [...span, lockHook].flatMap(([x, y]) => [x, y, 0])
  );
  const xyz = vertex.slice();
  // Visit both driven lifts, then unwind the same positions. The mesh
  // and diagram are both in the frame of the rotating group.
  const phases = [0, 0.25, 0.48, 0.78, 0.91, 0.95, 1];
  let bending = 0;
  for (const t of [...phases, ...phases.reverse()]) {
    const { lockSpring: a } = pose(primerClock(t)).rotation;
    flexLockSpring(vertex, a, xyz);
    const path = lockLeafPath(a);
    for (let i = 0; i < span.length; i++) {
      const [x, y] = path[i];
      expect(x).toBe(xyz[3 * i]);
      expect(y).toBe(xyz[3 * i + 1]);
      if (i <= 2) {
        expect(x * Math.cos(a) - y * Math.sin(a)).toBeCloseTo(rest[i][0], 6);
        expect(x * Math.sin(a) + y * Math.cos(a)).toBeCloseTo(rest[i][1], 6);
      } else if (i === lockLeafSteps) {
        expect(path[i]).toEqual(rest[i]);
      } else bending = Math.max(bending, Math.abs(x - rest[i][0]));
    }
    expect(xyz.slice(-3)).toEqual(vertex.slice(-3));
  }
  expect(bending).toBeGreaterThan(0.01);
});
