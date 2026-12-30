import { Path, Vector2 } from "three";

import { fingerTip } from "../../src/features/moonwatch/mechanism.ts";

// With the lower pivot in the straight bearing land through 0.051 mm
// of lift, allow about the same upper clearance as the adjacent runner.
// The two thrust faces and their spacing are inferred. See TRANSFER-FACE.
export const transferSeat = {
  underside: 3.42,
  shoulder: 3.42 - 0.04,
  top: 4.003,
};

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

// Paired highlights in the open sector track the runner in two views.
// Infer one flat behind the heart and tangent returns to the unobserved
// circular back. The height, staff seat and web contact are unchanged.
// See PICKUP-SEAT for the registration and its limits.
export const backingPosts = [
  [1.47, 0.27],
  [1.23, -1.08],
  [-1.39, -0.94],
];

export function faceBacking(geometry) {
  const [, b, c] = backingPosts.map(([x, y]) => new Vector2(x, y));
  const t = c.clone().sub(b).normalize();
  const n = new Vector2(-t.y, t.x);
  const face = n.dot(b) + 0.5;
  const halfSpan = 1.4;
  const corner = Math.atan2(halfSpan, face);
  const tangent = corner + Math.acos(1.791 / Math.hypot(halfSpan, face));
  const { position, normal } = geometry.attributes;
  const step = (2 * Math.PI) / geometry.parameters.segments;
  const axis = Math.atan2(n.y, n.x);
  for (let i = 0; i < position.count; ++i) {
    const x = position.getX(i),
      y = position.getY(i);
    const r = Math.hypot(x, y);
    if (r < 1.7) continue; // hub and central bore
    const a = Math.atan2(-x * t.x - y * t.y, x * n.x + y * n.y);
    if (Math.abs(a) >= tangent) continue;
    // Put a station on each corner. Offset the bevels and inner steel
    // edge along the face normal to preserve their section throughout.
    const angle =
      Math.abs(Math.abs(a) - corner) < step / 2 ? Math.sign(a) * corner : a;
    const flat = Math.abs(angle) <= corner;
    const direction = flat ? 0 : Math.sign(a) * tangent;
    const reach = (flat ? face + r - 1.791 : r) / Math.cos(angle - direction);
    position.setXY(
      i,
      reach * Math.cos(axis + angle),
      reach * Math.sin(axis + angle)
    );
    const radial = (x * normal.getX(i) + y * normal.getY(i)) / r;
    normal.setXY(
      i,
      radial * Math.cos(axis + direction),
      radial * Math.sin(axis + direction)
    );
  }
  return geometry;
}
