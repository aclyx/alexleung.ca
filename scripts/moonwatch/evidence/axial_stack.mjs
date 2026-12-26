// Run with the checkout as cwd. Resolve the same relative import as Next.
import assert from "node:assert/strict";
import { registerHooks } from "node:module";
import { pathToFileURL } from "node:url";

const root = pathToFileURL("src/features/moonwatch/");
const mechanism = new URL("mechanism.ts", root).href;
const parts = new URL("parts.ts", root).href;
registerHooks({
  resolve(name, context, next) {
    return next(
      name === "./mechanism" && context.parentURL === parts ? mechanism : name,
      context
    );
  },
});
const { explosion, initialView, openingDuration, openingOffset } = await import(
  parts
);
const {
  initialClock,
  advance,
  turnCrown,
  selectCrown,
  push,
  pose,
  hookRegistration,
  balanceRibbon,
  boltPosition,
  catchRibbon,
  latch,
  wireAngle,
  ribbonIndices,
  hairspring,
  minuteSeatAngle,
  rearSeatAngle,
  rearSeat,
} = await import(mechanism);

const stacks = {};
for (const [mode, options] of Object.entries({
  back: {},
  face: { dial: true },
  crown: { mode: "Crown", section: "keyless" },
})) {
  const config = {
    ...initialView,
    ...options,
    frontGlass: true,
    rearGlass: true,
  };
  const { layers, offsets } = explosion({
    ...config,
    spread: 1,
    spaceAround: "",
    extraSpace: 0,
  });
  const names = layers.map((l) => l.name);
  const members = layers.flatMap((l) => l.members);
  assert.equal(new Set(names).size, names.length);
  assert.equal(new Set(members).size, members.length);
  assert.deepEqual(Object.keys(offsets), members);
  for (let i = 1; i < layers.length; ++i)
    assert(offsets[layers[i].members[0]] > offsets[layers[i - 1].members[0]]);
  // Every local-gap coefficient is 0, 1 or 2 for an ordered pair.
  // Compare against the real function at both ends, near zero and in between.
  let checked = 0;
  for (const [spread, extraSpace] of [
    [0, 0],
    [Number.EPSILON, 0],
    [1e-6, 24],
    [1.35, 8],
    [3, 0],
    [3, 24],
  ]) {
    for (const [j, spaceAround] of ["", ...names].entries()) {
      const actual = explosion({
        ...config,
        spread,
        spaceAround,
        extraSpace,
      }).offsets;
      let last = -Infinity;
      for (const [i, layer] of layers.entries()) {
        const expect =
          offsets[layer.members[0]] * spread +
          (j === 0 ? 0 : Math.sign(i - j + 1) * extraSpace);
        for (const id of layer.members) {
          assert.equal(actual[id], expect);
          if (last !== -Infinity) assert(actual[id] >= last);
          last = actual[id];
        }
      }
      checked++;
    }
  }
  assert.deepEqual(
    [layers.length, members.length],
    {
      back: [48, 101],
      face: [6, 8],
      crown: [10, 23],
    }[mode]
  );
  // Omitting either end crystal cannot reorder the surviving layers.
  for (const frontGlass of [false, true])
    for (const rearGlass of [false, true]) {
      const visible = layers.filter(
        (l) =>
          (frontGlass || !l.members.includes("frontGlass")) &&
          (rearGlass || !l.members.includes("rearGlass"))
      );
      const actual = explosion({
        ...config,
        frontGlass,
        rearGlass,
        spread: 3,
        extraSpace: 24,
        spaceAround: "",
      });
      assert.deepEqual(actual.layers, visible);
      for (const name of visible.flatMap((l) => l.members)) {
        assert.equal(actual.offsets[name], offsets[name] * 3);
      }
    }
  stacks[mode] = { layers, offsets, checked };
}
// The frame replay needs the layers and their easing, without serializing
// the geometry for the separate mesh checks through a child process.
export { stacks, openingDuration, openingOffset };

const states = {};
function save(name, c) {
  const p = pose(c);
  states[name] = {
    ...p,
    hookIndex: hookRegistration(c.preload),
    spring: [...balanceRibbon(p.rotation.balance)],
    catchLeg: [...catchRibbon(p.rotation.boltSpring)],
  };
}
let c = initialClock(36);
save("ready", c);
push(c, "toggle", 0);
advance(c, 100);
save("starting", c);
advance(c, 78700);
save("running", c);
push(c, "toggle", 78700);
advance(c, 79700);
save("stopped", c);
push(c, "reset", 79700);
advance(c, 79800);
save("resetting", c);
c = initialClock(0);
save("empty", c);
turnCrown(c, 2, 0);
advance(c, 223);
save("winding", c);
selectCrown(c, true, 1100);
advance(c, 1500);
save("pulled", c);
turnCrown(c, 1.62, 1700);
advance(c, 2130);
save("setting", c);
save("full", initialClock());
// Match mountRibbon in viewer.ts. The fixed arc closes only the root.
// Sweep the entire guide slot independently of the shorter pusher travel.
const catchFaces = ribbonIndices(latch.flexSegments + 1);
catchFaces.splice(-12, 6);
const slot = Array.from({ length: 257 }, (_, i) => {
  const travel = (latch.slotLength * i) / 256;
  const pin = [
    latch.bolt[0] - travel * Math.sin(latch.axis),
    latch.bolt[1] + travel * Math.cos(latch.axis),
  ];
  const angle = wireAngle(pin);
  return {
    travel,
    translation: { hammerBolt: pin },
    rotation: { boltSpring: angle },
    axial: {},
    catchLeg: [...catchRibbon(angle)],
  };
});
const pressed = boltPosition(0, 1);
const pressedTravel = Math.hypot(
  pressed[0] - latch.bolt[0],
  pressed[1] - latch.bolt[1]
);
if (import.meta.main)
  console.log(
    JSON.stringify({
      catchFaces,
      slot,
      pressedTravel,
      stacks,
      states,
      rearSeatAngle,
      minuteSeatAngle,
      rearSeat,
      faces: ribbonIndices(hairspring.segments),
    })
  );
