import { Path, Vector2 } from "three";

import { fingerTip } from "../../src/features/moonwatch/mechanism.ts";

// The transfer wheel requires a radial escape on Reset. Two flats along
// that direction give the pickup a sliding fit without adding a fastener.
// This concealed interface is a mechanical interpretation, see PICKUP-SEAT.
export function runnerProfile(radius, halfWidth, rotation = 0) {
  const start = Math.atan2(fingerTip[1], fingerTip[0]) - rotation;
  const sweep = Math.asin(halfWidth / radius);
  const points = [];
  for (const axis of [start, start + Math.PI]) {
    for (let i = -16; i <= 16; i++) {
      const a = axis + (i * sweep) / 16;
      points.push(new Vector2(radius * Math.cos(a), radius * Math.sin(a)));
    }
  }
  return points;
}

// Match the 20-sided land of each turned recorder arbor. A circular
// hole sampled with a different phase or count would cut into it.
export function recorderBore(radius, rotation = 0) {
  return new Path(
    Array.from({ length: 20 }, (_, i) => {
      const a = (i * Math.PI) / 10 - rotation;
      return new Vector2(radius * Math.cos(a), radius * Math.sin(a));
    })
  );
}
