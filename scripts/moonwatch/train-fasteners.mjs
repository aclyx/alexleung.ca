import { BufferGeometry, Float32BufferAttribute, Path, Shape } from "three";

import { tau } from "../../src/features/moonwatch/mechanism.ts";
import {
  add,
  contact,
  disc,
  fitting,
  ring,
  slab,
  slottedHead,
} from "./geometry.mjs";

// The installed heads in DTK 23 and 28 give the centers and the slot
// directions. The three loose screws in 29 give proportions as a set.
// Do not assign a particular loose screw to one of the holes.
// Dark rim radii on the installed bridge in DTK 23, 25 and 28.
// The recess grows with the head. Their individual edges are not
// resolved separately in the photographs. See REVISION-48.md.
export const trainSeats = {
  rim: {
    at: [3.48, -11.44],
    radius: 0.845,
    slot: 0.596,
    title: "Train bridge rim screw",
    role: "This screw clamps the train bridge beside the curved opening. The switching spring passes over its head.",
  },
  counter: {
    at: [-8.45, 4.695],
    radius: 0.865,
    slot: 2.22,
    title: "Inner bridge screw",
    role: "This screw seats in the recessed hole beside the minute counter. The jumper passes above it.",
  },
  drive: {
    at: [12.46, -0.47],
    radius: 0.821,
    slot: 1.765,
    title: "Outer ledge fixing",
    role: "This screw secures the drive side of the train bridge. The curved lever crosses above the recessed head.",
  },
};
const floor = 1.37;

// Seven intervals on the exposed part of the shank. The spacing follows
// the photograph. The flank profile and runout are display dimensions.
export function thread(x, y, { turns, start, pitch, root, crest }) {
  const steps = turns * 32;
  const vertices = [],
    indices = [];
  const section = [
    [root, -pitch * 0.4375],
    [crest, -pitch * (23 / 240)],
    [crest, pitch * (23 / 240)],
    [root, pitch * 0.4375],
  ];
  for (let i = 0; i <= steps; i++) {
    const angle = (tau * i) / 32;
    for (const [r, z] of section)
      vertices.push(
        r * Math.cos(angle),
        r * Math.sin(angle),
        start + (pitch * i) / 32 + z
      );
    if (i === steps) break;
    for (let j = 0; j < 4; j++) {
      const a = i * 4 + j,
        b = i * 4 + ((j + 1) % 4);
      indices.push(a, a + 4, b + 4, a, b + 4, b);
    }
  }
  const k = steps * 4;
  indices.push(0, 1, 2, 0, 2, 3, k, k + 2, k + 1, k, k + 3, k + 2);
  const geometry = new BufferGeometry();
  geometry.setAttribute("position", new Float32BufferAttribute(vertices, 3));
  geometry.setIndex(indices);
  geometry.computeVertexNormals();
  add(geometry, "steel", x, y);
}

export function trainScrew({ at: [x, y], radius, slot, title, role }) {
  fitting(x, y, floor, radius, 0.408, title, role);
  contact("trainScrew", () => {
    disc(x, y, -0.762, 0.375, 2.152, "steel", 0.018);
    thread(x, y, {
      turns: 7,
      start: -0.635,
      pitch: 0.24,
      root: 0.363,
      crest: 0.459,
    });
    disc(x, y, 1.116, 0.445, 0.265, "steel", 0.012);
    disc(x, y, floor, radius, 0.256, "steel", 0.012);
    slottedHead(x, y, 1.593, radius, slot, 0.12);
  });
}

// Model the bearing lands as part of the mainplate. The service shows
// the exposed openings but cannot resolve the tapped walls below them.
// Leave a smooth clearance bore for the viewer's straight axial lift.
export function trainReceivers() {
  // Leave room for the winding click spring and the swept edge of
  // the balance stop. The relief is inferred from the model's motion.
  ring(...trainSeats.rim.at, -1.01, 0.624, 0.488, 2.056, "silver", 0.012, 48);
  ring(...trainSeats.drive.at, -1.01, 0.694, 0.488, 2.056, "silver", 0.017, 48);
  const land = new Shape();
  const center = Math.atan2(-0.963, -0.27);
  const arc = Math.acos(0.515 / 0.68);
  land.absarc(0, 0, 0.68, center + arc, center + tau - arc, false);
  land.closePath();
  land.holes.push(new Path().absarc(0, 0, 0.494, 0, tau, true));
  slab(land, -1.01, 2.056, "silver", 0.006, ...trainSeats.counter.at, 0, 28);
}
