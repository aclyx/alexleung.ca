import {
  advance,
  initialClock,
  keyless,
  pose,
  selectCrown,
  tau,
} from "../mechanism";

const pitch = tau / keyless.slidingLeaves;

it("reaches the same gap when reversing at a selector boundary between frames", () => {
  // Invert the cubic travel at the two play-adjusted departure planes.
  // The stem reaches these planes at 102.913 and 142.099 ms on pull.
  const leaveWind = 102.91309877323428;
  const leaveSetting = 142.09853913642192;
  function replay(fine: boolean) {
    const c = initialClock();
    c.speed = 900;
    selectCrown(c, true, 0);
    selectCrown(c, false, 320);
    let now = 640 - leaveSetting;
    advance(c, now);
    const span = leaveSetting - leaveWind;
    for (let pass = 0; pass < 2; pass++) {
      if (fine) for (let i = 1; i < span; i++) advance(c, now + i);
      advance(c, (now += span));
      if (pass === 0) selectCrown(c, true, now);
    }
    return pose(c).axial.stem;
  }
  // Without reselecting at the reversal, one schedule lands a whole
  // tooth away. Both would pass a comparison modulo the pinion pitch.
  expect(replay(true)).toBeCloseTo(replay(false), 10);
});

it("keeps the stem continuous when repeatedly reversing clear of both meshes", () => {
  const c = initialClock();
  c.speed = 900;
  selectCrown(c, true, 0);
  let now = 106;
  advance(c, now);
  for (let i = 0; i < 40; i++) {
    const before = pose(c);
    advance(c, (now += 25));
    const end = pose(c);
    // Aim no farther than half a pitch plus the motion of the incoming
    // setting wheel during this leg. The winding wheel is stationary.
    const roll = c.setting
      ? (Math.abs(end.rotation.settingGear - before.rotation.settingGear) *
          keyless.settingPair.teeth) /
        keyless.slidingLeaves
      : 0;
    expect(Math.abs(end.axial.stem - before.axial.stem)).toBeLessThanOrEqual(
      pitch / 2 + roll + 1e-10
    );
    selectCrown(c, !c.setting, now);
    expect(pose(c).axial).toEqual(end.axial);
  }
  expect(c.turns).toBe(0);
  expect(c.offset).toBe(0);
});
