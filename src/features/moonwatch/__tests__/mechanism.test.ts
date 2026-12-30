import {
  advance,
  angles,
  balanceRadius,
  balanceRibbon,
  beats,
  bladeSwing,
  boltPosition,
  brakeSwing,
  buttonTravel,
  calibre,
  camJumperAngle,
  camOutline,
  camTeeth,
  catchRibbon,
  chronoTeeth,
  chronoTip,
  clickAngle,
  clickArm,
  clickCapture,
  clickSpringAngle,
  clutchAngle,
  clutchDuration,
  clutchPivot,
  clutchState,
  contactRadius,
  couplingCenter,
  couplingRadius,
  crownStage,
  diagramFace,
  dialReading,
  dogFace,
  driveRadius,
  energy,
  escapementPhase,
  escapeTeeth,
  faceDistance,
  fingerRadius,
  fingerTip,
  foldFace,
  followerAngle,
  freeNotch,
  fullWind,
  fullyWound,
  gearOutline,
  hairspring,
  hammerDiagram,
  hammerLift,
  hammerSwing,
  heartOutline,
  heartReach,
  heartReset,
  hook,
  hookRadius,
  hookRegistration,
  hourFlat,
  hourHammerAngle,
  hourLink,
  hourSeatAngle,
  hourSlidePosition,
  hourSwing,
  impulseWindow,
  indexingMinute,
  indicatedElapsed,
  initialClock,
  inputAngle,
  inspectBeat,
  inspectMinute,
  jumperAngle,
  keyless,
  latch,
  leverPad,
  loads,
  lockAngle,
  lockHook,
  lockLink,
  lockPort,
  lockRamp,
  mainspringIndices,
  mainspringRibbon,
  minuteIndex,
  minuteInspection,
  minutesPerWind,
  motionWorks,
  mountReturnLeaf,
  notchPosition,
  notchRadius,
  pawlPivot,
  pawlPost,
  pawlPostRadius,
  pivots,
  plunger,
  pose,
  primerClock,
  push,
  pusherDirection,
  pusherDistance,
  reading,
  rearContact,
  rearLeaves,
  rearResetting,
  recordedSeconds,
  recorder,
  registers,
  releasesPerTurn,
  reserveSeconds,
  resetBrakeSwing,
  resetDuration,
  resetStroke,
  resetTime,
  returnPin,
  returnPinRadius,
  returnShape,
  returnStudRadius,
  runDown,
  runnerStep,
  runningLift,
  runningSeconds,
  selectCrown,
  selectorFit,
  selectorPosition,
  settingAngle,
  settingJumperCenter,
  settingPivot,
  settingSpringAngle,
  slideContact,
  springProfile,
  springRadius,
  springSpec,
  springTurns,
  startTravel,
  stopAngle,
  stopHalfThickness,
  stopHorn,
  stopLoaded,
  stopPivot,
  stopTipAt,
  swingRadius,
  switchArc,
  switchEdge,
  switchFace,
  switchHead,
  switchInput,
  switchPin,
  switchRadius,
  switchRest,
  tachymeterAngle,
  tachymeterLabels,
  tachymeterTicks,
  takeUp,
  tau,
  toothEntry,
  train,
  trainLevels,
  trainPinions,
  transferPhase,
  transmitting,
  tripAnchor,
  tripPost,
  turnCrown,
  wind,
  wireAngle,
  yokeAngle,
  yokeFace,
  yokePin,
  yokePivot,
  yokeReturn,
  yokeStudRadius,
  yokeTravel,
  type Speed,
} from "../mechanism";
import {
  chronographFitting,
  explosion,
  handPaths,
  initialView,
  isHand,
  openingOffset,
  rateFor,
  rateRows,
  runnerStudy,
  tracePath,
  trainRoute,
} from "../parts";

test("the underside keeps the runner in place until it is explicitly lifted", () => {
  const under = runnerStudy("under");
  const back = runnerStudy("back");
  const open = runnerStudy("lifted");
  expect(under.visible).toEqual(["levers", "finger", "runner", "transfer"]);
  expect(back.visible).toEqual(under.visible);
  expect(open.visible).toEqual(
    under.visible.filter((part) => part !== "runner")
  );
  expect(open.target).toEqual(under.target);
  expect(open.span).toBe(under.span);
  expect(open.highlight).toBe("finger");
});

it("opens seven groups from the outside in without reversing any layers", () => {
  const { layers } = explosion({ ...initialView, spread: 1 });
  expect(layers).toHaveLength(51);
  const starts = layers.filter(
    (layer, i) => !i || layer.z - layers[i - 1].z >= 5
  );
  expect(starts.map((layer) => layer.name)).toEqual([
    "Front crystal",
    "Chronograph seconds",
    "Black step dial",
    "Case and controls",
    "Balance stop",
    "Cam and clutch",
    "Caseback",
  ]);
  expect(openingOffset(layers[0].z, 0.25)).toBeLessThan(0);
  expect(openingOffset(2, 0.25)).toBe(0);
  for (const t of [0, 0.25, 0.5, 0.75, 1]) {
    const positions = layers.map(({ z }) => openingOffset(z, t));
    expect(positions).toEqual([...positions].sort((a, b) => a - b));
    if (t === 0) expect(positions.every((z) => z === 0)).toBe(true);
    if (t === 1) expect(positions).toEqual(layers.map(({ z }) => z));
  }
});

it("keeps linked parts together when opening a single exploded layer", () => {
  const view = { ...initialView, spread: 3 };
  const { layers, offsets } = explosion(view);
  const ids = layers.flatMap((a) => a.members);
  expect(ids).toHaveLength(102);
  expect(offsets.clickSpring).toBe(offsets.click);
  expect(offsets.click).toBe(offsets.ratchet);
  expect(Object.keys(offsets)).toHaveLength(ids.length);
  expect(offsets).not.toHaveProperty("resetScale");
  for (const part of layers) {
    const spaced = explosion({
      ...view,
      spaceAround: part.name,
      extraSpace: 24,
    }).offsets;
    // The GLB seats the shoe on the bridge and the split-eye fitting on
    // the arm. Both must separate from their mates for any selected layer.
    expect(spaced.upperLever).toBeGreaterThan(spaced.bridge);
    expect(spaced.arm).toBeGreaterThan(spaced.bridge);
    expect(spaced.upperLever).toBeGreaterThan(spaced.pawl);
    for (const id of ids)
      expect(spaced[id] - offsets[id]).toBeCloseTo(
        Math.sign(offsets[id] - offsets[part.members[0]]) * 24
      );
  }
  expect(offsets.crown).toBe(offsets.caseBand);
  expect(offsets.upperPusher).toBe(offsets.upperPusherRod);
  expect(offsets.hammer).toBe(offsets.hammerFeet);
  expect(offsets.camJumper).toBe(offsets.cam);
  expect(offsets.hammerSpring).toBeGreaterThan(offsets.hammer);
  expect(offsets.switchTail).toBeGreaterThan(offsets.hammerSpring);
  expect(offsets.switchTail).toBe(offsets.supports);
  expect(offsets.cam).toBe(offsets.camPivot);
  expect(offsets.balance).toBe(offsets.roller);
  expect(offsets.coil).toBeGreaterThan(offsets.barrel);
  expect(offsets.lid).toBeGreaterThan(offsets.coil);
  expect(offsets.ratchet).toBeGreaterThan(offsets.lid);
  expect(explosion({ ...view, frontGlass: false }).offsets).not.toHaveProperty(
    "frontGlass"
  );
});

it("removes the fixed housing without moving the controls or tying the crystals to it", () => {
  const view = { ...initialView, spread: 1.5, spaceAround: "Mainplate" };
  const housing = ["bezel", "caseBand", "rim", "upperSleeve", "lowerSleeve"];
  const assembled = explosion(view);
  for (const id of housing) expect(assembled.offsets).toHaveProperty(id);
  for (const frontGlass of [true, false]) {
    for (const rearGlass of [true, false]) {
      const { layers, offsets } = explosion({
        ...view,
        showCase: false,
        frontGlass,
        rearGlass,
      });
      const expected = { ...assembled.offsets };
      for (const id of housing) delete expected[id];
      if (!frontGlass) delete expected.frontGlass;
      if (!rearGlass) delete expected.rearGlass;
      expect(offsets).toEqual(expected);
      expect(layers.every((layer) => layer.members.length)).toBe(true);
      expect(
        layers.find((layer) => layer.name === "Crown and pushers")?.members
      ).toEqual(
        expect.arrayContaining([
          "crown",
          "stem",
          "upperPusher",
          "lowerPusher",
          "upperPusherRod",
          "lowerPusherRod",
        ])
      );
    }
  }
  const cutaways: Partial<typeof initialView>[] = [
    { dial: true },
    { section: "keyless" },
  ];
  for (const cutaway of cutaways) {
    expect(explosion({ ...view, ...cutaway, showCase: false })).toEqual(
      explosion({ ...view, ...cutaway })
    );
  }
});

it("separates only the parts shown in the dial and crown cutaways", () => {
  const view = { ...initialView, spread: 1 };
  const dial = explosion({ ...view, dial: true }).offsets;
  expect(Object.keys(dial)).toEqual([
    "sweep",
    "minute",
    "hour",
    "second",
    "minutes",
    "hours",
    "dial",
    "subplate",
  ]);
  expect(dial.dial).toBeLessThan(dial.subplate);
  const crown = explosion({ ...view, section: "keyless" }).offsets;
  expect(crown.crown).toBe(crown.stem);
  expect(crown).not.toHaveProperty("caseBand");
  expect(crown.barrel).toBeLessThan(crown.coil);
  expect(crown.coil).toBeLessThan(crown.arbor);
});

it("opens from dial to back in the same order in all three views", () => {
  const view = { ...initialView, spread: 1 };
  const { layers, offsets } = explosion(view);
  expect(new Set(layers.map((layer) => layer.name)).size).toEqual(
    layers.length
  );
  for (const chain of [
    "frontGlass bezel sweep minute hour second dial subplate dialSupport dialBlade settingBridge hourLock hourBridge hourRecorder hourWheel cannon plate",
    "settingBridge yoke settingGear plate stem balanceStop barrel coil lid windingWheel ratchet intermediate fourth third fork escapeBridge",
    "fourth escapeBridge balance center bridge intermediateBridge balanceCock coupling runner brake hammer works rim rearGlass",
    "fork escapeBridge roller balanceCock",
    "intermediate intermediateBridge drive",
    "cam upperLever hammer",
    "transfer runner hammerFeet",
    "counter minuteJumper hammerFeet works",
    "lowerPusherRod lid lowerLever bridge hammerBolt hammer works",
  ]) {
    const ids = chain.split(" ");
    for (let i = 1; i < ids.length; i++)
      expect(offsets[ids[i]]).toBeGreaterThan(offsets[ids[i - 1]]);
  }
  expect(offsets.hourLock).toBe(offsets.lockSpring);
  expect(offsets.balance).toBe(offsets.spring);
  expect(offsets.bridge).toBe(offsets.centerBridge);
  expect(offsets.barrel).toBe(offsets.hourClutch);
  expect(offsets.coupling).toBe(offsets.arm);
  expect(offsets.drive).toBe(offsets.coupling);
  expect(offsets.center).toBeGreaterThan(offsets.third);
  expect(offsets.runner).toBe(offsets.heart);
  expect(offsets.counter).toBe(offsets.minuteHeart);
  expect(offsets.tripSpring).toBeGreaterThan(offsets.upperLever);
  expect(offsets.resetTrip).toBeGreaterThan(offsets.tripSpring);
  expect(offsets.buttonScrews).toBeGreaterThan(offsets.resetTrip);
  for (const variant of [
    { dial: true },
    { section: "keyless" },
  ] satisfies Partial<typeof initialView>[]) {
    const cut = explosion({ ...view, ...variant }).offsets;
    for (const a of Object.keys(cut))
      for (const b of Object.keys(cut))
        expect(Math.sign(cut[a] - cut[b])).toBe(
          Math.sign(offsets[a] - offsets[b])
        );
  }
});

it("covers the full driving rim with each pinion and keeps the webs apart", () => {
  const meshes: readonly [
    keyof typeof trainLevels,
    keyof typeof trainPinions,
    number,
    number,
  ][] = [
    ["center", "third", 0.12, 0.15],
    ["third", "fourth", 0.15, 0.15],
    ["fourth", "intermediate", 0.15, 0.097],
  ];
  for (const [driver, driven, width, thickness] of meshes) {
    const [low, high] = trainPinions[driven];
    expect(low).toBeGreaterThan(trainLevels[driven] + thickness);
    expect(low).toBeLessThanOrEqual(trainLevels[driver]);
    expect(high).toBeGreaterThanOrEqual(trainLevels[driver] + width);
  }
});

it("keeps the DTK 25 and 31 wheel order through local separation", () => {
  const rims: readonly (keyof typeof trainLevels)[] = [
    "intermediate",
    "fourth",
    "third",
    "center",
  ];
  for (const part of explosion(initialView).layers) {
    if (!rims.some((wheel) => part.members.includes(wheel))) continue;
    for (const spread of [0, 0.1, 1, 3]) {
      const { offsets } = explosion({
        ...initialView,
        spread,
        spaceAround: part.name,
        extraSpace: spread === 0 ? 0 : 24,
      });
      const z = rims.map((wheel) => trainLevels[wheel] + offsets[wheel]);
      for (let i = 1; i < z.length; i++) {
        expect(z[i] - z[i - 1]).toBeGreaterThan(i === 1 ? 0.097 : 0.15);
      }
      expect(offsets.escape).toBe(offsets.intermediate);
    }
  }
});

it("keeps the correction when the arbor resumes driving the sleeve", () => {
  const c = initialClock(36);
  selectCrown(c, true, 0);
  advance(c, 400);
  const held = angles(c);
  turnCrown(c, 15, 450);
  advance(c, 1550);
  const adjusted = angles(c);
  expect(adjusted.center).toBe(held.center);
  expect(adjusted.cannon - held.cannon).toBeCloseTo(tau / 4);
  expect(adjusted.hour - held.hour).toBeCloseTo(tau / 48);
  selectCrown(c, false, 1550);
  advance(c, 901550);
  const running = angles(c);
  expect(running.center - adjusted.center).toBeCloseTo(tau / 4);
  expect(running.cannon - adjusted.cannon).toBeCloseTo(
    running.center - adjusted.center
  );
  selectCrown(c, true, 901550);
  expect(c.settingOrigin).toEqual(15);
});

it("runs at six beats a second independent of frame cadence", () => {
  const c = initialClock();
  for (const t of [4, 20, 801, 991, 995, 1000]) advance(c, t);
  expect(beats(runningSeconds(c))).toBe(6);
  expect(beats(0.16)).toBe(0);
  expect(angles(c).balance).toBeCloseTo(4.35 * Math.sin(0.02 * Math.PI));
  expect(angles({ ...c, releases: 0.98 }).balance).toBeCloseTo(0);
  expect(angles({ ...c, releases: 0.48 }).balance).toBeCloseTo(4.35);
  expect(angles({ ...c, releases: 1.48 }).balance).toBeCloseTo(-4.35);
});

it("conserves the train ratios and drives all three timekeeping hands", () => {
  const c = initialClock();
  const before = angles(c);
  advance(c, 3600000);
  const a = angles(c);
  expect(a.center).toBeCloseTo(tau);
  expect(a.third).toBeCloseTo(-8 * tau);
  expect(a.fourth).toBeCloseTo(60 * tau);
  expect(a.intermediate).toBeCloseTo(-225 * tau);
  expect(a.escape).toBeCloseTo(1350 * tau);
  expect(a.motion).toBeCloseTo(-tau / 3);
  expect(a.hourWheel).toBeCloseTo(tau / 12);
  expect(a.minute - before.minute).toBeCloseTo(tau);
  expect(a.hour - before.hour).toBeCloseTo(tau / 12);
  expect(a.second - before.second).toBeCloseTo(60 * tau);
  for (const pair of train)
    expect(pair.wheel / pair.pinion).toBeCloseTo(pair.ratio);
});

it("keeps the drive, fourth shaft and small seconds together through two full turns and a reset", () => {
  const c = initialClock(1);
  const offset = pose(c).rotation.second - pose(c).rotation.fourth;
  for (let i = 0; i <= 1440; i++) {
    const now = (i * 1000) / 12;
    if (i === 12 || i === 610) push(c, "toggle", now);
    if (i === 626) push(c, "reset", now);
    advance(c, now);
    const { drive, fourth, second } = pose(c).rotation;
    expect(drive).toBe(fourth);
    expect(second - drive).toBeCloseTo(offset, 10);
  }
  expect(pose(c).rotation.drive).toBeCloseTo(2 * tau, 9);
  expect(pose(c).rotation.runner).toBeCloseTo(0, 8);
});

it("meshes with the drive throughout clutch travel and engages the runner only at start", () => {
  for (const step of [0, 0.25, 0.5, 0.75, 1]) {
    const a = clutchAngle(step);
    const [x, y] = couplingCenter(step);
    expect(a).toBeCloseTo(Math.atan2(y, x - pivots.fourth[0]), 10);
    expect(y).toBeLessThan(0);
    expect(Math.hypot(x - pivots.fourth[0], y)).toBeCloseTo(
      couplingRadius + driveRadius
    );
    if (step < 1)
      expect(Math.hypot(x, y)).toBeGreaterThan(couplingRadius + driveRadius);
    else expect(Math.hypot(x, y)).toBeCloseTo(couplingRadius + driveRadius);
  }
});

it("stops, resumes, and resets elapsed time without stopping the train", () => {
  const c = initialClock();
  push(c, "toggle", 1000);
  push(c, "reset", 3000);
  expect(recordedSeconds(c)).toBe(2);
  expect(c.engaged).toBe(1);
  push(c, "toggle", 6000);
  const a = angles(c);
  advance(c, 50000);
  expect(angles(c).runner).toBe(a.runner);
  expect(angles(c).fourth).toBeGreaterThan(a.fourth);
  expect(c.engaged).toBe(0);
  push(c, "toggle", 50000);
  push(c, "toggle", 105000);
  expect(reading(recordedSeconds(c))).toEqual({ time: "00:01:00", tick: 0 });
  expect(angles(c).counter).toBeCloseTo(tau / 30);
  expect(angles(c).hours).toBeCloseTo(tau / 720);
  push(c, "reset", 106000);
  expect(recordedSeconds(c)).toBe(0);
  expect(runningSeconds(c)).toBe(106);
  expect(c.status).toBe("Ready");
});

it("applies speed and pause to both clock and stopwatch", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  c.speed = 60;
  advance(c, 60000);
  c.paused = true;
  advance(c, 70000);
  c.paused = false;
  c.speed = 0.1;
  advance(c, 75000);
  expect(runningSeconds(c)).toBeCloseTo(3600.5, 10);
  // At 60×, the open part of the first throw spans 39 whole beats.
  expect(reading(recordedSeconds(c))).toEqual({ time: "00:59:54", tick: 0 });
});

it("uses the 3861 beat rate and register periods", () => {
  const clock = initialClock();
  push(clock, "toggle", 0);
  expect(beats(3600)).toBe(21600);
  expect(calibre.frequency).toBe(3);
  const start = angles(clock);
  advance(clock, 60000);
  expect(angles(clock).runner).toBeCloseTo(tau);
  expect(angles(clock).second - start.second).toBeCloseTo(tau);
  advance(clock, 1800000);
  expect(angles(clock).counter).toBeCloseTo(tau);
  advance(clock, 43200000);
  expect(angles(clock).hours).toBeCloseTo(tau);
  expect(angles(clock).hour - start.hour).toBeCloseTo(tau);
});

it("stops both indications at the nominal 50-hour reserve even across a long frame", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  c.speed = 60;
  advance(c, 3001000);
  expect(reserveSeconds(c)).toBe(0);
  expect(runningSeconds(c)).toBe(50 * 3600);
  expect(recordedSeconds(c)).toBe(runningSeconds(c) - 39 / 6);
  expect(c.paused).toBe(true);
  const stopped = angles(c);
  advance(c, 3010000);
  wind(c, 3020000);
  expect(angles(c)).toEqual(stopped);
  advance(c, 3021000);
  expect(recordedSeconds(c)).toBe(50 * 3600 - 39 / 6 + 60);
  // Only four turns have reached the ratchet.
  expect(reserveSeconds(c)).toBeCloseTo(4 * minutesPerWind * 60 - 60);
});

it("fits the proposed gear pairs to their axes", () => {
  const axes = [
    pivots.barrel,
    pivots.center,
    pivots.third,
    pivots.fourth,
    pivots.intermediate,
    pivots.escape,
  ];
  const distance = ([x, y]: readonly number[], [u, v]: readonly number[]) =>
    Math.hypot(x - u, y - v);
  train.forEach(({ wheel, pinion, teeth, leaves }, i) => {
    expect(wheel + pinion).toBeCloseTo(distance(axes[i], axes[i + 1]), 8);
    expect(wheel / teeth).toBeCloseTo(pinion / leaves, 8);
  });
  for (const a of motionWorks)
    expect(a.wheel + a.pinion).toBeCloseTo(
      distance(pivots.center, pivots.motion),
      8
    );
  expect(minuteIndex.pinion + minuteIndex.wheel).toBeCloseTo(
    distance(pivots.counter, pivots.transfer),
    8
  );
  expect(driveRadius / couplingRadius).toBeCloseTo(
    chronoTeeth.drive / chronoTeeth.coupling
  );
  expect(recorder.wheel + recorder.pinion).toBeCloseTo(
    distance(pivots.barrel, pivots.hourRecorder),
    8
  );
  expect(distance(pivots.counter, pivots.barrel)).toBeGreaterThan(
    train[0].wheel + 1
  );
});
it("releases one half of an escape tooth per beat in the proposed train", () => {
  const c = initialClock();
  advance(c, 155);
  expect(angles(c).escape).toBe(0);
  advance(c, (1000 * 0.98) / 6);
  expect(angles(c).escape).toBeCloseTo(tau / (4 * escapeTeeth), 8);
  advance(c, 167);
  expect(angles(c).escape).toBeCloseTo(tau / (2 * escapeTeeth), 10);
  advance(c, (1000 * escapeTeeth) / calibre.frequency);
  expect(angles(c).escape).toBeCloseTo(tau, 10);
});
it("seats each long tooth, reverses through draw and advances the same train", () => {
  const c = initialClock(36);
  push(c, "toggle", 0);
  for (let n = 1; n <= 16; n++) {
    const at = (beat: number) => {
      advance(c, (beat * 1000) / 6);
      return pose(c).rotation;
    };
    const a = at(n + 0.95);
    const b = at(n + 0.96032);
    expect(escapementPhase(c).unlocking).toBe(true);
    expect(a.escape - b.escape).toBeGreaterThan(n % 2 ? 0.0002 : 0.000015);
    expect(a.escape - b.escape).toBeLessThan(n % 2 ? 0.00022 : 0.000017);
    expect(
      a.escape - b.escape + 6 * (a.intermediate - b.intermediate)
    ).toBeCloseTo(0, 10);
    expect((a.escape - b.escape) / (a.fourth - b.fourth)).toBeCloseTo(22.5, 7);
    expect(b.sweep - a.sweep).toBeCloseTo(b.fourth - a.fourth, 10);
    expect(b.hours - a.hours).toBeCloseTo((b.sweep - a.sweep) / 720, 10);
    expect(reading(indicatedElapsed(c)).tick).toBe(n % 6);
    const z = at(n + 1);
    expect(z.escape - a.escape).toBeCloseTo(tau / 16, 9);
    expect(z.sweep - a.sweep).toBeCloseTo(tau / 360, 9);
  }
});

it("preserves the last completed tick when rendering skips a lock", () => {
  for (const n of [1, 6, 359, 360, 21600]) {
    const c = initialClock(36);
    push(c, "toggle", 0);
    const t = ((n + 0.96032) * 1000) / 6;
    const fine = { ...c };
    advance(fine, (n * 1000) / 6);
    advance(c, t);
    advance(fine, t);
    expect(indicatedElapsed(c)).toBeCloseTo(n / 6, 8);
    expect(indicatedElapsed(c)).toBeCloseTo(indicatedElapsed(fine), 9);
    expect(dialReading(c)).toBe(dialReading(fine));
    expect(c.recorded).toBeLessThan(n);
    expect(c.recorded).toBeCloseTo(fine.recorded, 9);
  }
});

it.each([359.9999, 360.96032, 360.96041])(
  "seeks the next index through release at beat %s",
  (phase) => {
    const c = initialClock(36);
    push(c, "toggle", 0);
    const t = (phase * 1000) / 6;
    advance(c, t);
    expect(indexingMinute(c)).toBe(false);
    inspectMinute(c, t);
    expect(c.recorded).toBeCloseTo(719, 8);
    expect(indexingMinute(c)).toBe(true);
    inspectMinute(c, t);
    expect(c.recorded).toBeCloseTo(720, 8);
    expect(indexingMinute(c)).toBe(false);
  }
);
it("holds the index when the driving finger backs off the incoming flank", () => {
  const c = initialClock(36);
  push(c, "toggle", 0);
  for (let n = 353; n < 360; n++) {
    advance(c, (n * 1000) / 6);
    const held = pose(c).rotation;
    advance(c, ((n + 0.96032) * 1000) / 6);
    const r = pose(c).rotation;
    expect(r.finger).toBeLessThan(held.finger);
    expect(r.counter).toBeCloseTo(held.counter, 9);
    expect(r.transfer).toBeCloseTo(held.transfer, 9);
    expect(r.minuteJumper).toBeCloseTo(held.minuteJumper, 9);
  }
});

it("pauses on consecutive unlocking faces without changing the rate", () => {
  const c = initialClock(36);
  for (const direct of [true, false, true]) {
    inspectBeat(c, "Unlock", 0);
    expect(c.paused).toBe(true);
    expect(escapementPhase(c)).toMatchObject({
      locked: false,
      unlocking: true,
      direct,
    });
  }
});

it("fits the two candidate periods without changing the seconds shaft", () => {
  const c = initialClock();
  advance(c, 16000);
  const a = angles(c);
  expect(a.fourth / tau).toBeCloseTo(16 / 60, 10);
  expect(train[4]).toMatchObject({ teeth: 78, leaves: 13 });
  expect(a.intermediate / tau).toBeCloseTo(-1, 10);
  expect(a.escape / tau).toBeCloseTo(6, 10);
  expect(beats(runningSeconds(c))).toBe(96);
  expect(
    train[3].teeth * a.fourth + train[3].leaves * a.intermediate
  ).toBeCloseTo(0, 9);
  expect(
    train[4].teeth * a.intermediate + train[4].leaves * a.escape
  ).toBeCloseTo(0, 9);
});

it("conserves tooth passage at the crown in both directions of setting", () => {
  const c = initialClock(36);
  turnCrown(c, 1, 0);
  advance(c, 500);
  const w = pose(c);
  expect(w.axial.windingPinion * keyless.windingLeaves).toBeCloseTo(
    w.rotation.windingWheel * keyless.windingPair.teeth,
    9
  );
  selectCrown(c, true, 700);
  advance(c, 1120);
  const start = pose(c);
  expect(Math.abs(start.axial.crown - w.axial.crown)).toBeLessThanOrEqual(
    Math.PI / keyless.slidingLeaves
  );
  const phase =
    (start.axial.crown * keyless.slidingLeaves +
      start.rotation.settingGear * keyless.settingPair.teeth) /
    tau;
  expect(phase).toBeCloseTo(Math.round(phase), 10);
  let now = 1200;
  for (const minutes of [15, -30, 1, 14]) {
    const before = pose(c);
    turnCrown(c, minutes, now);
    now += 2000;
    advance(c, now);
    const after = pose(c);
    const turn = after.axial.crown - before.axial.crown;
    expect(turn / tau).toBeCloseTo(minutes / 60, 10);
    expect(after.axial.slidingPinion).toEqual(after.axial.crown);
    expect(after.axial.stem).toEqual(after.axial.crown);
    expect(after.axial.windingPinion).toEqual(w.axial.windingPinion);
    expect(-turn * keyless.slidingLeaves).toBeCloseTo(
      (after.rotation.settingGear - before.rotation.settingGear) *
        keyless.settingPair.teeth,
      9
    );
    expect(after.rotation.ratchet).toEqual(start.rotation.ratchet);
  }
  expect(pose(c).axial.crown).toBeCloseTo(start.axial.crown, 10);
});

it("advances the transfer one tooth on each completed minute", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  advance(c, 58000);
  expect(angles(c).transfer).toBeCloseTo(0);
  expect(angles(c).counter).toBe(0);
  advance(c, 60000);
  expect(angles(c).transfer).toBeCloseTo(-tau / 20);
  expect(angles(c).counter).toBeCloseTo(tau / 30);
  advance(c, 1800000);
  expect(angles(c).transfer).toBeCloseTo((-30 * tau) / 20);
  expect(angles(c).counter).toBeCloseTo(tau);
});
it("decouples the 12 hour recorder from the timekeeping motion works", () => {
  const c = initialClock();
  c.speed = 60;
  push(c, "toggle", 0);
  // Compare from the first fully open stop, including departure.
  advance(c, 720000);
  push(c, "toggle", 720000);
  advance(c, 720200);
  const a = angles(c);
  expect(a.hourRecorder).toBeCloseTo(
    (tau * (43200 - (39 - 32) / 6)) / 43200,
    10
  );
  expect(a.hours).toBeCloseTo(a.hourRecorder);
  expect(a.hourClutch).toBeCloseTo(
    a.barrel + ((39 + 72 - 32) * tau) / releasesPerTurn,
    10
  );
  expect(a.hourRecorder * recorder.leaves).toBeCloseTo(
    -a.hourClutch * recorder.teeth
  );
  advance(c, 780200);
  const b = angles(c);
  expect(b.hourRecorder).toBe(a.hourRecorder);
  expect(b.hourWheel - a.hourWheel).toBeCloseTo(tau / 12);
  push(c, "reset", 780200);
  expect(angles(c).hourRecorder).toBeCloseTo(0);
  expect(angles(c).hourWheel).toBe(b.hourWheel);
});

it("keeps the split pivot in the service-photo range while preserving both coupling stops", () => {
  const [px, py] = clutchPivot;
  const d = Math.hypot(px - pivots.fourth[0], py - pivots.fourth[1]);
  // At this scale one pixel on each end of the measured span contributes
  // about 0.06 mm. Use the four service views as one sequence.
  expect(d).toBeGreaterThan(4.49);
  expect(d).toBeLessThan(4.71);
  expect((Math.abs(clutchAngle(1) - clutchAngle(0)) * 360) / tau).toBeCloseTo(
    2.1,
    9
  );
  const [x, y] = couplingCenter(0);
  const radius = Math.hypot(x - px, y - py);
  for (let k = 0; k <= 128; k++) {
    const [u, v] = couplingCenter(k / 128);
    expect(Math.hypot(u - px, v - py)).toBeCloseTo(radius, 10);
    expect(
      Math.abs(Math.hypot(u - pivots.fourth[0], v) - swingRadius)
    ).toBeLessThan(0.0005);
  }
});

it("rolls around the drive and changes state only at the ends of travel", () => {
  const c = initialClock();
  expect(clutchState(c)).toBe("Disengaged");
  push(c, "toggle", 0);
  expect(clutchState(c)).toBe("Engaging");
  let previous = 0;
  for (let step = 1; step <= 20; step++) {
    advance(c, step * 10);
    const {
      coupling: [x, y],
      rotation: a,
    } = pose(c);
    expect(a.arm).toBeLessThanOrEqual(previous);
    previous = a.arm;
    if (step <= 2) expect(a.arm).toBeCloseTo(0, 10);
    if (step === 10) expect(a.arm).toBeCloseTo(-yokeTravel / 2, 10);
    if (step >= 18) expect(a.arm).toBeCloseTo(-yokeTravel, 10);
    const [u, v] = couplingCenter(0);
    const [px, py] = clutchPivot;
    expect(x - px).toBeCloseTo(
      (u - px) * Math.cos(a.arm) - (v - py) * Math.sin(a.arm),
      10
    );
    expect(y - py).toBeCloseTo(
      (u - px) * Math.sin(a.arm) + (v - py) * Math.cos(a.arm),
      10
    );
    expect(a.coupling * couplingRadius + a.drive * driveRadius).toBeCloseTo(
      (clutchAngle(c.engaged) - clutchAngle(0)) * swingRadius,
      10
    );
    expect(clutchState(c)).toBe(step < 20 ? "Engaging" : "Engaged");
  }
  push(c, "toggle", 200);
  expect(c.pending).toBe("toggle");
  advance(c, 579);
  expect(clutchState(c)).toBe("Engaged");
  advance(c, 580);
  expect(c.status).toBe("Stopped");
  expect(c.pending).toBeNull();
  advance(c, 680);
  expect(c.engaged).toBeCloseTo(0.5);
  expect(clutchState(c)).toBe("Disengaging");
  advance(c, 780);
  expect(clutchState(c)).toBe("Disengaged");
});

it("carries one drive turn to the runner through the same 60 coupling teeth", () => {
  expect(chronoTeeth).toMatchObject({ drive: 80, coupling: 60, runner: 160 });
  expect(runnerStep).toBe(2);
  const c = initialClock();
  push(c, "toggle", 0);
  advance(c, 1000);
  const start = pose(c).rotation;
  // Three revolutions of the drive return all three wheels to the same phase.
  for (let beat = 1; beat <= 1080; beat++) {
    advance(c, 1000 + (beat * 1000) / 6);
    const a = pose(c).rotation;
    const drive = (a.drive - start.drive) / tau;
    const teeth = (-(a.coupling - start.coupling) * 60) / tau;
    const gaps = ((a.runner - start.runner) * 160) / tau;
    expect(teeth).toBeCloseTo(drive * 80, 8);
    expect(gaps).toBeCloseTo(teeth * 2, 8);
  }
  expect((pose(c).rotation.sweep - start.sweep) / tau).toBeCloseTo(3, 8);
});

it("chooses the same runner tooth at a half-pitch across frame cadences", () => {
  // Invert the smooth part of the impulse. At entry the fourth wheel
  // has advanced 1 + 1/8 degrees, exactly half a fine runner pitch.
  const part = 0.5 - Math.sin(Math.asin(1 - 2 / 8) / 3);
  const entry = ((2 - impulseWindow * (1 - part)) * 1000) / 6;
  const press = entry - 1000 * clutchDuration * toothEntry;
  const half = Math.PI / chronoTeeth.runner;
  for (const extra of [-0.001, 0, 0.001]) {
    const run = (fps: number) => {
      const c = initialClock();
      const t = press + extra;
      push(c, "toggle", t);
      const step = 1000 / fps;
      for (let n = 1; n * step < 200; n++) advance(c, t + n * step);
      advance(c, t + 200);
      return c;
    };
    const single = run(1);
    for (const fps of [60, 75, 144]) {
      const fine = run(fps);
      expect(Math.abs(fine.rimOffset)).toBeLessThanOrEqual(half);
      expect(fine.rimOffset).toBeCloseTo(single.rimOffset, 12);
      expect(fine.recorded).toBeCloseTo(single.recorded, 12);
    }
    if (!extra) expect(single.rimOffset).toBeCloseTo(-half, 12);
    // A microsecond on either side still selects opposite spaces.
    expect(Math.sign(single.rimOffset)).toBe(extra < 0 ? 1 : -1);
  }
});

it("keeps the runner on the fourth wheel's beat after off-beat starts and resumes", () => {
  const c = initialClock();
  push(c, "toggle", 120);
  advance(c, 167);
  expect(beats(recordedSeconds(c))).toBe(0);
  expect(indicatedElapsed(c)).toBe(0);
  expect(pose(c).rotation.sweep).toBe(0);
  advance(c, 320);
  expect(beats(indicatedElapsed(c))).toBe(0);
  advance(c, 334);
  expect(beats(indicatedElapsed(c))).toBe(1);
  push(c, "toggle", 831);
  advance(c, 1031);
  const held = pose(c).rotation;
  advance(c, 1772);
  const idle = pose(c).rotation;
  expect(idle.runner).toBe(held.runner);
  expect(idle.drive).toBeGreaterThan(held.drive);
  expect(idle.coupling).not.toBe(held.coupling);
  push(c, "toggle", 1772);
  expect(Math.abs(c.rimOffset)).toBeLessThanOrEqual(
    Math.PI / chronoTeeth.runner
  );
  for (let step = 1; step <= 360; step++) {
    advance(c, 1772 + (step * 1000) / 6);
    const a = pose(c).rotation;
    // While the carrier swings, the contact normal moves on both rims.
    const [x, y] = couplingCenter(c.engaged),
      [u, v] = couplingCenter(1);
    const roll =
      Math.atan2(y, x) -
      Math.atan2(v, u) -
      clutchAngle(c.engaged) +
      clutchAngle(1);
    const difference =
      ((a.runner - a.drive) * chronoTeeth.runner -
        roll * (chronoTeeth.runner + chronoTeeth.coupling * runnerStep)) /
      tau;
    expect(difference).toBeCloseTo(Math.round(difference), 8);
    expect(a.finger).toBeCloseTo(a.sweep);
    expect(a.lid).toBe(a.barrel);
  }
  expect(beats(recordedSeconds(c))).toBe(363);
  push(c, "toggle", 62000);
  push(c, "reset", 62300);
  expect(c.pending).toBe("reset");
  const stopped = pose(c).rotation;
  expect(stopped.runner - stopped.sweep).toBeCloseTo(tau / 1440, 9);
  advance(c, 62350);
  // The queued Reset drops one whole turn from the displayed angles.
  // The rim must keep its quarter-degree offset while the brake holds it.
  const onset = pose(c).rotation;
  expect(onset.runner).toBeCloseTo(stopped.runner - tau, 9);
  expect(onset.sweep).toBeCloseTo(stopped.sweep - tau, 9);
  advance(c, 62900);
  expect(pose(c).rotation.runner).toBe(0);
  expect(c.rimOffset).toBe(0);
  expect(clutchState(c)).toBe("Disengaged");
});

it("keeps the fine rim still until the brake lifts on a loaded restart", () => {
  for (const speed of [0.01, 0.1, 1, 60, 900] satisfies Speed[]) {
    const c = initialClock();
    push(c, "toggle", 0);
    const stop = (357 * 1000) / 6;
    push(c, "toggle", stop);
    const resume = stop + 1000;
    advance(c, resume);
    const held = pose(c).rotation;
    expect(held.brake).toBe(0);
    expect(held.counter).toBeGreaterThan(0);
    expect(held.counter).toBeLessThan(tau / 60);
    c.speed = speed;
    push(c, "toggle", resume);
    const once = { ...c, work: { ...c.work } };
    const at = (ms: number) => resume + ms / Math.min(speed, 1);
    for (const ms of [4, 12, 23, 24, 40, 75, 100]) {
      advance(c, at(ms));
      const r = pose(c).rotation;
      expect(transmitting(c)).toBe(false);
      if (ms <= 24) {
        expect(r.brake).toBeCloseTo(0, 12);
        expect(r.runner).toBeCloseTo(held.runner, 12);
      } else expect(r.brake).toBeGreaterThan(0);
      for (const part of [
        "heart",
        "finger",
        "sweep",
        "counter",
        "transfer",
      ] satisfies (keyof typeof held)[])
        expect(r[part]).toBe(held[part]);
    }
    for (const w of [once, c]) advance(w, at(200));
    const r = pose(c).rotation;
    expect(r.runner).toBeCloseTo(pose(once).rotation.runner, 9);
    const pitch = ((r.runner - r.drive) * chronoTeeth.runner) / tau;
    expect(pitch).toBeCloseTo(Math.round(pitch), 8);
  }
});

it("transmits the last drive beats until the tooth tips separate", () => {
  const c = initialClock();
  c.speed = 60;
  push(c, "toggle", 0);
  push(c, "toggle", 1000);
  const atStop = pose(c).rotation;
  advance(c, 1050);
  expect(runningSeconds(c)).toBeCloseTo(63, 10);
  const leaving = pose(c);
  const arbor =
    leaving.rotation.coil - springProfile(leaving.compaction).turns * tau;
  expect(arbor).toBeCloseTo(-(14.5 + 300 / 43) * tau, 8);
  const reach = chronoTip("coupling") + chronoTip("runner");
  expect(Math.hypot(...couplingCenter(toothEntry))).toBeCloseTo(reach, 12);
  advance(c, 1090);
  expect(Math.hypot(...couplingCenter(c.engaged))).toBeLessThan(reach);
  expect(transmitting(c)).toBe(true);
  for (let t = 1090; t <= 1120; t++) {
    const sample = { ...c };
    advance(sample, t);
    const r = pose(sample).rotation;
    const clear = Math.hypot(...couplingCenter(sample.engaged)) > reach;
    expect(clear).toBe(t >= 1091);
    const beatsInMotion = Math.floor((t - 1000) * 0.36 + 1e-8);
    expect(r.drive - atStop.drive).toBeCloseTo((tau * beatsInMotion) / 360, 10);
    expect(r.sweep - atStop.sweep).toBeCloseTo(
      (tau * Math.min(32, beatsInMotion)) / 360,
      10
    );
    expect((r.hours - atStop.hours) * 720).toBeCloseTo(
      r.sweep - atStop.sweep,
      10
    );
  }
  push(c, "reset", 1090);
  expect(c.engaged).toBeCloseTo(0.55);
  expect(c.pending).toBe("reset");
  advance(c, 1349);
  expect(c.pending).toBe("reset");
  expect(c.hammer).toBe(0);
  advance(c, 1350);
  expect(c.pending).toBeNull();
  expect(c.engaged).toBe(0);
  expect(c.hammer).toBe(1);
  advance(c, 1940);
  expect(pose(c).rotation.runner).toBe(0);
});

it("centers the register openings and their matching hands on the same axes", () => {
  expect(registers.map((r) => r.axis)).toEqual([
    pivots.fourth,
    pivots.counter,
    pivots.hourRecorder,
  ]);
  expect(registers.map((r) => r.marks)).toEqual([12, 30, 12]);
  for (const { axis } of registers)
    expect(Math.hypot(...axis)).toBeCloseTo(pivots.fourth[0]);
});

it("moves the crown wheel and ratchet, stops at full wind and keeps the nominal time", () => {
  const c = initialClock(36);
  const start = pose(c);
  turnCrown(c, 1, 0);
  advance(c, 500);
  const end = pose(c);
  expect(reserveSeconds(c)).toBeCloseTo(36 * 3600 + 60 * minutesPerWind - 0.5);
  expect(end.axial.crown).toBeCloseTo(tau);
  expect(end.axial.windingPinion).toEqual(end.axial.crown);
  expect(end.rotation.ratchet).toBeCloseTo((-tau * 14) / 56);
  expect(end.rotation.windingWheel * keyless.windingPair.ratio).toBeCloseTo(
    -end.rotation.ratchet
  );
  expect(end.compaction).toBeGreaterThan(start.compaction);
  expect(c.offset).toBe(0);
  turnCrown(c, 70, 500);
  expect(reserveSeconds(c)).toBeCloseTo(36 * 3600 + 60 * minutesPerWind - 0.5);
  const target = c.turnsTarget;
  turnCrown(c, 5, 500);
  expect(c.turnsTarget).toEqual(target);
  advance(c, 4500);
  expect(c.turns).toBe(Math.floor(target * 14) / 14);
  expect(fullyWound(c)).toBe(true);
  expect(reserveSeconds(c)).toBeCloseTo(36 * 3600 + (109 / 14) * 6450 - 4.5);
});

it("hacks the balance and sets the hands without changing the stopwatch or reserve", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  const beforePull = pose(c).translation;
  selectCrown(c, true, 2530);
  advance(c, 2850);
  const reading = dialReading(c);
  const a = pose(c);
  const held = [runningSeconds(c), recordedSeconds(c), reserveSeconds(c)];
  turnCrown(c, 15, 3000);
  advance(c, 5500);
  const b = pose(c);
  expect([runningSeconds(c), recordedSeconds(c), reserveSeconds(c)]).toEqual(
    held
  );
  expect(b.rotation.balance).toBe(a.rotation.balance);
  expect(b.rotation.sweep).toBe(a.rotation.sweep);
  expect(b.rotation.second).toBe(a.rotation.second);
  expect(b.rotation.minute - a.rotation.minute).toBeCloseTo(tau / 4);
  expect(b.rotation.hour - a.rotation.hour).toBeCloseTo(tau / 48);
  expect(b.rotation.cannon - a.rotation.cannon).toBeCloseTo(tau / 4);
  expect(b.rotation.ratchet).toBe(a.rotation.ratchet);
  expect(b.translation.crown[0]).toBeLessThan(beforePull.crown[0]);
  expect(b.translation.slidingPinion[0]).toBeGreaterThan(
    beforePull.slidingPinion[0]
  );
  expect(
    b.rotation.settingIdler * keyless.settingPair.leaves +
      b.rotation.motion * motionWorks[0].teeth
  ).toBeCloseTo(0);
  expect(
    b.rotation.settingGear * keyless.settingPair.teeth +
      b.rotation.settingIdler * keyless.settingPair.leaves
  ).toBeCloseTo(0);
  turnCrown(c, -15, 5600);
  advance(c, 6600);
  expect(dialReading(c)).toBe(reading);
  selectCrown(c, false, 6700);
  advance(c, 7700);
  expect(recordedSeconds(c)).toBe(held[1] + 1);
  expect(pose(c).translation.crown).toEqual(beforePull.crown);
});

it("keeps the rotating blade on the shoe and the connector in its moving socket", () => {
  const c = initialClock();
  const [ux, uy] = pusherDirection(1);
  const [ox, oy] = pivots.operating;
  const idle = pose(c);
  for (const time of [0, 1000, 2000]) {
    const reset = time === 2000;
    push(c, reset ? "reset" : "toggle", time);
    let previous = 0;
    for (let ms = 0; ms <= 580; ms += 5) {
      advance(c, time + ms);
      const { translation: t, rotation: r } = pose(c);
      const dx = t.upperPusher[0] - idle.translation.upperPusher[0];
      const dy = t.upperPusher[1] - idle.translation.upperPusher[1];
      const travel = -dx * ux - dy * uy;
      expect(t.upperPusher).toEqual(t.upperPusherRod);
      expect(dx * uy - dy * ux).toBeCloseTo(0, 9);
      if (ms <= clutchDuration * 1000)
        expect(travel).toBeGreaterThanOrEqual(previous - 1e-10);
      else expect(travel).toBeLessThanOrEqual(previous + 1e-10);
      previous = travel;
      if (ms === clutchDuration * 1000 || reset)
        expect(travel).toBeCloseTo(reset ? 0 : startTravel, 9);

      // Reconstruct points from the displayed blade pivot and angle.
      // Only the shoe follows the plunger's straight line.
      const cos = Math.cos(r.upperLever),
        sin = Math.sin(r.upperLever);
      const onBlade = ([x, y]: readonly number[]) => [
        t.upperLever[0] + (x - ox) * cos - (y - oy) * sin,
        t.upperLever[1] + (x - ox) * sin + (y - oy) * cos,
      ];
      const [padX, padY] = onBlade(leverPad);
      expect(padX).toBeCloseTo(leverPad[0] + dx, 9);
      expect(padY).toBeCloseTo(leverPad[1] + dy, 9);
      const offset = pusherDistance - plunger.radius;
      expect(
        Math.hypot(
          t.upperPusherRod[0] - ux * offset - padX,
          t.upperPusherRod[1] - uy * offset - padY
        )
      ).toBeCloseTo(contactRadius, 9);
      const [x, y] = onBlade(pawlPivot);
      expect(t.pawl[0]).toBeCloseTo(x, 9);
      expect(t.pawl[1]).toBeCloseTo(y, 9);
      expect(r.upperLever).toBeCloseTo((bladeSwing * travel) / startTravel, 9);
      if (!reset && ms === clutchDuration * 1000) {
        expect(r.upperLever).toBeLessThan(0);
        expect(Math.sign(r.pawl)).toBe(time === 0 ? 1 : -1);
      }
    }
    const { translation, rotation } = pose(c);
    expect(translation.upperPusher).toEqual(idle.translation.upperPusher);
    expect(translation.upperLever).toEqual(pivots.operating);
    expect(translation.pawl).toEqual(pawlPivot);
    expect(rotation.upperLever).toBeCloseTo(0, 10);
    expect(rotation.pawl).toBeCloseTo(0, 10);
    expect(rotation.resetTrip).toBeCloseTo(idle.rotation.resetTrip, 10);
  }
});

it("picks up the correct switch tooth, then clears it as the cam finishes indexing", () => {
  const c = initialClock();
  for (const time of [0, 1000]) {
    push(c, "toggle", time);
    const [x, y] = time === 0 ? camTeeth.start : camTeeth.stop;
    let contacts = 0;
    for (let ms = 24; ms <= 200; ms += 2) {
      advance(c, time + ms);
      const { rotation: r, translation: t } = pose(c);
      const u =
        pivots.cam[0] + x * Math.cos(r.cam) - y * Math.sin(r.cam) - t.pawl[0];
      const v =
        pivots.cam[1] + x * Math.sin(r.cam) + y * Math.cos(r.cam) - t.pawl[1];
      const angle = dogFace.angle + r.pawl;
      const along = v * Math.cos(angle) - u * Math.sin(angle);
      const gap =
        u * Math.cos(angle) +
        v * Math.sin(angle) -
        dogFace.reach -
        camTeeth.radius -
        camTeeth.bevel;
      expect(along).toBeGreaterThan(dogFace.near);
      expect(along).toBeLessThan(dogFace.far);
      expect(gap).toBeGreaterThanOrEqual(camTeeth.gap - 1e-8);
      if (r.upperLever > bladeSwing + 1e-9) {
        expect(gap).toBeCloseTo(camTeeth.gap, 8);
        contacts++;
      }
      if (ms === 200) expect(gap).toBeGreaterThan(camTeeth.gap);
    }
    expect(contacts).toBeGreaterThan(50);
  }
});

it("returns the upper plunger while the cam stays indexed and only trips reset after stop", () => {
  const c = initialClock();
  const start = pose(c);
  push(c, "toggle", 0);
  advance(c, 150);
  const pressed = pose(c);
  expect(pressed.translation.upperPusher[0]).toBeGreaterThan(
    start.translation.upperPusher[0]
  );
  expect(pressed.translation.lowerPusher).toEqual(
    start.translation.lowerPusher
  );
  expect(pressed.translation.upperLever[0]).toBeGreaterThan(
    pivots.operating[0]
  );
  expect(pressed.rotation.cam).toBeLessThan(0);
  push(c, "reset", 800);
  expect(c.status).toBe("Running");
  expect(pose(c).translation.upperPusher).toEqual(
    start.translation.upperPusher
  );
  expect(pose(c).rotation.cam).toBeCloseTo(-switchArc);
  push(c, "toggle", 62750);
  advance(c, 63400);
  expect(pose(c).rotation.cam).toBe(0);
  push(c, "reset", 63500);
  advance(c, 63650);
  const reset = pose(c);
  expect(reset.translation.lowerPusher[0]).toBeGreaterThan(
    start.translation.lowerPusher[0]
  );
  expect(reset.rotation.hammer).toBeLessThan(0);
  expect(reset.rotation.hammerFeet).toBe(reset.rotation.hammer);
  expect(reset.translation.lowerLever[0]).toBeGreaterThan(0);
  for (const i of [0, 1]) {
    expect(
      reset.translation.lowerPusherRod[i] - start.translation.lowerPusherRod[i]
    ).toBeCloseTo(reset.translation.lowerLever[i], 10);
  }
  expect(reset.rotation.cam).toBe(0);
  advance(c, 64200);
  expect(pose(c).translation.lowerPusher).toEqual(
    start.translation.lowerPusher
  );
  expect(pose(c).rotation.hammer).toBeCloseTo(-hammerSwing);
  expect(pose(c).rotation.brake).toBe(start.rotation.brake);
});

it.each<Speed>([0.1, 1, 60])(
  "lifts the seated hammer only on Start at %s×",
  (speed) => {
    const c = initialClock();
    c.speed = speed;
    const ms = (t: number) => t / Math.min(speed, 1);
    const ready = pose(c).rotation;
    expect(ready.hammer).toBe(-hammerSwing);
    expect(ready.brake).toBeCloseTo((2.8 * Math.PI) / 180, 8);
    expect(ready.brake).toBe(resetBrakeSwing);
    let lastBrake = ready.brake;
    push(c, "toggle", 0);
    expect(pose(c).rotation.hammer).toBe(ready.hammer);
    // Compare the moving cam pin with the hammer flat. A prescribed
    // half-lift time would miss both a disconnected pin and a bad slope.
    const {
      firstLift: [x, y],
      flat,
    } = hammerLift;
    const dx = pivots.cam[0] - pivots.hammer[0],
      dy = pivots.cam[1] - pivots.hammer[1];
    let last = ready.hammer;
    for (const t of [35, 68, 98, 109, 110, 120, 145, 172, 180]) {
      advance(c, ms(t));
      const r = pose(c).rotation;
      const a = flat + r.hammer + hammerSwing;
      const u = dx + (x - dx) * Math.cos(r.cam) - (y - dy) * Math.sin(r.cam);
      const v = dy + (x - dx) * Math.sin(r.cam) + (y - dy) * Math.cos(r.cam);
      expect(v * Math.cos(a) - u * Math.sin(a)).toBeCloseTo(
        y * Math.cos(flat) - x * Math.sin(flat),
        9
      );
      expect(r.hammer).toBeGreaterThanOrEqual(last);
      last = r.hammer;
      expect(r.brake).toBeLessThanOrEqual(lastBrake + 1e-10);
      expect(r.brake).toBeGreaterThanOrEqual(brakeSwing - 1e-10);
      lastBrake = r.brake;
      if (Math.hypot(...couplingCenter(c.engaged)) > 2.252772 + 2.9647728)
        expect(indicatedElapsed(c)).toBe(0);
      else if (speed === 60)
        expect(indicatedElapsed(c)).toBeCloseTo(
          (Math.floor(0.36 * t) - 39) / 6,
          9
        );
    }
    expect(lastBrake).toBeCloseTo((1.54 * Math.PI) / 180, 8);
    expect(last).toBeCloseTo(runningLift, 8);
    push(c, "toggle", ms(3000));
    advance(c, ms(3600));
    expect(pose(c).rotation.brake).toBe(0);
    expect(pose(c).rotation.hammer).toBeCloseTo(0);
    push(c, "toggle", ms(3700));
    expect(pose(c).rotation.brake).toBe(0);
    advance(c, ms(3750));
    expect(pose(c).rotation.hammer).toBeCloseTo(0);
    expect(pose(c).rotation.brake).toBeGreaterThan(0);
  }
);

it("resumes a stop before the first beat without dropping the hammer", () => {
  const c = initialClock(0);
  push(c, "toggle", 0);
  push(c, "toggle", 130);
  advance(c, 800);
  expect(recordedSeconds(c)).toBe(0);
  expect(c.status).toBe("Stopped");
  push(c, "toggle", 850);
  advance(c, 1160);
  expect(c.status).toBe("Running");
  expect(pose(c).rotation.hammer).toBeCloseTo(0);
  expect(pose(c).rotation.brake).toBe(0);
});

it("holds the hour recorder for two hours when stopped and again after reset", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  push(c, "toggle", 3600000);
  for (const expected of [tau / 12, 0]) {
    wind(c, c.last);
    advance(c, c.last + 1000);
    const before = pose(c).rotation;
    advance(c, c.last + 7200000);
    const after = pose(c).rotation;
    expect(after.hours).toBeCloseTo(expected);
    expect(after.hourRecorder).toBe(before.hourRecorder);
    expect(after.hourClutch).toBe(before.hourClutch);
    expect(after.hour - before.hour).toBeCloseTo(tau / 6);
    expect(after.barrel).not.toBe(before.barrel);
    if (expected) push(c, "reset", c.last);
  }
});

it("keeps the pusher, connecting rod and indexing cam in sync in slow motion", () => {
  const c = initialClock();
  c.speed = 0.1;
  const idle = pose(c);
  const travel = () => {
    const { upperPusher, upperPusherRod } = pose(c).translation;
    expect(upperPusherRod).toEqual(upperPusher);
    const [x, y] = idle.translation.upperPusher;
    const dx = upperPusher[0] - x;
    const dy = upperPusher[1] - y;
    return Math.hypot(dx, dy);
  };
  push(c, "toggle", 0);
  // The rod takes up nearly half the travel before the cam moves.
  // Distances below are for the fitted linkage in model millimetres.
  advance(c, 240);
  expect(travel()).toBeCloseTo(0.412, 3);
  expect(pose(c).rotation.cam).toBeCloseTo(0, 8);
  advance(c, 590);
  expect(travel()).toBeCloseTo(0.509, 3);
  expect(-pose(c).rotation.cam / switchArc).toBeCloseTo(0.135, 2);
  advance(c, 1500);
  const stroke = pose(c);
  expect(stroke.translation.upperPusherRod).toEqual(
    stroke.translation.upperPusher
  );
  expect(stroke.rotation.pawl).toBeGreaterThan(idle.rotation.pawl);
  expect(stroke.rotation.switchTail).not.toBeCloseTo(followerAngle(0), 4);
  expect(stroke.rotation.brake).toBeGreaterThan(0);
  advance(c, 2000);
  expect(travel()).toBeCloseTo(0.9, 9);
  advance(c, 6000);
  expect(pose(c).translation.upperPusher).toEqual(idle.translation.upperPusher);
  expect(pose(c).rotation.cam).toBeLessThan(0);
  push(c, "toggle", 6100);
  // Stop takes up less travel before the cam moves back.
  advance(c, 6340);
  expect(travel()).toBeCloseTo(0.247, 3);
  expect(pose(c).rotation.cam).toBeCloseTo(-switchArc, 8);
  advance(c, 6690);
  expect(travel()).toBeCloseTo(0.315, 3);
  expect(-pose(c).rotation.cam / switchArc).toBeCloseTo(0.865, 2);
  expect(pose(c).rotation.pawl).toBeLessThan(idle.rotation.pawl);
  advance(c, 8100);
  expect(travel()).toBeCloseTo(0.9, 9);
  advance(c, 12100);
  expect(pose(c).rotation.cam).toBe(0);
  expect(pose(c).rotation.brake).toBe(0);
  expect(pose(c).rotation.arm).toBeCloseTo(idle.rotation.arm);
});

it("moves the upright pin between the two seats on the setting spring", () => {
  // The loose spring has 33.53 pixels between notches at about 49 px/mm.
  const [x, y] = settingJumperCenter(0);
  const [u, v] = settingJumperCenter(1);
  expect(
    Math.abs(Math.hypot(x - u, y - v) * 49 - Math.hypot(32, 10))
  ).toBeLessThan(1);
  const c = initialClock();
  for (let i = 0; i <= 64; i++) {
    c.lift = i / 64;
    const { rotation } = pose(c);
    // The spring follows the pin on the lever, including its lost motion.
    const lift =
      (-Math.sin(rotation.settingLever) * settingPivot[1]) / keyless.stemTravel;
    expect(rotation.settingBridge).toBeCloseTo(settingSpringAngle(lift), 10);
    expect(rotation.settingBridge).toBeCloseTo(
      settingSpringAngle(1 - lift),
      10
    );
  }
  expect(settingSpringAngle(0)).toBeCloseTo(0, 10);
  expect(settingSpringAngle(1)).toBeCloseTo(0, 10);
  expect(settingSpringAngle(0.5)).toBeCloseTo(-0.0195, 10);
});
it("reaches the rim clearance only on the loaded pull and unloads on insertion", () => {
  const c = initialClock();
  // Measure from the nearest point of the rotating rectangle, including
  // its corners. The contact experiment in stop_drive.py tracks the play.
  const gap = () => {
    const [x, y] = stopTipAt(0);
    const angle = pose(c).rotation.balanceStop;
    const dx = pivots.balance[0] - stopPivot[0];
    const dy = pivots.balance[1] - stopPivot[1];
    const u = dx * Math.cos(angle) + dy * Math.sin(angle) - x + stopPivot[0];
    const v = dy * Math.cos(angle) - dx * Math.sin(angle) - y + stopPivot[1];
    const face = foldFace;
    const radial = u * Math.cos(face) + v * Math.sin(face) - stopHalfThickness;
    const offset = v * Math.cos(face) - u * Math.sin(face);
    return (
      Math.hypot(radial, Math.max(0, offset - 0.227, -0.373 - offset)) -
      balanceRadius
    );
  };
  expect(gap()).toBeCloseTo(1.01225042, 7);
  selectCrown(c, true, 0);
  advance(c, 160);
  expect(runningSeconds(c)).toBeCloseTo(0.16);
  expect(gap()).toBeCloseTo(0.51314825, 7);
  advance(c, 325);
  expect(runningSeconds(c)).toBeCloseTo(0.32);
  expect(gap()).toBeCloseTo(selectorFit.film, 10);
  const held = pose(c);
  advance(c, 1400);
  expect(pose(c).rotation.balance).toEqual(held.rotation.balance);
  selectCrown(c, false, 1400);
  advance(c, 1450);
  // The slide backs away before the opposite shoulder reaches the horn.
  expect(pose(c).translation.slidingPinion[0]).toBeLessThan(
    held.translation.slidingPinion[0]
  );
  expect(pose(c).rotation.balanceStop).toBe(held.rotation.balanceStop);
  expect(runningSeconds(c)).toBeCloseTo(0.37, 9);
  advance(c, 1465);
  expect(gap()).toBeGreaterThan(selectorFit.film);
  advance(c, 1560);
  expect(gap()).toBeCloseTo(0.41266824, 7);
  advance(c, 1780);
  expect(gap()).toBeCloseTo(1.01225042, 7);
  expect(runningSeconds(c)).toBeCloseTo(0.7);
});
it("indexes the cam plates and follower while the fixed pivot stays still", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  advance(c, 630);
  const running = pose(c).rotation;
  expect((running.cam * 360) / tau).toBeCloseTo(-21.5);
  expect(running).not.toHaveProperty("camPivot");
  expect(running).not.toHaveProperty("brakePivot");
  expect(running).not.toHaveProperty("buttonScrews");
  expect(running.switchTail).toBeCloseTo(followerAngle(1));
  expect(running).not.toHaveProperty("camFollower");
  push(c, "toggle", 700);
  advance(c, 1350);
  expect(pose(c).rotation.cam).toBe(0);
  expect(pose(c).rotation.switchTail).toBeCloseTo(followerAngle(0));
});
it("uses distinct rear heart profiles with continuous zero flats", () => {
  for (const [axis, width] of [
    [pivots.center, 1],
    [pivots.counter, 1.64],
  ] satisfies [readonly [number, number], number][]) {
    const cam = camOutline(axis);
    const seats = cam.filter(([x]) => Math.abs(x + 0.52) < 1e-9);
    expect(seats).toHaveLength(2);
    expect(Math.abs(seats[0][1] - seats[1][1])).toBeCloseTo(width, 7);
    expect(cam[0]).toBe(seats[0]);
    expect(cam.at(-1)).toBe(seats[1]);
    expect(heartReach(0, axis)).toBeCloseTo(0.52, 8);
  }
  expect(camOutline(pivots.hourRecorder)).toBe(heartOutline);
});

it("turns the hands only when the hammer faces reach the hearts", () => {
  for (const reading of [0, 3, 59, 61, 498, 1722, 1594, 434.5, 15, 38, 1789]) {
    const original = heartReset(reading, 0);
    for (let i = 0; i <= 80; i++) {
      const t = i / 80;
      const r = heartReset(reading, t);
      for (const [axis, angle, before] of [
        [pivots.center, r.seconds, original.seconds],
        [pivots.counter, r.minutes, original.minutes],
      ] satisfies [readonly [number, number], number, number][]) {
        const clearance = rearContact(axis, angle, r.opening).gap;
        expect(clearance).toBeGreaterThanOrEqual(-1e-6);
        if (t < 0.61 && angle !== before)
          expect(clearance).toBeLessThan(0.00001);
        if (t > 0.61) expect(angle).toBe(0);
      }
    }
  }
});
it("resets across both rear cam tips without jumping between contact roots", () => {
  // Each pair straddles the measured change of return direction. The
  // former 2.5° chords jumped between two roots over these intervals.
  for (const [beat, phase, hand, direction] of [
    [145, 0.26005195, "seconds", -1],
    [146, 0.26003634, "seconds", 1],
    [5756, 0.30458963, "minutes", -1],
    [5757, 0.30459264, "minutes", 1],
  ] satisfies [number, number, "seconds" | "minutes", number][]) {
    const c = initialClock(36);
    const stop = (beat * 1000) / 6;
    push(c, "toggle", 0);
    push(c, "toggle", stop);
    push(c, "reset", stop + 350);
    const start = pose(c).rotation;
    const seconds = hand === "seconds";
    const axis = seconds ? pivots.center : pivots.counter;
    const reading = seconds ? "finger" : "counter";
    expect(Math.sign(start[reading])).toBe(-direction);
    const at = (p: number) => {
      advance(c, stop + 350 + 1000 * resetTime(p));
      const r = pose(c).rotation;
      const opening = hammerSwing + r.hammerFeet;
      const contact = rearContact(axis, r[reading], opening);
      expect(contact.gap).toBeGreaterThanOrEqual(-1e-7);
      expect(contact.gap).toBeLessThan(0.000003);
      expect(r.finger).toBe(r.sweep);
      expect(r.counter).toBe(r.minutes);
      expect(r.counter).toBe(r.minuteHeart);
      return r;
    };
    const a = at(phase - 1e-8);
    const b = at(phase + 1e-8);
    const step = (b[reading] - a[reading]) * direction;
    expect(step).toBeGreaterThan(0);
    expect(step).toBeLessThan((0.001 * tau) / 360);
    expect(b.transfer - a.transfer).toBeCloseTo(
      -(b.counter - a.counter) * minuteIndex.ratio,
      9
    );
    advance(c, stop + 350 + 1000 * resetTime(0.61));
    expect(pose(c).rotation[reading]).toBeCloseTo(0, 8);
  }
});

it("reports Reset until the rear hammer seats, even at slow speed", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  push(c, "toggle", 18000);
  advance(c, 19000);
  c.speed = 0.1;
  push(c, "reset", 19000);
  advance(c, 19300);
  expect(rearResetting(c)).toBe(true);
  expect(pose(c).rotation.sweep).toBeCloseTo((108 * tau) / 360, 9);
  advance(c, 19720);
  expect(rearResetting(c)).toBe(false);
  expect(pose(c).rotation.sweep).toBe(0);
  expect(pose(c).rotation.hours).toBeGreaterThan(0);
});

it("seats the rear pair first, then presses and releases the dial-side hammer", () => {
  const c = initialClock();
  const held = pose(c, 0).rotation;
  const trip = pose(c, 0.61).rotation;
  const press = pose(c, 0.82).rotation;
  const release = pose(c, 1).rotation;
  expect(held.hours).toBeCloseTo(((3 * 3600 + 498) * tau) / 43200);
  expect([trip.minutes, trip.sweep, trip.hours]).toEqual([0, 0, held.hours]);
  expect(trip.hourHammer).toBe(held.hourHammer);
  expect(pose(c, 0.82).translation.lowerLever[0]).toBeGreaterThan(
    pose(c, 0.61).translation.lowerLever[0]
  );
  expect([press.hours, press.hourRecorder, press.hourHammer]).toEqual([
    0, 0, 0,
  ]);
  expect(release.hourHammer).toBe(held.hourHammer);
  expect(release.hours).toBe(0);
  expect(release.hammer).toBe(press.hammer);
});

it("keeps the third heart clear until contact, including on release", () => {
  // The hammer is still tilted at the high point. Both readings are
  // beyond six hours but the flat catches them on opposite sides.
  expect(heartReset(22_369, 0).hours).toBeGreaterThan(0);
  expect(heartReset(22_371, 0).hours).toBeLessThan(0);
  // Bracket the former 27° jump at 6 h 10 m as the hammer descends.
  const at = (ms: number) =>
    heartReset(22_200, 0.61 + (0.19 * (ms - 72)) / 40).hours;
  const before = at(96.6585);
  const after = at(96.658501);
  expect(after).toBeGreaterThan(0);
  expect(after).toBeLessThan(before);
  expect(before - after).toBeLessThan((0.01 * tau) / 360);
  for (const time of [0, 600, 7200, 11298, 21600, 30700, 42000]) {
    const initial = heartReset(time, 0).hours;
    for (let i = 0; i <= 100; i++) {
      const { hours, hourOpening } = heartReset(time, i / 100);
      const gap =
        faceDistance(pivots.hourRecorder, hourOpening, pivots.hourHammer) -
        heartReach(hours - hourOpening);
      expect(gap).toBeGreaterThanOrEqual(-1e-6);
      if (i <= 61) expect(hours).toBe(initial);
      if (i >= 80) expect(hours).toBe(0);
      if (i <= 84 && hours !== initial) expect(gap).toBeLessThan(0.00001);
    }
  }
});

it("keeps the hour heart under its hammer across both high flanks", () => {
  // The complete high arc passes between adjacent 1% stroke samples.
  // The two stopped readings straddle the branch at first contact.
  for (const elapsed of [22_369, 22_371]) {
    let previous = heartReset(elapsed, 0).hours;
    let moving = 0;
    for (let i = 0; i <= 256; ++i) {
      const { hours, hourOpening } = heartReset(
        elapsed,
        0.7271 + (0.0014 * i) / 256
      );
      if (hours === previous) continue;
      expect(Math.abs(hours)).toBeLessThan(Math.abs(previous));
      const gap =
        faceDistance(pivots.hourRecorder, hourOpening, pivots.hourHammer) -
        heartReach(hours - hourOpening);
      expect(gap).toBeGreaterThanOrEqual(-1e-7);
      expect(gap).toBeLessThan(0.000002);
      previous = hours;
      moving++;
    }
    expect(moving).toBeGreaterThan(250);
  }
});

it("replays a reset without changing the live stopwatch", () => {
  const c = initialClock();
  push(c, "toggle", 120);
  advance(c, 2650);
  const live = pose(c);
  const held = pose(c, 0).rotation,
    released = pose(c, 0.2).rotation,
    seated = pose(c, 0.69).rotation;
  expect(held.heart).toBeCloseTo((tau * 18) / 60);
  expect(held.runner).toBe(held.sweep);
  expect(held.minuteHeart).toBeCloseTo((tau * 8) / 30);
  expect(released.brake).toBeGreaterThan(held.brake);
  expect(released.heart).toBe(held.heart);
  expect(seated.heart).toBe(0);
  expect(seated.minuteHeart).toBe(0);
  const end = pose(c, 1).rotation;
  expect(end.hammer).toBe(-hammerSwing);
  expect(end.hammerFeet).toBe(seated.hammerFeet);
  expect(end.brake).toBe(seated.brake);
  expect(pose(c, 1).translation.lowerLever).toEqual([0, 0]);
  expect(pose(c)).toEqual(live);
});

it("follows the cam contour in both directions with a small reversal between detents", () => {
  const c = initialClock();
  const steps = Array.from({ length: 41 }, (_, i) => followerAngle(i / 40));
  expect(Math.max(...steps)).toBeGreaterThan(
    Math.max(steps[0], steps[40]) + 0.001
  );
  for (const [ms, sign] of [
    [0, 1],
    [1000, -1],
  ]) {
    push(c, "toggle", ms);
    for (let i = 0; i <= 40; i++) {
      advance(c, ms + i * 5);
      const { cam, switchTail } = pose(c).rotation;
      expect(switchTail).toBeCloseTo(followerAngle(-cam / switchArc), 6);
      if (i === 40)
        expect(switchTail).toBeCloseTo(sign === 1 ? steps[40] : steps[0]);
    }
  }
});

it("aligns each tachymeter mark with the sweep hand and keeps 95 as a tick", () => {
  const values = tachymeterLabels.map(([speed]) => speed);
  expect(values).toHaveLength(25);
  expect(values).not.toContain(95);
  expect(tachymeterTicks).toContain(95);
  for (const speed of [...values, 450, ...tachymeterTicks]) {
    const seconds = 3600 / speed;
    expect(tachymeterAngle(speed)).toBeCloseTo((seconds * tau) / 60, 10);
    if (Number.isInteger(seconds * 6)) {
      const clock = initialClock();
      push(clock, "toggle", 0);
      advance(clock, seconds * 1000);
      expect(pose(clock).rotation.sweep).toBeCloseTo(tachymeterAngle(speed), 9);
    }
  }
  expect(tachymeterAngle(90)).toBeCloseTo((4 * Math.PI) / 3);
});
it("traces all six hands to their driven wheels over one real minute and a stop", () => {
  const c = initialClock();
  const a = pose(c).rotation;
  push(c, "toggle", 0);
  advance(c, 58000);
  expect(pose(c).rotation.minutes).toBe(0);
  advance(c, 60000);
  const b = pose(c).rotation;
  expect(b.second - a.second).toBeCloseTo(tau);
  expect(b.second - a.second).toBeCloseTo(b.fourth);
  expect(b.minute - a.minute).toBeCloseTo(b.cannon);
  expect(b.hour - a.hour).toBeCloseTo(b.hourWheel);
  expect(b.sweep).toBeCloseTo(tau);
  expect(b.sweep).toBe(b.finger);
  expect(b.minutes).toBeCloseTo(tau / 30);
  expect(b.minutes).toBe(b.counter);
  expect(b.hours).toBeCloseTo(tau / 720);
  expect(b.hours).toBe(b.hourRecorder);
  push(c, "toggle", 60000);
  advance(c, 120000);
  const held = pose(c).rotation;
  expect(held.second - b.second).toBeCloseTo(tau);
  expect(held.minute - b.minute).toBeCloseTo(tau / 60);
  expect(held.hour - b.hour).toBeCloseTo(tau / 720);
  expect(held.sweep).toBe(b.sweep);
  expect(held.minutes).toBe(b.minutes);
  expect(held.hours).toBe(b.hours);
  push(c, "reset", 120000);
  advance(c, 120700);
  const zero = pose(c).rotation;
  expect([zero.sweep, zero.minutes, zero.hours]).toEqual([0, 0, 0]);
  expect(zero.second).toBeGreaterThan(held.second);
});

it("keeps the hour recorder and pinion in ratio when reset back-drives the slipping pinion", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  push(c, "toggle", 8143450);
  push(c, "reset", 8144350);
  for (let step = 0; step <= 58; step++) {
    advance(c, 8144350 + 1000 * resetTime(step / 58));
    const a = pose(c).rotation;
    expect(a.hourRecorder * recorder.leaves).toBeCloseTo(
      -a.hourClutch * recorder.teeth,
      8
    );
    expect(a.hours).toEqual(a.hourRecorder);
  }
});

it("keeps the marked hour pinion and minute transfer continuous across Reset", () => {
  // A full tooth pitch is invisible if we compare only meshing teeth.
  const wrap = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
  const c = initialClock();
  c.speed = 900;
  push(c, "toggle", 0);
  push(c, "toggle", 28_000);
  advance(c, 28_700);
  const held = pose(c).rotation;
  push(c, "reset", 28_700);
  const pressed = pose(c).rotation;
  expect(wrap(pressed.hourClutch - held.hourClutch)).toBeCloseTo(0, 9);
  expect(wrap(pressed.hourRecorder - held.hourRecorder)).toBeCloseTo(0, 9);
  advance(c, 29_000);
  const home = pose(c).rotation.hourClutch;
  expect(wrap(home + (72 * tau) / 43)).toBeCloseTo(0, 9);
  expect(pose(c, 1).rotation.hourClutch).toBe(0);
  push(c, "reset", 29_000);
  push(c, "toggle", 29_700);
  expect(pose(c).rotation.hourClutch).toBeCloseTo(home, 9);

  // The first stop is at 15 minutes. The second catches the indexing
  // finger partway through the next step. Both straddle hammer contact.
  for (const stop of [901_200, 959_000]) {
    const clock = initialClock();
    push(clock, "toggle", 0);
    push(clock, "toggle", stop);
    push(clock, "reset", stop + 700);
    advance(clock, stop + 752);
    const a = pose(clock).rotation;
    advance(clock, stop + 752.1);
    const b = pose(clock).rotation;
    const counter = wrap(b.counter - a.counter);
    expect(counter).toBeLessThan(0);
    expect(wrap(b.transfer - a.transfer)).toBeCloseTo(-1.5 * counter, 9);
  }
});

it.each([14, 16])(
  "tracks the actual transfer teeth from minute %s on reset",
  (minute) => {
    // Both return directions cross the stationary nose. Measure the
    // closest segment of the entire generated outline, including corners.
    const outline = gearOutline(
      minuteIndex.pinion,
      minuteIndex.leaves,
      transferPhase
    );
    const clock = initialClock(36);
    const stop = minute * 60000 + (355 * 1000) / 6;
    push(clock, "toggle", 0);
    push(clock, "toggle", stop);
    push(clock, "reset", stop + 350);
    let withdrawn = 0;
    for (let i = 0; i <= 500; i++) {
      advance(clock, stop + 350 + 1000 * resetTime(i / 500));
      const { rotation, translation } = pose(clock);
      const [x, y] = translation.finger;
      if (!x && !y) continue;
      const [u, v] = fingerTip;
      const s = Math.sin(rotation.finger),
        c = Math.cos(rotation.finger);
      const dx = u * c - v * s + x - pivots.transfer[0];
      const dy = u * s + v * c + y - pivots.transfer[1];
      const a = Math.cos(rotation.transfer),
        b = Math.sin(rotation.transfer);
      const px = a * dx + b * dy,
        py = a * dy - b * dx;
      let nearest = Infinity;
      for (const [j, [x0, y0]] of outline.entries()) {
        const [x1, y1] = outline[(j + 1) % outline.length];
        const ex = x1 - x0,
          ey = y1 - y0;
        const t = ((px - x0) * ex + (py - y0) * ey) / (ex * ex + ey * ey);
        const k = Math.max(0, Math.min(1, t));
        nearest = Math.min(
          nearest,
          Math.hypot(px - x0 - k * ex, py - y0 - k * ey)
        );
      }
      // The reset solver brackets the 0.0003 guard in 16 bisections.
      expect(nearest - fingerRadius).toBeCloseTo(0.0003, 6);
      withdrawn++;
    }
    expect(withdrawn).toBeGreaterThan(20);
  }
);

it("winds a strip of nearly constant length without crossing adjacent turns", () => {
  const { inner, outer, width } = springSpec;
  for (let i = 0; i <= 20; i++) {
    const { turns, knee } = springProfile(i / 20);
    expect(turns).toBeCloseTo(14.5 + (300 * i) / (43 * 20));
    expect(springRadius(0, turns, knee)).toBeCloseTo(inner);
    expect(springRadius(turns, turns, knee)).toBeCloseTo(outer);
    let length = 0,
      clearance = Infinity,
      x = inner,
      y = 0;
    for (let j = 1; j <= springSpec.segments; j++) {
      const u = (turns * j) / springSpec.segments;
      const r = springRadius(u, turns, knee);
      const a = r * Math.cos(tau * u),
        b = r * Math.sin(tau * u);
      length += Math.hypot(a - x, b - y);
      x = a;
      y = b;
      if (u >= 1)
        clearance = Math.min(
          clearance,
          r - springRadius(u - 1, turns, knee) - width
        );
    }
    expect(Math.abs(length / springSpec.length - 1)).toBeLessThan(0.001);
    expect(clearance).toBeGreaterThan(0.015);
  }
});
it("fits the twelve outer spring ridges in the open-barrel reference", () => {
  const { turns, knee } = springProfile(0);
  const r = (n: number) => springRadius(turns - n, turns, knee);
  // The archived ratio is between diameters. A single radius
  // misses a free bend intruding on the opposite twelfth ridge.
  for (const phase of [0, 0.05, 0.1]) {
    const diameter = (n: number) => r(n + phase) + r(n + phase + 0.5);
    const ratio = diameter(11) / diameter(0);
    expect(ratio).toBeGreaterThanOrEqual(0.7286);
    expect(ratio).toBeLessThanOrEqual(0.734);
    for (const side of [phase, phase + 0.5]) {
      for (let i = 0; i < 11; i++)
        expect(r(side + i) - r(side + i + 1)).toBeCloseTo(0.1225, 5);
      expect(r(side + 11) - r(side + 12)).toBeGreaterThan(0.25);
    }
  }
});
it("keeps two pierced eyes on the installed arbor and barrel", () => {
  const end = 4 * (springSpec.segments + 1);
  const indices = mainspringIndices();
  const datum = initialClock(36).preload;
  for (const hours of [0, 12, 36, 50]) {
    const c = initialClock(hours);
    turnCrown(c, 2, 0);
    for (const t of [0, 500, 600000, 36e6]) {
      advance(c, t);
      const { rotation, compaction } = pose(c);
      const v = mainspringRibbon(compaction);
      expect(Math.max(...indices)).toBe(v.length / 3 - 1);
      const phase = (index: number) =>
        Math.atan2(v[3 * index + 1], v[3 * index]) + rotation.coil;
      const inner =
        rotation.arbor + hookRegistration(c.preload) - (14.5 + datum) * tau;
      for (const [offset, target] of [
        [0, inner + 0.09],
        [16, inner + 0.27],
        [20, rotation.barrel - 0.072],
        [36, rotation.barrel - 0.024],
      ]) {
        const error = phase(end + offset) - target;
        expect(Math.cos(error)).toBeCloseTo(1, 6);
        expect(Math.sin(error)).toBeCloseTo(0, 6);
      }
    }
  }
});
it("runs both ends of the rendered strip with their shafts through winding and rundown", () => {
  const c = initialClock(0);
  const ribbon = mainspringRibbon(0);
  const offset = () => {
    const { rotation, compaction } = pose(c);
    expect(mainspringRibbon(compaction, ribbon)).toBe(ribbon);
    const inner = Math.atan2(ribbon[1], ribbon[0]);
    const end = 12 * springSpec.segments + 3;
    const outer = Math.atan2(ribbon[end + 1], ribbon[end]);
    expect(outer + rotation.coil).toBeCloseTo(rotation.barrel, 6);
    const phase = inner + rotation.coil - rotation.arbor;
    return [Math.cos(phase), Math.sin(phase)];
  };
  const zero = offset();
  turnCrown(c, 5, 0);
  for (const t of [
    50, 100, 300, 600, 1300, 5000, 3600000, 14400000, 28800000,
  ]) {
    advance(c, t);
    offset().forEach((value, i) => expect(value).toBeCloseTo(zero[i], 6));
  }
});
it("keeps the inner end with the winding arbor and the outer end with the drum", () => {
  const c = initialClock(36);
  const ends = () => {
    const { rotation, compaction } = pose(c);
    expect(rotation.arbor).toBe(rotation.ratchet);
    expect(rotation.lid).toBe(rotation.barrel);
    return {
      arbor: rotation.coil - springProfile(compaction).turns * tau,
      drum: rotation.coil,
      ratchet: rotation.ratchet,
    };
  };
  const a = ends();
  turnCrown(c, 4, 0);
  advance(c, 2000);
  const b = ends();
  expect(b.arbor - a.arbor).toBeCloseTo(b.ratchet - a.ratchet, 7);
  advance(c, 25802000);
  const after = ends();
  expect(after.arbor).toBeCloseTo(b.arbor, 7);
  expect(after.drum - b.drum).toBeCloseTo(-tau, 7);
});
it("keeps the slide on the heel and takes up the free stroke at the rod", () => {
  const axis = pusherDirection(-1);
  const projection = (x: number, y: number) => x * axis[0] + y * axis[1];
  const slideRadius = (s: number) => projection(...hourSlidePosition(s));
  const heel = (s: number) => {
    const a = hourHammerAngle(s);
    return (
      projection(...pivots.hourHammer) +
      hourLink.length * projection(-Math.sin(a), Math.cos(a))
    );
  };
  for (let i = 0; i <= 100; i++) {
    const s = i / 100;
    const gap =
      hourLink.pin - hourLink.pinRadius - buttonTravel * s - slideRadius(s);
    expect(gap).toBeCloseTo(
      hourLink.gap + buttonTravel * Math.max(0, takeUp - s),
      8
    );
    expect(gap).toBeCloseTo(slideContact(s).rodGap, 8);
    expect(slideRadius(0) - slideRadius(s)).toBeCloseTo(heel(0) - heel(s), 8);
    expect(heel(0) - heel(s)).toBeCloseTo(
      buttonTravel * Math.max(0, s - takeUp),
      8
    );
  }
});

it("keeps the two stages of reset independent of the hour reading", () => {
  for (const elapsed of [65, 3894, 12060, 32617]) {
    const trip = heartReset(elapsed, 0.61);
    expect(trip.seconds).toBe(0);
    expect(trip.minutes).toBe(0);
    expect(trip.hourOpening).toBe(hourSwing);
    expect(heartReset(elapsed, 0.82).hourOpening).toBe(0);
    expect(heartReset(elapsed, 1).hourOpening).toBe(hourSwing);
  }
});
it("only spends wind that reached the arbor, even if the stem is pulled mid-turn", () => {
  const c = initialClock(0);
  turnCrown(c, 1, 0);
  expect(reserveSeconds(c)).toBe(0);
  advance(c, 125);
  expect(pose(c).axial.crown).toBeCloseTo(Math.PI);
  expect(pose(c).rotation.ratchet).toBeCloseTo((-tau * 7) / 56);
  expect(springTurns(c)).toBeCloseTo(7 / 56);
  expect(reserveSeconds(c)).toBeCloseTo(3225 - 0.125);
  selectCrown(c, true, 125);
  advance(c, 1125);
  expect(c.turnsTarget).toBe(0.5);
  expect(c.turns).toBe(0.5);
  selectCrown(c, false, 1125);
  advance(c, 3700000);
  expect(reserveSeconds(c)).toBe(0);
  expect(runningSeconds(c)).toBeCloseTo(3225);
  expect(angles(c).barrel).toBeCloseTo((-tau * 7) / 56);
});

it("runs all six hands off the same finite wind and restarts the engaged recorder", () => {
  const c = initialClock(0);
  push(c, "toggle", 0);
  advance(c, 1000);
  expect(c.paused).toBe(true);
  const stopped = pose(c);
  advance(c, 60000);
  expect(pose(c)).toEqual(stopped);
  turnCrown(c, 0.75, 60000);
  advance(c, 60250);
  expect(releasesPerTurn).toBe(154800);
  expect(springTurns(c) * releasesPerTurn + Math.floor(c.releases)).toBeCloseTo(
    (10 * releasesPerTurn) / 56
  );
  runDown(c, 60250);
  advance(c, 62000);
  const end = pose(c);
  expect(c.draining).toBe(false);
  // The tenth tooth supplies 27,642 complete beats and part of the
  // interval before the next release. The drum is still at that beat.
  expect(reserveSeconds(c)).toBe(0);
  expect(end.compaction).toBeLessThan(1 / 1080000);
  expect(recordedSeconds(c)).toBe(4607);
  function checkTurns(id: keyof typeof end.rotation, turns: number) {
    expect((end.rotation[id] - stopped.rotation[id]) / tau).toBeCloseTo(
      turns,
      8
    );
  }
  checkTurns("barrel", -27642 / releasesPerTurn);
  checkTurns("minute", 4607 / 3600);
  checkTurns("hour", 4607 / 43200);
  checkTurns("second", 4607 / 60);
  checkTurns("sweep", 4607 / 60);
  checkTurns("minutes", 76 / 30);
  checkTurns("hours", 4607 / 43200);
  advance(c, 200000);
  expect(pose(c)).toEqual(end);
  turnCrown(c, 1, 200000);
  advance(c, 201000);
  expect(recordedSeconds(c)).toBe(4608);
  expect(reserveSeconds(c)).toBeCloseTo(6449);
});

it("reaches the same gear positions at normal speed and in accelerated run down", () => {
  const fast = initialClock(4),
    normal = initialClock(4);
  for (const c of [fast, normal]) push(c, "toggle", 0);
  // Start acceleration after tooth entry in both clocks.
  runDown(fast, 1000);
  advance(fast, 1600);
  advance(normal, 10801000);
  expect(pose(fast)).toEqual(pose(normal));
  runDown(fast, 1600);
  push(fast, "toggle", 1600);
  advance(fast, 61600);
  expect(recordedSeconds(fast)).toBe(10801);
  expect(dialReading(fast)).toBe("13:09:37");
  expect(reserveSeconds(fast)).toBeCloseTo(3539, 9);
  expect(pose(fast).rotation.hours).toBe(pose(normal).rotation.hours);
});

it("holds the recorder while the barrel slips, then transmits both elapsed branches", () => {
  const c = initialClock(36);
  c.speed = 60;
  push(c, "toggle", 0);
  advance(c, 109);
  const a = pose(c).rotation;
  expect(a.sweep).toBe(0);
  expect(a.minutes).toBe(0);
  expect(a.hours).toBe(0);
  expect(a.hourClutch).toBeCloseTo(0, 12);
  expect(a.barrel).toBeLessThan(0);
  advance(c, 250);
  const b = pose(c).rotation;
  expect(b.sweep).toBeCloseTo((tau * 51) / 360, 10);
  expect(b.hourClutch).toBeCloseTo(b.barrel - a.barrel, 10);
  expect(b.hours).toBeCloseTo((-b.hourClutch * 43) / 72, 10);
  expect(b.hours * 720).toBeCloseTo(b.sweep, 10);
});

it.each([0.96, 0.98, 0.9999])(
  "keeps fractional travel when Stop is pressed at phase %s",
  (phase) => {
    const c = initialClock();
    push(c, "toggle", 0);
    const t = 1000 + (phase * 1000) / 6;
    advance(c, t);
    const before = pose(c).rotation;
    push(c, "toggle", t);
    expect(pose(c).rotation).toEqual(before);
    advance(c, t + 120);
    expect(pose(c).rotation.escape).toBeGreaterThanOrEqual(before.escape);
    expect(pose(c).rotation.sweep).toBeGreaterThanOrEqual(before.sweep);
  }
);
it("keeps the jumper on the same side of the crest across display cadences", () => {
  // Enter and leave at the same point in an impulse. Four intervals
  // transmit exactly 359 beats. A microsecond extra must still release it.
  const beat = 1000 / 6;
  const entry = 1000 * clutchDuration * toothEntry;
  const exit = 1000 * clutchDuration - entry;
  const start = 3600000;
  const run = (fps: number, hack: boolean, extra: number) => {
    const c = initialClock();
    advance(c, start);
    let n = 0;
    const spans = [342, 7, 5, 5];
    for (const [index, beats] of spans.entries()) {
      const begin = start + (n + 0.97) * beat - entry;
      n += beats;
      const last = index === spans.length - 1;
      const pull = hack && last;
      const end =
        start + (n + 0.97) * beat - (pull ? 320 : exit) + (last ? extra : 0);
      push(c, "toggle", begin);
      if (fps) {
        for (let i = 1; begin + (i * 1000) / fps < end; i++)
          advance(c, begin + (i * 1000) / fps);
      }
      if (pull) selectCrown(c, true, end);
      else push(c, "toggle", end);
      advance(c, end + 800);
      n += 7;
    }
    return c;
  };
  for (const hack of [false, true]) {
    for (const extra of [0, -0.001, 0.001]) {
      const single = run(0, hack, extra);
      if (!extra) expect(single.recorded).toBeCloseTo(359, 8);
      const fraction = (angles(single).counter * 30) / tau;
      if (extra < 0) expect(fraction).toBeLessThan(0.5);
      else expect(fraction).toBeCloseTo(extra > 0 ? 1 : 0.5, 9);
      for (const fps of [24, 144]) {
        const fine = run(fps, hack, extra);
        expect(angles(fine).counter).toBeCloseTo(angles(single).counter, 9);
        expect(angles(fine).transfer).toBeCloseTo(angles(single).transfer, 9);
        expect(fine.recorded).toBeCloseTo(single.recorded, 8);
      }
    }
  }
});

it("seeks the crest and finishes the minute at high speed after a long session", () => {
  const c = initialClock();
  const day = 24 * 3600000;
  advance(c, day);
  const press = day + 0.962 * (1000 / 6) - toothEntry * clutchDuration * 1000;
  push(c, "toggle", press);
  const now = press + 1000;
  advance(c, now);
  c.speed = 900;
  inspectMinute(c, now, 1);
  expect(minuteInspection(c)).toMatchObject({ halfway: true, finish: true });
  expect(c.recorded).toBeCloseTo(359, 8);
  expect(c.last).toBe(now);
  inspectMinute(c, now, 1);
  expect(c.recorded).toBeCloseTo(360, 8);
  expect(angles(c).counter).toBeCloseTo(tau / 30, 9);
  expect(c.last).toBe(now);
  expect(c.paused).toBe(true);
});

it("seeks a partial beat at high speed without advancing the display timestamp", () => {
  const c = initialClock();
  const day = 24 * 3600000;
  advance(c, day);
  c.speed = 900;
  inspectBeat(c, "Direct", day);
  expect(escapementPhase(c).travel).toBeCloseTo(0.5, 8);
  expect(c.last).toBe(day);
  expect(c.paused).toBe(true);
});

it("preserves a partial impulse across Stop, resume and both minute inspections", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  const t = 1000 + (0.98 * 1000) / 6 - clutchDuration * (1 - toothEntry) * 1000;
  push(c, "toggle", t);
  advance(c, 2000);
  expect(c.recorded).toBeCloseTo(6.5, 9);
  const held = angles(c).runner;
  push(c, "toggle", 2000);
  expect(angles(c).runner).toBe(held);
  advance(c, 3000);
  expect(c.recorded).toBeCloseTo(12.5, 9);
  inspectMinute(c, 3000);
  expect(c.recorded).toBeCloseTo(359, 8);
  expect(indexingMinute(c)).toBe(true);
  inspectMinute(c, 3000);
  expect(c.recorded).toBeCloseTo(360, 8);
  expect(angles(c).counter).toBeCloseTo(tau / 30, 10);
});

it("keeps the collet on the staff and each spring segment at rest length", () => {
  const center = (v: Float32Array, i: number) => [
    (v[12 * i] + v[12 * i + 3]) / 2,
    (v[12 * i + 1] + v[12 * i + 4]) / 2,
  ];
  const length = (v: Float32Array, i: number) => {
    const [x, y] = center(v, i);
    const [u, w] = center(v, i - 1);
    return Math.hypot(x - u, y - w);
  };
  const ref = balanceRibbon(0);
  const { segments, inner, outer } = hairspring;
  for (const a of [-4.35, -2, 0, 2, 4.35]) {
    const v = balanceRibbon(a);
    const [x, y] = center(v, 0);
    expect(x).toBeCloseTo(inner * Math.cos(a), 5);
    expect(y).toBeCloseTo(inner * Math.sin(a), 5);
    const [u, w] = center(v, segments);
    expect(u).toBeCloseTo(outer, 5);
    expect(w).toBeCloseTo(0, 5);
    let max = 0,
      minGap = Infinity;
    for (let i = 1; i <= segments; i++) {
      max = Math.max(max, Math.abs(length(v, i) - length(ref, i)));
      if (i >= 64)
        minGap = Math.min(
          minGap,
          Math.hypot(...center(v, i)) - Math.hypot(...center(v, i - 64))
        );
    }
    expect(max).toBeLessThan(0.000001);
    expect(minGap).toBeGreaterThan(hairspring.width);
  }
});

it("winds clockwise outward from the caseback and clears both hairspring pins", () => {
  const { segments, turns, inner, outer, studRadius, pinRadius } = hairspring;
  const turn = segments / turns;
  const rest = balanceRibbon(0);
  expect(rest[13]).toBeLessThan(0);
  // The loose 3861 balance shows a wider gap along the terminal arc.
  const radius = (i: number) => Math.hypot(rest[12 * i], rest[12 * i + 1]);
  for (const i of [segments - turn / 4, segments - turn / 16]) {
    const pitch = radius(i - turn) - radius(i - 2 * turn);
    const ratio = (radius(i) - radius(i - turn)) / pitch;
    expect(ratio).toBeGreaterThan(3.3);
    expect(ratio).toBeLessThan(3.8);
  }

  // Test each straight ribbon edge against the pin, including points
  // between vertices. Exclude the attached half-turn at that pin only.
  let fixed = Infinity;
  let moving = Infinity;
  for (let step = -87; step <= 87; step++) {
    const angle = step / 20;
    const v = balanceRibbon(angle);
    const gap = (start: number, end: number, x: number, y: number) => {
      let min = Infinity;
      for (let i = start; i < end; i++) {
        for (const k of [12 * i, 12 * i + 3]) {
          const dx = v[k + 12] - v[k];
          const dy = v[k + 13] - v[k + 1];
          const u = x - v[k];
          const w = y - v[k + 1];
          const t = (u * dx + w * dy) / (dx * dx + dy * dy);
          const s = Math.max(0, Math.min(1, t));
          min = Math.min(min, Math.hypot(u - s * dx, w - s * dy));
        }
      }
      return min;
    };
    fixed = Math.min(fixed, gap(0, segments - turn / 2, outer, 0));
    moving = Math.min(
      moving,
      gap(turn / 2, segments, inner * Math.cos(angle), inner * Math.sin(angle))
    );
  }
  expect(fixed).toBeGreaterThan(studRadius);
  expect(moving).toBeGreaterThan(pinRadius);
});

it("advances the shared train to alternate impulses and preserves a stopped balance", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  inspectBeat(c, "Direct", 0);
  expect(escapementPhase(c).direct).toBe(true);
  expect(escapementPhase(c).travel).toBeCloseTo(0.5);
  const first = pose(c).rotation;
  inspectBeat(c, "Lever", 0);
  expect(escapementPhase(c).direct).toBe(false);
  const second = pose(c).rotation;
  expect(second.escape - first.escape).toBeCloseTo(tau / 16);
  expect(second.second - first.second).toBeCloseTo(tau / 360);
  expect(second.hourClutch).toBe(second.barrel);
  advance(c, 1300);
  expect(pose(c).rotation.roller).toBe(second.roller);
});

it("keeps the connector return independent of hammer capture and release", () => {
  const c = initialClock();
  const home = pose(c);
  const lifted = () => pose(c).translation.hammerBolt[1] - latch.bolt[1];
  push(c, "toggle", 0);
  advance(c, 100);
  expect(lifted()).toBe(0);
  advance(c, 130);
  expect(lifted()).toBeGreaterThan(0.01);
  expect(pose(c).translation.lowerLever).toEqual([0, 0]);
  advance(c, 800);
  expect(lifted()).toBeCloseTo(0, 10);
  push(c, "toggle", 800);
  advance(c, 990);
  expect(pose(c).rotation.resetTrip).toBeLessThan(-0.15);
  expect(lifted()).toBeCloseTo(0, 10);
  advance(c, 1500);
  expect(pose(c).rotation.hammer).toBeCloseTo(0);
  push(c, "reset", 1500);
  advance(c, 1530);
  const released = pose(c).rotation;
  expect(lifted()).toBeGreaterThan(0.02);
  expect(pose(c).translation.lowerLever[1]).toBeGreaterThan(0.02);
  expect(released.resetTrip).toBeCloseTo(home.rotation.resetTrip, 10);
  expect(returnShape(yokePin(released.resetTrip))).toEqual(
    returnShape(yokePin(home.rotation.resetTrip))
  );
  expect(released.hammer).toBeCloseTo(0);
  advance(c, 1950);
  expect(pose(c).rotation.hammer).toBeCloseTo(-hammerSwing);
});

it("holds the hammer up on the catch after the upper cam returns", () => {
  const at = (t: number) => pose(primerClock(t)).rotation;
  expect(at(0).hammer).toBe(-hammerSwing);
  expect(at(0.09).cam).toBeLessThan(0);
  expect(at(0.09).hammer).toBeGreaterThan(-hammerSwing);
  expect(at(0.09).hammer).toBeLessThan(0);
  expect(at(0.27).hammer).toBeCloseTo(runningLift, 10);
  expect(at(0.68).cam).toBe(0);
  expect(at(0.68).hammer).toBeCloseTo(0);
  expect(at(0.68).brake).toBe(0);
  expect(at(1).hammer).toBeCloseTo(-hammerSwing);
});

it("guides the yoke pin along the solid switch nose and opens the hour lock from its far end", () => {
  const clock = initialClock();
  for (const start of [0, 1000]) {
    push(clock, "toggle", start);
    for (let t = 0; t <= 300; t += 5) {
      advance(clock, start + t);
      const r = pose(clock).rotation;
      const [x, y] = switchInput(r.switchTail);
      const c = Math.cos(r.hourSwitch),
        s = Math.sin(r.hourSwitch);
      const u = Math.cos(inputAngle),
        v = Math.sin(inputAngle);
      const along = (x * c + y * s) * u + (y * c - x * s) * v;
      const across = (y * c - x * s) * u - (x * c + y * s) * v;
      const seat = switchRest[0] * u + switchRest[1] * v;
      expect(along).toBeGreaterThan(seat - 0.064);
      expect(along).toBeLessThan(seat + 0.024);
      expect(switchEdge - across - yokeStudRadius).toBeCloseTo(0.005, 8);
      const [hx, hy] = switchHead;
      const dx = pivots.hourSwitch[0] + hx * c - hy * s - pivots.hourLock[0];
      const dy = pivots.hourSwitch[1] + hx * s + hy * c - pivots.hourLock[1];
      const normal = switchFace + r.hourLock;
      const height = dx * Math.cos(normal) + dy * Math.sin(normal);
      const flat =
        switchPin[0] * Math.cos(switchFace) +
        switchPin[1] * Math.sin(switchFace);
      expect(height - flat - switchRadius).toBeCloseTo(0.005, 8);
    }
  }
});

it("keeps the return hook on the tail pin and the fixed post inside the port through both lifts", () => {
  const point = (
    [x, y]: readonly number[],
    [u, v]: readonly number[],
    a: number
  ) => [
    x + u * Math.cos(a) - v * Math.sin(a),
    y + u * Math.sin(a) + v * Math.cos(a),
  ];
  const fixed = point(pivots.hourLock, lockPort, 0);
  let travel = 0;
  for (let i = 0; i <= 300; i++) {
    const r = pose(primerClock(i / 300)).rotation;
    const [px, py] = point(pivots.hourLock, returnPin, r.hourLock);
    const [tx, ty] = point(pivots.lockSpring, lockHook, r.lockSpring);
    const [cx, cy] = point(pivots.hourLock, lockPort, r.hourLock);
    expect(
      Math.hypot(tx - px, ty - py) - hookRadius - returnPinRadius
    ).toBeCloseTo(0.005, 9);
    expect(tx).toBeLessThan(px);
    expect(Math.hypot(cx - fixed[0], cy - fixed[1]) + 0.257).toBeLessThan(0.43);
    travel = Math.max(travel, -r.lockSpring);
    if (r.hourLock === 0) expect(r.lockSpring).toBeCloseTo(0, 10);
  }
  expect(travel).toBeGreaterThan(0.01);
});

it("holds the pinion on Stop and clears the hour lock for the second hammer", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  advance(c, 3600000);
  const run = pose(c).rotation;
  expect(run.hourLock).toBeLessThan(-0.04);
  push(c, "toggle", 3600000);
  advance(c, 7200000);
  const stop = pose(c).rotation;
  expect(stop.hourLock).toBeCloseTo(0);
  expect(stop.hourClutch).toBe(run.hourClutch);
  expect(stop.barrel - run.barrel).toBeCloseTo((-tau * 12) / 86);
  const resetting = pose(c, 0.8).rotation;
  expect(resetting.hourLock).toBeLessThan(-0.04);
  expect(resetting.hours).toBeCloseTo(0);
  expect(resetting.hourClutch).toBeCloseTo(0);
  expect(resetting.barrel).toBe(stop.barrel);
  expect(pose(c, 1).rotation.hourLock).toBeCloseTo(0);
});

it("checks all six dial rates, including every central seconds step over a lap", () => {
  const c = initialClock();
  const start = pose(c).rotation;
  push(c, "toggle", 0);
  for (let i = 2; i <= 360; i++) {
    advance(c, (i * 1000) / 6);
    const r = pose(c).rotation;
    expect(r.sweep).toBeCloseTo((i * tau) / 360, 9);
    expect(r.second - start.second).toBeCloseTo(r.sweep, 9);
    expect(r.minute - start.minute).toBeCloseTo(r.sweep / 60, 9);
    expect(r.hour - start.hour).toBeCloseTo(r.sweep / 720, 9);
    if (i <= 352) expect(r.minutes).toBeCloseTo(0, 9);
    else if (i === 360) expect(r.minutes).toBeCloseTo(tau / 30, 9);
    else {
      expect(r.minutes).toBeGreaterThan(0);
      expect(r.minutes).toBeLessThanOrEqual(tau / 60 + 1e-9);
      expect(r.minutes).toBeCloseTo(-r.transfer / minuteIndex.ratio, 9);
    }
    expect(r.hours).toBeCloseTo(r.sweep / 720, 9);
  }
});

it("keeps the entire hour heart within the hammer flat whenever contact is possible", () => {
  // Bound every possible starting angle with the circumscribed circle.
  // The rotating flat translates along its own tangent as well as its normal.
  const radius = Math.max(...heartOutline.map(([x, y]) => Math.hypot(x, y)));
  const [px, py] = pivots.hourHammer;
  const [x, y] = pivots.hourRecorder;
  let first = Infinity,
    last = -Infinity;
  for (let i = 0; i <= 2000; i++) {
    const opening = (hourSwing * i) / 2000;
    const distance = faceDistance(
      pivots.hourRecorder,
      opening,
      pivots.hourHammer
    );
    if (distance > radius) continue;
    const a = hourSeatAngle,
      b = a + opening;
    const offset =
      (y - py) * (Math.cos(b) - Math.cos(a)) -
      (x - px) * (Math.sin(b) - Math.sin(a));
    const half = Math.sqrt(radius ** 2 - distance ** 2);
    first = Math.min(first, offset - half);
    last = Math.max(last, offset + half);
  }
  expect(last).toBeGreaterThan(first);
  expect(first).toBeGreaterThan(hourFlat.start);
  expect(last).toBeLessThan(hourFlat.end);
});

it("takes up the hammer pin gap, clears the lock and only then seats the hour heart", () => {
  let last = 0;
  for (let i = 0; i <= 200; i++) {
    const opening = hourSwing * (1 - i / 200);
    const angle = lockAngle(opening);
    const [x, y] = lockLink.pin;
    const dx =
      pivots.hourHammer[0] -
      pivots.hourLock[0] +
      x * Math.cos(opening) -
      y * Math.sin(opening);
    const dy =
      pivots.hourHammer[1] -
      pivots.hourLock[1] +
      x * Math.sin(opening) +
      y * Math.cos(opening);
    const projection =
      dx * Math.cos(angle + lockLink.ramp) +
      dy * Math.sin(angle + lockLink.ramp);
    const gap = lockLink.face - projection - lockLink.radius;
    if (opening > 0.24) {
      expect(gap).toBeGreaterThan(0.006);
      expect(angle).toBe(0);
    } else {
      expect(gap).toBeCloseTo(0.006, 8);
      const along =
        dy * Math.cos(angle + lockLink.ramp) -
        dx * Math.sin(angle + lockLink.ramp);
      expect(along).toBeGreaterThan(lockRamp[0][1]);
      expect(along).toBeLessThan(lockRamp[1][1]);
    }
    expect(angle).toBeLessThanOrEqual(last);
    if (faceDistance(pivots.hourRecorder, opening, pivots.hourHammer) < 1.42)
      expect(angle).toBeLessThan(-0.025);
    last = angle;
  }
  expect(last).toBeGreaterThan(-0.05);
});

it("keeps all six hands indexed to their own arbors through timing and reset", () => {
  const clock = initialClock(36);
  const ref = pose(clock).rotation;
  function check(r: typeof ref) {
    function mounted(hand: keyof typeof ref, arbor: keyof typeof ref) {
      expect(r[hand] - r[arbor]).toBeCloseTo(ref[hand] - ref[arbor], 9);
    }
    mounted("hour", "hourWheel");
    mounted("minute", "cannon");
    mounted("second", "fourth");
    mounted("sweep", "heart");
    mounted("minutes", "counter");
    mounted("hours", "hourRecorder");
  }
  push(clock, "toggle", 0);
  advance(clock, 79800);
  check(pose(clock).rotation);
  push(clock, "toggle", 79800);
  advance(clock, 80400);
  check(pose(clock).rotation);
  for (let i = 0; i <= 50; i++) check(pose(clock, i / 50).rotation);
});

it("seats the jumper once per tooth and follows the counter back to zero", () => {
  const pitch = tau / minuteIndex.teeth;
  const clock = initialClock();
  const angles = Array.from({ length: 65 }, (_, i) =>
    jumperAngle((i * pitch) / 64)
  );
  expect(Math.max(...angles) - Math.min(...angles)).toBeGreaterThan(0.001);
  for (let i = 0; i <= minuteIndex.teeth; i++)
    expect(jumperAngle(i * pitch)).toBeCloseTo(angles[0], 9);
  for (let i = 0; i <= 100; i++) {
    const r = pose(clock, i / 100).rotation;
    expect(r.minuteJumper).toBeCloseTo(jumperAngle(r.minutes), 10);
  }
});

it("lifts the minute jumper over one crest with no intermediate seat in either direction", () => {
  const pitch = tau / minuteIndex.teeth;
  for (const side of [-1, 1]) {
    const sweep = Array.from({ length: 513 }, (_, i) =>
      jumperAngle((side * pitch * i) / 512)
    );
    // Spring torque is positive. A second dip past halfway would
    // require the departing finger to lift the rocker again.
    for (let i = 1; i <= 512; i++) {
      if (i <= 256) expect(sweep[i]).toBeLessThan(sweep[i - 1]);
      else expect(sweep[i]).toBeGreaterThan(sweep[i - 1]);
    }
    expect(sweep[0] - sweep[256]).toBeGreaterThan(0.04);
    expect(sweep[512]).toBeCloseTo(sweep[0], 10);
  }
});

it("returns the jumper furthest at the indicated minute from both flanks", () => {
  // A positive spring moment rotates the rocker toward increasing angles.
  // An earlier seat would pull the counter back off the indicated mark.
  const pitch = tau / minuteIndex.teeth;
  for (let n = 0; n < minuteIndex.teeth; n++) {
    const mark = n * pitch;
    const seated = jumperAngle(mark);
    for (const side of [-1, 1]) {
      let previous = seated;
      for (let i = 1; i <= 8; i++) {
        const lift = jumperAngle(mark + (side * i * pitch) / 512);
        expect(lift).toBeLessThan(previous);
        previous = lift;
      }
    }
  }
});

it("keeps both rider centrelines on the groove in the manufacturing fixture", () => {
  const c = initialClock();
  for (let i = 0; i <= 64; i++) {
    const t = i / 64,
      lift = t * t * (3 - 2 * t);
    const { translation } = pose({ ...c, lift: t });
    const shaft = settingPivot[1] * Math.sin(settingAngle(lift));
    expect(shaft).toBeCloseTo(translation.stem[0] + 21.42, 10);
    const theta = stopAngle(lift);
    const hornX =
      stopPivot[0] +
      stopHorn[0] * Math.cos(theta) -
      stopHorn[1] * Math.sin(theta);
    const groove =
      keyless.slidingAxis +
      keyless.grooveOffset +
      keyless.selectorTravel * lift;
    expect(hornX).toBeCloseTo(groove, 9);
    const toeX =
      yokePivot[0] +
      0.183 * Math.cos(yokeAngle(lift)) +
      yokePivot[1] * Math.sin(yokeAngle(lift));
    expect(toeX).toBeCloseTo(groove, 9);
    expect(groove - keyless.grooveOffset - keyless.slidingAxis).toBeCloseTo(
      ((-translation.stem[0] - 21.42) * keyless.selectorTravel) /
        keyless.stemTravel,
      10
    );
  }
});

it("reports the stroke and the loaded detent separately from the crown command", () => {
  const c = initialClock();
  const check = (phase: string, held: boolean) => {
    expect(crownStage(c)).toEqual({
      phase,
      held,
      shifting: phase === "Pulling" || phase === "Returning",
    });
  };
  check("Winding", false);
  selectCrown(c, true, 0);
  check("Pulling", false);
  advance(c, 160);
  selectCrown(c, false, 160);
  check("Returning", false);
  advance(c, 240);
  selectCrown(c, true, 240);
  advance(c, 479);
  check("Pulling", false);
  advance(c, 481);
  check("Setting", true);
  const horn = pose(c).rotation.balanceStop;
  selectCrown(c, false, 481);
  check("Returning", false);
  advance(c, 486);
  expect(pose(c).rotation.balanceStop).toBe(horn);
  selectCrown(c, true, 486);
  check("Pulling", false);
  advance(c, 495);
  check("Setting", true);
  selectCrown(c, false, 495);
  advance(c, 816);
  check("Winding", false);
});

it("requires active thrust, even when a reversal leaves the horn at the rim", () => {
  const pulled = selectorPosition(1, selectorPosition(0));
  expect(stopLoaded(1, pulled)).toBe(true);
  expect(stopLoaded(1, pulled, 0.67)).toBe(false);
  expect(stopLoaded(1, pulled, 0.8)).toBe(false);
  const joints: (keyof typeof pulled)[] = ["lever", "yoke", "travel", "stop"];
  for (const key of joints) {
    expect(stopLoaded(1, { ...pulled, [key]: pulled[key] + 0.001 })).toBe(
      false
    );
  }
  const loose = selectorPosition(0.999, pulled);
  expect(loose).toEqual(pulled);
  expect(stopLoaded(0.999, loose)).toBe(false);

  const c = initialClock();
  selectCrown(c, true, 0);
  advance(c, 400);
  selectCrown(c, false, 400);
  advance(c, 410);
  selectCrown(c, true, 410);
  expect(pose(c).rotation.balanceStop).toBe(pulled.stop);
  // The stem is still crossing its own slack on the re-pull.
  advance(c, 415);
  expect(runningSeconds(c)).toBeCloseTo(0.335, 10);
  advance(c, 600);
  expect(runningSeconds(c)).toBeCloseTo(0.34, 10);
});

it("takes up each clearance before moving its follower in either direction", () => {
  const c = initialClock();
  const pin = (r: number, a: number) =>
    Math.max(
      ...Array.from({ length: 20 }, (_, j) => r * Math.cos(a + (j * tau) / 20))
    );
  for (const setting of [true, false]) {
    const start = setting ? 0 : 320;
    const direction = setting ? 1 : -1;
    selectCrown(c, setting, start);
    const onset = [0, 0, 0, 0];
    const positions = () => {
      const { rotation, translation } = pose(c);
      return [
        -rotation.settingLever,
        rotation.yoke,
        translation.slidingPinion[0],
        rotation.balanceStop,
      ];
    };
    let last = positions();
    for (let i = 1; i <= 128; i++) {
      advance(c, start + 2.5 * i);
      const now = positions();
      now.forEach((value, j) => {
        const change = direction * (value - last[j]);
        expect(change).toBeGreaterThanOrEqual(-1e-12);
        if (change > 1e-10 && !onset[j]) onset[j] = i * 2.5;
      });
      const [lever, yoke, slider] = now;
      if (onset[0]) {
        const stem = pose(c).translation.stem[0] + 21.42;
        const stud = -settingPivot[1] * Math.sin(lever);
        const gap =
          selectorFit.stemHalf -
          direction * (stud - stem) -
          pin(selectorFit.leverStud, lever);
        expect(gap).toBeCloseTo(selectorFit.film, 10);
      }
      if (onset[2]) {
        const toe =
          yokePivot[0] + 0.183 * Math.cos(yoke) + yokePivot[1] * Math.sin(yoke);
        const gap =
          selectorFit.grooveHalf -
          direction * (toe - slider - keyless.grooveOffset) -
          pin(selectorFit.toe, yoke);
        expect(gap).toBeCloseTo(selectorFit.film, 10);
      }
      last = now;
    }
    expect(onset).toEqual(setting ? [30, 30, 45, 57.5] : [30, 30, 47.5, 60]);
  }
});

it("retraces the same crown angle after reversing at half a tooth", () => {
  const pitch = tau / keyless.slidingLeaves;
  for (const sign of [-1, 1]) {
    for (const part of [2.5, 7.5, 12.5]) {
      for (const bias of [-1e-6, 0, 1e-6]) {
        for (const frames of [0, 120]) {
          const c = initialClock();
          c.paused = true;
          selectCrown(c, true, 0);
          turnCrown(c, sign * 15, 320);
          const end = 320 + ((part + bias) * 1000) / 24;
          if (frames)
            for (let t = 320; t < end; t += 1000 / frames) advance(c, t);
          const target = sign * (Math.floor(part / 5) + Number(bias > 0));
          const setting = sign * ((part + bias) / 5);
          for (let i = 0; i < 6; i++) {
            const pull = i % 2 === 1;
            const start = end + i * 320;
            selectCrown(c, pull, start);
            advance(c, start + 320);
            const { axial } = pose(c);
            expect(axial.stem / pitch).toBeCloseTo(pull ? setting : target, 10);
            expect(axial.crown).toBe(axial.slidingPinion);
            expect(crownStage(c).held).toBe(pull);
            expect(c.releases).toBe(0);
            expect(c.turns).toBe(0);
          }
        }
      }
    }
  }
});

it("reaches each crown detent at the end of the same 320 ms stroke", () => {
  for (const fps of [24, 60, 120, 144]) {
    const c = initialClock();
    for (const setting of [true, false]) {
      const start = c.last;
      selectCrown(c, setting, start);
      for (let i = 1; (1000 * i) / fps < 320; i++)
        advance(c, start + (1000 * i) / fps);
      const early = { ...c };
      advance(early, start + 320 - 1e-6);
      expect(crownStage(early).shifting).toBe(true);
      expect(crownStage(early).held).toBe(false);
      advance(c, start + 320);
      expect(c.lift).toBe(Number(setting));
      expect(crownStage(c).held).toBe(setting);
      expect(crownStage(c).shifting).toBe(false);
    }
  }
});

it("keeps the square keyed through the pull and return", () => {
  const c = initialClock();
  const k = keyless;
  expect(k.socketHalf).toBeGreaterThan(k.squareHalf);
  expect(k.socketHalf).toBeLessThan(Math.SQRT2 * k.squareHalf);
  for (let i = 0; i <= 200; i++) {
    const { translation, axial } = pose({
      ...c,
      lift: 1 - Math.abs(i - 100) / 100,
    });
    const d = translation.stem[0] + 21.42;
    const x = translation.slidingPinion[0];
    expect(k.squareStart + d).toBeLessThan(x - 0.583);
    expect(k.squareEnd + d - (x - 0.583)).toBeGreaterThan(0.42);
    expect(axial.stem).toBe(axial.slidingPinion);
  }
});

it("keeps the yoke return on its moving stud throughout selection", () => {
  const c = initialClock();
  const { anchor, follower, stud, toe, radius, gap } = yokeReturn;
  for (let i = 0; i <= 200; i++) {
    const { rotation: r } = pose({ ...c, lift: i / 200 });
    const a = r.yoke,
      b = r.yokeSpring;
    const dx =
      yokePivot[0] +
      follower[0] * Math.cos(a) -
      follower[1] * Math.sin(a) -
      anchor[0] -
      toe[0] * Math.cos(b) +
      toe[1] * Math.sin(b);
    const dy =
      yokePivot[1] +
      follower[0] * Math.sin(a) +
      follower[1] * Math.cos(a) -
      anchor[1] -
      toe[0] * Math.sin(b) -
      toe[1] * Math.cos(b);
    expect(Math.hypot(dx, dy)).toBeCloseTo(stud + radius + gap, 10);
  }
});

it("keeps the wire on the catch shaft throughout the slot", () => {
  // Independent local registrations of the shoulder in DTK 14 and
  // the second service. Allow the observed spread of both centers.
  for (const [x, y] of [
    [-9.48, -4.2],
    [-9.53, -4.18],
  ]) {
    expect(Math.hypot(latch.bolt[0] - x, latch.bolt[1] - y)).toBeLessThan(0.05);
  }
  let shortest = Infinity;
  for (let i = 0; i <= 256; i++) {
    const pin = boltPosition(0, i / 256);
    const a = wireAngle(pin);
    const dx = pin[0] - latch.bend[0];
    const dy = pin[1] - latch.bend[1];
    const normal = dy * Math.cos(a) - dx * Math.sin(a);
    const reach = dx * Math.cos(a) + dy * Math.sin(a);
    expect(normal - latch.guideRadius - latch.wire).toBeCloseTo(latch.gap, 10);
    expect(reach).toBeGreaterThan(0);
    shortest = Math.min(shortest, latch.legLength - reach);
  }
  expect(shortest).toBeGreaterThan(0.07);
});

it("keeps the moving wire seated on the bend without stretching", () => {
  const points = catchRibbon(0);
  for (let i = 0; i <= 256; i++) {
    const angle = wireAngle(boltPosition(0, i / 256));
    expect(catchRibbon(angle, points)).toBe(points);
    const c = Math.cos(angle),
      s = Math.sin(angle);
    let x = 0,
      y = 0,
      length = 0;
    for (let j = 0; j < points.length; j += 12) {
      const u = (points[j] + points[j + 3]) / 2;
      const v = (points[j + 1] + points[j + 4]) / 2;
      if (j === 0) {
        expect(c * u - s * v).toBeCloseTo(latch.join[0], 7);
        expect(s * u + c * v).toBeCloseTo(latch.join[1], 7);
        const dx = points[0] - points[3],
          dy = points[1] - points[4];
        expect(
          Math.abs(
            (c * dx - s * dy) * Math.sin(latch.arcStart) -
              (s * dx + c * dy) * Math.cos(latch.arcStart)
          )
        ).toBeLessThan(1e-7);
      } else length += Math.hypot(u - x, v - y);
      x = u;
      y = v;
    }
    expect(length).toBeCloseTo(latch.legLength + Math.hypot(...latch.join), 6);
    expect(y).toBeCloseTo(0, 8);
    expect(x).toBeGreaterThan(latch.legLength - 0.006);
  }
});

it("clears the entire hook arc on the first stage of reset", () => {
  const release = resetStroke(0.18);
  const retracted = boltPosition(0, release)[1];
  let highest = -Infinity;
  for (let i = 0; i <= 4096; i++) {
    const angle = (-hammerSwing * i) / 4096;
    const [x, y] = boltPosition(angle, 0, 1);
    highest = Math.max(highest, y);
    expect(
      (x - latch.bolt[0]) * Math.cos(latch.axis) +
        (y - latch.bolt[1]) * Math.sin(latch.axis)
    ).toBeCloseTo(0, 10);
    expect(boltPosition(angle, release, 1)[1]).toBeCloseTo(retracted, 10);
  }
  expect(retracted - highest).toBeGreaterThan(0.03);
  expect(boltPosition(-hammerSwing, 0, 1)[1]).toBe(latch.bolt[1]);
  const full = boltPosition(0, 1);
  expect(
    Math.hypot(full[0] - latch.bolt[0], full[1] - latch.bolt[1])
  ).toBeLessThan(latch.slotLength);
});

it("slides parallel to the retaining face and blocks reverse hammer motion", () => {
  // Check the signed distance to the actual finite flank. An uncommanded
  // drop would penetrate the seated pin, even with zero sliding friction.
  const [x, y] = latch.bolt;
  const [a, b] = pivots.hammer;
  function flank(hammer: number) {
    const u =
      (x - a) * Math.cos(hammer) + (y - b) * Math.sin(hammer) + a - hook[0];
    const v =
      (y - b) * Math.cos(hammer) - (x - a) * Math.sin(hammer) + b - hook[1];
    const d = u * Math.cos(latch.axis) + v * Math.sin(latch.axis);
    const t = v * Math.cos(latch.axis) - u * Math.sin(latch.axis);
    expect(t).toBeLessThan(0);
    expect(t).toBeGreaterThan(latch.ramp[1]);
    return d - latch.hookRadius - latch.radius;
  }
  expect(flank(0)).toBeCloseTo(latch.gap, 10);
  expect(flank(-0.001)).toBeLessThan(0);
  expect(boltPosition(0, 0)).toEqual(latch.bolt);
});

it("seats the pin only after the first lift, continuously through the stroke", () => {
  let limit = Infinity;
  for (const steps of [512, 1024, 2048]) {
    const c = initialClock();
    push(c, "toggle", 0);
    let previous = latch.bolt[1],
      largest = 0,
      early = 0;
    for (let i = 0; i <= steps; i++) {
      advance(c, (200 * i) / steps);
      const { rotation, translation } = pose(c);
      const pin = translation.hammerBolt[1];
      if (rotation.hammer >= 0) early = Math.max(early, pin - latch.bolt[1]);
      largest = Math.max(largest, Math.abs(pin - previous));
      previous = pin;
    }
    expect(early).toBeGreaterThan(0.024);
    expect(previous).toBe(latch.bolt[1]);
    expect(largest).toBeLessThan(limit);
    limit = largest * 0.53;
  }
});
it("keeps the post against the operating yoke and the loop against its stud", () => {
  const point = (
    [a, b]: readonly number[],
    x: number,
    y: number,
    t: number
  ) => [
    a + x * Math.cos(t) - y * Math.sin(t),
    b + x * Math.sin(t) + y * Math.cos(t),
  ];
  const free = returnShape(freeNotch);
  // Relative bending energy for constant stiffness. A further push
  // must load the leaf, so its reaction tends to release the pusher.
  function energy(angle: number) {
    const path = returnShape(yokePin(angle));
    return path.slice(1).reduce((sum, p, i) => {
      const prev = path[i];
      return (
        sum +
        (p.angle - prev.angle) ** 2 / Math.hypot(p.x - prev.x, p.y - prev.y)
      );
    }, 0);
  }
  const c = initialClock();
  for (const start of [0, 900]) {
    push(c, "toggle", start);
    for (let i = 0; i <= 150; i++) {
      advance(c, start + i * 5);
      const { rotation: r, translation: t } = pose(c);
      const angle = r.resetTrip;
      const [px, py] = point(t.pawl, ...pawlPost, r.pawl);
      const side =
        (py - pivots.resetTrip[1]) * Math.cos(angle + yokeFace.angle) -
        (px - pivots.resetTrip[0]) * Math.sin(angle + yokeFace.angle);
      expect(side - yokeFace.offset - pawlPostRadius).toBeCloseTo(0.006, 8);
      const along =
        (px - pivots.resetTrip[0]) * Math.cos(angle + yokeFace.angle) +
        (py - pivots.resetTrip[1]) * Math.sin(angle + yokeFace.angle);
      expect(along).toBeGreaterThan(yokeFace.near);
      expect(along).toBeLessThan(yokeFace.far);
      const [x, y] = point(pivots.resetTrip, tripPost[0], tripPost[1], angle);
      const path = returnShape(yokePin(angle));
      expect(r.tripSpring).toBe(0);
      expect(path[0]).toEqual(free[0]);
      const tip = path[path.length - 1],
        end = free[free.length - 1];
      const [u, v] = point(
        [tip.x, tip.y],
        freeNotch[0] - end.x,
        freeNotch[1] - end.y,
        tip.angle
      );
      expect(Math.hypot(x - u, y - v)).toBeLessThan(1e-9);
      expect(energy(angle - 1e-5)).toBeGreaterThan(energy(angle));
    }
  }
});

it("releases the spring only after the yoke pin clears it", () => {
  for (const turn of [0, -0.155, -0.34]) {
    expect(notchPosition(turn, 0.2)).toEqual(yokePin(turn));
    expect(notchPosition(turn, 0.3)).toEqual(freeNotch);
    expect(notchPosition(turn, 24)).toEqual(freeNotch);
    for (let k = 0; k <= 100; k++) {
      const lift = 0.2 + k * 0.001;
      const a = notchPosition(turn, lift);
      expect(returnShape(a)[0]).toEqual(returnShape(freeNotch)[0]);
      expect(a[0]).toBeGreaterThanOrEqual(freeNotch[0]);
      expect(a[1]).toBeGreaterThanOrEqual(freeNotch[1]);
    }
  }
});

it("keeps the mounting eye fixed and the concave end concentric through the upper stroke", () => {
  const free = returnShape(freeNotch);
  const pin = yokePin(0);
  const rest = returnShape(pin);
  const notch = rest[rest.length - 1];
  const a = notch.angle + 1.3;
  const x = pin[0] - tripAnchor[0] + notchRadius * Math.cos(a);
  const y = pin[1] - tripAnchor[1] + notchRadius * Math.sin(a);
  const vertices = new Float32Array([0.12, 0.04, 2.55, x, y, 2.55]);
  const bend = mountReturnLeaf(vertices),
    out = vertices.slice();
  for (const target of [
    freeNotch,
    ...Array.from({ length: 101 }, (_, i) => yokePin((-0.34 * i) / 100)),
  ]) {
    bend(target, out);
    expect(out.slice(0, 3)).toEqual(vertices.slice(0, 3));
    const radius = Math.hypot(
      out[3] + tripAnchor[0] - target[0],
      out[4] + tripAnchor[1] - target[1]
    );
    expect(radius - returnStudRadius).toBeCloseTo(0.01, 6);
    const path = returnShape(target);
    let maxStretch = 0;
    for (let i = 1; i < path.length; i++) {
      const distance = (p: typeof path) =>
        Math.hypot(p[i].x - p[i - 1].x, p[i].y - p[i - 1].y);
      maxStretch = Math.max(
        maxStretch,
        Math.abs(distance(path) - distance(free))
      );
    }
    expect(maxStretch).toBeLessThan(1e-12);
  }
});

it("indexes both ends of the sliding pinion after partial wind and reverse setting", () => {
  const c = initialClock(24);
  c.paused = true;
  const pitch = tau / keyless.slidingLeaves;
  let now = 0;
  for (const change of [-17, 36, 8, -12]) {
    turnCrown(c, 0.173, now);
    advance(c, (now += 500));
    const wound = pose(c).axial;
    selectCrown(c, true, now);
    advance(c, (now += 400));
    const pulled = pose(c);
    expect(Math.abs(pulled.axial.crown - wound.crown)).toBeLessThanOrEqual(
      pitch / 2 + 1e-10
    );
    turnCrown(c, change, now);
    advance(c, (now += 2000));
    const set = pose(c);
    expect(set.axial.crown - pulled.axial.crown).toBeCloseTo(
      (change * tau) / 60,
      9
    );
    expect(set.axial.windingPinion).toBe(wound.windingPinion);
    selectCrown(c, false, now);
    advance(c, (now += 400));
    const pushed = pose(c).axial;
    expect(Math.abs(pushed.crown - set.axial.crown)).toBeLessThanOrEqual(
      pitch / 2 + 1e-10
    );
    const teeth = (pushed.slidingPinion - pushed.windingPinion) / pitch;
    expect(teeth).toBeCloseTo(Math.round(teeth), 9);
  }
});

it("keeps the dogs in phase until the seated selector clears the winding teeth", () => {
  // At 98 ms the driven slider has advanced only 0.09244 mm. Its
  // dogs still overlap the winding dogs by 0.00156 along the shaft.
  for (const speed of [0.01, 0.1, 1, 60, 900] satisfies Speed[]) {
    const c = initialClock(36);
    c.speed = speed;
    const start = 145000 / speed;
    selectCrown(c, true, start);
    for (let i = 0; i <= 98; i++) {
      advance(c, start + i);
      const r = pose(c).axial;
      expect(r.slidingPinion).toBe(r.windingPinion);
    }
  }
});

it("chooses the nearer gap on leaving each mesh, including skipped frames", () => {
  // At 900x the setting side moves past a half pitch before separation.
  // Sample unwrapped angles, since a whole pitch slips past a modulo check.
  const c = initialClock(36);
  c.speed = 900;
  const start = 145000 / c.speed;
  const pitch = tau / keyless.slidingLeaves;
  selectCrown(c, true, start);
  const skipped = { ...c, work: { ...c.work } };
  advance(skipped, start + 320);
  const stroke = (from: number) => {
    let old = pose(c).axial.stem;
    for (let ms = 1; ms <= 320; ms++) {
      advance(c, from + ms);
      const r = pose(c).axial;
      expect(r.stem).toBe(r.slidingPinion);
      expect(Math.abs(r.stem - old)).toBeLessThan(pitch / 100);
      old = r.stem;
    }
    expect(pose(skipped).axial.stem).toBeCloseTo(old, 9);
    expect(c.releases).toBeCloseTo(skipped.releases, 8);
    return old;
  };
  const pulled = stroke(start);
  // The chosen tooth is one earlier than the tooth facing the stem
  // at button press, even if one frame spans the whole transfer.
  expect(pulled - angles(c).cannon).toBeCloseTo(-pitch, 9);
  for (const clock of [c, skipped]) selectCrown(clock, false, start + 320);
  advance(skipped, start + 640);
  expect(stroke(start + 320)).toBeCloseTo(pitch, 9);
});

it("retraces a partial crown shift when the running train passes half a pitch", () => {
  for (const repull of [false, true]) {
    const c = initialClock(36);
    c.speed = 60;
    if (repull) selectCrown(c, true, 2130);
    selectCrown(c, !repull, 2450);
    advance(c, 2530);
    const before = pose(c);
    selectCrown(c, repull, 2530);
    const after = pose(c);
    expect(after.axial).toEqual(before.axial);
    expect(after.translation.slidingPinion).toEqual(
      before.translation.slidingPinion
    );
    advance(c, 2850);
    const { axial, rotation } = pose(c);
    const phase = repull
      ? 12 * axial.slidingPinion + 14 * rotation.settingGear
      : 12 * (axial.slidingPinion - axial.windingPinion);
    expect(Math.sin(phase / 2)).toBeCloseTo(0, 9);
  }
});

it("integrates the same input, losses and impulse over a coarse or fine wind", () => {
  for (const running of [true, false]) {
    const simulate = (dt: number) => {
      const c = initialClock(0);
      if (running) push(c, "toggle", 0);
      turnCrown(c, fullWind, 0);
      for (let t = dt; t < 14000; t += dt) advance(c, t);
      advance(c, 14000);
      expect(energy(c).residual).toBeCloseTo(0, 9);
      expect(c.work[running ? "recorder" : "slip"]).toBeGreaterThan(0);
      const openSeconds = running ? toothEntry * clutchDuration : 14;
      expect(c.work.slip).toBeCloseTo(
        (loads.slip * 6 * openSeconds) / releasesPerTurn,
        11
      );
      expect(c.work.recorder).toBeCloseTo(
        (loads.recorder * 6 * (14 - openSeconds)) / releasesPerTurn,
        11
      );
      expect(energy(c).margin).toBeGreaterThan(0);
      expect(c.turns).toBeCloseTo(390 / 14);
      expect(c.work.returned).toBeGreaterThan(0);
      runDown(c, 14000);
      advance(c, 28000);
      expect(energy(c).stored).toBeCloseTo(0, 9);
      expect(energy(c).residual).toBeCloseTo(0, 9);
      expect(c.releases).toBeCloseTo((390 / 56) * releasesPerTurn, 8);
      return c.work;
    };
    const a = simulate(37),
      b = simulate(14000);
    const keys: (keyof typeof a)[] = [
      "input",
      "returned",
      "train",
      "slip",
      "recorder",
      "impulse",
    ];
    for (const key of keys) expect(a[key]).toBeCloseTo(b[key], 9);
  }
});

it("holds a partial hand setting on insertion and waits for the winding dogs", () => {
  const c = initialClock(15);
  selectCrown(c, true, 0);
  turnCrown(c, 25, 320);
  advance(c, 570);
  expect(c.offset).toBeCloseTo(6);
  const minute = angles(c).minute;
  selectCrown(c, false, 570);
  expect(angles(c).minute).toBeCloseTo(minute, 9);
  turnCrown(c, 1, 570);
  advance(c, 800);
  expect(c.turns).toBe(0);
  advance(c, 1140);
  expect(c.turns).toBeCloseTo(1);
  expect(c.offset).toBeCloseTo(6);
  expect(energy(c).residual).toBeCloseTo(0, 9);
});

it("leaves a rod gap at rest and keeps the rendered slide on the heel", () => {
  expect(slideContact(0).rodGap).toBeGreaterThan(0.5);
  expect(slideContact(takeUp).angle).toBeCloseTo(hourSwing);
  for (const f of [takeUp, 0.6, 1, 0.7, takeUp])
    expect(slideContact(f).rodGap).toBeCloseTo(hourLink.gap, 8);
  expect(slideContact(1).angle).toBeCloseTo(0);
  const c = initialClock();
  const rest = hourSlidePosition(0);
  expect(pose(c).translation.hourSlide).toEqual(rest);
  for (const phase of [0, 0.12, 0.18, 0.61, 0.74, 0.82, 0.87, 0.92, 0.96, 1]) {
    const replay = pose(c, phase);
    const stroke = resetStroke(phase);
    expect(replay.translation.hourSlide).toEqual(hourSlidePosition(stroke));
    if (stroke <= takeUp) expect(replay.translation.hourSlide).toEqual(rest);
  }
});

it("uses the incoming flank before the last beat, then lets the jumper seat", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  let previous = 0;
  for (let beat = 350; beat < 360; beat++) {
    for (let i = 0; i <= 32; i++) {
      advance(c, ((beat + 1 - impulseWindow * (1 - i / 32)) * 1000) / 6);
      const r = pose(c).rotation;
      const progress = (r.counter * minuteIndex.teeth) / tau;
      expect(progress).toBeGreaterThanOrEqual(previous - 1e-9);
      expect(r.transfer).toBeCloseTo((-progress * tau) / minuteIndex.leaves, 8);
      expect(r.minuteJumper).toBeCloseTo(jumperAngle(r.counter), 8);
      expect(r.minutes).toBe(r.counter);
      expect(r.minuteHeart).toBe(r.counter);
      if (beat === 354 && i === 32) {
        expect(progress).toBeGreaterThan(0.2);
        expect(progress).toBeLessThan(0.35);
      }
      if (beat === 358 && i === 32) expect(progress).toBeCloseTo(0.5, 8);
      previous = progress;
    }
  }
  expect(previous).toBeCloseTo(1);
  expect(recordedSeconds(c)).toBe(60);
});

it("advances one tooth per lap after stopping on every loaded pickup pose", () => {
  const beat = 1000 / 6;
  // Nine start beats cover the fine rim's 160/360 phase cycle. Change
  // the phase again on resume without changing the held staff angle.
  for (let phase = 0; phase < 9; phase++) {
    for (let n = 353; n <= 359; n++) {
      const c = initialClock(36);
      const stop = (phase + n) * beat;
      const resume = stop + (4 + phase) * beat;
      push(c, "toggle", phase * beat);
      push(c, "toggle", stop);
      const loaded = pose(c).rotation;
      expect(loaded.minutes).toBeGreaterThan(0);
      expect(loaded.minutes).toBeLessThanOrEqual(tau / 60 + 1e-10);
      push(c, "toggle", resume);
      const held = pose(c).rotation;
      expect(held.minutes).toBeCloseTo(loaded.minutes, 10);
      expect(held.finger).toBeCloseTo(loaded.finger, 10);
      const first = resume + (360 - n) * beat;
      const check = (turns: number) => {
        const r = pose(c).rotation;
        expect(r.finger).toBeCloseTo(turns * tau, 8);
        expect(r.minutes).toBeCloseTo((turns * tau) / 30, 8);
        expect(r.transfer - c.transferHome).toBeCloseTo((-turns * tau) / 20, 8);
        expect(r.minutes).toBe(r.counter);
        expect(r.minutes).toBe(r.minuteHeart);
        expect(pose(c).translation.finger).toEqual([0, 0]);
      };
      advance(c, first);
      check(1);
      advance(c, first + 60000);
      check(2);
      // Cross a complete minute-register turn. On reset its meshed
      // transfer retains half a turn, including through the next start.
      const final = first + 29 * 60000;
      push(c, "toggle", final);
      check(30);
      push(c, "reset", final + 350);
      push(c, "toggle", final + 1000);
      check(0);
      expect(Math.abs(c.transferHome)).toBeCloseTo(Math.PI, 8);
      advance(c, final + 61000);
      check(1);
    }
  }
});

it("counts complete runner laps from engagement partway through a release", () => {
  const beat = 1000 / 6;
  for (let phase = 0; phase < 9; phase++) {
    for (const fraction of [0.01, 0.25, 0.5, 0.75, 0.99]) {
      const c = initialClock(36);
      const entry = (phase + 1 - impulseWindow * (1 - fraction)) * beat;
      push(c, "toggle", entry - 1000 * clutchDuration * toothEntry);
      advance(c, (phase + 352) * beat);
      expect(pose(c).rotation.minutes).toBe(0);
      let previous = 0;
      for (let n = 353; n <= 360; n++) {
        advance(c, (phase + n) * beat);
        const step = (pose(c).rotation.minutes * 30) / tau;
        expect(step).toBeGreaterThanOrEqual(previous - 1e-9);
        expect(step).toBeLessThanOrEqual(1 + 1e-9);
        previous = step;
      }
      // The same point of the same impulse type recurs 360 beats
      // later. Measure a lap on the staff rather than at button press.
      for (const lap of [1, 2, 30]) {
        advance(c, entry + 60000 * lap);
        const r = pose(c).rotation;
        expect(r.finger).toBeCloseTo(lap * tau, 8);
        expect((r.minutes * 30) / tau).toBeCloseTo(lap, 8);
        expect((-r.transfer * 20) / tau).toBeCloseTo(lap, 8);
      }
    }
  }
});

it("holds each partly indexed reading through stop and the start of reset", () => {
  for (const minute of [0, 1, 14, 15, 28, 29, 30, 719]) {
    for (let beat = 352; beat <= 359; beat++) {
      const t = 60000 * minute + (beat * 1000) / 6;
      const c = initialClock(36);
      push(c, "toggle", 0);
      advance(c, t);
      const held = pose(c).rotation;
      push(c, "toggle", t);
      advance(c, t + 330);
      expect(pose(c).rotation.minutes).toBeCloseTo(held.minutes, 7);
      push(c, "reset", t + 330);
      const reset = pose(c).rotation;
      for (const k of [
        "minutes",
        "minuteHeart",
        "transfer",
        "sweep",
        "finger",
        "hours",
      ] satisfies (keyof typeof reset)[]) {
        expect(Math.cos(reset[k])).toBeCloseTo(Math.cos(held[k]), 7);
        expect(Math.sin(reset[k])).toBeCloseTo(Math.sin(held[k]), 7);
      }
      advance(c, t + 1230);
      expect(pose(c).rotation.counter).toBeCloseTo(0, 8);
    }
  }
});

it("finishes a released minute on Stop while the sweep stays put", () => {
  const c = initialClock();
  push(c, "toggle", 54);
  push(c, "toggle", 59950);
  const skipped = { ...c };
  advance(c, 60050);
  expect(transmitting(c)).toBe(false);
  const mid = pose(c).rotation;
  expect(mid.minutes).toBeGreaterThan(tau / 60);
  expect(mid.minutes).toBeLessThan(tau / 30);
  c.paused = true;
  advance(c, 61050);
  expect(pose(c).rotation.minutes).toBe(mid.minutes);
  c.paused = false;
  advance(c, 61550);
  advance(skipped, 60550);
  const seat = pose(c).rotation;
  expect(seat.minutes).toBeCloseTo(tau / 30, 9);
  expect(seat.minutes).toBe(pose(skipped).rotation.minutes);
  expect(seat.minuteHeart).toBe(seat.minutes);
  expect(seat.transfer).toBeCloseTo(-tau / 20, 9);
  expect(seat.minuteJumper).toBeCloseTo(jumperAngle(0), 9);
  expect(seat.sweep).toBe(mid.sweep);
  expect(indicatedElapsed(c)).toBeCloseTo(59.928839, 5);
  push(c, "toggle", c.last);
  advance(c, c.last + 700);
  expect(pose(c).rotation.minutes).toBeCloseTo(seat.minutes, 9);
  push(skipped, "reset", skipped.last);
  expect(pose(skipped).rotation.minutes).toBeCloseTo(seat.minutes, 9);
  advance(skipped, skipped.last + 500);
  expect(pose(skipped).rotation.minutes).toBe(0);
});

it("lets a released jumper settle through a running lock without another beat", () => {
  const beat = 1000 / 6;
  for (const side of [0, 1]) {
    for (const fraction of [0.15, 0.45, 0.75, 0.95]) {
      const entry = (side + 1 - impulseWindow * (1 - fraction)) * beat;
      const lock = (360 + side) * beat;
      const c = initialClock();
      push(c, "toggle", entry - 1000 * clutchDuration * toothEntry);
      const skipped = { ...c };
      advance(c, lock);
      const start = angles(c);
      expect(start.counter).toBeGreaterThan(tau / 60);
      expect(start.counter).toBeLessThan(tau / 30);
      const staff = c.recorded;
      const midpoint = lock + 0.25 * beat;
      advance(c, midpoint);
      expect(angles(c).counter).toBeGreaterThan(start.counter);
      expect(angles(c).runner).toBe(start.runner);
      expect(c.recorded).toBe(staff);
      // One large frame can land in the next recoil, or skip it entirely.
      for (const t of [
        lock + 0.94 * beat,
        lock + 0.96032 * beat,
        lock + beat,
      ]) {
        advance(c, t);
        const single = { ...skipped };
        advance(single, t);
        const current = angles(c);
        expect(current.counter).toBeCloseTo(angles(single).counter, 9);
        expect(current.transfer).toBeCloseTo(angles(single).transfer, 9);
      }
      expect(angles(c).counter).toBeCloseTo(tau / 30, 9);
      advance(c, lock + 60000 + beat);
      expect(angles(c).counter).toBeCloseTo(tau / 15, 9);
    }
  }
});

it("finishes only released minutes when hacking or exhausting the train", () => {
  for (const hack of [true, false]) {
    // A fractional start leaves the runner beyond the crest at 60 s.
    // A whole-beat start at the preceding lock holds exactly half pitch.
    for (const released of [true, false]) {
      const held = released ? 60000 : 59850;
      const c = initialClock(hack ? 1 : held / 3600000);
      push(c, "toggle", released ? 54 : 0);
      if (hack) selectCrown(c, true, held - 320);
      const skipped = { ...c };
      advance(c, held);
      const start = pose(c).rotation;
      const reserve = reserveSeconds(c);
      const staff = c.recorded;
      if (released) {
        expect(start.counter).toBeGreaterThan(tau / 60);
        expect(start.counter).toBeLessThan(tau / 30);
      } else expect(start.counter).toBeCloseTo(tau / 60, 8);
      advance(c, held + 30);
      const mid = pose(c).rotation;
      if (released) {
        expect(mid.counter).toBeGreaterThan(start.counter);
        expect(mid.counter).toBeLessThan(tau / 30);
        c.paused = true;
        advance(c, held + 1030);
        expect(pose(c).rotation.counter).toBe(mid.counter);
        c.paused = false;
      }
      advance(c, held + 1250);
      advance(skipped, held + 250);
      const seat = pose(c).rotation;
      const index = released ? 1 : 0.5;
      expect(seat.counter).toBeCloseTo((index * tau) / 30, 9);
      expect(seat.transfer).toBeCloseTo((-index * tau) / 20, 9);
      expect(seat.counter).toBeCloseTo(pose(skipped).rotation.counter, 9);
      expect(seat.sweep).toBe(start.sweep);
      expect(seat.finger).toBe(start.finger);
      expect(c.recorded).toBe(staff);
      expect(reserveSeconds(c)).toBe(reserve);
      expect(c.paused).toBe(!hack);
      if (hack) selectCrown(c, false, c.last);
      else turnCrown(c, 1, c.last);
      advance(c, c.last + 750);
      expect(pose(c).rotation.counter).toBeCloseTo(tau / 30, 9);
      advance(c, c.last + 60000);
      expect(pose(c).rotation.counter).toBeCloseTo(tau / 15, 9);
    }
  }
});

it("settles a released minute while a queued wind waits for the dogs", () => {
  for (const released of [true, false]) {
    const end = released ? 60000 : 59850;
    const c = initialClock(end / 3600000);
    push(c, "toggle", released ? 54 : 0);
    selectCrown(c, true, end - 320);
    selectCrown(c, false, end);
    const reference = { ...c };
    const staff = c.recorded;
    turnCrown(c, 1, end);
    for (const dt of [20, 50, 100, 300]) {
      advance(reference, end + dt);
      advance(c, end + dt);
      expect(c.recorded).toBe(staff);
      expect(c.turns).toBe(0);
      expect(c.paused).toBe(false);
      expect(reserveSeconds(c)).toBe(0);
      const r = pose(c).rotation;
      const expected = pose(reference).rotation;
      for (const part of [
        "counter",
        "transfer",
        "minuteJumper",
        "finger",
      ] satisfies (keyof typeof r)[])
        expect(r[part]).toBeCloseTo(expected[part], 10);
    }
    expect(angles(c).counter).toBeCloseTo(released ? tau / 30 : tau / 60, 9);
    advance(c, end + 750);
    expect(c.turns).toBe(1);
    expect(c.recorded).toBeGreaterThan(staff);
    expect(angles(c).counter).toBeCloseTo(tau / 30, 9);
    advance(c, end + 60750);
    expect(angles(c).counter).toBeCloseTo(tau / 15, 9);
  }
});

it("inspects the next reachable point even if the tooth is already moving", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  advance(c, 59000);
  expect(indexingMinute(c)).toBe(true);
  for (const paused of [false, true]) {
    const early = { ...c, paused };
    expect(minuteInspection(early)).toMatchObject({
      halfway: false,
      finish: false,
    });
    inspectMinute(early, early.last);
    expect(early.paused).toBe(true);
    expect(indicatedElapsed(early)).toBeCloseTo(359 / 6, 8);
    expect(minuteInspection(early)).toMatchObject({
      halfway: true,
      finish: true,
    });
  }
  advance(c, 59840);
  const atRelease = { ...c };
  inspectMinute(atRelease, atRelease.last);
  expect(atRelease.paused).toBe(true);
  expect(atRelease.releases).toBe(c.releases);
  advance(c, 59999);
  const offered = minuteInspection(c);
  expect(offered).toMatchObject({ halfway: false, finish: true });
  const late = { ...c };
  inspectMinute(late, 60005, offered?.minute);
  expect(late.paused).toBe(true);
  expect(indicatedElapsed(late)).toBeCloseTo(60, 9);
  expect(runningSeconds(late)).toBeCloseTo(60.005, 9);
  inspectMinute(c, c.last);
  expect(indicatedElapsed(c)).toBeCloseTo(60, 9);
});

it("blocks minute inspection while Stop is queued", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  push(c, "toggle", 220);
  advance(c, 300);
  expect(c.pending).toBe("toggle");
  expect(c.engaged).toBe(1);
  expect(minuteInspection(c)).toBeNull();
  const before = { ...c };
  inspectMinute(c, 300);
  expect(c).toEqual(before);
});

it("can pause halfway up the tooth and finish the step using the same reserve", () => {
  for (const speed of [0.01, 0.1, 1, 60, 900] satisfies Speed[]) {
    const c = initialClock(1);
    push(c, "toggle", 0);
    advance(c, 900);
    c.speed = speed;
    const toe = pose(c).rotation.minuteJumper;
    inspectMinute(c, 900);
    expect(c.paused).toBe(true);
    expect(indexingMinute(c)).toBe(true);
    const mid = pose(c).rotation;
    expect(mid.counter).toBeCloseTo(tau / 60, 8);
    expect(mid.transfer).toBeCloseTo(-tau / 40, 8);
    expect(Math.abs(mid.minuteJumper - toe)).toBeGreaterThan(0.02);
    expect(indicatedElapsed(c)).toBeCloseTo(359 / 6);
    advance(c, 8320);
    expect(pose(c).rotation).toEqual(mid);
    inspectMinute(c, 8320);
    expect(c.paused).toBe(true);
    expect(indexingMinute(c)).toBe(false);
    expect(indicatedElapsed(c)).toBe(60);
    expect(reserveSeconds(c)).toBeCloseTo(3540);
    const settled = pose(c).rotation;
    expect(settled.counter).toBeCloseTo(tau / 30);
    expect(settled.minuteJumper).toBeCloseTo(toe, 8);
    push(c, "toggle", 8320);
    const stopped = 8320 + 680 / Math.min(speed, 1);
    advance(c, stopped);
    push(c, "reset", stopped);
    advance(c, stopped + 800 / Math.min(speed, 1));
    expect(pose(c).rotation.minutes).toBeCloseTo(0);
  }
});

it("cannot manufacture a minute when the reserve runs out or the recorder is held", () => {
  const c = initialClock(1 / 120);
  inspectMinute(c, 0);
  expect(c.releases).toBe(0);
  push(c, "toggle", 0);
  advance(c, 330);
  inspectMinute(c, 330);
  expect(reserveSeconds(c)).toBeCloseTo(0);
  expect(recordedSeconds(c)).toBe(30);
  expect(pose(c).rotation.counter).toBeCloseTo(0);
});

it("holds the last released beat on Stop during an index and resets all three recorders", () => {
  const c = initialClock(1);
  push(c, "toggle", 0);
  advance(c, 1000);
  inspectMinute(c, 1000);
  expect(indexingMinute(c)).toBe(true);
  push(c, "toggle", 1000);
  advance(c, 2000);
  expect(indexingMinute(c)).toBe(false);
  expect(indicatedElapsed(c)).toBeCloseTo(359 / 6);
  expect(pose(c).rotation.minutes).toBeCloseTo(tau / 60, 8);
  push(c, "reset", 2000);
  advance(c, 3000);
  const final = pose(c).rotation;
  for (const angle of [final.sweep, final.minutes, final.hours, final.transfer])
    expect(angle).toBeCloseTo(0, 9);
  expect(reserveSeconds(c)).toBeCloseTo(3540 + 1 / 6, 7);
});

it("retains transfer orientation through successive resets in opposite halves", () => {
  const clock = initialClock(36);
  let t = 0;
  for (const [minutes, home] of [
    [18, -1],
    [4, -1],
    [28, 1],
  ]) {
    push(clock, "toggle", t);
    t += minutes * 60000;
    push(clock, "toggle", t);
    push(clock, "reset", t + 450);
    t += 1500;
    advance(clock, t);
    const r = pose(clock).rotation;
    expect(Math.cos(r.transfer)).toBeCloseTo(home, 9);
    expect(r.counter).toBeCloseTo(0, 8);
  }
});

it("passes fourteen teeth per wind and keeps the recorder staff independent", () => {
  expect(keyless.windingLeaves).toBe(14);
  expect(keyless.windingPair.teeth).toBe(43);
  expect(keyless.windingPair.leaves).toBe(56);
  expect(minutesPerWind).toBe(107.5);
  const c = initialClock(0);
  turnCrown(c, 1, 0);
  advance(c, 500);
  const { rotation: r, axial: a } = pose(c);
  expect(a.stem).toBeCloseTo(tau, 9);
  expect(r.windingWheel / tau).toBeCloseTo(14 / 43, 9);
  expect(r.ratchet / tau).toBeCloseTo(-14 / 56, 9);
  expect(r.counter).toBeCloseTo(0, 9);
  expect(r.minutes).toEqual(r.counter);
  expect(fullWind * minutesPerWind).toBeCloseTo(3000, 9);
});

it("matches the loose 3861 rims and reconciles both twelve-hour paths", () => {
  expect(train[0].teeth).toBe(86);
  expect(recorder.leaves).toBe(72);
  expect(motionWorks.map((pair) => pair.teeth)).toEqual([36, 48]);
  expect([keyless.settingPair.teeth, keyless.settingPair.leaves]).toEqual([
    14, 14,
  ]);
  expect(train[0].leaves * recorder.teeth * 12).toBe(
    train[0].teeth * recorder.leaves
  );
  expect(motionWorks[0].ratio * motionWorks[1].ratio).toBe(12);
  const clock = initialClock(12);
  push(clock, "toggle", 0);
  const before = pose(clock).rotation;
  advance(clock, 43200000);
  const after = pose(clock).rotation;
  for (const id of [
    "hours",
    "hour",
    "hourRecorder",
    "hourWheel",
  ] satisfies (keyof typeof after)[]) {
    expect((after[id] - before[id]) / tau).toBeCloseTo(1, 9);
  }
  expect(reserveSeconds(clock)).toBeCloseTo(0, 8);
});

it("returns the click into the next space without moving either post", () => {
  const { anchor, heel, heelRadius, leafHalfWidth } = clickArm;
  const pitch = tau / keyless.windingPair.leaves;
  const range = [];
  let previous = clickAngle(0);
  for (let i = 0; i <= 1024; ++i) {
    const a = clickAngle((-i * pitch) / 1024);
    const b = clickSpringAngle(a);
    const dx = anchor[0] - heel[0] * Math.cos(a) + heel[1] * Math.sin(a);
    const dy = anchor[1] - heel[0] * Math.sin(a) - heel[1] * Math.cos(a);
    const along = dx * Math.cos(b) + dy * Math.sin(b);
    expect(along).toBeGreaterThan(4.34);
    expect(along).toBeLessThan(5.67);
    expect(
      dx * Math.sin(b) - dy * Math.cos(b) - heelRadius - leafHalfWidth
    ).toBeCloseTo(0.009, 9);
    expect(Math.abs(a - previous)).toBeLessThan(0.01);
    previous = a;
    range.push(a);
  }
  expect(previous).toBeCloseTo(clickAngle(0), 9);
  expect(Math.max(...range) - Math.min(...range)).toBeGreaterThan(0.1);
});

it("keeps the click synchronized to the ratchet through winding and hand setting", () => {
  const c = initialClock(0);
  const phases = new Set<number>();
  turnCrown(c, 0.75, 0);
  for (let ms = 0; ms <= 500; ms += 5) {
    advance(c, ms);
    const r = pose(c).rotation;
    expect(r.click).toBeCloseTo(clickAngle(r.ratchet), 10);
    expect(r.clickSpring).toBeCloseTo(clickSpringAngle(r.click), 10);
    phases.add(r.clickSpring);
  }
  expect(phases.size).toBeGreaterThan(10);
  const held = pose(c).rotation;
  selectCrown(c, true, 500);
  advance(c, 910);
  turnCrown(c, 1, 910);
  advance(c, 1500);
  const r = pose(c).rotation;
  expect(r.clickSpring).toBe(held.clickSpring);
  expect(r.click).toBe(held.click);
  expect(r.ratchet).toBe(held.ratchet);
  expect(r.cannon).not.toBe(held.cannon);
  expect(keyless.crownAxis[0]).toBeLessThan(pivots.counter[0] - 0.9);
});

it("seats the winding click at whole ratchet pitches and on every completed crown turn", () => {
  const pitch = tau / keyless.windingPair.leaves;
  const rest = clickAngle(0);
  const positions = Array.from({ length: 4097 }, (_, i) =>
    clickAngle((-pitch * i) / 4096)
  );
  expect(rest - Math.min(...positions)).toBeLessThan(0.002);
  for (let i = 0; i < keyless.windingPair.leaves; i++) {
    expect(clickAngle(-i * pitch)).toBeCloseTo(rest, 10);
    expect(clickAngle(-(i + 0.25) * pitch)).toBeGreaterThan(rest + 0.04);
  }
  const clock = initialClock(0);
  for (let i = 0; i < 3; i++) {
    turnCrown(clock, 1, 1000 * i);
    advance(clock, 1000 * (i + 1));
    const { rotation } = pose(clock);
    expect(rotation.click).toBeCloseTo(rest, 9);
    expect(rotation.ratchet).toBeCloseTo(-(i + 1) * 14 * pitch, 9);
  }
});

it("returns only unheld wind, with both gears, arbor, click and reserve linked", () => {
  for (const [hours, amount, teeth] of [
    [0, fullWind, 390],
    [49, 1, 7],
    [12.75, 0.173, 2],
    [0, 0.75, 10],
  ]) {
    const c = initialClock(hours);
    turnCrown(c, amount, 0);
    advance(c, 9000);
    const { rotation: r, axial } = pose(c);
    expect(r.click).toBeCloseTo(clickAngle(0), 9);
    expect(r.clickSpring).toBeCloseTo(clickSpringAngle(clickAngle(0)), 9);
    expect(r.arbor).toBe(r.ratchet);
    expect(r.ratchet / tau).toBeCloseTo(-teeth / 56, 10);
    expect(r.windingWheel / tau).toBeCloseTo(teeth / 43, 10);
    expect(axial.crown / tau).toBeCloseTo(teeth / 14, 10);
    expect(reserveSeconds(c)).toBeCloseTo(
      hours * 3600 + (teeth * 6450) / 14 - 9,
      8
    );
    expect(c.work.returned).toBeGreaterThan(0);
    expect(energy(c).residual).toBeCloseTo(0, 10);
    expect(fullyWound(c)).toBe(hours === 49 || amount === fullWind);
  }
});

it("keeps a captured winding tooth on release without borrowing the next pitch", () => {
  // Bracket the sign reversal measured on the exported flanks. Check
  // natural release, a stem pull and a run-down command at every tooth.
  expect(clickCapture).toBeGreaterThan(0.991);
  expect(clickCapture).toBeLessThan(0.992);
  for (let tooth = 0; tooth < 56; tooth++) {
    for (const fraction of [0.991, 0.992, 0.995]) {
      const requested = (tooth + fraction) / 14;
      const time = requested * 250;
      const held = fraction > 0.991 ? requested : tooth / 14;
      for (const interrupt of ["end", "pull", "drain"]) {
        const c = initialClock(1);
        turnCrown(c, requested + (interrupt === "end" ? 0 : 1), 0);
        advance(c, time / 2);
        if (interrupt === "pull") selectCrown(c, true, time);
        else if (interrupt === "drain") runDown(c, time);
        else advance(c, time);
        expect(c.turns).toBeCloseTo(held, 11);
        expect(c.turnsTarget).toBe(c.turns);
        const { rotation: r, axial } = pose(c);
        expect(r.ratchet).toBeCloseTo((-held * tau) / 4, 10);
        expect(r.arbor).toBe(r.ratchet);
        expect(r.windingWheel).toBeCloseTo((held * tau * 14) / 43, 10);
        expect(axial.crown).toBeCloseTo(held * tau, 10);
        expect(r.click).toBeCloseTo(clickAngle(0), 10);
        expect(r.clickSpring).toBeCloseTo(clickSpringAngle(clickAngle(0)), 10);
        expect(reserveSeconds(c)).toBeCloseTo(
          3600 + held * 6450 - time / 1000,
          7
        );
        expect(energy(c).residual).toBeCloseTo(0, 10);
        if (held === requested) expect(c.work.returned).toBe(0);
        else expect(c.work.returned).toBeGreaterThan(0);
      }
    }
  }
});

it("can capture a final tooth when the capacity falls just short of a whole pitch", () => {
  const toothHours = 6450 / (14 * 3600);
  const c = initialClock(50 - toothHours * 0.995);
  expect(fullyWound(c)).toBe(false);
  wind(c, 0);
  advance(c, 100);
  expect(c.turns * 14).toBeCloseTo(0.995, 9);
  expect(fullyWound(c)).toBe(true);
  expect(reserveSeconds(c)).toBeCloseTo(50 * 3600 - 0.1, 8);
  expect(energy(c).residual).toBeCloseTo(0, 10);
  expect(fullyWound(initialClock(50 - toothHours * 0.99))).toBe(true);
});

it("keeps the click down through the remaining play on a second wind", () => {
  const c = initialClock(0);
  turnCrown(c, 1.995 / 14, 0);
  advance(c, 100);
  expect(c.turns * 14).toBeCloseTo(1.995, 10);
  turnCrown(c, 0.005 / 14, 100);
  for (let i = 1; i <= 16; i++) {
    advance(c, 100 + (250 * 0.005 * i) / (14 * 16));
    expect(pose(c).rotation.click).toBeCloseTo(clickAngle(0), 10);
  }
  advance(c, 200);
  expect(c.turns * 14).toBeCloseTo(2, 10);
  turnCrown(c, 1 / 14, 200);
  advance(c, 208);
  expect(pose(c).rotation.click).toBeGreaterThan(clickAngle(0) + 0.04);
  advance(c, 300);
  expect(c.turns * 14).toBeCloseTo(3, 10);
  expect(energy(c).residual).toBeCloseTo(0, 10);
});

it("seats before shifting the stem or starting an accelerated run down", () => {
  for (const pull of [true, false]) {
    const c = initialClock(0);
    turnCrown(c, 1, 0);
    advance(c, 80);
    const elapsed = c.releases;
    const before = pose(c).rotation;
    if (pull) selectCrown(c, true, 80);
    else runDown(c, 80);
    expect(c.releases).toBe(elapsed);
    expect(c.turns).toBe(4 / 14);
    expect(c.turnsTarget).toBe(c.turns);
    expect(pose(c).rotation.click).toBeCloseTo(clickAngle(0), 9);
    expect(pose(c).rotation.second).toEqual(before.second);
    expect(energy(c).residual).toBeCloseTo(0, 10);
    advance(c, 1000);
    expect(c.turns).toBe(4 / 14);
    expect(c.draining).toBe(false);
  }
});

it("never removes a spent beat when interrupted before the first tooth", () => {
  const c = initialClock(0);
  c.speed = 900;
  turnCrown(c, 1, 0);
  selectCrown(c, true, 8);
  expect(c.releases).toBeCloseTo(43.2);
  expect(reserveSeconds(c)).toBe(0);
  expect(c.paused).toBe(true);
  advance(c, 1000);
  expect(c.releases).toBeCloseTo(43.2);
  expect(energy(c).residual).toBeCloseTo(0, 10);
});

it("keeps the jumper against the lower cam through the crest in both directions", () => {
  const at = (t: number) => pose(primerClock(t)).rotation;
  const before = at(0),
    run = at(0.27),
    stop = at(0.68);
  expect(before.camJumper).toBeCloseTo(-0.00218, 4);
  expect(run.camJumper).toBeLessThan(-0.007);
  expect(stop.camJumper).toBe(before.camJumper);
  expect(Math.abs(run.camJumper - before.camJumper)).toBeGreaterThan(0.0002);
  const sweep = Array.from({ length: 257 }, (_, i) => camJumperAngle(i / 256));
  const high = Math.max(...sweep);
  expect(high).toBeGreaterThan(0.002);
  expect(sweep.indexOf(high)).toBeGreaterThan(70);
  expect(sweep.indexOf(high)).toBeLessThan(190);
  // The jumper must complete each stroke after the pawl clears.
  // A second dip on either side would oppose the cam at release.
  const crest = sweep.indexOf(high);
  for (let i = 1; i < sweep.length; i++) {
    if (i <= crest) expect(sweep[i]).toBeGreaterThanOrEqual(sweep[i - 1]);
    else expect(sweep[i]).toBeLessThanOrEqual(sweep[i - 1]);
  }
});

it("keeps the hammer return in contact as the hammer settles on Stop", () => {
  const { root, hammerPad, hammerToe, hammerRadius, radius, gap } = rearLeaves;
  const at = (t: number) => pose(primerClock(t)).rotation;
  const move = (
    [x, y]: readonly number[],
    [u, v]: readonly number[],
    a: number
  ) => [
    x + (u - x) * Math.cos(a) - (v - y) * Math.sin(a),
    y + (u - x) * Math.sin(a) + (v - y) * Math.cos(a),
  ];
  let worst = 0;
  for (let i = 0; i <= 512; i++) {
    const r = at(i / 512);
    const [x, y] = move(pivots.hammer, hammerPad, r.hammer);
    const [u, v] = move(root, hammerToe, r.hammerSpring);
    worst = Math.max(
      worst,
      Math.abs(Math.hypot(x - u, y - v) - radius - hammerRadius - gap)
    );
  }
  expect(worst).toBeLessThan(1e-10);
  expect(at(0.27).hammerSpring - at(0).hammerSpring).toBeGreaterThan(0.013);
  expect(at(0.68).hammerSpring).toBeLessThan(at(0.27).hammerSpring);
  expect(at(0.68).hammerSpring).toBeGreaterThan(at(0).hammerSpring);
  expect(at(1).hammerSpring).toBe(at(0).hammerSpring);
});

test("trace speeds follow the actual rotations, including the minute jump", () => {
  const clock = initialClock(36);
  push(clock, "toggle", 0);
  advance(clock, 5000);
  const before: Record<string, number> = pose(clock).rotation;
  advance(clock, 65000);
  const after: Record<string, number> = pose(clock).rotation;
  for (const hand of Object.keys(handPaths).filter(isHand)) {
    for (const timing of [false, true]) {
      const path = tracePath({ hand, timing });
      expect(path.wheels.at(-1)).toBe(hand);
      expect(path.wheels[0]).toBe(timing ? "escape" : "coil");
      expect(path.wheels.length).toBe(path.route.length);
      expect(new Set(path.wheels).size).toBe(path.wheels.length);
      for (const id of path.wheels) {
        if (id === "coil") continue;
        const rate = rateFor(id, timing)!;
        const measured = Math.abs(after[id] - before[id]) / (2 * Math.PI);
        expect({ id, turns: measured }).toEqual({
          id,
          turns: expect.closeTo(60 / rate.period, 6),
        });
      }
    }
  }
  expect(rateRows(trainRoute.wheels, false).map((row) => row.time)).toEqual([
    "7 h 10 min",
    "1 h",
    "7.5 min",
    "1 min",
    "16 s",
    "2.667 s",
  ]);
  expect(rateFor("escape", true)?.ratio).toBe("6 beats/s ÷ 16");
});
test("only the two spring ends flex before the stack separates", () => {
  for (const level of [0, 0.36, 0.72, 1]) {
    const a = mainspringRibbon(level);
    const b = mainspringRibbon(level, undefined, 1);
    const last = a.length - 12 * 11;
    for (const i of [0, last]) {
      expect(
        Math.hypot(b[i], b[i + 1]) - Math.hypot(a[i], a[i + 1])
      ).toBeCloseTo(i ? -0.03 : 0.03, 6);
      expect(b[i] * a[i + 1] - a[i] * b[i + 1]).toBeCloseTo(0, 5);
    }
    expect(a.slice(320, last - 320)).toEqual(b.slice(320, last - 320));
  }
});

it("hands the spring load between the cam and the catch in both views", () => {
  const c = initialClock();
  let previous = pose(c).rotation.hammer;
  const visits = new Set<string>();
  for (const [index, start] of [0, 2000, 4000, 6000].entries()) {
    push(c, "toggle", start);
    for (let i = 0; i <= 200; i++) {
      advance(c, start + i);
      const { rotation: r, translation: t } = pose(c);
      const { rise, pinY } = hammerDiagram(r.hammer);
      expect(rise).toBeCloseTo(r.hammer + hammerSwing, 12);
      const camGap = Math.min(
        ...diagramFace.map(
          ([x, y]) =>
            (x - 101) * Math.sin(rise - r.cam) +
            (y - 118) * Math.cos(rise - r.cam) +
            77 * Math.sin(rise) +
            30 * Math.cos(rise) -
            6
        )
      );
      const pinGap = 140 * Math.sin(rise) + (pinY - 88) * Math.cos(rise) - 13;
      expect(r.hammerFeet).toBe(r.hammer);
      expect(Math.abs(r.hammer - previous)).toBeLessThan(0.003);
      previous = r.hammer;
      if (index > 0) {
        expect(t.hammerBolt).toEqual(latch.bolt);
        expect(r.hammer).toBeGreaterThanOrEqual(0);
        expect(pinGap).toBeGreaterThan(-1e-9);
      }
      if (index === 0 || r.hammer > 0) {
        expect(Math.abs(camGap)).toBeLessThan(0.001);
        visits.add(index + "cam");
      } else {
        expect(pinGap).toBeCloseTo(0, 9);
        expect(camGap).toBeGreaterThan(-0.001);
        visits.add(index + "bolt");
      }
    }
    if (index % 2 === 0) {
      expect(((previous + hammerSwing) * 360) / tau).toBeCloseTo(15.05, 2);
      expect((previous * 360) / tau).toBeGreaterThan(1.02);
      expect((previous * 360) / tau).toBeLessThan(1.14);
    } else expect(previous).toBe(0);
  }
  expect(visits.size).toBe(7);
});

it("finishes the first press before stopping and counts only the beats through release", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  advance(c, 130);
  const before = pose(c);
  push(c, "toggle", 130);
  expect(pose(c)).toEqual(before);
  expect(c.pending).toBe("toggle");
  push(c, "reset", 150);
  expect(c.pending).toBe("toggle");
  advance(c, 579);
  expect(c.status).toBe("Running");
  advance(c, 580);
  expect(c.status).toBe("Stopped");
  expect(recordedSeconds(c)).toBe(0.5);
  advance(c, 1300);
  expect(indicatedElapsed(c)).toBe(4 / 6);
});

it("lets the upper cap return while the lower starts, without rewinding the hammer", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  push(c, "toggle", 18100);
  const unbroken = { ...c };
  push(c, "reset", 18190);
  for (let ms = 200; ms <= 580; ms += 5) {
    advance(c, 18100 + ms);
    advance(unbroken, 18100 + ms);
    const a = pose(c),
      b = pose(unbroken);
    for (const part of [
      "upperPusher",
      "upperPusherRod",
      "upperLever",
      "pawl",
    ] satisfies (keyof typeof a.translation)[]) {
      expect(a.translation[part][0]).toBeCloseTo(b.translation[part][0], 10);
      expect(a.translation[part][1]).toBeCloseTo(b.translation[part][1], 10);
    }
    expect(a.rotation.pawl).toBeCloseTo(b.rotation.pawl, 10);
    expect(a.rotation.cam).toBeCloseTo(0, 10);
  }
});

it("presses Reset repeatedly at zero without lifting the rear hammer or braking the runner", () => {
  const c = initialClock();
  const rest = pose(c);
  for (const start of [0, 260, 520]) {
    push(c, "reset", start);
    expect(c.pusher).toBe("lower");
    expect(c.status).toBe("Ready");
    for (let ms = 0; ms <= 240; ms += 2) {
      advance(c, start + ms);
      const { rotation: r, translation: t } = pose(c);
      for (const part of [
        "sweep",
        "minutes",
        "hours",
        "transfer",
        "hammer",
        "hammerFeet",
        "brake",
      ] satisfies (keyof typeof r)[])
        expect(r[part]).toBe(rest.rotation[part]);
      if (ms === 112) {
        expect(t.lowerPusher).not.toEqual(rest.translation.lowerPusher);
        expect(t.hammerBolt).not.toEqual(rest.translation.hammerBolt);
        expect(t.hourSlide).not.toEqual(rest.translation.hourSlide);
        expect(r.hourHammer).toBe(0);
        expect(r.hourLock).not.toBe(rest.rotation.hourLock);
      }
    }
    expect(pose(c).translation.lowerPusher).toEqual(
      rest.translation.lowerPusher
    );
    expect(pose(c).rotation.hourLock).toBe(rest.rotation.hourLock);
  }
});

it("keeps a quick repeat behind the returning cap and preserves the indexed transfer", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  push(c, "toggle", 1200000);
  push(c, "reset", 1201000);
  const home = c.transferHome;
  expect(Math.abs(home)).toBeCloseTo(Math.PI);
  push(c, "reset", 1201050);
  expect(c.pending).toBe("reset");
  advance(c, 1201239);
  expect(c.pending).toBe("reset");
  advance(c, 1201240);
  expect(c.pending).toBeNull();
  expect(c.stroke).toBe(1);
  expect(c.hammer).toBe(0);
  advance(c, 1201352);
  expect(c.transferHome).toBe(home);
  expect(pose(c).rotation.hammer).toBe(-hammerSwing);
  expect(pose(c).rotation.hourHammer).toBe(0);
});

it.each([0.1, 1, 60] satisfies Speed[])(
  "separates a quick hammer fall from the return of the reset button at %s×",
  (speed) => {
    const c = initialClock(36);
    push(c, "toggle", 120);
    push(c, "toggle", 7998000);
    const t = 8000000;
    advance(c, t);
    c.speed = speed;
    const offset = c.rimOffset;
    expect(offset).toBeCloseTo(tau / 360, 9);
    push(c, "reset", t);
    const at = (ms: number) => {
      advance(c, t + ms / Math.min(speed, 1));
      return pose(c).rotation;
    };
    const held = at(40);
    expect(held.hammer).toBeCloseTo(0, 9);
    expect(held.runner - held.sweep).toBeCloseTo(offset, 9);
    const falling = at(56);
    expect(falling.hammer).toBeCloseTo(-hammerSwing / 2, 9);
    expect(falling.runner - falling.sweep).toBeGreaterThan(0);
    expect(falling.runner - falling.sweep).toBeLessThan(offset);
    const r = at(72);
    expect(r.hammer).toBeCloseTo(-hammerSwing, 9);
    expect(r.runner).toBeCloseTo(0, 9);
    expect(r.sweep).toBeCloseTo(0, 9);
    expect(r.minutes).toBeCloseTo(0, 9);
    expect(Math.abs(r.hours)).toBeGreaterThan(0.1);
    expect(at(112).hours).toBeCloseTo(0, 9);
    at(239);
    expect(c.stroke).toBeGreaterThan(0);
    at(240);
    expect(c.stroke).toBe(0);
    expect(resetDuration).toBe(0.24);
  }
);

it("can show the short clockwise return in adjacent 30 fps dial frames", () => {
  // Owner's 3861 at 667.733 and 667.767 s, see REVISION-70.md.
  // The exposure and button phase are unknown. Look for a compatible
  // frame pair without assuming where the stroke starts within a frame.
  const c = initialClock();
  push(c, "toggle", 0);
  push(c, "toggle", 55500);
  advance(c, 57000);
  expect(recordedSeconds(c)).toBe(55.5);
  push(c, "reset", 57000);
  const signed = (ms: number) => {
    const sample = { ...c };
    advance(sample, 57000 + ms);
    const angle = pose(sample).rotation.sweep;
    return Math.atan2(Math.sin(angle), Math.cos(angle));
  };
  const stopped = signed(0);
  expect(stopped).toBeCloseTo((-27 * Math.PI) / 180, 9);
  let lastStopped = 0;
  let previous = stopped;
  for (let ms = 1; ms <= 112; ms++) {
    const next = signed(ms);
    expect(next).toBeGreaterThanOrEqual(previous - 1e-9);
    if (Math.abs(next - stopped) < 1e-9) lastStopped = ms;
    previous = next;
  }
  expect(previous).toBeCloseTo(0, 9);
  expect(signed(lastStopped + 1000 / 30)).toBeCloseTo(0, 9);
});

it("holds a restart through reset, including the return after the hands reach zero", () => {
  const c = initialClock();
  push(c, "toggle", 0);
  push(c, "toggle", 18100);
  push(c, "reset", 19000);
  advance(c, 19150);
  const before = pose(c);
  push(c, "toggle", 19150);
  expect(pose(c)).toEqual(before);
  expect(c.pending).toBe("toggle");
  push(c, "toggle", 19160);
  advance(c, 19239);
  expect(c.status).toBe("Ready");
  expect(pose(c).rotation.sweep).toBeCloseTo(0, 10);
  advance(c, 19240);
  expect(c.status).toBe("Running");
  expect(c.atStart.fromZero).toBe(true);
  expect(c.pending).toBeNull();
  expect(c.engaged).toBe(0);
});

it.each([0.01, 0.1, 1, 60, 900] satisfies Speed[])(
  "splits a delayed frame at the same press boundary at %s×",
  (speed) => {
    const c = initialClock();
    c.speed = speed;
    push(c, "toggle", 0);
    push(c, "toggle", 130);
    const boundary = 130 + 580 - 130 * Math.min(speed, 1);
    const other = { ...c };
    advance(c, boundary + 300);
    advance(other, boundary - 1);
    expect(other.status).toBe("Running");
    advance(other, boundary);
    expect(other.status).toBe("Stopped");
    advance(other, boundary + 300);
    expect(c.pending).toBeNull();
    // The queued stroke completes the remaining approach at normal speed.
    const inputRate = Math.min(speed, 1);
    const entry = toothEntry * clutchDuration * 1000;
    const start =
      entry <= 130 * inputRate
        ? entry / inputRate
        : 130 + entry - 130 * inputRate;
    const stop = Math.min(boundary + 300, boundary + (200 - entry) / inputRate);
    const shaft = (t: number) => {
      const control = initialClock();
      control.speed = speed;
      advance(control, t);
      return (angles(control).fourth * 360) / tau;
    };
    expect(c.recorded).toBeCloseTo(shaft(stop) - shaft(start), 8);
    expect(c.recorded).toBe(other.recorded);
    expect(c.engaged).toBeCloseTo(other.engaged, 10);
    expect(c.releases).toBeCloseTo(other.releases, 7);
    expect(reserveSeconds(c)).toBeCloseTo(reserveSeconds(other), 7);
    expect(pose(c).rotation.sweep).toBeCloseTo(pose(other).rotation.sweep, 10);
  }
);

test("picking a guide or a spring identifies just that fitting", () => {
  const body = { x: 0, y: 0, z: 0, height: 1, r: 1, role: "Guide" };
  const outer = { ...body, title: "Outer guide" };
  const inner = { ...body, title: "Inner guide" };
  const seats = [outer, inner];
  expect(chronographFitting("outerGuide", seats)).toMatchObject(outer);
  expect(chronographFitting("innerGuide", seats)).toMatchObject(inner);
  expect(chronographFitting("runnerSpring", seats)?.title).toBe(
    "Runner friction spring"
  );
  const screw = { ...body, title: "Runner friction spring screw" };
  expect(chronographFitting("runnerSpring", seats, screw)).toMatchObject({
    title: screw.title,
    detail: "runnerSpring",
  });
  expect(chronographFitting("boltGuide")?.title).toBe("Hammer catch guide");
});
