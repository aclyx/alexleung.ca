// Pitch circles in the caseback plane. Units and tooth counts are illustrative.
// Use a common module within each pair, so the engagement distance and
// transmission ratio are both determined by the same data.
type Point = readonly [number, number];
// Rectified window, 1000 units across. The center runner is the origin.
// Photo coordinates run down the image, positive model Y points to twelve.
export const tau = 2 * Math.PI;
// Clockwise from twelve, with the crown at the left. The 2026 review
// photograph shows the six recesses rotated about 6° counterclockwise.
export const backOffset = (-5.6 * tau) / 360;
// Fixed tachymeter. Only the white dots and ticks encode elapsed time.
// Upright labels sit beside their marks to avoid the neighboring numerals.
// Label centres on the 2200 px steel catalogue photograph.
export const tachymeterLabels: readonly [number, number, number][] = [
  [60, 1101, 512.6],
  [500, 1410.6, 637],
  [400, 1468, 699.8],
  [350, 1504.4, 750.9],
  [300, 1537.8, 821.9],
  [275, 1552.2, 869.2],
  [250, 1564, 929.6],
  [225, 1561.9, 1048.1],
  [200, 1539.4, 1137.8],
  [190, 1524.4, 1178.1],
  [180, 1500.4, 1222.6],
  [170, 1467.7, 1270.8],
  [160, 1425.2, 1316.4],
  [150, 1370.6, 1362.4],
  [140, 1304.3, 1402.6],
  [130, 1219.1, 1435.8],
  [120, 1101, 1453.8],
  [110, 976.7, 1433.4],
  [100, 838.4, 1363.4],
  [90, 700.2, 1225.1],
  [85, 650, 1112.3],
  [80, 630.2, 981.5],
  [75, 655.7, 839.4],
  [70, 735.1, 691],
  [65, 880.2, 570.4],
];
export const tachymeterTicks = [
  ...Array.from({ length: 39 }, (_, i) => 61 + i).filter(
    (n) => n % 5 !== 0 || n === 95
  ),
  105,
  115,
  125,
  135,
];
export const tachymeterAngle = (unitsPerHour: number) =>
  (tau * 60) / unitsPerHour;
export const windowScale = 13.5 / 500;
export function onBack(x: number, y: number): Point {
  return [(x - 500) * windowScale, (500 - y) * windowScale];
}
// Register the two jewel bearings separately on the loose and installed
// pallet bridge. Keep the balance-to-roller working distances (REVISION-51).
// Fit the fourth-to-escape bearing triangle together with the two
// same-staff pinion ratios. Rotate the complete pallet assembly about
// the fixed balance. See TRAIN-BEARINGS.md for the held-out plate views.
export const regulatorTurn = (-5 * tau) / 360;
const balanceAxis: Point = [2.2156954, 7.5314602];
export function registerRegulator(
  x: number,
  y: number,
  angle = regulatorTurn
): Point {
  const c = Math.cos(angle),
    s = Math.sin(angle);
  const [bx, by] = balanceAxis;
  return [bx + c * (x - bx) - s * (y - by), by + s * (x - bx) + c * (y - by)];
}
export const pivots = {
  // Register the exposed 3861 train on the center and fourth wheel.
  // Combine rear and mounted dial views. An empty aperture is a poor
  // proxy for the barrel axis. See REVISION-9.md.
  barrel: [-2.94, -6.24],
  center: [0, 0],
  // Third from the four plate seats. DTK 34 gives the intermediate
  // seat relative to the fourth and escape bearings.
  third: [3.926, -1.807],
  fourth: onBack(751, 500),
  intermediate: [7.063, 3.595],
  escape: registerRegulator(4.8527471, 6.540376, 0.033 + regulatorTurn),
  fork: registerRegulator(4.7281236, 8.8576557, -0.042 + regulatorTurn),
  // Midpoint of two local bearing fits. See evidence/recorder.py.
  transfer: [-3.468, 1.882],
  motion: [-2.18, 3.2],
  hourRecorder: [0, -251 * windowScale],
  balance: balanceAxis,
  counter: onBack(249, 500),
  cam: onBack(489, 821),
  operating: onBack(78, 540),
  resetTrip: onBack(288, 795),
  // Local 3861 service fits, with the outer screw and lower post
  // observed separately. See evidence/brake_axes.py.
  brake: [0.055, -5.095],
  hammer: onBack(366, 857),
  hourLock: [4.68, -9.1],
  clutchHeel: onBack(693, 759),
  // Axis estimates from the empty 3861 plate seats in DTK 37, 45 and 46.
  // Use the local rocker-to-fixing vector in 37 and 45 for the spring.
  // The rocker must also touch the yoke pin. See HOUR-SWITCH.md.
  lockSpring: [12.48, -2.05],
  hourSwitch: [10.18, -2.535],
  hourYoke: onBack(855, 683),
  hourStud: [12.04, 1.39],
  hourHammer: [-8.45, -5.97],
} satisfies Record<string, Point>;
// Rectified dial reference. The distance from the center to a register
// is 93.7 image pixels. Use one scale on both sides of the sapphire.
export const dialScale = pivots.fourth[0] / 93.7;
// DTK 5 loose-part length fit (CENTER-REVIEW). The three receivers
// retain their relative heights, so the hour pipe and central runner
// share the extra reach of the cannon toward the crystal (-Z).
export const centerHandRise = 1.35;
// Shared by the flat portion of each central blade and its trace
// in the viewer. The remote tips of the long hands turn down.
export const handLevels = {
  hour: -4.065 - centerHandRise,
  minute: -4.298 - centerHandRise,
  sweep: -4.54 - centerHandRise,
};
// Front profiles in catalogue pixels. The dial mesh and the live hand
// diagram use the same contour and the same register axes.
const sweepProfile: readonly Point[] = [
  [-0.88, 205],
  [-1.12, 155],
  [-7.6, 121],
  [-2.22, 113],
  [-2.42, 27],
  [-2.85, -12],
  [-5.25, -50],
  [0, -55],
  [5.25, -50],
  [2.85, -12],
  [2.42, 27],
  [2.22, 113],
  [7.6, 121],
  [1.12, 155],
  [0.88, 205],
];
const registerProfile: readonly Point[] = [
  [-1.57, -7],
  [1.57, -7],
  [1.57, 48],
  [0.41, 56],
  [-0.41, 56],
  [-1.57, 48],
];
export function handProfile(id: string): readonly Point[] {
  if (id === "sweep") return sweepProfile;
  if (id !== "hour" && id !== "minute") return registerProfile;
  const [l, w] = id === "hour" ? [133, 6.35] : [196, 5.35];
  return [
    [-w, 0],
    [-w, l - 13],
    [0, l],
    [w, l - 13],
    [w, 0],
  ];
}
export const registers: readonly {
  id: string;
  axis: Point;
  marks: number;
  labels: readonly number[];
}[] = [
  { id: "second", axis: pivots.fourth, marks: 12, labels: [60, 20, 40] },
  { id: "minutes", axis: pivots.counter, marks: 30, labels: [30, 10, 20] },
  { id: "hours", axis: pivots.hourRecorder, marks: 12, labels: [12, 3, 6, 9] },
];
function pair(from: Point, to: Point, teeth: number, leaves: number) {
  const step = Math.hypot(from[0] - to[0], from[1] - to[1]) / (teeth + leaves);
  return {
    bearing: Math.atan2(to[1] - from[1], to[0] - from[0]),
    wheel: teeth * step,
    pinion: leaves * step,
    ratio: teeth / leaves,
    teeth,
    leaves,
  };
}
const {
  barrel,
  center,
  third,
  fourth,
  intermediate,
  escape,
  motion,
  transfer,
  counter,
  hourRecorder,
} = pivots;
export const train = [
  pair(barrel, center, 86, 12),
  pair(center, third, 80, 10),
  pair(third, fourth, 75, 10),
  // A candidate fit to 48- and 8-cycle patterns in both 3861 recordings.
  // Assigning either period to a shaft is inferential. See TOOTH-COUNTS.md.
  pair(fourth, intermediate, 60, 16),
  // The loose wheel and pinion in the same service support 78 and 13.
  pair(intermediate, escape, 78, 13),
];
// DTK 18–20 and 26. The drive and runner turn together when engaged.
// One pointed coupling tooth advances the runner by two fine pitches.
// See REVISION-37 for the photographic counts and remaining uncertainty.
export const chronoTeeth = Object.freeze({
  drive: 80,
  coupling: 60,
  runner: 160,
  counter: 30,
});
export const runnerStep = chronoTeeth.runner / chronoTeeth.drive;
export const swingRadius = 190.4 * windowScale;
export const driveRadius =
    (swingRadius * chronoTeeth.drive) /
    (chronoTeeth.drive + chronoTeeth.coupling),
  couplingRadius = swingRadius - driveRadius;
export const minuteIndex = pair(counter, transfer, chronoTeeth.counter, 20);
const transferOffset = 0.024;
export const transferPhase =
  Math.atan2(-transfer[1], -transfer[0]) + transferOffset;
// Register the underside of the detached bridge on the two wheel jewels.
// The third jewel provides a separate check of the reflection (Rev 11).
export const counterPhase = matePhase(
  minuteIndex.bearing + Math.PI,
  minuteIndex.leaves,
  minuteIndex.teeth,
  transferPhase
);
const jumperLayout = {
  // DTK 16 and 17 show both ends of the pivot and spring anchor.
  // Use the next valley to place the rounded shoe under the hook without
  // rephasing the counter or changing the pickup and reset motions.
  axis: [-9.17, 2.84] satisfies Point,
  bearing: counterPhase + (14.5 * tau) / minuteIndex.teeth,
  root: [-5.346, 7.263] satisfies Point,
  heel: [0.31, -0.51] satisfies Point,
  heelRadius: 0.117,
  halfWidth: 0.039,
  clampEnd: 0.93,
};
export const motionWorks = [
  pair(center, motion, 36, 12),
  pair(center, motion, 48, 12),
];
export const escapeTeeth = 8;

// Loose 3861 rims give 86 drum teeth and 72 recorder teeth. The
// center pinion and friction drive are inferred. Their product must
// be 86 * 72 / 12 for a 12-hour register. See evidence/rims.py.
export const recorder = pair(barrel, hourRecorder, 43, 72);
// The two loose and installed marks are a quarter turn apart. Keep
// the opening over the notch in the heart. Absolute phase is inferred.
export const recorderMarks = {
  // The empty opening is eccentric to the ruby (evidence/aperture.py).
  // Leave a land for the rear end of the recorder staff on the near side.
  aperture: [barrel[0] - 0.7, barrel[1] - 0.25] satisfies Point,
  // Loose cover at 2:34–35 and the two-hole leaf at 2:37–38.
  // DTK 32 smooth edge against tooth tips, checked against DTK 4.
  backing: 5.53,
  screw: 1.9,
  head: 0.409,
  bore: 0.535,
  pinionBore: 0.54,
  flange: 1.35,
  slotHalf: 0.045,
  tip: 1.066,
  port: [-0.61, 1.064] satisfies Point,
  rivet: [-0.96, -0.545] satisfies Point,
};
function locateIdler(a: Point, b: Point, ab: number, bc: number): Point {
  const dx = b[0] - a[0],
    dy = b[1] - a[1];
  const ac = Math.hypot(dx, dy);
  const angle =
    Math.atan2(dy, dx) +
    Math.acos((ac * ac + ab * ab - bc * bc) / (2 * ac * ab));
  return [a[0] + ab * Math.cos(angle), a[1] + ab * Math.sin(angle)];
}
const engagedAngle = Math.acos(-fourth[0] / (2 * swingRadius));
// The 2.1° observation is the change in bearing FROM THE DRIVE at
// 3:58–4:06 in webChronosTV. The detached yoke at 2:24 in gJDGvSYPijA
// pivots on the split end, farther out than the driving wheel.
export const clutchTravel = (2.1 * tau) / 360;
// Locate the pivot on the perpendicular bisector of the two observed
// coupling centers. The distance from the fourth arbor is estimated from
// four service registrations (REVISION-16).
// Preserve the pitch distance at both stops.
const bisector = Math.PI - engagedAngle + clutchTravel / 2;
const pivotOffset = 4.565;
export const clutchPivot: Point = [
  fourth[0] + pivotOffset * Math.cos(bisector),
  fourth[1] + pivotOffset * Math.sin(bisector),
];
const halfChord = swingRadius * Math.sin(clutchTravel / 2);
const yokeRadius = Math.hypot(
  halfChord,
  pivotOffset + swingRadius * Math.cos(clutchTravel / 2)
);
export const yokeTravel = 2 * Math.asin(halfChord / yokeRadius);
const camProgress = (engaged: number) => ease(engaged, 0.12, 0.88);
/** @public Called by scripts/moonwatch/evidence/shoulder.py through Node. */
export function yokeRotation(engaged: number) {
  return -yokeTravel * camProgress(engaged);
}
// A thin leaf presses the heel against the cam. Represent the small
// flexure by a rotation about its fixed end. Solve the two tangent
// circles, rather than scheduling the motion of the spring separately.
export const clutchSpringRoot: Point = [11.56, -4.38];
export const clutchSpringToe: Point = [5.66, -7.59];
export const heelRadius = 0.57,
  toeRadius = 0.172;
function springAngle(yoke: number) {
  const [x, y] = clutchSpringRoot;
  const dx = pivots.clutchHeel[0] - clutchPivot[0],
    dy = pivots.clutchHeel[1] - clutchPivot[1];
  const hx = clutchPivot[0] + dx * Math.cos(yoke) - dy * Math.sin(yoke) - x;
  const hy = clutchPivot[1] + dx * Math.sin(yoke) + dy * Math.cos(yoke) - y;
  const tx = clutchSpringToe[0] - x,
    ty = clutchSpringToe[1] - y;
  const a = Math.hypot(hx, hy),
    b = Math.hypot(tx, ty);
  return (
    Math.atan2(hy, hx) +
    Math.acos(
      (a * a + b * b - (heelRadius + toeRadius + 0.007) ** 2) / (2 * a * b)
    ) -
    Math.atan2(ty, tx)
  );
}
// The pin follows the cam on Start and retraces the arc on Stop.
export const switchArc = (21.5 * tau) / 360;
// Solve the visible lever against the cam profile, including its chamfers.
// Regenerate with evidence/assembly.py --follower after editing either solid.
// Recess and rise are non-linear. The profile is retraced on Stop.
const followerSamples = [
  -0.019803, -0.019451, -0.019083, -0.0187, -0.018302, -0.017888, -0.017457,
  -0.016451, -0.015045, -0.013597, -0.012105, -0.010567, -0.008981, -0.007345,
  -0.005313, -0.003224, -0.001162, 0.000873, 0.00288, 0.004861, 0.006814,
  0.008741, 0.01064, 0.012513, 0.014156, 0.015674, 0.017168, 0.018637, 0.020083,
  0.021504, 0.022902, 0.024275, 0.025625, 0.026951, 0.028253, 0.029531,
  0.030419, 0.029856, 0.029309, 0.028779, 0.028266,
];
export function followerAngle(progress: number) {
  const t = Math.max(0, Math.min(1, progress)) * (followerSamples.length - 1);
  const i = Math.min(followerSamples.length - 2, Math.floor(t));
  return (
    followerSamples[i] + (t - i) * (followerSamples[i + 1] - followerSamples[i])
  );
}
// Register the exposed controls against the 730 px assembled view.
// The two heads guide the slotted blade. The little triangular connector
// meets its V at the far end, beyond the second screw.
const casebackPoint = (x: number, y: number): Point => [
  (x - 365.5) * ((windowScale * 502) / 343),
  (371 - y) * ((windowScale * 502) / 343),
];
export const bladeStud = casebackPoint(74, 240);
export const innerGuide = onBack(249, 661);
export const socketRadius = 0.31;
export const pawlPivot: Point = [-5.48, -5.03];
// The connector presents one straight face to two teeth, one per stroke.
// The local origin is the rounded point in the blade, not the pin above it.
export const dogFace = {
  angle: (-35.8 * tau) / 360,
  reach: 4.026,
  near: -0.94,
  far: 1.115,
};
// DTK 13 and the exposed lower cam in the second service at 6:10.
// Centers are relative to the hub. Include the shoulder added by the GLB
// extrusion when solving for contact against the radiused tips.
export const camTeeth = {
  start: [-1.17, 1.559] satisfies Point,
  stop: [-2.19, -0.302] satisfies Point,
  radius: 0.018,
  bevel: 0.055,
  gap: 0.007,
};
function toothArc(center: Point, high: number, low: number) {
  return Array.from({ length: 13 }, (_, i) => {
    const a = ((high + ((low - high) * i) / 12) * tau) / 360;
    return [
      489 + (center[0] + camTeeth.radius * Math.cos(a)) / windowScale,
      821 - (center[1] + camTeeth.radius * Math.sin(a)) / windowScale,
    ];
  });
}
export const lowerCam = [
  ...toothArc(camTeeth.stop, 180, 85),
  [439, 830],
  [439, 811, 447, 792, 461, 780],
  ...toothArc(camTeeth.start, 215, 125),
  [451, 748, 492, 741, 514, 746],
  [525, 749],
  [526, 784],
  [539, 802, 550, 824, 547, 854],
  [536, 867],
  [511, 863],
  [496, 871, 498, 896, 473, 906],
  // The return curve also bears on the jumper. Keep one crest between
  // detents. A wider return reversed the jumper near the Stop seat.
  [442, 915, 410, 869, ...toothArc(camTeeth.stop, 180, 85)[0]],
];
const edgePoints: Point[] = [];
for (const segment of lowerCam) {
  const [x, y, u, v, w, h] = segment;
  if (segment.length === 2) {
    edgePoints.push([x, y]);
    continue;
  }
  const [a, b] = edgePoints[edgePoints.length - 1];
  for (let i = 1; i <= 8; i++) {
    const t = i / 8,
      s = 1 - t;
    edgePoints.push([
      a * s ** 3 + 3 * x * t * s * s + 3 * u * t * t * s + w * t ** 3,
      b * s ** 3 + 3 * y * t * s * s + 3 * v * t * t * s + h * t ** 3,
    ]);
  }
}
const camEdges = edgePoints.slice(1).map(([x, y], i) => {
  const [a, b] = edgePoints[i],
    dx = x - a,
    dy = y - b;
  return { a, b, dx, dy, sq: dx * dx + dy * dy };
});
// The dog and cam jumper follow different portions of the same lower
// plate. Measure point-to-edge distances in the original profile plane.
function camContact(u: number, v: number, limit: number) {
  for (const edge of camEdges) {
    const X = u - edge.a,
      Y = v - edge.b;
    const ratio = Math.max(
      0,
      Math.min(1, (X * edge.dx + Y * edge.dy) / edge.sq)
    );
    if ((X - ratio * edge.dx) ** 2 + (Y - ratio * edge.dy) ** 2 <= limit)
      return true;
  }
  return false;
}
export const rearLeaves = {
  root: onBack(821, 797),
  locator: onBack(812, 849),
  // DTK 10. Locate the pad from the two arms and shorten the blade
  // together with it. The old spring cannot reach this stud.
  hammerPad: casebackPoint(238.5, 632.8),
  hammerRadius: 0.395,
  hammerToe: [-5.035, -10.819] satisfies Point,
  camToe: [-1.78, -10.86] satisfies Point,
  radius: 0.14,
  gap: 0.006,
};
export const rearLeafSteps = 40;
export function rearLeafProfile(lower: boolean) {
  const toe = lower ? rearLeaves.camToe : rearLeaves.hammerToe;
  const u = toe[0] - rearLeaves.root[0],
    v = toe[1] - rearLeaves.root[1];
  return lower
    ? [
        [-1.31, -2.36],
        [-2.8, -3.22, -6.42, -4.28, -9.35, -4.14],
        [u - 0.36, v - 1.24],
        [u - 0.82, v - 1.19, u - 0.88, v - 0.86, u - 0.67, v - 0.58],
        [u - 0.14, v - 0.04],
        [u + 0.06, v - 0.02],
        [u + 0.27, v - 0.61, u + 0.58, v - 0.92, u + 1.28, v - 0.91],
        [-6.28, -3.79, -3.35, -2.97, -1.4, -2.09],
      ]
    : [
        [-1.58, -2.64],
        [-5.07, -5.13, -10.22, -5.24, -13.43, -4.02],
        [u - 1.32, v - 0.19],
        [u - 1.66, v - 0.07, u - 1.5, v + 0.39, u - 1.22, v + 0.31],
        [u - 0.5, v + 0.12],
        [u - 0.16, v + 0.05],
        [u + 0.07, v - 0.03],
        [u + 0.18, v - 0.66, u + 0.39, v - 0.87, u + 1.02, v - 0.98],
        [-8.65, -4.94, -4.49, -4.35, -1.74, -2.29],
      ];
}

// The two rear leaves share three fixing points. Only the free span
// can bend. The circular end fixes a trajectory but does not impose
// a tangent. Use the in-plane bending modes of two unit loads at its
// centre, and solve for their amplitudes at each prescribed position.
function rearBlade(lower: boolean) {
  const edge = rearLeafProfile(lower);
  const toe = lower ? rearLeaves.camToe : rearLeaves.hammerToe;
  const xTip = toe[0] - rearLeaves.root[0],
    yTip = toe[1] - rearLeaves.root[1];
  function sample(i: number, u: number, k: number) {
    const p = edge.at(i - 1)!.slice(-2),
      q = edge.at(i)!;
    const v = 1 - u;
    return (
      v * v * v * p[k] +
      3 * v * v * u * q[k] +
      3 * v * u * u * q[k + 2] +
      u * u * u * q[k + 4]
    );
  }
  // Follow the paired cubic edges from the first full section past
  // the lap to the last before the broadened head.
  const start = lower ? 5 : 3;
  const end = rearLeafSteps - 2;
  const rows = Array.from({ length: end - start + 1 }, (_, i) => {
    const u = (i + start) / rearLeafSteps;
    const ax = sample(1, u, 0),
      ay = sample(1, u, 1),
      bx = sample(-1, 1 - u, 0),
      by = sample(-1, 1 - u, 1);
    return { x: (ax + bx) / 2, y: (ay + by) / 2, wx: bx - ax, wy: by - ay };
  });
  let fx = 0,
    fy = 0;
  const chords = rows.map(({ x, y, wx, wy }, i) => {
    const next = rows[i + 1] ?? { x: xTip, y: yTip };
    const dx = next.x - x,
      dy = next.y - y;
    if (i) {
      const a = rows[i - 1],
        b = rows[i + 1] ?? rows[i];
      const tx = b.x - a.x,
        ty = b.y - a.y,
        ds = Math.hypot(tx, ty);
      const width = Math.abs(wx * ty - wy * tx) / ds;
      // Incremental curvature scales with moment arm and inverse
      // second moment. Gauge and modulus cancel for this blade.
      const weight = ds / 2 / width ** 3;
      fx += (xTip - x) * weight;
      fy += (yTip - y) * weight;
    }
    return { x, y, dx, dy, fx, fy };
  });
  // Cache the closest neutral-axis station for each material vertex.
  const cache = new WeakMap<
    Float32Array,
    { index: number; x: number; y: number }[]
  >();
  function bind(rest: Float32Array) {
    return Array.from({ length: rest.length / 3 }, (_, i) => {
      const x = rest[3 * i],
        y = rest[3 * i + 1];
      let index = 0,
        best = Infinity;
      for (const [j, p] of chords.entries()) {
        const u = x - p.x,
          v = y - p.y;
        const t = Math.max(
          0,
          Math.min(1, (u * p.dx + v * p.dy) / (p.dx * p.dx + p.dy * p.dy))
        );
        const d = (u - t * p.dx) ** 2 + (v - t * p.dy) ** 2;
        if (d < best) {
          index = j;
          best = d;
        }
      }
      return { index, x: x - chords[index].x, y: y - chords[index].y };
    });
  }
  // The strip and the circular contact use separate materials but
  // follow one set of frames, even when drawn in separate calls.
  const frames = chords.map(() => ({ x: 0, y: 0, c: 0, s: 0 }));
  let previous = NaN;
  function solve(angle: number) {
    const c = Math.cos(angle),
      s = Math.sin(angle);
    const root = chords[0];
    let u = 0,
      v = 0;
    // Keep every neutral-axis chord inextensible. Work in the turning
    // group frame where the round end stays at (xTip,yTip). Newton's
    // two equations preserve its centre while the head turns freely.
    for (let k = 0; k < 6; k++) {
      let x = root.x * c + root.y * s,
        y = -root.x * s + root.y * c;
      let a = 0,
        b = 0,
        d = 0,
        e = 0;
      for (const [j, p] of chords.entries()) {
        const t = p.fx * u + p.fy * v - angle,
          ct = Math.cos(t),
          st = Math.sin(t);
        const dx = ct * p.dx - st * p.dy,
          dy = st * p.dx + ct * p.dy;
        const frame = frames[j];
        frame.x = x;
        frame.y = y;
        frame.c = ct;
        frame.s = st;
        x += dx;
        y += dy;
        a -= dy * p.fx;
        b -= dy * p.fy;
        d += dx * p.fx;
        e += dx * p.fy;
      }
      const rx = xTip - x,
        ry = yTip - y;
      if (Math.hypot(rx, ry) < 1e-10) {
        previous = angle;
        return;
      }
      const det = a * e - b * d;
      u += (rx * e - ry * b) / det;
      v += (a * ry - d * rx) / det;
    }
    throw Error("Unreachable rear spring toe");
  }
  return (rest: Float32Array, angle: number, xyz: Float32Array) => {
    let vertices = cache.get(rest);
    if (!vertices) {
      vertices = bind(rest);
      cache.set(rest, vertices);
    }
    if (angle !== previous) solve(angle);
    for (let i = 0; i < vertices.length; i++) {
      const { index, x, y } = vertices[i];
      const p = frames[index];
      xyz[3 * i] = p.x + x * p.c - y * p.s;
      xyz[3 * i + 1] = p.y + x * p.s + y * p.c;
      xyz[3 * i + 2] = rest[3 * i + 2];
    }
  };
}
export const flexCamJumper = rearBlade(true);
export const flexHammerSpring = rearBlade(false);

function springToe(toe: Point, a: number): Point {
  const [x, y] = rearLeaves.root;
  const dx = toe[0] - x,
    dy = toe[1] - y;
  return [
    x + dx * Math.cos(a) - dy * Math.sin(a),
    y + dx * Math.sin(a) + dy * Math.cos(a),
  ];
}
// The curved blade is clamped at the root. Solve the position of
// its toe on the existing contact path. rearBlade bends the span.
function hammerSpringAngle(hammer: number) {
  const { hammerPad, hammerToe, root, radius, hammerRadius, gap } = rearLeaves;
  const [x, y] = pivots.hammer;
  const dx = hammerPad[0] - x,
    dy = hammerPad[1] - y;
  const a = hammer;
  const u = x + dx * Math.cos(a) - dy * Math.sin(a) - root[0];
  const v = y + dx * Math.sin(a) + dy * Math.cos(a) - root[1];
  const fx = hammerToe[0] - root[0],
    fy = hammerToe[1] - root[1];
  const d = Math.hypot(fx, fy),
    e = Math.hypot(u, v);
  return (
    Math.atan2(v, u) +
    Math.acos(
      (d * d + e * e - (radius + hammerRadius + gap) ** 2) / (2 * d * e)
    ) -
    Math.atan2(fy, fx)
  );
}
export function camJumperAngle(cam: number) {
  const { camToe, radius, gap } = rearLeaves;
  const ca = Math.cos(cam * switchArc),
    sa = Math.sin(cam * switchArc);
  const limit = ((radius + camTeeth.bevel + gap) / windowScale) ** 2;
  let lo = -0.075,
    hi = 0.065;
  for (let i = 0; i < 18; i++) {
    const mid = (lo + hi) / 2;
    const [x, y] = springToe(camToe, mid);
    const dx = x - pivots.cam[0],
      dy = y - pivots.cam[1];
    if (
      camContact(
        489 + (ca * dx - sa * dy) / windowScale,
        821 - (sa * dx + ca * dy) / windowScale,
        limit
      )
    )
      lo = mid;
    else hi = mid;
  }
  return hi;
}
export const clutchDuration = 0.2;
export function couplingCenter(engaged: number): Point {
  const a = bisector - Math.PI + yokeTravel / 2 + yokeRotation(engaged);
  return [
    clutchPivot[0] + yokeRadius * Math.cos(a),
    clutchPivot[1] + yokeRadius * Math.sin(a),
  ];
}
// Tooth phase follows the line of centers even as the carrier pivots
// on its separate eccentric. The small midstroke change is radial play.
export function clutchAngle(engaged: number) {
  const [x, y] = couplingCenter(engaged);
  return Math.atan2(y - fourth[1], x - fourth[0]);
}
// On the line of centers, halfway between the two pitch circles.
export function meshPoint(engaged: number): Point {
  const [x, y] = couplingCenter(engaged);
  const t = (1 + (driveRadius - couplingRadius) / Math.hypot(x, y)) / 2;
  return [x * t, y * t];
}
export function clutchState(clock: Clock) {
  if (clock.status === "Running")
    return clock.engaged === 1 ? "Engaged" : "Engaging";
  return clock.engaged === 0 ? "Disengaged" : "Disengaging";
}
// External gear pair. Clock the second profile so a tooth faces a gap.
export function matePhase(
  bearing: number,
  driver: number,
  driven: number,
  phase = 0
) {
  return (
    (bearing + Math.PI + ((bearing - phase) * driver - Math.PI) / driven) %
    ((Math.PI * 2) / driven)
  );
}
export function pinionPhase(pair: typeof minuteIndex) {
  return matePhase(pair.bearing, pair.teeth, pair.leaves);
}
export const calibre = Object.freeze({
  frequency: 3,
  reserveHours: 50,
  jewels: 26,
  minuteRegister: 30,
  hourRegister: 12,
});
// The 4:51 dial-side frame shows two small setting wheels leading
// to the compound minute wheel. The first surrounds the counter staff.
// Enforce a common pitch through all three meshes.
const moduleRadius = motionWorks[0].wheel / motionWorks[0].teeth;
const settingAxis = counter;
const settingIdlerAxis = locateIdler(
  settingAxis,
  motion,
  28 * moduleRadius,
  (14 + motionWorks[0].teeth) * moduleRadius
);
// The underside has a four-port crown wheel with an open center.
// In the underside photograph the annulus center and counter shaft
// project to different points. Keep the face mesh on the stem axis.
// The four-port disc is provisionally fixed. See REVISION-10.md.
const crownAxis: Point = [-7.75, 0];
// Counting the loose ring gives 43, independently of the fitted roots
// in DTK 30. The 14 and 56 end counts set the net ratio. See REVISION-69.
const windingPair = pair(crownAxis, barrel, 43, 56);
// At this datum the click is at the minimum of its 56-tooth lift curve.
// Index the ring and the transverse pinion from the seated ratchet.
const ratchetPhase = 0.02693;
const windingPhase = matePhase(
  windingPair.bearing + Math.PI,
  windingPair.leaves,
  windingPair.teeth,
  ratchetPhase
);
export const keyless = {
  crownAxis,
  slidingAxis: -8.8,
  // DTK 44. Centre the groove about two fifths of the way from the
  // clutch dogs to the setting teeth, keeping both meshes in place.
  grooveOffset: -0.747,
  // Place the winding end at its new pitch. Carry the setting teeth
  // up to the other face of the same shaft. Z is positive to the back.
  stemZ: -0.865,
  settingFace: 1.685,
  // Keep the sliding wheel keyed even when it moves inwards as
  // the stem moves outwards. Dimensions are reconstructed.
  squareStart: -9.63,
  squareEnd: -7.18,
  squareHalf: 0.218,
  socketHalf: 0.226,
  crownRadius: windingPair.wheel,
  crownZ: 0.151,
  crownDepth: 0.074,
  selectorTravel: 0.54,
  stemTravel: 0.666,
  // Pinions on the stem meet the flat gears at right angles.
  windingLeaves: 14,
  slidingLeaves: 12,
  windingPair,
  windingPhase,
  ratchetPhase,
  settingAxis,
  settingIdlerAxis,
  settingPair: pair(settingAxis, settingIdlerAxis, 14, 14),
  minutePair: pair(settingIdlerAxis, motion, 14, motionWorks[0].teeth),
};
export const idlerPhase = matePhase(
  keyless.minutePair.bearing + Math.PI,
  keyless.minutePair.leaves,
  keyless.minutePair.teeth
);
export const settingPhase = matePhase(
  keyless.settingPair.bearing + Math.PI,
  keyless.settingPair.leaves,
  keyless.settingPair.teeth,
  idlerPhase
);

// Illustrative involute profiles. Heights are multiples of radius/count.
// One flank is shared by the GLB, the dial-side diagrams and followers.
export const addendum = 1.72,
  dedendum = 2.08;
const pressureAngle = (27 * tau) / 360;
const involute = (a: number) => Math.tan(a) - a;
export function halfTooth(
  teeth: number,
  radiusRatio: number,
  angle = pressureAngle
) {
  const a = Math.acos(Math.min(1, Math.cos(angle) / radiusRatio));
  return (Math.PI / 2 - 0.024) / teeth + involute(angle) - involute(a);
}
// The finer runner has an extra point between successive engagements.
// Specify heights and half-widths in units of runner pitch radius / 160.
// The same narrow coupling teeth enter the wider drive gaps and alternate
// runner gaps. The flank angle and clearances are model parameters.
const couplingHalfWidth = 1.16;
const runnerBacklash = 0.048;
const chronoFlanks = {
  drive: {
    tip: 5.56,
    root: 3.05,
    width: Math.PI * runnerStep - couplingHalfWidth - 0.072,
  },
  coupling: { tip: 2.7, root: 5.95, width: couplingHalfWidth },
  runner: {
    tip: 1.48,
    root: 3.05,
    width: Math.PI - couplingHalfWidth - runnerBacklash,
  },
};
type ChronographWheel = keyof typeof chronoFlanks;
function finePitches(wheel: ChronographWheel) {
  return chronoTeeth[wheel] * (wheel === "runner" ? 1 : runnerStep);
}
export function chronoTip(wheel: ChronographWheel) {
  const pitch = wheel === "coupling" ? couplingRadius : driveRadius;
  return pitch * (1 + chronoFlanks[wheel].tip / finePitches(wheel));
}
export function chronoTooth(wheel: ChronographWheel): Point[] {
  const { tip, root, width } = chronoFlanks[wheel];
  const n = finePitches(wheel);
  const angle = (18.5 * tau) / 360;
  const side: Point[] = [];
  for (let j = 0; j <= 12; j++) {
    const rise = ((root + tip) * j) / 12 - root;
    const r = 1 + rise / n;
    const a = Math.acos(Math.min(1, Math.cos(angle) / r));
    // Round the visible tops of the driving teeth beyond the contact band.
    const crown =
      wheel === "drive" ? Math.max(0, (rise - 3.8) / (tip - 3.8)) ** 2 : 0;
    side.push([(width - 1.25 * crown) / n + involute(angle) - involute(a), r]);
  }
  return [...side.map(([a, r]): Point => [-a, r]), ...side.reverse()];
}
export function toothFlanks(
  teeth: number,
  segments = 7,
  height = addendum,
  angle = pressureAngle
): Point[] {
  const root = 1 - dedendum / teeth,
    tip = 1 + height / teeth;
  const start = Math.max(Math.cos(angle), root);
  const side: Point[] = [];
  if (root < start) side.push([halfTooth(teeth, start, angle), root]);
  for (let i = 0; i <= segments; i++) {
    const u = i / segments;
    const r = start + (tip - start) * u * (0.45 + 0.55 * u);
    side.push([halfTooth(teeth, r, angle), r]);
  }
  return [...side.map(([a, r]): Point => [-a, r]), ...side.reverse()];
}
export function gearOutline(
  radius: number,
  teeth: number,
  phase = 0,
  profile = toothFlanks(teeth)
): Point[] {
  const out: Point[] = [];
  for (let i = 0; i < teeth; i++)
    for (const [angle, r] of profile) {
      const t = phase + (tau * i) / teeth + angle;
      out.push([radius * r * Math.cos(t), radius * r * Math.sin(t)]);
    }
  return out;
}
// DTK 19 shows the loose runner. The hidden pickup and its return
// are inferred. See PICKUP-SEAT.md for the limits of this drive.
// A rounded nose approaches the OUTER corner of an incoming tooth.
// The guard includes the small separation used in the mesh checks.
const transferDistance = Math.hypot(...transfer);
const tipCircle = minuteIndex.pinion * (1 + addendum / minuteIndex.leaves);
const tipHalfWidth = halfTooth(
  minuteIndex.leaves,
  tipCircle / minuteIndex.pinion
);
export const fingerRadius = 0.055;
const contact = fingerRadius + 0.0003;
const bite = 0.019;
const lengthToNose = transferDistance - tipCircle - contact + bite;
const transferPitch = tau / minuteIndex.leaves;
const fingerBearing = Math.atan2(transfer[1], transfer[0]);
const crossing = Math.acos(
  (transferDistance ** 2 + lengthToNose ** 2 - (tipCircle + contact) ** 2) /
    (2 * transferDistance * lengthToNose)
);
function pushFraction(theta: number) {
  const x = transferDistance - lengthToNose * Math.cos(theta);
  const y = lengthToNose * Math.sin(theta);
  const r = Math.hypot(x, y);
  const corner = Math.acos(
    Math.min(1, (r * r + tipCircle ** 2 - contact ** 2) / (2 * r * tipCircle))
  );
  return (
    (Math.atan2(y, x) + transferOffset + tipHalfWidth + corner) / transferPitch
  );
}
// The spring takes over at half pitch. Solve for that particular
// runner angle once, so forward play and inspection share one event.
const releasePoint = (() => {
  let lo = 0,
    hi = crossing * 0.96;
  if (pushFraction(hi) < 0.5) throw Error("Finger cannot lift the jumper");
  for (let n = 0; n < 36; n++) {
    const a = (lo + hi) / 2;
    if (pushFraction(a) < 0.5) lo = a;
    else hi = a;
  }
  return hi;
})();
const beatsPerSecond = calibre.frequency * 2;
const beatsPerLap = 60 * beatsPerSecond;
// Clear the following tooth before the runner comes to rest at twelve.
const lead = releasePoint + tau / beatsPerLap;
export const fingerTip: Point = [
  lengthToNose * Math.cos(fingerBearing + lead),
  lengthToNose * Math.sin(fingerBearing + lead),
];
export function minutePosition(runner: number) {
  const laps = runner / tau;
  const whole = Math.floor(laps + 1e-9);
  const theta = (laps - whole - 1) * tau + lead;
  if (theta <= -crossing) return whole;
  if (theta < releasePoint) return whole + Math.max(0, pushFraction(theta));
  // The spring carries the wheel off the nose and into the next space.
  // This settling curve is illustrative. There is no torque measurement.
  const travel = ease(theta, releasePoint, lead);
  const driven = pushFraction(Math.min(theta, crossing * 0.96));
  return whole + driven + (1 - driven) * travel;
}

// The two hearts can move independently on reset. Prescribe just enough
// radial withdrawal to clear each flat tooth tip and its two corners.
// The sleeve can slide on the staff. Its return force remains unknown.
const transferTipX = tipCircle * Math.cos(tipHalfWidth);
const transferTipY = tipCircle * Math.sin(tipHalfWidth);
function resetFinger(sweep: number, wheel: number): Point {
  const theta = sweep + lead;
  const c = Math.cos(theta),
    s = Math.sin(theta);
  if (c < Math.cos(crossing)) return [0, 0];
  const clears = (yieldBy: number) => {
    const x = transferDistance - (lengthToNose - yieldBy) * c;
    const y = (lengthToNose - yieldBy) * s;
    const phase = Math.atan2(y, x) + wheel + transferOffset;
    const angle = Math.abs(
      phase - Math.round(phase / transferPitch) * transferPitch
    );
    const d = Math.hypot(x, y);
    // In the nearest tooth's frame, project the rounded nose onto
    // the tip chord. Beyond either endpoint it bears on the corner.
    const normal = d * Math.cos(angle) - transferTipX;
    const side = Math.max(0, d * Math.sin(angle) - transferTipY);
    return normal * normal + side * side >= contact * contact;
  };
  if (clears(0)) return [0, 0];
  let lo = 0,
    hi = bite;
  for (let i = 0; i < 16; i++) {
    const a = (lo + hi) / 2;
    if (clears(a)) hi = a;
    else lo = a;
  }
  return [
    -hi * Math.cos(fingerBearing + theta),
    -hi * Math.sin(fingerBearing + theta),
  ];
}

// The folded return and the ratchet click both follow the exported
// tooth outline. Only one pitch is needed for each cam table.
const pawlPair = keyless.windingPair;

const clickPhase = keyless.ratchetPhase;
// Register the underside of the removed bridge on the four train
// bearings. The click tip reaches the ratchet near the left edge of
// the slotted boss. The hidden working radius and lift remain inferred.
const clickAxis: Point = [2.04, -9.25];
// Clock the nose to the gap at an integral tooth advance. The contact
// normal of the reverse flank must push it into the gap. See the
// independent first-contact check in evidence/click.py.
const noseBearing = -0.822454;
const noseRadius = 0.134;
const noseDistance = pawlPair.pinion + noseRadius;
const clickNose: Point = [
  barrel[0] + noseDistance * Math.cos(noseBearing) - clickAxis[0],
  barrel[1] + noseDistance * Math.sin(noseBearing) - clickAxis[1],
];
const clickAnchor: Point = [4.61, -0.88];
const clickHeel: Point = [-0.62, -1.38];
export const clickArm = {
  axis: clickAxis,
  nose: clickNose,
  radius: noseRadius,
  noseSides: 20,
  anchor: clickAnchor,
  heel: clickHeel,
  heelRadius: 0.245,
  leafHalfWidth: 0.088,
};

const followerClearance = 0.006;
function toothFollower(
  phase: number,
  r0: number,
  teeth: number,
  radius: number,
  tipAt: (angle: number) => Point,
  start: number,
  end: number,
  profile = toothFlanks(teeth),
  iterations = 16
) {
  const pitch = tau / teeth;
  const points: Point[] = [];
  for (const n of [-1, 0, 1])
    for (const [f, k] of profile) {
      const angle = n * pitch + phase + f;
      points.push([r0 * k * Math.sin(angle), -r0 * k * Math.cos(angle)]);
    }
  // Bisection needs only a yes/no threshold. Stop at the first
  // obstructing segment, and keep distances squared in this loop.
  const limit2 = (radius + followerClearance) ** 2;
  let lo = start,
    hi = end;
  for (let j = 0; j < iterations; j++) {
    const a = (lo + hi) / 2;
    const [x, y] = tipAt(a);
    let obstructed = false;
    for (let i = 1; i < points.length; i++) {
      const u = points[i - 1][0],
        v = points[i - 1][1],
        dx = points[i][0] - u,
        dy = points[i][1] - v;
      // Keep the bisection on the exterior of the tooth, even when
      // a small nose starts entirely within its two flanks.
      if (
        u * y - v * x >= 0 &&
        x * (v + dy) - y * (u + dx) >= 0 &&
        dx * (y - v) >= dy * (x - u)
      ) {
        obstructed = true;
        break;
      }
      const t = Math.min(
        1,
        Math.max(0, ((x - u) * dx + (y - v) * dy) / (dx * dx + dy * dy))
      );
      if ((x - u - t * dx) ** 2 + (y - v - t * dy) ** 2 < limit2) {
        obstructed = true;
        break;
      }
    }
    if (obstructed) lo = a;
    else hi = a;
  }
  return hi;
}
function pitchLookup(
  teeth: number,
  initial: number,
  sample: (phase: number) => number,
  returnSlope?: number
) {
  const pitch = tau / teeth;
  const table = Array.from({ length: 513 }, (_, i) =>
    sample(pitch * (i / 512 - 0.5))
  );
  // The ratchet turns toward decreasing angles. Once the tip clears a
  // tooth, limit the leaf's return per radian of travel. The nose may
  // separate from the outgoing flank but must never cut through it.
  if (returnSlope !== undefined) {
    const drop = (returnSlope * pitch) / (table.length - 1);
    for (let i = table.length - 2; i >= 0; --i) {
      table[i] = Math.max(table[i], table[i + 1] - drop);
    }
  }
  return (angle: number) => {
    const phase = (angle + initial) / pitch + 0.5;
    const x = (phase - Math.floor(phase)) * 512,
      i = Math.floor(x);
    return table[i] + (table[i + 1] - table[i]) * (x - i);
  };
}
// Rotate the follower into a radial frame with the contact on -Y.
// The actual boss and pivot-to-nose vector drive both this solution
// and the exported solid, even if the winding pair changes radius.
const normalToClick = noseBearing + tau / 4;
const vx = clickAxis[0] - barrel[0],
  vy = clickAxis[1] - barrel[1];
const cx = vx * Math.cos(normalToClick) + vy * Math.sin(normalToClick),
  cy = -vx * Math.sin(normalToClick) + vy * Math.cos(normalToClick);
export const clickAngle = pitchLookup(
  pawlPair.leaves,
  clickPhase - noseBearing,
  (phase) =>
    toothFollower(
      phase,
      pawlPair.pinion,
      pawlPair.leaves,
      noseRadius,
      (a) => [
        cx * (1 - Math.cos(a)) + (cy + noseDistance) * Math.sin(a),
        cy - cx * Math.sin(a) - (cy + noseDistance) * Math.cos(a),
      ],
      -0.16,
      0.16
    ),
  54
);
// First reverse contact changes from lifting the click to seating it
// when the flank normal passes through the pivot. Find that normal on
// the actual flank segments. The farthest nose vertex is the support
// point on this line. A smooth disc would give a different threshold.
function clickDeadCenter() {
  const step = tau / clickArm.noseSides;
  const phi = Math.round(Math.atan2(clickNose[1], clickNose[0]) / step) * step;
  const x = clickNose[0] + noseRadius * Math.cos(phi);
  const y = clickNose[1] + noseRadius * Math.sin(phi);
  const span = Math.hypot(vx, vy);
  const points = toothFlanks(pawlPair.leaves).map(([a, r]) => [
    pawlPair.pinion * r * Math.cos(a),
    pawlPair.pinion * r * Math.sin(a),
  ]);
  for (let i = 1; i < points.length; i++) {
    const [u, v] = points[i - 1];
    const dx = points[i][0] - u,
      dy = points[i][1] - v;
    const length = Math.hypot(dx, dy);
    const distance = (u * dy - v * dx) / length + Math.hypot(x, y);
    if (distance > span) continue;
    // Tangential coordinate of the foot along the reverse flank.
    const along =
      -Math.sqrt(span ** 2 - distance ** 2) - (u * dx + v * dy) / length;
    if (along < 0 || along > length) continue;
    return Math.atan2(vy, vx) + Math.acos(distance / span) - Math.atan2(-y, -x);
  }
  throw Error("Missing ratchet locking flank");
}
// Use the falling side of the existing finite-rate click trajectory.
// This is a geometric capture criterion, not a measured recoil time.
export const clickCapture = (() => {
  const critical = clickDeadCenter();
  const pitch = tau / pawlPair.leaves;
  let lo = 0.5,
    hi = 1;
  for (let i = 0; i < 40; i++) {
    const t = (lo + hi) / 2;
    if (clickAngle(-t * pitch) > critical) lo = t;
    else hi = t;
  }
  return hi;
})();
// A short rotation about the observed post approximates leaf bending.
// Keep the working edge tangent to the moving heel throughout a pitch.
// The exposed shape constrains the lever, not spring stiffness or preload.
export function clickSpringAngle(angle: number) {
  const {
    anchor,
    heel: [x, y],
    heelRadius,
    leafHalfWidth,
  } = clickArm;
  const dx = anchor[0] - (x * Math.cos(angle) - y * Math.sin(angle));
  const dy = anchor[1] - (x * Math.sin(angle) + y * Math.cos(angle));
  return (
    Math.atan2(dy, dx) +
    Math.asin((heelRadius + leafHalfWidth + 0.009) / Math.hypot(dx, dy))
  );
}
// The exposed counter teeth in the 07:01 frame suggest rounded tops.
// Use one arc tangent to both last flank segments, keeping the existing
// tip radius. A straight chord would put a second seat on the tooth.
export const counterFlanks = ((): Point[] => {
  const flank = toothFlanks(minuteIndex.teeth);
  const side = flank.slice(flank.length / 2).reverse();
  const [a, r] = side[side.length - 2],
    [b, tip] = side[side.length - 1];
  const x = r * Math.cos(a),
    y = r * Math.sin(a);
  const limit = Math.atan2(tip * Math.cos(b) - x, y - tip * Math.sin(b));
  const radius =
    ((x - tip) * Math.cos(limit) + y * Math.sin(limit)) / (1 - Math.cos(limit));
  side.pop();
  for (let i = 16; i > 0; i--) {
    const t = (limit * i) / 16;
    const u = tip - radius * (1 - Math.cos(t)),
      v = radius * Math.sin(t);
    side.push([Math.atan2(v, u), Math.hypot(u, v)]);
  }
  return [
    ...side.map(([angle, r]): Point => [-angle, r]),
    [0, tip],
    ...side.reverse(),
  ];
})();
const normal = jumperLayout.bearing + tau / 4;
const dx = jumperLayout.axis[0] - counter[0],
  dy = jumperLayout.axis[1] - counter[1];
const jx = dx * Math.cos(normal) + dy * Math.sin(normal),
  jy = -dx * Math.sin(normal) + dy * Math.cos(normal);
const valley = Math.PI / minuteIndex.teeth;
// Keep the registered web and spring angle from the two-flank seat
// in #453. The hidden shoe is fitted under the existing return.
export const jumperRest = 0.013718414306640631;
const counterTip = minuteIndex.wheel * (1 + addendum / minuteIndex.teeth);
function seatedRadius(radius: number) {
  return toothFollower(
    valley,
    minuteIndex.wheel,
    minuteIndex.teeth,
    radius,
    (r) => [0, -r],
    minuteIndex.wheel * (1 - dedendum / minuteIndex.teeth),
    counterTip + radius,
    counterFlanks,
    26
  );
}
// The seated center is on the valley bisector. At half pitch the
// crown normal must pass through the counter axis and shoe center.
// These two centers lie on the same radial line and rocker orbit,
// hence their midpoint is the projection of the pivot on that line.
export const jumper = {
  ...jumperLayout,
  radius: (() => {
    let lo = 0,
      hi = 2 * (-jy - counterTip);
    for (let i = 0; i < 26; i++) {
      const r = (lo + hi) / 2;
      if (seatedRadius(r) + counterTip + r + followerClearance < -2 * jy)
        lo = r;
      else hi = r;
    }
    return hi;
  })(),
};
const seatRadius = seatedRadius(jumper.radius);
// Relative to the previous seated center, to retain the back of the shoe.
export const shoeShift = seatRadius - 2.23733;
function jumperContact(phase: number) {
  return toothFollower(
    phase,
    minuteIndex.wheel,
    minuteIndex.teeth,
    jumper.radius,
    (a) => [
      jx * (1 - Math.cos(a)) + (jy + seatRadius) * Math.sin(a),
      jy - (jy + seatRadius) * Math.cos(a) - jx * Math.sin(a),
    ],
    0.07,
    -0.12,
    counterFlanks,
    24
  );
}
const seatX = seatRadius * Math.cos(jumper.bearing) - dx,
  seatY = seatRadius * Math.sin(jumper.bearing) - dy;
export const jumperTip: Point = [
  seatX * Math.cos(jumperRest) + seatY * Math.sin(jumperRest),
  seatY * Math.cos(jumperRest) - seatX * Math.sin(jumperRest),
];
export const jumperAngle = pitchLookup(
  minuteIndex.teeth,
  counterPhase - jumper.bearing,
  (phase) => jumperRest + jumperContact(phase)
);
export const pusherSlope = 0.431;
export const pusherDirection = (side: number): Point => [
  -Math.cos(pusherSlope),
  side * Math.sin(pusherSlope),
];
// The cap face sits 1.32 farther out. Its outer radius from the watch
// center is 23.67 in the assembled rear view. The two inner shoes travel independently.
export const pusherDistance = 22.35;
export const buttonTravel = 1.19;
// In the uncased views the wider end is about 1.06 long and starts
// near radius 13.7. The concealed shaft and lift pin are inferred.
// Keep the external cap reach independent of the internal rod seat.
export const plunger = {
  z: -0.38,
  radius: 13.71,
  shoulder: 0.65,
  length: 1.06,
  tip: 0.244,
  pad: 0.455,
  gap: 0.007,
};
export const contactRadius = plunger.tip + plunger.pad + plunger.gap;
export const leverPad = pusherDirection(1).map(
  (n) => n * (plunger.radius - contactRadius)
);

// The pin and bore on the blade move by slightly different amounts.
// Approximate the small in-plane turn about the moving button shoe.
export const startTravel = 0.9;
export const bladeSwing = -0.018;
export function operatingOffset(
  stroke: number,
  at: Point = pivots.operating
): Point {
  const [x, y] = pusherDirection(1);
  const a = bladeSwing * stroke,
    c = Math.cos(a) - 1,
    s = Math.sin(a);
  const u = at[0] - leverPad[0],
    v = at[1] - leverPad[1];
  return [
    -x * startTravel * stroke + c * u - s * v,
    -y * startTravel * stroke + s * u + c * v,
  ];
}
// Trace a single face through the observed pickup and release. The film
// constrains the slide and the cam. The hidden rocking angles are fitted.
function strokeContact(start: boolean, progress: number) {
  const t = start ? progress : 1 - progress;
  const angle =
    ((start
      ? 7.1 * (1 - Math.max(0, 1 - progress / 0.27) ** 2)
      : -3.85 - 7.1 * progress) *
      tau) /
    360;
  const [x, y] = start ? camTeeth.start : camTeeth.stop;
  const theta = -switchArc * t,
    c = Math.cos(theta),
    s = Math.sin(theta);
  const u = pivots.cam[0] + x * c - y * s - pawlPivot[0];
  const v = pivots.cam[1] + x * s + y * c - pawlPivot[1];
  const nx = Math.cos(dogFace.angle + angle),
    ny = Math.sin(dogFace.angle + angle);
  const travel =
    u * nx +
    v * ny -
    dogFace.reach -
    camTeeth.radius -
    camTeeth.bevel -
    camTeeth.gap;
  // Invert the socket displacement along the face normal. The second
  // and third passes correct for the curvature of the blade's path.
  const [dx, dy] = operatingOffset(1, pawlPivot);
  const rate = dx * nx + dy * ny;
  let stroke = travel / rate;
  for (let i = 0; i < 2; i++) {
    const [sx, sy] = operatingOffset(stroke, pawlPivot);
    stroke += (travel - sx * nx - sy * ny) / rate;
  }
  return { stroke: Math.min(1, stroke), angle };
}
function upperLink(
  start: boolean,
  cam: number,
  pressure: number,
  advancing: boolean
) {
  if (pressure === 0) return { stroke: 0, angle: 0 };
  if (advancing) {
    const fit = strokeContact(start, start ? cam : 1 - cam);
    const approach = ease(pressure, 0, 0.12);
    return { stroke: approach * fit.stroke, angle: approach * fit.angle };
  }
  // The switch has indexed. Pull clear of both teeth before centering
  // the connector on the way out.
  const stroke = ease(pressure, 0, 1);
  return {
    stroke,
    angle: strokeContact(start, 1).angle * ease(stroke, 0.02, 0.255),
  };
}
// DTK 31 and 34–36 show an independent pivot and a horn beside the
// sliding pinion. The groove engagement, pivot depth and bend are inferred.
export const balanceRadius = 5.56;
// DTK 31 and 34. Fit the post to the local stem scale, independently
// of the terminal. Solve the post height and face normal together for
// the retained rim clearances. See KEYLESS-REVIEW.md for the fit.
export const stopPivot: Point = [-9.49, 3.157116];
export const stopHorn: Point = [
  keyless.slidingAxis + keyless.grooveOffset - stopPivot[0],
  // At full pull the centre reaches 0.564, inside the 0.565 land.
  0.52 - stopPivot[1],
];
export const stopHalfThickness = 0.055;
// Retain the DTK 34 fold root and its orientation on the loose blank.
export const stopFold: Point = [7.07062436, -1.5287084];
export const foldFace = 0.534756205;
export const foldInset = 0.25;
export const settingPivot: Point = [-12.43, 2.12];
// Both sets of dogs project this far across the joint. The pin and
// slot dimensions below also set the lost motion before the slide.
export const selectorFit = {
  dogReach: 0.047,
  dogLength: 0.113,
  stemHalf: 0.2,
  leverStud: 0.192,
  followerGap: 0.009,
  flankBevel: 0.003,
  flare: 0.166,
  neck: 0.134,
  flareLength: 0.2,
  hornBevel: 0.008,
  foldWidth: 0.454,
  tongueWidth: 0.6,
  foldBevel: 0.007,
  windingLand: 0.565,
  // Numerical separation of loaded faces in the drawing. Not lubrication data.
  film: 0.0001,
  grooveHalf: 0.182,
  toe: 0.174,
};
// Register the exposed yoke and its spring to the two setting wheels.
// The stem release plunger in the detached rear bridge is separate.
export const yokePivot: Point = [-9.73, 6.19];
// The arc radii and first stationary bend also define the lengths of
// strip available to flex between the banked leg and the round toe.
export const yokeWire = {
  inner: 0.266,
  outer: 0.396,
  bend: [0.591, -1.048],
  bevel: 0.007,
};
export const yokeReturn: {
  anchor: Point;
  follower: Point;
  stud: number;
  toe: Point;
  radius: number;
  gap: number;
} = {
  anchor: [-8.32, 5.91],
  follower: [0.36, -3.51],
  stud: 0.148,
  toe: [-0.77, -3.23],
  radius: 0.12,
  gap: selectorFit.film,
};
// Resolve each of the two round working surfaces to a quarter of
// the drawing separation. Use complete quadrants to keep the same
// support axes on both sides of the exported lathe.
export const returnSides = (radius: number) =>
  4 * Math.ceil(Math.PI / (4 * Math.acos(1 - selectorFit.film / (4 * radius))));
const followerSides = returnSides(yokeReturn.stud);
export const settingAngle = (lift: number) =>
  -Math.asin((keyless.stemTravel * lift) / settingPivot[1]);
// The two pockets in the loose setting spring and two observed positions
// of the upright stud constrain its travel. The elastic lift between them
// is a contact model. See REVISION-23 for the image fits.
export const settingJumper: {
  root: Point;
  pin: Point;
  radius: number;
  gap: number;
} = {
  // Effective origin of the prescribed bend. Move along the measured
  // return normal to preserve first-order normal travel while matching
  // the revised neck at peak lift. The heel itself stays clamped.
  root: [-7.50889, 2.39299],
  pin: [0.435, 2.083],
  radius: 0.181,
  gap: 0.008,
};
export function settingSpringAngle(lift: number) {
  return -0.0195 * Math.sin(Math.PI * lift) ** 2;
}
export function settingJumperCenter(lift: number): Point {
  const {
    root,
    pin: [x, y],
  } = settingJumper;
  const theta = settingAngle(lift),
    deflection = settingSpringAngle(lift);
  const u =
    settingPivot[0] - root[0] + x * Math.cos(theta) - y * Math.sin(theta);
  const v =
    settingPivot[1] - root[1] + x * Math.sin(theta) + y * Math.cos(theta);
  return [
    u * Math.cos(deflection) + v * Math.sin(deflection),
    v * Math.cos(deflection) - u * Math.sin(deflection),
  ];
}
// The lower edge sets the beam direction. The fixed part of the
// cover overlaps the heel through station 0.258 including its bevel.
// End the free span where the lower edge starts to curve into the lip.
export const settingBeam = (() => {
  const start: Point = [-7.3188, 2.10089];
  const finish: Point = [-10.56, 3.52434];
  const x = finish[0] - start[0],
    y = finish[1] - start[1];
  const length = Math.hypot(x, y);
  const dx = x / length,
    dy = y / length;
  const station = (u: number, v: number) =>
    (u - settingJumper.root[0]) * dx + (v - settingJumper.root[1]) * dy;
  return {
    start,
    finish,
    dx,
    dy,
    station,
    clamp: 0.2885,
    end: station(...finish),
  };
})();

// Work in the nominal moving frame used to cut the two pockets. Keep
// the heel fixed to the plate and the pin at the same local point on
// the rigid lip. Only the straight neck between them bends.
export function flexSettingFinger(
  rest: Float32Array,
  lever: number,
  xyz: Float32Array
) {
  const lift = (-Math.sin(lever) * settingPivot[1]) / keyless.stemTravel;
  const angle = settingSpringAngle(lift);
  const [px, py] = settingJumperCenter(lift);
  const { dx, dy, clamp, end } = settingBeam;
  const length = end - clamp;
  const pin = px * dx + py * dy;
  const height = py * dx - px * dy;

  // Small deflection of a uniform cantilever under a transverse force
  // through the stud. Integrating the moment arm (reach - s) gives tip
  // slope, and integrating its square gives compliance at the stud.
  // Divide to eliminate force and stiffness. The prescribed transverse
  // travel gives no information about preload or the axial force.
  const reach = pin - clamp;
  const slope =
    (angle * pin * (reach - length / 2)) /
    (reach * reach - length * reach + (length * length) / 3);
  const c0 = Math.cos(-angle),
    s0 = Math.sin(-angle);
  const c1 = Math.cos(slope - angle),
    s1 = Math.sin(slope - angle);
  const x0 = clamp * c0,
    y0 = clamp * s0;
  const x1 = pin + (end - pin) * c1 + height * s1;
  const y1 = height + (end - pin) * s1 - height * c1;

  // Cubic interpolation between the two end positions and tangents.
  // Extend the end tangents rigidly outside the beam, rotating each
  // section with the local normal so it keeps its full width.
  const ax = 3 * (x1 - x0) - length * (2 * c0 + c1);
  const ay = 3 * (y1 - y0) - length * (2 * s0 + s1);
  const bx = 2 * (x0 - x1) + length * (c0 + c1);
  const by = 2 * (y0 - y1) + length * (s0 + s1);
  for (let i = 0; i < rest.length; i += 3) {
    const u = rest[i] * dx + rest[i + 1] * dy;
    const v = rest[i + 1] * dx - rest[i] * dy;
    const t = Math.max(0, Math.min(1, (u - clamp) / length));
    const tail = u - clamp - t * length;
    const tx = length * c0 + t * (2 * ax + 3 * t * bx);
    const ty = length * s0 + t * (2 * ay + 3 * t * by);
    const norm = Math.hypot(tx, ty);
    const x =
      x0 + t * (length * c0 + t * (ax + t * bx)) + (tx * tail - ty * v) / norm;
    const y =
      y0 + t * (length * s0 + t * (ay + t * by)) + (ty * tail + tx * v) / norm;
    xyz[i] = x * dx - y * dy;
    xyz[i + 1] = x * dy + y * dx;
    xyz[i + 2] = rest[i + 2];
  }
}
export const yokeAngle = (lift: number) => {
  const x = keyless.slidingAxis + keyless.grooveOffset - yokePivot[0];
  return (
    Math.asin(
      (x + keyless.selectorTravel * lift) / Math.hypot(x, yokePivot[1])
    ) - Math.atan2(x, yokePivot[1])
  );
};
// Find the inner tangent of the moving follower and rounded wire tip.
// The folded wire flexes in reality. Only the contact is solved here.
export function yokeReturnAngle(angle: number, gap = yokeReturn.gap) {
  const {
    anchor,
    follower: [x, y],
    stud,
    toe,
    radius,
  } = yokeReturn;
  const dx =
    yokePivot[0] - anchor[0] + x * Math.cos(angle) - y * Math.sin(angle);
  const dy =
    yokePivot[1] - anchor[1] + x * Math.sin(angle) + y * Math.cos(angle);
  const d = Math.hypot(dx, dy);
  const r = Math.hypot(...toe);
  const reach = (d * d + r * r - (stud + radius + gap) ** 2) / (2 * d * r);
  return Math.atan2(dy, dx) + Math.acos(reach) - Math.atan2(toe[1], toe[0]);
}
// With the short leg banked and the toe carried by the follower, a
// concentric loop sweeps an extra radius * angle. Supply that length
// from the free strip on both sides and the loop at the same nominal
// strain. Use the projected leg lengths for this small-deflection fit.
// The support radius, preload and stiffness are not solved from force.
export function flexSelectorSpring(
  rest: Float32Array,
  angle: number,
  xyz: Float32Array
) {
  const { inner, outer, bend, bevel } = yokeWire;
  const { toe, radius } = yokeReturn;
  const r = (inner + outer) / 2;
  const short = -bend[1] - bevel,
    long = -toe[1] - radius;
  const strain = (r * angle) / (short + Math.PI * r + long);
  for (let i = 0; i < rest.length; i += 3) {
    let x = rest[i],
      y = rest[i + 1];
    let turn;
    if (y >= 0) {
      // Material at the first tangent advances by short * strain.
      // Undo the group's rotation in the viewer.
      turn = strain * (short / r + Math.atan2(y, x)) - angle;
    } else {
      const banked = x > 0;
      const reach = banked ? short : long;
      const slope = banked
        ? (outer - bend[0]) / bend[1]
        : (-r - toe[0]) / toe[1];
      // Rotate the corresponding section of the arc, fading the slip
      // down each sloping leg to zero at the first rigid land.
      const arm = x + slope * y;
      const slip = ((banked ? 1 : -1) * strain * Math.max(0, reach + y)) / r;
      x += arm * (Math.cos(slip) - 1);
      y += arm * Math.sin(slip);
      turn = banked ? -angle : 0;
    }
    const c = Math.cos(turn),
      s = Math.sin(turn);
    xyz[i] = x * c - y * s;
    xyz[i + 1] = x * s + y * c;
    xyz[i + 2] = rest[i + 2];
  }
}
// Centreline construction for laying out the groove and the clearance cuts.
// Playback uses the contacting edge of the flare instead.
export function stopAngle(lift: number) {
  const [x, y] = stopHorn;
  return (
    Math.asin((x + keyless.selectorTravel * lift) / Math.hypot(x, y)) -
    Math.atan2(x, -y)
  );
}
// Each loose part can stay where the preceding stroke left it until the
// opposing face arrives. All four limits are monotone in shaft travel, so
// saving the coordinates only at a reversal also handles a single long frame.
type Selector = { lever: number; yoke: number; travel: number; stop: number };
function selectorPlayLimit(previous: number, low: number, high: number) {
  return Math.min(high, Math.max(low, previous));
}
// Support of the faceted pins in the drawing along a face normal.
function pinReach(radius: number, angle: number, sides = 20) {
  const pitch = tau / sides;
  return radius * Math.cos(angle - pitch * Math.round(angle / pitch));
}
function seatedYoke(lever: number) {
  const lift = (-Math.sin(lever) * settingPivot[1]) / keyless.stemTravel;
  const theta = yokeAngle(lift);
  const [x, y] = yokeReturn.follower;
  const u = x * Math.cos(theta) - y * Math.sin(theta);
  const v = y * Math.cos(theta) + x * Math.sin(theta);
  // Tangent of the same stud path used to cut the lever. Express the
  // derivative in fixed axes, including the rotation of the lever frame.
  const dx = keyless.slidingAxis + keyless.grooveOffset - yokePivot[0];
  const dy = yokePivot[1] * Math.cos(theta) - dx * Math.sin(theta);
  const a = keyless.selectorTravel / dy;
  const b = keyless.stemTravel / (settingPivot[1] * Math.cos(lever));
  const tx = -a * v - b * (v + yokePivot[1] - settingPivot[1]);
  const ty = a * u + b * (u + yokePivot[0] - settingPivot[0]);
  const toward = Math.atan2(tx, -ty);
  const reach = pinReach(yokeReturn.stud, toward - theta, followerSides);
  const free =
    selectorFit.followerGap -
    selectorFit.flankBevel +
    (yokeReturn.stud - reach) -
    selectorFit.film;
  const slope = (u * tx + v * ty) / Math.hypot(tx, ty);
  return theta + free / slope;
}
function stopLimit(travel: number, side: number) {
  // The bevel of an acute corner spans a chord of sqrt(2) times
  // its thickness along the bisector of the two incident edges.
  const { flare, neck, flareLength, hornBevel, grooveHalf, film } = selectorFit;
  const half = Math.atan2(flareLength, flare - neck) / 2;
  const x =
    stopHorn[0] + side * (flare + hornBevel * Math.SQRT2 * Math.cos(half));
  const y = stopHorn[1] - hornBevel * Math.SQRT2 * Math.sin(half);
  const face = stopHorn[0] + travel + side * (grooveHalf - film);
  const angle = Math.asin(face / Math.hypot(x, y)) - Math.atan2(x, -y);
  // Once this edge slopes back over the flare, its contact migrates
  // to the end of the flat winding land before the conical relief.
  const taper = Math.atan2(flare - neck, flareLength);
  const shoulderX = stopHorn[0] - neck - hornBevel;
  const shoulderY = stopHorn[1] + flareLength + hornBevel * Math.tan(taper / 2);
  const slope = Math.atan2(shoulderX - x, shoulderY - y);
  if (side > 0 || angle <= slope) return angle;
  const end = selectorFit.windingLand - stopPivot[1];
  const intercept = x * Math.cos(slope) - y * Math.sin(slope);
  return (
    slope + Math.atan2(end, face) + Math.acos(intercept / Math.hypot(face, end))
  );
}
function studLimit(lift: number, side: number) {
  const { stemHalf, leverStud, film } = selectorFit;
  const face = -keyless.stemTravel * lift + side * (stemHalf - film);
  const pitch = tau / 20;
  // Rotate the supporting vertex of the pin to the slot wall.
  // The slack is much less than a vertex pitch. Only the adjacent
  // vertex can replace this one when rocking out of the centreline.
  let a = settingAngle(lift);
  for (let i = 0; i < 2; i++) {
    const vertex = pitch * Math.round(a / pitch);
    const x = side * leverStud * Math.cos(vertex);
    const y = settingPivot[1] + side * leverStud * Math.sin(vertex);
    a = Math.asin(face / Math.hypot(x, y)) - Math.atan2(x, y);
  }
  return a;
}
export function selectorPosition(
  lift: number,
  previous: Pick<Selector, "lever" | "travel" | "stop"> = inserted
): Selector {
  const { grooveHalf, toe, film } = selectorFit;
  const lever = selectorPlayLimit(
    previous.lever,
    studLimit(lift, -1),
    studLimit(lift, 1)
  );
  const yoke = seatedYoke(lever);
  const dx = keyless.slidingAxis + keyless.grooveOffset - yokePivot[0];
  const center = dx * (Math.cos(yoke) - 1) + yokePivot[1] * Math.sin(yoke);
  const play = grooveHalf - pinReach(toe, yoke) - film;
  const travel = selectorPlayLimit(
    previous.travel,
    center - play,
    center + play
  );
  const stop = selectorPlayLimit(
    previous.stop,
    stopLimit(travel, -1),
    stopLimit(travel, 1)
  );
  return { lever, yoke, travel, stop };
}
// Enter winding from the end of an insertion, with each driven face
// touching its return limit. No preload at the loose coordinates.
const inserted = selectorPosition(0, {
  lever: -Infinity,
  travel: Infinity,
  stop: Infinity,
});
const pulled = selectorPosition(1, inserted);
// Fit only the inferred quarter-bend radius. With every pulling face
// seated, project the staff onto the working normal at the fold root.
// Use the same numerical film as at the driving contacts.
function radiusAtRim(angle: number) {
  const normal = foldFace + angle;
  return (
    (pivots.balance[0] - stopPivot[0]) * Math.cos(normal) +
    (pivots.balance[1] - stopPivot[1]) * Math.sin(normal) -
    stopFold[0] * Math.cos(foldFace) -
    stopFold[1] * Math.sin(foldFace) -
    balanceRadius -
    stopHalfThickness -
    selectorFit.film
  );
}
export const bendRadius = radiusAtRim(pulled.stop);
export function stopLoaded(lift: number, p: Selector, radius = bendRadius) {
  // The slider or horn can be left in the same position after the
  // stem unloads. Require the full pulling path, including the stud.
  const drive = lift === 1 ? pulled : selectorPosition(lift, inserted);
  const reach = radius - radiusAtRim(p.stop);
  if (
    p.lever !== studLimit(lift, 1) ||
    p.yoke !== drive.yoke ||
    p.travel !== drive.travel ||
    p.stop !== drive.stop ||
    reach < 0 ||
    reach > selectorFit.film
  )
    return false;
  // Reject a mathematical tangency beyond either edge of the real flat.
  const normal = foldFace + p.stop;
  const along =
    (pivots.balance[1] - stopPivot[1]) * Math.cos(normal) -
    (pivots.balance[0] - stopPivot[0]) * Math.sin(normal) +
    stopFold[0] * Math.sin(foldFace) -
    stopFold[1] * Math.cos(foldFace) -
    foldInset;
  const { foldWidth, tongueWidth, foldBevel } = selectorFit;
  return (
    along >= foldWidth / 2 - tongueWidth + foldBevel &&
    along <= foldWidth / 2 - foldBevel
  );
}
// Focus the viewer on the loaded position. Use the full nominal
// stroke for the surrounding relief, including the take-up allowance.
export const stopTip = tipAtRotation(pulled.stop);
export function stopTipAt(lift: number): Point {
  return tipAtRotation(stopAngle(lift));
}
function tipAtRotation(a: number): Point {
  const [x, y] = stopFold;
  const f = foldFace + a;
  return [
    stopPivot[0] +
      x * Math.cos(a) -
      y * Math.sin(a) +
      bendRadius * Math.cos(f) -
      foldInset * Math.sin(f),
    stopPivot[1] +
      x * Math.sin(a) +
      y * Math.cos(a) +
      bendRadius * Math.sin(f) +
      foldInset * Math.cos(f),
  ];
}

// Nominal distance from a hand staff to its seated hammer face.
export const seat = 0.8;
// Zero to the retaining face of the catch. The cam can lift farther
// while running. The latter angle is a screen-space estimate from the
// 3861 at 241 and 244.40 s, not a measurement of the hidden eccentric.
export const hammerSwing = (13.93 * tau) / 360;
// DTK 10 gives the slopes of the two straight ends in the held pose.
// At zero, turn their inward normals back through the measured swing.
// The two visible edges are the faces used by the reset solver.
export const rearSeatAngle = (55.5 * tau) / 360 - hammerSwing;
export const minuteSeatAngle = (67 * tau) / 360 - hammerSwing;
export const runningLift = (1.12 * tau) / 360;
const fullLift = hammerSwing + runningLift;
// Angular estimates from the same brake stud at 3:58.55, 4:01,
// 4:04.8 and 4:06.6 in the webChronosTV caseback sequence.
// The hammer holds the lever farther clear at zero than the cam does on Start.
export const brakeSwing = (1.54 * tau) / 360;
export const resetBrakeSwing = (2.8 * tau) / 360;
const hourRise = 1.01;
const hourExponent = 4.3;
function hourRadius(a: number) {
  return 0.405 + hourRise * (1 - (1 - a / Math.PI) ** hourExponent);
}
// Preserve the 2.5° vertices on the lower profile. Over the two high
// flanks the reset solver follows the continuous tangent. Subdivide
// those chords so that the exported heart stays against the hammer.
const hourHalfSegments = 72;
const hourArcSegment = 48;
const hourArcStart = (Math.PI * hourArcSegment) / hourHalfSegments;
function hourCam(): Point[] {
  const outline: Point[] = [];
  for (let i = -hourHalfSegments; i < hourHalfSegments; i++) {
    const slices = i < -hourArcSegment || i >= hourArcSegment ? 16 : 1;
    for (let j = 0; j < slices; j++) {
      const a = (Math.PI * (i + j / slices)) / hourHalfSegments;
      const r = hourRadius(Math.abs(a));
      outline.push([Math.max(-seat, -r * Math.cos(a)), r * Math.sin(a)]);
    }
  }
  return outline;
}
export const heartOutline = hourCam();
// DTK 18 shows a short flat on the central cam and a longer one
// on the minute cam. Fit a convex outline to each within the travel
// of its arm. These radii are model dimensions. Keep the dial-side
// cam separate. Its outline is not visible in the rear photographs.
// The projected seat is 0.42–0.50 in DTK 18. The two installed
// ends in DTK 9 put it slightly farther out. Use a common fit.
export const rearSeat = 0.52;
// The last four 2.5° intervals meet the corner of the hammer face.
// Near the high point the radius gained in one interval is smaller
// than the sag of its chord. A polygon then has extra local maxima.
const halfSegments = 72;
const arcStartSegment = halfSegments - 4;
const rearArcStart = arcStartSegment / halfSegments;
function rearCam(radius: number, halfFlat: number) {
  // Interpolate the distance h to the tangent with normal (-cos a,
  // sin a). Its derivative is the coordinate along that tangent. The
  // two samples at a=0 bound one straight edge across the whole seat.
  const rise = radius - rearSeat;
  function at(u: number): Point {
    const a = u * Math.PI,
      q = 1 - u;
    const h = rearSeat + rise * u * u * (3 - 2 * u) + halfFlat * a * q * q;
    const d = (6 * rise * u * q) / Math.PI + halfFlat * q * (1 - 3 * u);
    return [
      -h * Math.cos(a) + d * Math.sin(a),
      h * Math.sin(a) + d * Math.cos(a),
    ];
  }
  // Keep the original vertices, including the join. Subdivide only the
  // corner-contact arc to bound the clearance to the continuous cam.
  const half: Point[] = [];
  for (let i = 0; i < halfSegments; i++) {
    const slices = i < arcStartSegment ? 1 : 16;
    for (let j = 0; j < slices; j++)
      half.push(at((i + j / slices) / halfSegments));
  }
  half.push(at(1));
  return {
    at,
    radius,
    join: Math.hypot(...at(rearArcStart)),
    outline: [
      ...half,
      ...half
        .slice(0, -1)
        .reverse()
        .map(([x, y]): Point => [x, -y]),
    ],
  };
}
const secondsCam = rearCam(1.82, 0.5);
const minutesCam = rearCam(1.82, 0.82);
export const secondsEdge = { start: -0.56, end: 1.15, angle: rearSeatAngle };
export const minutesEdge = { start: -0.9, end: 1.13, angle: minuteSeatAngle };
export function camOutline(axis: Point) {
  if (axis[0] === pivots.counter[0]) return minutesCam.outline;
  if (axis[0] === pivots.center[0] && axis[1] === pivots.center[1])
    return secondsCam.outline;
  return heartOutline;
}
export function heartReach(angle: number, axis: Point = pivots.hourRecorder) {
  const c = Math.cos(angle),
    s = Math.sin(angle);
  let far = 0;
  for (const [x, y] of camOutline(axis)) far = Math.max(far, -x * c + y * s);
  return far;
}
export function faceDistance(
  axis: Point,
  opening: number,
  pivot: Point = pivots.hammer
) {
  // Resolve in the heart’s own frame. The dial-side heart presents
  // an angled flat to the hooked hammer, each rear heart meets the end of an arm.
  const a =
    pivot === pivots.hourHammer
      ? hourSeatAngle
      : axis[0] === pivots.counter[0]
        ? minuteSeatAngle
        : rearSeatAngle;
  const x = axis[0] - pivot[0],
    y = axis[1] - pivot[1];
  return (
    (pivot === pivots.hourHammer ? seat : rearSeat) +
    x * (Math.cos(a + opening) - Math.cos(a)) +
    y * (Math.sin(a + opening) - Math.sin(a))
  );
}
// In the hammer frame the cam staff travels along the edge as well
// as towards it. Near the tip, first contact can be a corner sliding
// along a flank, well before a tangent fits on the striking surface.
function edgeFrame(axis: Point, opening: number) {
  const edge = axis[0] === pivots.counter[0] ? minutesEdge : secondsEdge;
  const a = edge.angle;
  const offset =
    (axis[1] - pivots.hammer[1]) * (Math.cos(a + opening) - Math.cos(a)) -
    (axis[0] - pivots.hammer[0]) * (Math.sin(a + opening) - Math.sin(a));
  return { low: edge.start - offset, high: edge.end - offset, offset };
}
export function rearContact(axis: Point, angle: number, opening: number) {
  const { low, high, offset } = edgeFrame(axis, opening);
  const c = Math.cos(angle - opening),
    s = Math.sin(angle - opening);
  const outline = camOutline(axis);
  let reach = -Infinity,
    tangent = 0;
  const [x, y] = outline[outline.length - 1];
  let prevN = -x * c + y * s,
    prevT = x * s + y * c;
  // Clip every polygon edge to the actual width of the hammer end.
  for (const [u, v] of outline) {
    const n = -u * c + v * s,
      t = u * s + v * c;
    if (t >= low && t <= high && n > reach) {
      reach = n;
      tangent = t;
    }
    for (const limit of [low, high]) {
      if ((prevT - limit) * (t - limit) >= 0) continue;
      const hit = prevN + ((n - prevN) * (limit - prevT)) / (t - prevT);
      if (hit > reach) {
        reach = hit;
        tangent = limit;
      }
    }
    prevN = n;
    prevT = t;
  }
  return {
    gap: faceDistance(axis, opening) - reach,
    tangent: tangent + offset,
  };
}
// Find the cam orientation with its high point at the nearest point
// on the finite edge. This divides the two directions of return.
function turnLimit(axis: Point) {
  const front = axis === pivots.hourRecorder;
  const radius = Math.max(
    ...camOutline(axis).map(([u, v]) => Math.hypot(u, v))
  );
  let lo = 0,
    hi = front ? hourSwing : hammerSwing;
  for (let i = 0; i < 40; i++) {
    const mid = (lo + hi) / 2;
    // The full hour heart fits on its flat. The shorter rear ends
    // can meet a cam at a corner before reaching its tangent.
    let d = faceDistance(axis, mid, front ? pivots.hourHammer : pivots.hammer);
    if (!front) {
      const { low, high } = edgeFrame(axis, mid);
      d = Math.hypot(d, Math.max(low, 0, -high));
    }
    if (d < radius) lo = mid;
    else hi = mid;
  }
  if (front) return Math.PI + hi;
  const { low, high } = edgeFrame(axis, hi);
  return (
    hi + Math.atan2(Math.max(low, Math.min(high, 0)), -faceDistance(axis, hi))
  );
}
const secondsLimit = turnLimit(pivots.center);
const minutesLimit = turnLimit(pivots.counter);
// On both rear cams the near corner still contacts the high arc at
// the join. In the hammer frame it is (-distance, low). Match radii
// first, then turn that point of the continuous cam onto the corner.
// Keep the initial reading until contact on its own return branch.
function rearArc(axis: Point, initial: number, opening: number) {
  const cam = axis === pivots.center ? secondsCam : minutesCam;
  const distance = faceDistance(axis, opening);
  const { low } = edgeFrame(axis, opening);
  const r = Math.hypot(distance, low);
  if (low <= 0 || r < cam.join) return null;
  if (r >= cam.radius) return initial;
  let lo = rearArcStart,
    hi = 1;
  for (let i = 0; i < 32; i++) {
    const u = (lo + hi) / 2;
    if (Math.hypot(...cam.at(u)) < r) lo = u;
    else hi = u;
  }
  const [x, y] = cam.at(lo);
  const angle = Math.atan2(y, x);
  const corner = opening + Math.atan2(low, -distance);
  return initial > 0
    ? Math.min(initial, corner - angle)
    : Math.max(initial, corner + angle - tau);
}
// At the high end of the hour heart, successive polygon corners
// create local peaks in the support distance. Follow the tangent of
// the same radius law used to cut the outline. Its normal lags the
// radius by atan(r'/r), and its distance increases up to the tip.
function hourTangent(a: number) {
  const r = hourRadius(a);
  const slope =
    ((hourRise * hourExponent) / Math.PI) *
    (1 - a / Math.PI) ** (hourExponent - 1);
  const offset = Math.atan(slope / r);
  return { angle: a - offset, distance: r * Math.cos(offset) };
}
// Join on the 120° vertex, before the first local peak at 122.5°.
// Here the tangent supports the polygon and analytic curve together.
const hourArcDistance = hourTangent(hourArcStart).distance;
function hourArc(initial: number, opening: number, distance: number) {
  if (distance >= hourRadius(Math.PI)) return initial;
  let lo = hourArcStart,
    hi = Math.PI;
  for (let i = 0; i < 32; i++) {
    const mid = (lo + hi) / 2;
    if (hourTangent(mid).distance <= distance) lo = mid;
    else hi = mid;
  }
  const angle = hourTangent(lo).angle;
  return initial > 0
    ? Math.min(initial, opening + angle)
    : Math.max(initial, opening - angle);
}
// Until the edge reaches this heart the hand stays at the stopped reading.
// After contact solve for the first permissible angle towards the zero seat.
function resetAngle(
  axis: Point,
  initial: number,
  opening: number,
  pivot: Point = pivots.hammer
) {
  if (opening <= 1e-9) return 0;
  const front = pivot === pivots.hourHammer;
  const distance = front ? faceDistance(axis, opening, pivot) : 0;
  if (front && distance >= hourArcDistance)
    return hourArc(initial, opening, distance);
  if (!front) {
    const angle = rearArc(axis, initial, opening);
    if (angle !== null) return angle;
  }
  const gap = (angle: number) =>
    front
      ? distance - heartReach(angle - opening)
      : rearContact(axis, angle, opening).gap;
  if (gap(initial) >= 0) return initial;
  let lo = 0,
    hi = initial;
  for (let i = 0; i < 26; i++) {
    const mid = (hi + lo) / 2;
    if (gap(mid) < 0) hi = mid;
    else lo = mid;
  }
  return lo;
}
function ease(t: number, from: number, to: number) {
  const d = Math.max(0, Math.min(1, (t - from) / (to - from)));
  return d * d * (3 - 2 * d);
}
// Positions along the lower pusher stroke, shared by live Reset and replay.
const brakeClear = 1 / 6;
const rearSeated = 0.61;
export function rearResetting(clock: Clock) {
  return 1 - clock.hammer < rearSeated;
}
function hammerDrop(progress: number) {
  return ease(progress, 0.12, rearSeated);
}
// The stem first trips the spring-loaded rear hammer. Further depression
// pushes the dial-side hammer against a third heart. The stroke fractions
// and hidden pivot are illustrative. Both faces use the same support solver.
export const hourSwing = 0.33;
// The loose head looks steeper than the old 30-degree edge. Keep the
// working normal far enough off the pivot line that the lock withdraws
// before even the maximum heart radius reaches the flat.
export const hourSeatAngle = (-49 * tau) / 360;
export const hourFlat = { start: -1.47, end: 1.45 };
// At first possible contact the flat is still tilted. Keep the same
// side of its high point for both the recorder and its meshed pinion.
const hoursLimit = turnLimit(pivots.hourRecorder);
function hourResetTurns(elapsed: number) {
  return Math.ceil(elapsed / 43200 - hoursLimit / tau);
}
// The hammer carries the pin. It first crosses free space, then slides
// on the inclined end of the lock. Solve the position of that face
// directly from the pin center. See SERVICE-REVIEW for the two views.
const lockPin: Point = [
  -2.75 - pivots.hourHammer[0],
  -4.08 - pivots.hourHammer[1],
];
function pinFromLock(angle: number): Point {
  const [x, y] = lockPin;
  return [
    pivots.hourHammer[0] -
      pivots.hourLock[0] +
      x * Math.cos(angle) -
      y * Math.sin(angle),
    pivots.hourHammer[1] -
      pivots.hourLock[1] +
      x * Math.sin(angle) +
      y * Math.cos(angle),
  ];
}
// Refit the inclined lock face to the new hammer arm. Preserve the
// free stroke and limit the lift at the end of the stroke.
const ramp = 0.221;
const atContact = pinFromLock(0.24);
const offset = atContact[0] * Math.cos(ramp) + atContact[1] * Math.sin(ramp);
const pinRadius = 0.168;
export const lockLink = {
  pin: lockPin,
  radius: pinRadius,
  ramp,
  face: offset + pinRadius + 0.006,
};
// Coordinates are in the moving lock frame. The drawing and the GLB
// share the pivot, the contour, the relief and the working shoe.
export const shoeRadius =
  recorder.pinion * (1 + addendum / recorder.leaves) + 0.012;
// Relief at the end of the brake shoe clears the hammer corner during
// both halves of the stroke. Use the same arc for the inset and the GLB.
export const shoeArc = { start: 1.05, end: 1.195, width: 0.39 };
// DTK 0, 2 and 3. Scale the photographed heads to the new eye-to-head
// span. The inferred flat normal preserves peak lock lift as the rocker
// turns through its revised angle.
export const switchFace = 1.421241015;
export const switchPivotRadius = 1.047;
export const switchRadius = 0.762;
const reach = switchRadius + 0.005;
const switchEnd: Point = [2.83, 1.8];
export const switchPin: Point = [
  switchEnd[0] - reach * Math.cos(switchFace),
  switchEnd[1] - reach * Math.sin(switchFace),
];
export const switchLand = (u: number, v: number): Point => [
  switchPin[0] + u * Math.cos(switchFace) - v * Math.sin(switchFace),
  switchPin[1] + u * Math.sin(switchFace) + v * Math.cos(switchFace),
];
// The separate lock has a port over a stationary post and a raised tail
// pin. The spring hook is visible loose. Its loaded flank is inferred.
export const lockHeel: readonly Point[] = [
  [-0.53, -1.91],
  [-0.47, 1.68],
  [0.09, 2.12],
  [0.47, 1.76],
  [0.52, -1.61],
  [-0.08, -2.29],
];
export const lockStuds: readonly Point[] = [
  [0.06, 1.78],
  [-0.12, -1.95],
];
export const lockPort: Point = [0.62, -1.46];
export const returnPin: Point = [-0.32, -2.87];
export const returnPinRadius = 0.275,
  hookRadius = 0.085;
export const lockHook: Point = [
  pivots.hourLock[0] +
    returnPin[0] -
    pivots.lockSpring[0] -
    returnPinRadius -
    hookRadius -
    0.005,
  pivots.hourLock[1] + returnPin[1] - pivots.lockSpring[1],
];
export type LockPath = readonly (readonly number[])[];
const [toeX, toeY] = lockHook;
// Barrel underside, 3:48. The inward screw bosses stop short of the
// flange. Only the two opposing tongues cross the turned contact track.
// Trace each closed contour once for the teaching diagram and GLB.
function opposed(half: LockPath): LockPath {
  return [...half, ...half.slice(1).map((segment) => segment.map((x) => -x))];
}
export const frictionLeaf = opposed([
  [0, 2.95],
  [1.09, 2.95, 2.05, 2.75, 2.66, 2.39],
  [3.14, 2.11, 3.27, 1.79, 3.27, 1.21],
  [3.27, -1.21],
  [3.27, -1.79, 3.14, -2.11, 2.66, -2.39],
  [2.05, -2.75, 1.09, -2.95, 0, -2.95],
]);
const tipRadius = recorderMarks.tip;
// Trace the open window in the opposite sense so that the short
// polished return walls face into the openings in the exported mesh.
export const frictionWindow = opposed([
  [0, -1.49],
  [0.46, -1.49, 0.53, -2.11, 1.7, -2.11],
  [2.42, -2.11, 2.91, -1.91, 2.91, -1.23],
  [2.91, -0.46, 2.28, -0.335, 1.224, -0.212],
  [tipRadius, -0.194, tipRadius, -0.08],
  [tipRadius, 0.08],
  [tipRadius, 0.194, 1.224, 0.212],
  [2.28, 0.335, 2.91, 0.46, 2.91, 1.23],
  [2.91, 1.91, 2.42, 2.11, 1.7, 2.11],
  [0.53, 2.11, 0.46, 1.49, 0, 1.49],
]);
export const returnLeaf: LockPath = [
  [-0.52, 0.04],
  [-0.19, -4.66, -3.79, -9.09, toeX + 0.93, toeY - 0.39],
  [toeX + 0.37, toeY - 0.57, toeX + 0.06, toeY - 0.49, toeX + 0.06, toeY],
  [toeX - 0.063, toeY],
  [
    toeX - 0.073,
    toeY - 0.55,
    toeX + 0.28,
    toeY - 0.74,
    toeX + 0.99,
    toeY - 0.55,
  ],
  [-3.42, -9.12, 0.75, -4.66, 0.53, 0.03],
];
// Match the paired cubic edges used to cut the spring in internals.mjs.
// The heel and first chord overlap one another. Clamp the blade through
// the first complete station after that lap. Keep the formed hook rigid.
export const lockLeafSteps = 8;
function leafEdge(start: number, i: number): Point {
  const p = returnLeaf[start - 1].slice(-2);
  const q = returnLeaf[start];
  const t = i / lockLeafSteps,
    u = 1 - t;
  function coord(j: number) {
    return (
      u ** 3 * p[j] +
      3 * u * u * t * q[j] +
      3 * u * t * t * q[j + 2] +
      t ** 3 * q[j + 4]
    );
  }
  return [coord(0), coord(1)];
}
const lockRows = Array.from({ length: lockLeafSteps + 1 }, (_, i) => [
  leafEdge(1, i),
  leafEdge(5, lockLeafSteps - i),
]);

function lockBeam() {
  const points = lockRows
    .slice(2)
    .map(([[x, y], [u, v]]) => ({ x: (x + u) / 2, y: (y + v) / 2 }));
  const lengths = [0];
  for (const [i, p] of points.entries()) {
    if (i)
      lengths.push(
        lengths[i - 1] +
          Math.hypot(p.x - points[i - 1].x, p.y - points[i - 1].y)
      );
  }
  const s = lengths.map((length) => length / lengths.at(-1)!);
  // Interpolate the share of tip rotation with a cubic in arc length.
  // Its endpoint values are 0 and 1. Integrate the tangent change on
  // each chord. Two remaining coefficients make the final displacement
  // equal the hook's exact motion about the mounting axis in X and Y.
  function integrate(share: (u: number) => number) {
    let dx = 0,
      dy = 0;
    return points.map(({ x, y }, i) => {
      if (i) {
        const a = s[i - 1],
          b = s[i];
        const mean = (share(a) + 4 * share((a + b) / 2) + share(b)) / 6;
        dx += mean * (x - points[i - 1].x);
        dy += mean * (y - points[i - 1].y);
      }
      return { dx, dy };
    });
  }
  const line = integrate((u) => u).at(-1)!;
  const a = integrate((u) => u * (1 - u)).at(-1)!;
  const b = integrate((u) => u * u * (1 - u)).at(-1)!;
  const tip = points.at(-1)!;
  const x = tip.x - line.dx,
    y = tip.y - line.dy;
  const det = a.dx * b.dy - a.dy * b.dx;
  if (!det) throw Error("The hour spring needs a curved centreline");
  const p = (x * b.dy - y * b.dx) / det,
    q = (a.dx * y - a.dy * x) / det;
  const share = (u: number) => u + u * (1 - u) * (p + q * u);
  const offsets = integrate(share);
  return points.map((point, i) => ({
    ...point,
    ...offsets[i],
    share: share(s[i]),
  }));
}
const lockStations = lockBeam();
export function flexLockSpring(
  rest: Float32Array,
  angle: number,
  xyz: Float32Array
) {
  const c = Math.cos(angle),
    s = Math.sin(angle);
  // Let d = (dx, dy) be the integrated chord shares. A centre p
  // travels to p + (R - I)d in the fixed frame. Undo the group turn
  // to get d + inverse(R)(p - d). Cross sections keep their widths.
  const frames = lockStations.map(({ x, y, dx, dy, share }) => ({
    x,
    y,
    u: dx + (x - dx) * c + (y - dy) * s,
    v: dy - (x - dx) * s + (y - dy) * c,
    cos: Math.cos((share - 1) * angle),
    sin: Math.sin((share - 1) * angle),
  }));
  for (let i = 0; i < rest.length; i += 3) {
    const x = rest[i],
      y = rest[i + 1];
    let station = frames[0],
      best = Infinity;
    for (const row of frames) {
      const d = (x - row.x) ** 2 + (y - row.y) ** 2;
      if (d < best) {
        best = d;
        station = row;
      }
    }
    const { u, v, cos, sin } = station;
    xyz[i] = u + cos * (x - station.x) - sin * (y - station.y);
    xyz[i + 1] = v + sin * (x - station.x) + cos * (y - station.y);
    xyz[i + 2] = rest[i + 2];
  }
}
// The dial-side diagram uses the same sections. The three curved and
// straight segments of the formed hook stay in the moving local frame.
export function lockLeafPath(angle: number): LockPath {
  const rest = Float32Array.from(
    lockRows.flatMap((pair) => pair.flatMap(([x, y]) => [x, y, 0]))
  );
  const xyz = rest.slice();
  flexLockSpring(rest, angle, xyz);
  const side = (offset: number) =>
    lockRows.map((_, i) => [xyz[i * 6 + offset], xyz[i * 6 + offset + 1]]);
  return [...side(0), ...returnLeaf.slice(2, 5), ...side(3).reverse().slice(1)];
}
// Follow the moving pin on both switch lift and hammer lift.
function lockReturn(angle: number) {
  const [u, v] = returnPin;
  const x =
    pivots.hourLock[0] -
    pivots.lockSpring[0] +
    u * Math.cos(angle) -
    v * Math.sin(angle);
  const y =
    pivots.hourLock[1] -
    pivots.lockSpring[1] +
    u * Math.sin(angle) +
    v * Math.cos(angle);
  const r = Math.hypot(x, y),
    l = Math.hypot(...lockHook);
  const d = returnPinRadius + hookRadius + 0.005;
  return (
    Math.atan2(y, x) -
    Math.acos((r * r + l * l - d * d) / (2 * r * l)) -
    Math.atan2(lockHook[1], lockHook[0])
  );
}
export const lockProfile: LockPath = [
  [-0.71, -2.88],
  [-0.68, -3.23, -0.37, -3.29, -0.03, -3.11],
  [1.41, -2.22, 2.69, -0.39, ...switchLand(-0.47, -0.47)],
  switchLand(0, -0.47),
  switchLand(0, 0.69),
  [1.38, 0.53, 1.31, 0.43],
  [0.97, 0.5, 0.51, 0.64, -0.25, 1.41],
  [-2.26, 4.72],
  [-3.02, 5.94, -4.18, 6.1, -5.37, 5.75],
  [-7.25, 5.41],
  [-7.05, 4.73],
  [-4.01, pivots.hourRecorder[1] - pivots.hourLock[1] + shoeRadius + 0.1],
  [-3.56, 4.18, -3.22, 4.44, -2.43, 3.16],
  [-0.83, -0.23],
  [-0.58, -0.84, -0.75, -2.48, -0.71, -2.88],
];
export const lockRamp: readonly Point[] = [
  // The pin runs from 6.22 to 7.93 along this face. Relieve the
  // unused heel so it clears the bridge during axial withdrawal.
  [lockLink.face, 5.89],
  [lockLink.face, 8.04],
  [lockLink.face + 0.4, 7.84],
  [lockLink.face + 0.69, 5.53],
  [lockLink.face + 0.94, 5.12],
];
export function lockAngle(opening: number) {
  const [x, y] = pinFromLock(opening);
  return Math.min(
    0,
    Math.atan2(y, x) - ramp - Math.acos(offset / Math.hypot(x, y))
  );
}
// The 3861 dial plate shows a short rocker with a slotted head on the
// output end. The solid nose bears on one side of the rear stud. Its working face is estimated.
export const switchHead: Point = [
  pivots.hourLock[0] + switchEnd[0] - pivots.hourSwitch[0],
  pivots.hourLock[1] + switchEnd[1] - pivots.hourSwitch[1],
];
export function switchInput(angle: number): Point {
  const [x, y] = pivots.hourYoke;
  const dx = pivots.hourStud[0] - x,
    dy = pivots.hourStud[1] - y;
  return [
    x + dx * Math.cos(angle) - dy * Math.sin(angle) - pivots.hourSwitch[0],
    y + dx * Math.sin(angle) + dy * Math.cos(angle) - pivots.hourSwitch[1],
  ];
}
// The pin drives the tapered side of the nose. Set the bearing edge
// once at rest. Solve the signed tangent as the yoke advances.
export const yokeStudRadius = 0.418;
export const switchRest = switchInput(followerAngle(0));
export const inputAngle = 1.33;
const pinOffset =
  switchRest[1] * Math.cos(inputAngle) - switchRest[0] * Math.sin(inputAngle);
export const switchEdge = pinOffset + yokeStudRadius + 0.005;
function tangentAngle([x, y]: Point) {
  return Math.atan2(y, x) - Math.asin(pinOffset / Math.hypot(x, y));
}
const initialTangent = tangentAngle(switchRest);
function hourSwitchAngle(yoke: number) {
  return tangentAngle(switchInput(yoke)) - initialTangent;
}
// Rotate the output head about the switch screw. Solve tangency with
// the tilted flat on the lock. The reset pin can open it farther.
function switchLift(angle: number) {
  if (angle === 0) return 0;
  const [u, v] = switchHead;
  const x =
    pivots.hourSwitch[0] -
    pivots.hourLock[0] +
    u * Math.cos(angle) -
    v * Math.sin(angle);
  const y =
    pivots.hourSwitch[1] -
    pivots.hourLock[1] +
    u * Math.sin(angle) +
    v * Math.cos(angle);
  const height =
    switchPin[0] * Math.cos(switchFace) +
    switchPin[1] * Math.sin(switchFace) +
    reach;
  return Math.min(
    0,
    Math.atan2(y, x) -
      switchFace +
      Math.acos(Math.min(1, height / Math.hypot(x, y)))
  );
}
// The loose pawl and four mounted views locate the pin axis at its base.
// A cap seen at an angle is displaced from this point. Its working radius
// and the running clearance below remain estimates.
export const pawlPost: Point = [0.91, -0.63];
// The two outline fits give apparent rim radii of 0.207 and 0.246.
// One intermediate radius improves the installed outline in all three
// views. The contact underneath the cap is still hidden.
export const pawlPostRadius = 0.226;
// DTK 13. The bearing edge is a chord, offset from the centre of the
// yoke screw. Distances along it are measured from the normal foot.
export const yokeFace = { angle: 0.482, offset: 1.218, near: 0.35, far: 2.51 };
export function yokeEdge(distance: number): Point {
  const { angle, offset } = yokeFace;
  const c = Math.cos(angle),
    s = Math.sin(angle);
  return [distance * c - offset * s, distance * s + offset * c];
}
function operatingYokeAngle(x: number, y: number, angle: number) {
  const c = Math.cos(angle),
    s = Math.sin(angle);
  const u = x + pawlPost[0] * c - pawlPost[1] * s - pivots.resetTrip[0];
  const v = y + pawlPost[0] * s + pawlPost[1] * c - pivots.resetTrip[1];
  return (
    Math.atan2(v, u) -
    Math.asin((yokeFace.offset + pawlPostRadius + 0.006) / Math.hypot(u, v)) -
    yokeFace.angle
  );
}
// DTK 12 and 13 show the notch after the yoke is lifted. Its bearing
// radius and the height of the stud under the installed yoke are estimates.
export const tripAnchor: Point = [-6.9, -9.38];
export const tripPost: Point = [-1.4, 0.53];
export const returnStudRadius = 0.31;
export const notchRadius = returnStudRadius + 0.01;
export const freeNotch: Point = [-7.31, -7.77];

export function yokePin(angle: number): Point {
  const [x, y] = tripPost;
  return [
    pivots.resetTrip[0] + x * Math.cos(angle) - y * Math.sin(angle),
    pivots.resetTrip[1] + x * Math.sin(angle) + y * Math.cos(angle),
  ];
}

// The stud extends down to 2.503 and the leaf ends at 2.695. Hold
// the loaded shape until the stud is axially clear. The next 0.1 mm
// blends into the unloaded service position for exploded inspection.
export function notchPosition(angle: number, lift: number): Point {
  const [x, y] = yokePin(angle);
  const t = ease(lift, 0.2, 0.3);
  return [x + t * (freeNotch[0] - x), y + t * (freeNotch[1] - y)];
}

// Centreline with the yoke off, in the plane of the bridge. The eye and
// notch stay rigid. A pair of bending modes comes from integrating the
// moment arms of two unit tip loads along the free strip. The resulting
// angles are kinematic estimates. No spring constant is known.
const returnRoot: Point = [-8.1, -9.34];
const returnSpan = (() => {
  const points: Point[] = [returnRoot];
  const curve = (b: Point, c: Point, d: Point) => {
    const a = points[points.length - 1];
    for (let j = 1; j <= 14; j++) {
      const t = j / 14,
        u = 1 - t;
      const axis = (i: number) =>
        u ** 3 * a[i] +
        3 * t * u * u * b[i] +
        3 * t * t * u * c[i] +
        t ** 3 * d[i];
      points.push([axis(0), axis(1)]);
    }
  };
  curve([-8.65, -8.96], [-9.35, -8.26], [-9.85, -7.83]);
  curve([-10.35, -7.4], [-10.57, -6.8], [-10.21, -6.27]);
  curve([-9.85, -5.74], [-9.1, -5.37], [-8.39, -5.64]);
  curve([-8.06, -5.77], [-7.56, -6.1], [-7.23, -6.48]);
  let a = 0,
    b = 0;
  return points.map(([x, y], i) => {
    const [nx, ny] = points[i + 1] ?? freeNotch;
    const dx = nx - x,
      dy = ny - y;
    const section = { dx, dy, a, b };
    const ds = Math.hypot(dx, dy);
    a += (y - freeNotch[1]) * ds;
    b += (freeNotch[0] - x) * ds;
    return section;
  });
})();

// Fit the two bending amplitudes to the moving pin. Rotating each
// segment keeps its length fixed even during the largest stroke.
export function returnShape(pin: Point) {
  let u = 0,
    v = 0;
  for (let pass = 0; pass < 8; pass++) {
    let [x, y] = returnRoot;
    let xu = 0,
      xv = 0,
      yu = 0,
      yv = 0;
    const path = returnSpan.map(({ dx, dy, a, b }) => {
      const angle = a * u + b * v;
      const point = { x, y, angle };
      const s = Math.sin(angle),
        c = Math.cos(angle);
      const rx = dx * c - dy * s,
        ry = dx * s + dy * c;
      x += rx;
      y += ry;
      xu -= a * ry;
      xv -= b * ry;
      yu += a * rx;
      yv += b * rx;
      return point;
    });
    const ex = pin[0] - x,
      ey = pin[1] - y;
    if (Math.hypot(ex, ey) < 1e-10) return path;
    const det = xu * yv - xv * yu;
    u += (ex * yv - ey * xv) / det;
    v += (ey * xu - ex * yu) / det;
  }
  throw Error("Return spring cannot reach the operating yoke");
}

// The GLB stores the fitted zero-stroke shape. Bind each vertex to the
// nearest section once, including the fixed foot and the rigid hook.
export function mountReturnLeaf(rest: Float32Array) {
  const ref = returnShape(yokePin(0));
  const sections = new Uint8Array(rest.length / 3);
  for (let i = 0; i < rest.length; i += 3) {
    let best = Infinity;
    const x = rest[i] + tripAnchor[0],
      y = rest[i + 1] + tripAnchor[1];
    ref.forEach((p, j) => {
      const d = (x - p.x) ** 2 + (y - p.y) ** 2;
      if (d < best) {
        best = d;
        sections[i / 3] = j;
      }
    });
  }
  return (pin: Point, out: Float32Array) => {
    const frames = returnShape(pin).map(({ x, y, angle }, j) => {
      const p = ref[j],
        c = Math.cos(angle - p.angle),
        s = Math.sin(angle - p.angle);
      const dx = p.x - tripAnchor[0],
        dy = p.y - tripAnchor[1];
      return {
        c,
        s,
        x: x - tripAnchor[0] - dx * c + dy * s,
        y: y - tripAnchor[1] - dx * s - dy * c,
      };
    });
    for (let i = 0; i < rest.length; i += 3) {
      const { x, y, c, s } = frames[sections[i / 3]];
      out[i] = x + c * rest[i] - s * rest[i + 1];
      out[i + 1] = y + s * rest[i] + c * rest[i + 1];
      out[i + 2] = rest[i + 2];
    }
  };
}
// Each leaf bears against a separate round surface. Use the same face
// for the contact solution and the mesh. The deflection is kinematic.
function leafAngle(x: number, y: number, gap: number) {
  return Math.atan2(y, x) - Math.asin(gap / Math.hypot(x, y));
}
const heelClearance = jumper.halfWidth + jumper.heelRadius + followerClearance;
function minuteHeel(a: number): Point {
  const [x, y] = jumper.heel;
  return [
    jumper.axis[0] + x * Math.cos(a) - y * Math.sin(a) - jumper.root[0],
    jumper.axis[1] + x * Math.sin(a) + y * Math.cos(a) - jumper.root[1],
  ];
}
// Retain the seated registration inside the split clamp. The straight
// reference is the assembled spring, not a measurement of its free shape.
const leafSeat = leafAngle(...minuteHeel(jumperAngle(0)), heelClearance);
const leafCos = Math.cos(leafSeat),
  leafSin = Math.sin(leafSeat);
export function flexMinuteLeaf(
  rest: Float32Array,
  rocker: number,
  xyz: Float32Array
) {
  const [x, y] = minuteHeel(rocker);
  const u = x * leafCos + y * leafSin - jumper.clampEnd;
  const v = y * leafCos - x * leafSin;
  // Small-deflection cantilever under a point load. The tangent at
  // the load has slope 3d/(2L). Locate the contact along the heel's
  // normal, allowing its station to slide as the rocker turns.
  let span = u,
    rise = v - heelClearance;
  for (let i = 0; i < 3; i++) {
    const slope = (1.5 * rise) / span;
    const normal = heelClearance / Math.hypot(1, slope);
    span = u + normal * slope;
    rise = v - normal;
  }
  for (let i = 0; i < rest.length; i += 3) {
    const x = rest[i],
      y = rest[i + 1];
    const t = Math.max(0, (x - jumper.clampEnd) / span);
    // Beyond the heel the unloaded overhang follows the end tangent.
    const w = rise * (t < 1 ? (t * t * (3 - t)) / 2 : 1 + 1.5 * (t - 1));
    const slope = ((1.5 * rise) / span) * (t < 1 ? t * (2 - t) : 1);
    const offset = y / Math.hypot(1, slope);
    xyz[i] = x - offset * slope;
    xyz[i + 1] = w + offset;
    xyz[i + 2] = rest[i + 2];
  }
}
// The slot direction comes from the two ends of the opening in DTK 23.
// The running clearance, stroke, hook and shoe remain estimates. The pin
// moves independently of the operating yoke. A shallow press must
// already withdraw it before either heart starts to turn.
export const latch = {
  bolt: [-9.5, -4.19] satisfies Point,
  axis: 0.471,
  // The narrow pilots meet the hammer and input. The slot and
  // return wire bear on the wider guide land between them.
  radius: 0.094,
  guideRadius: 0.152,
  hookRadius: 0.023,
  seat: 0.026,
  ramp: [-0.31, -0.56] satisfies Point,
  gap: 0.005,
  // Tangent where the moving leg leaves the return, not the arc center.
  bend: [-6.18, -3.29] satisfies Point,
  legLength: 3.68,
  join: [0.013, 0.006] satisfies Point,
  arcStart: -1.305,
  flexSegments: 24,
  floor: 1.535,
  thickness: 0.061,
  wire: 0.043,
  // Estimated end slope. It gives the hook room to clear on a shallow
  // press and leaves the pin inside the slot on a full press.
  shoeTilt: tau / 360,
  shoe: [-1.45, 0.12] satisfies Point,
  slotLength: 0.786,
};
const catchReach = latch.radius + latch.hookRadius + latch.gap;
const slotCos = Math.cos(latch.axis),
  slotSin = Math.sin(latch.axis);
export const hook: Point = [
  latch.bolt[0] - catchReach * slotCos - latch.seat * slotSin,
  latch.bolt[1] - catchReach * slotSin + latch.seat * slotCos,
];
// Cross section shared by the cutaway and the contact end in the GLB.
export const resetFace: Point[] = (() => {
  const [left, right] = latch.shoe;
  const y = -latch.radius - latch.gap;
  const c = Math.cos(latch.shoeTilt),
    s = Math.sin(latch.shoeTilt);
  return [
    [left, y],
    [right, y],
    [right - 0.03, y - 0.23],
    [right - 0.23, y - 0.3],
    [left + 0.18, y - 0.25],
  ].map(
    ([u, v]): Point => [
      latch.bolt[0] + u * c + v * s,
      latch.bolt[1] - u * s + v * c,
    ]
  );
})();
// The lower stem moves the bolt before the hour hammer is reached.
// In the cutaway a flat on the stem illustrates the concealed contact.
// Project its displacement onto the guide. There is no second rocker
// or loop on the upper operating yoke screw.
function shoeTravel(stroke: number) {
  return (
    (buttonTravel * stroke * Math.sin(pusherSlope + latch.shoeTilt)) /
    Math.cos(latch.axis + latch.shoeTilt)
  );
}
// Find the highest point at which the approaching ramp can touch
// the pin. Work in slot coordinates with the pin constrained to X=0.
function rampTravel(hammer: number) {
  const [x, y] = latch.bolt;
  const a = hook[0] - pivots.hammer[0],
    b = hook[1] - pivots.hammer[1];
  const X = pivots.hammer[0] + a * Math.cos(hammer) - b * Math.sin(hammer) - x;
  const Y = pivots.hammer[1] + a * Math.sin(hammer) + b * Math.cos(hammer) - y;
  const hx = X * slotCos + Y * slotSin,
    hy = Y * slotCos - X * slotSin;
  const [u, v] = latch.ramp;
  const dx = u * Math.cos(hammer) - v * Math.sin(hammer);
  const dy = u * Math.sin(hammer) + v * Math.cos(hammer);
  // Before the far end of the ramp reaches the pin, the extension
  // of its tangent is outside the actual metal.
  if (hx + dx >= catchReach) return 0;
  const tangent = (-dy * catchReach) / Math.hypot(dx, dy);
  const t = Math.min(1, Math.max(0, (tangent - hx) / dx));
  // A rigid follower would have infinite speed at the end of the
  // round nose. Continue above that contact envelope with a tangent
  // quadratic over the last part of the return. Its width estimates
  // the lag of the wire. The pin clears the hook before settling.
  const d = catchReach ** 2 - (hx + t * dx) ** 2;
  const blend = 0.042;
  const arc =
    d >= blend ** 2
      ? Math.sqrt(d)
      : blend * (Math.max(0, 3 + d / blend ** 2) / 4) ** 2;
  return Math.max(0, hy + t * dy + arc);
}
export function boltPosition(hammer: number, lower: number, entry = 0): Point {
  // The flat on the far side of the ramp lies parallel to the
  // slot. Once seated, returning the cam cannot cam the bolt out.
  // Only the first lift brings the ramp past the nose. The extra lift
  // allows the wire to return the pin before the cam comes back.
  const slide = Math.max(0, shoeTravel(lower), entry * rampTravel(hammer));
  return [latch.bolt[0] - slide * slotSin, latch.bolt[1] + slide * slotCos];
}
export function wireAngle([x, y]: Point) {
  // The moving leg runs from the bend to the underside of the shoulder.
  const dx = x - latch.bend[0],
    dy = y - latch.bend[1];
  return leafAngle(dx, dy, latch.guideRadius + latch.wire + latch.gap);
}

// In moving-leg coordinates, join the fixed arc to the straight pin
// contact with a cubic. Preserve the tangent at both ends and pay out
// any length change at the free tip. The flex span is an estimate.
export function catchRibbon(
  angle: number,
  vertices = new Float32Array(12 * (latch.flexSegments + 2))
) {
  const { join, arcStart, wire, floor, thickness, flexSegments, legLength } =
    latch;
  const c = Math.cos(angle),
    s = Math.sin(angle);
  const x0 = c * join[0] + s * join[1];
  const y0 = c * join[1] - s * join[0];
  const span = 1.5 - x0;
  const slope = Math.tan(arcStart - Math.PI / 2 - angle);
  let remaining = legLength + Math.hypot(...join);
  let lastX = x0,
    lastY = y0;
  for (let i = 0; i <= flexSegments + 1; i++) {
    const t = Math.min(1, i / flexSegments);
    const x = i > flexSegments ? lastX + remaining : x0 + span * t;
    const y = (1 - t) ** 2 * (y0 * (1 + 2 * t) + span * slope * t);
    const dy = (1 - t) * (slope * (1 - 3 * t) - (6 * t * y0) / span);
    const half = wire / Math.hypot(1, dy);
    remaining -= Math.hypot(x - lastX, y - lastY);
    lastX = x;
    lastY = y;
    for (let j = 0; j < 4; j++) {
      const k = i * 12 + j * 3,
        side = j === 1 || j === 2 ? -half : half;
      vertices[k] = x - side * dy;
      vertices[k + 1] = y + side;
      vertices[k + 2] = j < 2 ? floor : floor + thickness;
    }
  }
  return vertices;
}

export const hourLink = {
  pin: 15.46,
  pinRadius: 0.163,
  heelRadius: 0.27,
  foldCenter: -0.39,
  foldWidth: 1.64,
  gap: 0.006,
  length: 1.95, // estimated pivot to heel centre in the dial plane
};
// The export uses the outer pin seat as its local origin. The rendered
// slide rests against the open heel and is displaced even at zero stroke.
function slideAt(distance: number): Point {
  const radius = hourLink.pin - hourLink.pinRadius - hourLink.gap - distance;
  const [x, y] = pusherDirection(-1);
  return [x * radius, y * radius];
}
export const hourSlideOrigin = slideAt(0);
const heelProjection = (angle: number) =>
  hourLink.length * Math.sin(angle - pusherSlope);
const heelTravel = heelProjection(hourSwing) - heelProjection(0);
const freeTravel = buttonTravel - heelTravel;
export const takeUp = freeTravel / buttonTravel;
// Minimum driven travel. The rod can press the fold inward. As the
// hammer opens, its heel returns the slide only until the hammer stops.
// A loose slide could move farther. Its position under the bridge is
// unresolved and the last part of the hammer lift is prescribed.
export function slideContact(stroke: number) {
  const push = buttonTravel * Math.max(0, Math.min(1, stroke));
  const travel = Math.max(0, push - freeTravel);
  const angle =
    travel === 0
      ? hourSwing
      : Math.max(
          0,
          pusherSlope +
            Math.asin((heelProjection(hourSwing) - travel) / hourLink.length)
        );
  return {
    angle,
    travel,
    rodGap: hourLink.gap + Math.max(0, freeTravel - push),
  };
}
export function hourSlidePosition(stroke: number): Point {
  return slideAt(freeTravel + slideContact(stroke).travel);
}
export function hourHammerAngle(stroke: number) {
  return slideContact(stroke).angle;
}
export function resetStroke(progress: number) {
  return (
    takeUp * ease(progress, 0, 0.18) +
    (1 - takeUp) * ease(progress, rearSeated, 0.8) -
    ease(progress, 0.84, 1)
  );
}
// The finite rear hammer edge decides which way the minute heart returns.
// Use the same branch before contact and when counting the turns retained
// by the transfer wheel at zero.
function minuteResetTurns(index: number) {
  return Math.ceil(index / minuteIndex.teeth - minutesLimit / tau);
}
export function heartReset(
  elapsed: number,
  progress: number,
  index = minutePosition((elapsed * tau) / 60)
) {
  const drop = hammerDrop(progress),
    opening = hammerSwing * (1 - drop);
  const hourOpening = hourHammerAngle(resetStroke(progress));
  // The finite seconds face reaches the high point before half a turn.
  // Choose its branch before contact, as for the other two hearts.
  const turns = elapsed / 60;
  const seconds = (turns - Math.ceil(turns - secondsLimit / tau)) * tau;
  return {
    drop,
    opening,
    seconds:
      progress >= rearSeated ? 0 : resetAngle(pivots.center, seconds, opening),
    minutes:
      progress >= rearSeated
        ? 0
        : resetAngle(
            pivots.counter,
            (index / minuteIndex.teeth - minuteResetTurns(index)) * tau,
            opening
          ),
    hourOpening,
    hours:
      progress >= 0.8
        ? 0
        : resetAngle(
            pivots.hourRecorder,
            (elapsed / 43200 - hourResetTurns(elapsed)) * tau,
            hourOpening,
            pivots.hourHammer
          ),
  };
}
const startMinute = 10 * 60 + 8;
// Each beat unlocks half an escape tooth. Work back through every mesh
// to find the corresponding fraction of a barrel revolution.
export const releasesPerTurn = train.reduce(
  (n, gear) => n * gear.ratio,
  2 * escapeTeeth
);
const capacity =
  (calibre.reserveHours * 3600 * beatsPerSecond) / releasesPerTurn;
function windingTrain(turns: number) {
  const pinion = turns * tau;
  const wheel = (pinion * keyless.windingLeaves) / keyless.windingPair.teeth;
  const ratchet = -wheel * keyless.windingPair.ratio;
  return { pinion, wheel, ratchet };
}
const turnsPerWind = keyless.windingLeaves / keyless.windingPair.leaves;
export const minutesPerWind =
  (turnsPerWind * releasesPerTurn) / (60 * beatsPerSecond);
export const fullWind = capacity / turnsPerWind;
function woundTurns(clock: Clock) {
  return clock.preload + clock.turns * turnsPerWind;
}
function steps(clock: Clock) {
  return Math.floor(clock.releases + 1e-8);
}
// Give the escape wheel a short travel interval near each neutral
// crossing. The window and lever motion are illustrative. Count full
// beats for the readout and use the same in-flight fraction on each mesh.
export const impulseWindow = 0.04;
export const rollerPin = 0.93;
// The lever rests between two pins on the plate. Five 3861 plate
// photographs constrain their centres. The swing and running gap
// are reconstruction values shared by the animation and the export.
export const bank = 0.13;
// In DTK 25 and 27 the driven pinion is visible over the two gold
// levels. Heights are model clearances, measured towards the caseback.
// DTK 27. The detached intermediate wheel puts its upper tip about
// 0.86 rim radii above the web. Retain the measured wheel order and
// the model's bearing positions. The levels are estimates in model units.
export const escapeLevels = {
  long: -0.449,
  short: -0.348,
  pinion: -0.249,
  // DTK 27, fitted to the offset between star and pinion centers.
  pinionFace: 0.221,
};
// One height per mesh, from the barrel to the two stars. DTK 25 and
// 27 show the intermediate pinion on the caseback side of its web.
export const trainLevels = {
  barrel: -0.14,
  center: 1.888,
  third: 0.786,
  fourth: -0.096,
  intermediate: escapeLevels.pinion,
};
// The pinions project past the adjacent wheel. Keep a single toothed
// solid for each mesh, including the span visible between the two rims.
export const trainPinions: Readonly<
  Record<
    "center" | "third" | "fourth" | "intermediate",
    readonly [number, number]
  >
> = {
  center: [trainLevels.barrel, 1.67],
  third: [1.03, trainLevels.center + 0.16],
  // DTK 33. The same flutes continue to the neck of the upper
  // pivot. The third wheel can slide up them in its working phase.
  fourth: [trainLevels.fourth + 0.226, 1.595],
  intermediate: [trainLevels.fourth, trainLevels.intermediate + 0.689],
};
// DTK 33. The third wheel has a short upper pivot and a longer lower
// end. Its pierced jewel and blind socket move with the lower pivot.
export const thirdSeatDrop = 0.675;
const staffSpan = Math.hypot(
  pivots.fork[0] - pivots.balance[0],
  pivots.fork[1] - pivots.balance[1]
);
export function balanceAngle(releases: number) {
  return 4.35 * Math.sin(Math.PI * (releases + impulseWindow / 2));
}
// Set both banks at the same half-pitch wheel phase. Intersect the
// leading tooth corner with each exported facet (evidence/draw.py).
// Keep a small numerical margin inside the float32 surface tolerance.
// These are fits to the mesh, not dimensions measured on a watch.
const lockBank = 0.12997278;
const seatPhase = 0.00032486;
const beatAngle = tau / (2 * escapeTeeth);
function pinBearing(angle: number) {
  return Math.atan2(
    -rollerPin * Math.sin(angle),
    staffSpan - rollerPin * Math.cos(angle)
  );
}
// Use the clearance in the slot to reach each bank at the edge of
// the impulse window. Once clear of the horns the pin turns freely.
const leverGain = -lockBank / pinBearing(balanceAngle(0));
function leverAngle(angle: number) {
  if (Math.abs(angle) > Math.PI / 2) return -Math.sign(angle) * lockBank;
  const bearing = pinBearing(angle) * leverGain;
  return Math.max(-lockBank, Math.min(lockBank, bearing));
}
function escapeTravel(direct: boolean, progress: number) {
  const nominal = ease(progress, 0, 1);
  if (progress <= 0 || progress >= 1 || (progress > 0.08 && progress < 0.92))
    return nominal;
  // During draw the tooth follows a flat on the departing jewel.
  // On arrival it must clear the opposite corner before it can seat.
  const leaving = progress < 0.5;
  const entry = direct === leaving;
  const edge = entry ? 0.00266 : 0.00228;
  const angle = balanceAngle((progress - 1) * impulseWindow);
  const d = lockBank - Math.abs(leverAngle(angle));
  const u = Math.min(d, edge);
  const recoil = entry
    ? u * (0.00781227 + 0.294355 * u)
    : u * (0.11112492 - 0.344219 * u);
  const free = ease(d, edge, 0.014);
  return (
    (leaving ? nominal * free : nominal) - ((1 - free) * recoil) / beatAngle
  );
}
export function escapementPhase(clock: Clock) {
  const n = steps(clock);
  const progress = 1 - (1 - (clock.releases - n)) / impulseWindow;
  const direct = n % 2 === 0;
  const travel = escapeTravel(direct, progress);
  const unlocking = progress > 0 && progress <= (direct ? 0.0109 : 0.0093);
  return { travel, direct, locked: progress <= 0, unlocking };
}
function shaftTravel(clock: Clock) {
  return steps(clock) + escapementPhase(clock).travel;
}
function releaseAtTravel(travel: number) {
  const whole = Math.floor(travel + 1e-8);
  const part = travel - whole;
  if (part < 1e-8) return whole;
  // The outgoing tooth backs up before the advancing branch. Seek the
  // forward crossing, including a partial engagement near either lock.
  let low = 0,
    high = 1;
  for (let i = 0; i < 44; i++) {
    const mid = (low + high) / 2;
    if (escapeTravel(whole % 2 === 0, mid) < part) low = mid;
    else high = mid;
  }
  return whole + 1 - impulseWindow * (1 - high);
}
export function inspectBeat(
  clock: Clock,
  target: "Direct" | "Lever" | "Lock" | "Unlock" | "Tight" | "Open" | "Center",
  now: number
) {
  advance(clock, now);
  if (clock.setting || !reserveSeconds(clock)) return;
  const n = steps(clock);
  const cycle = n - (n % 2);
  const nextPhase = {
    Direct: cycle + 1 - impulseWindow / 2,
    Lever: cycle + 2 - impulseWindow / 2,
    Lock: n + 0.5,
    Unlock: n + 1 - impulseWindow * 0.992,
    Tight: cycle + 1.5 - impulseWindow / 2,
    Open: cycle + 0.5 - impulseWindow / 2,
    Center: n + 1 - impulseWindow / 2,
  };
  let next = nextPhase[target];
  if (next <= clock.releases + 1e-8)
    next +=
      target === "Lock" || target === "Unlock" || target === "Center" ? 1 : 2;
  clock.paused = false;
  clock.draining = false;
  advanceBy(
    clock,
    Math.max(0, next - clock.releases) / (clock.speed * beatsPerSecond)
  );
  clock.paused = true;
}
export function indexingMinute(clock: Clock) {
  if (!transmitting(clock)) return false;
  const index = drivenIndex(clock);
  return Math.abs(index - Math.round(index)) > 1e-8;
}
// Use the same next reachable event for the button and the command. A
// manual pause can land anywhere on the tooth, including before release.
export function minuteInspection(clock: Clock) {
  if (
    clock.pending ||
    clock.setting ||
    clock.status !== "Running" ||
    clock.engaged < 1 ||
    !reserveSeconds(clock)
  )
    return null;
  const index = drivenIndex(clock);
  const next = Math.floor(index + 1e-8) + 1;
  const halfway = Math.abs(index - (next - 0.5)) < 1e-8;
  const finish = halfway ? clock.paused : index > next - 0.5;
  return { halfway, finish, minute: next };
}
export function inspectMinute(
  clock: Clock,
  now: number,
  displayedMinute?: number
) {
  advance(clock, now);
  const step = minuteInspection(clock);
  if (!step) return;
  clock.draining = false;
  // The step may have finished between rendering the button and clicking
  // it. Pause in place then, or if the finger is recoiling at release.
  if (
    (displayedMinute !== undefined && step.minute !== displayedMinute) ||
    (step.halfway && !step.finish)
  ) {
    clock.paused = true;
    return;
  }
  const travel = step.minute * beatsPerLap - (step.finish ? 0 : 1);
  const target = releaseAtTravel(shaftTravel(clock) - clock.recorded + travel);
  clock.paused = false;
  advanceBy(
    clock,
    Math.max(0, target - clock.releases) / (clock.speed * beatsPerSecond)
  );
  clock.paused = true;
}
function drumAngle(releases: number) {
  return (-tau * releases) / releasesPerTurn;
}
// The drum indexes in steps. The remaining fraction of the current beat
// describes the balance between releases. The spring ends follow the
// actual ratchet and drum even when another crown turn is queued.
export function springTurns(clock: Clock, barrel = drumAngle(steps(clock))) {
  return Math.max(0, woundTurns(clock) + barrel / tau);
}
export function reserveSeconds(clock: Clock) {
  const seconds =
    (woundTurns(clock) * releasesPerTurn - clock.releases) / beatsPerSecond;
  // Subtraction after returning a partial tooth can leave floating-point dust.
  return seconds < 1e-8 ? 0 : seconds;
}
export function runningSeconds(clock: Clock) {
  return clock.releases / beatsPerSecond;
}
export function recordedSeconds(clock: Clock) {
  return clock.recorded / beatsPerSecond;
}

export type Speed = 0.01 | 0.1 | 1 | 60 | 900;
type Status = "Ready" | "Running" | "Stopped";
export type Clock = {
  // Initial arbor preload in turns, then escape half-teeth released and
  // the subset transmitted while timing. There are no per-hand clocks.
  preload: number;
  work: {
    input: number;
    returned: number;
    train: number;
    recorder: number;
    slip: number;
    impulse: number;
  };
  releases: number;
  releaseRemainder: number;
  recorded: number;
  // Maximum travel transmitted to the one-way finger and tick display.
  // The runner itself follows the small signed movement on each release.
  indicated: number;
  // Equivalent runner travel in beats reached by the free minute jumper.
  minuteCarry: number;
  draining: boolean;
  last: number;
  speed: Speed;
  status: Status;
  paused: boolean;
  engaged: number;
  hammer: number;
  rimOffset: number;
  atStart: { fromZero: boolean };
  setting: boolean;
  lift: number;
  selector: Selector;
  turns: number;
  turnsTarget: number;
  // The click can drop into a space before the next exact pitch.
  clickSeatedThrough: number;
  offset: number;
  offsetTarget: number;
  offsetRemainder: number;
  settingOrigin: number;
  windingSeat: number;
  settingSeat: number;
  // A partial reversal in the clear interval fixes a new starting angle.
  neutralTurn: { weight: number; angle: number } | null;
  stroke: number;
  // The upper pusher can still be returning during the lower stroke.
  upperReturn: number;
  pending: "toggle" | "reset" | null;
  pusher: "upper" | "lower";
  beforeReset: number;
  indexBeforeReset: number;
  transferHome: number;
  hourPinionHome: number;
};
export function initialClock(hours: number = calibre.reserveHours): Clock {
  return {
    work: { input: 0, returned: 0, train: 0, recorder: 0, slip: 0, impulse: 0 },
    preload: Math.min(
      capacity,
      Math.max(0, (hours * 3600 * beatsPerSecond) / releasesPerTurn)
    ),
    releases: 0,
    releaseRemainder: 0,
    recorded: 0,
    indicated: 0,
    minuteCarry: 0,
    draining: false,
    last: 0,
    speed: 1,
    status: "Ready",
    paused: hours <= 0,
    engaged: 0,
    hammer: 0,
    rimOffset: 0,
    atStart: { fromZero: true },
    setting: false,
    lift: 0,
    selector: inserted,
    turns: 0,
    turnsTarget: 0,
    clickSeatedThrough: 0,
    offset: 0,
    offsetTarget: 0,
    offsetRemainder: 0,
    settingOrigin: 0,
    windingSeat: 0,
    settingSeat: 0,
    neutralTurn: null,
    stroke: 0,
    upperReturn: 0,
    pending: null,
    pusher: "upper",
    beforeReset: 0,
    indexBeforeReset: 0,
    transferHome: 0,
    hourPinionHome: 0,
  };
}
// Dimensionless work per barrel revolution. The reserve and beat rate
// constrain the integrator. These load shares and the torque curve are
// illustrative. There is no measured amplitude or inertia in the footage.
export const loads = {
  preload: 0.65,
  rise: 0.7,
  train: 0.32,
  slip: 0.035,
  recorder: 0.125,
  minimumImpulse: 0.16,
};
function springWork(turns: number) {
  return turns * (loads.preload + (loads.rise * turns) / (2 * capacity));
}
export function energy(clock: Clock) {
  const turns = Math.max(
    0,
    woundTurns(clock) - clock.releases / releasesPerTurn
  );
  const torque = loads.preload + (loads.rise * turns) / capacity;
  const load =
    loads.train + (transmitting(clock) ? loads.recorder : loads.slip);
  const stored = springWork(turns);
  const { input, returned, train, recorder, slip, impulse } = clock.work;
  return {
    turns,
    stored,
    torque,
    load,
    margin: torque - load - loads.minimumImpulse,
    residual:
      springWork(clock.preload) +
      input -
      returned -
      stored -
      train -
      recorder -
      slip -
      impulse,
  };
}

// After the crest the jumper can finish even with a stationary runner.
// Use the remaining fraction of the existing one-beat settling curve.
// The elapsed beats here are a duration, never extra train releases.
function carryMinute(
  clock: Clock,
  elapsed: number,
  from = Math.max(clock.indicated, clock.minuteCarry)
) {
  const seat = Math.ceil(from / beatsPerLap) * beatsPerLap;
  if (from <= seat - 1 + 1e-8 || from >= seat) return false;
  clock.minuteCarry = Math.max(
    clock.minuteCarry,
    Math.min(seat, from + elapsed)
  );
  return clock.minuteCarry < seat;
}
// A stopped train cannot supply another beat. Wait for any released
// minute to settle before auto-pausing. An explicit pause freezes both.
function holdTrain(clock: Clock, elapsed: number) {
  const settling = carryMinute(clock, elapsed);
  // An awaiting wind can restart the train once the dogs engage. Keep
  // the command live while the jumper settles independently of the stem.
  if (
    !settling &&
    !reserveSeconds(clock) &&
    clock.turns >= clock.turnsTarget - 1e-12
  ) {
    clock.paused = true;
    clock.draining = false;
  }
}

// A frame can span a shift, the end of winding and exhaustion. Integrate
// each constant-rate interval separately. The mean of the endpoint
// torques integrates the linear spring law exactly, even while winding.
// A slipping pinion dissipates work. A running recorder takes work away
// from the balance. The regulator still releases one beat at a time.
function driveTrain(clock: Clock, duration: number, wind: number) {
  const before = energy(clock);
  const start = clock.releases;
  const released = shaftTravel(clock);
  clock.turns += wind;
  const rate = clock.draining ? calibre.reserveHours * 360 : clock.speed;
  const available = woundTurns(clock) * releasesPerTurn;
  if (!clock.paused && duration > 0 && before.margin >= 0) {
    // Preserve sub-beat time lost to rounding each frame. After hours of
    // running, a tiny error at tooth separation can release the jumper
    // instead of holding it exactly at the crest. Discard excess at exhaustion.
    const beats = duration * rate * beatsPerSecond + clock.releaseRemainder;
    clock.releases = Math.min(available, start + beats);
    clock.releaseRemainder =
      clock.releases === available ? 0 : beats - (clock.releases - start);
    if (transmitting(clock)) {
      // A frame can cross a lock and end partway into the next recoil.
      // Include that peak even if no frame happened to land on it.
      const lastLock = steps(clock);
      const offset = clock.recorded - released;
      // After the crest, the free jumper can settle during the locked
      // part of a beat regardless of clutch or crown position. If one
      // frame spans several beats, only the last dwell can still matter.
      if (clock.minuteCarry > 0)
        carryMinute(clock, clock.releases - start, clock.minuteCarry);
      if (lastLock >= start) {
        const peak = lastLock + offset;
        clock.indicated = Math.max(clock.indicated, peak);
        carryMinute(clock, Math.max(0, clock.releases - lastLock), peak);
      }
      clock.recorded += shaftTravel(clock) - released;
      clock.indicated = Math.max(clock.indicated, clock.recorded);
    } else {
      carryMinute(clock, clock.releases - start);
    }
    if (clock.releases >= available) {
      const spentBeats = clock.releases - start;
      holdTrain(
        clock,
        Math.max(0, duration * rate * beatsPerSecond - spentBeats)
      );
    }
  }
  const after = energy(clock);
  const input = (wind * turnsPerWind * (before.torque + after.torque)) / 2;
  const spent = before.stored + input - after.stored;
  const output = Math.max(0, before.turns + wind * turnsPerWind - after.turns);
  const running = transmitting(clock);
  const w = clock.work;
  clock.work = {
    input: w.input + input,
    returned: w.returned,
    train: w.train + output * loads.train,
    recorder: w.recorder + (running ? output * loads.recorder : 0),
    slip: w.slip + (running ? 0 : output * loads.slip),
    impulse: w.impulse + spent - output * before.load,
  };
}
const pressDuration = 0.58;
// Preserve the path used by the inspection slider. The 3861 caseback
// footage shows a stopped hammer at 246.233 s, blur at 246.266 s and
// zero at 246.300 s. A separate dial recording shows a short return in
// adjacent frames. The times below are estimates. See REVISION-70.md.
// [elapsed seconds, position in the inspection sequence]
const resetPath: readonly [number, number][] = [
  [0, 0],
  [0.04, 0.12],
  [0.072, rearSeated],
  [0.112, 0.8],
  [0.14, 0.84],
  [0.24, 1],
];
function mapReset(value: number, from: 0 | 1) {
  const to = from === 0 ? 1 : 0;
  if (value <= 0) return 0;
  for (let i = 1; i < resetPath.length; i++) {
    const a = resetPath[i - 1],
      b = resetPath[i];
    if (value <= b[from]) {
      const u = (value - a[from]) / (b[from] - a[from]);
      return a[to] + (b[to] - a[to]) * u;
    }
  }
  return resetPath[resetPath.length - 1][to];
}
export const resetTime = (progress: number) => mapReset(progress, 1);
export const resetDuration = resetTime(1);

// These are the times of the illustrated strokes. A second use of the
// upper button needs the blade back at home. The bolt must clear the returning upper
// blade. A 340 ms delay clips the blade in the assembled model.
const resetDelay = 0.35;
function untilFree(clock: Clock, action: "toggle" | "reset") {
  if (clock.pusher === "lower") {
    // Both another reset and the next start need the lower cap back home.
    return Math.max(
      resetDuration - resetTime(1 - clock.stroke),
      clock.upperReturn * pressDuration
    );
  }
  const remaining = clock.stroke * pressDuration;
  return action === "reset"
    ? Math.max(0, remaining - (pressDuration - resetDelay))
    : remaining;
}

export function advance(clock: Clock, now: number) {
  const delta = Math.max(0, now - clock.last) / 1000;
  clock.last = now;
  advanceBy(clock, delta);
}
// Inspection has a known duration. Adding it to an old display timestamp
// and subtracting again can round away the last part of an impulse at
// high speed, leaving the next inspection stuck just short of the crest.
function advanceBy(clock: Clock, delta: number) {
  const next = clock.pending;
  if (next) {
    // Split a long display frame at the release, so the train, reserve
    // and counter use the same event time as a sequence of short frames.
    const wait = untilFree(clock, next);
    if (wait <= delta + 1e-10) {
      const before = Math.abs(delta - wait) <= 1e-10 ? delta : wait;
      stepClock(clock, before);
      clock.pending = null;
      actuate(clock, next);
      stepClock(clock, delta - before);
      return;
    }
  }
  stepClock(clock, delta);
}
// A released click can hold once its nose passes the locking normal.
// Treat take-up as an event. No recoil duration is measured. The spring
// cannot return energy it has already delivered to the escapement.
function releaseWind(clock: Clock) {
  const n = keyless.windingLeaves;
  const teeth = clock.turns * n;
  const whole = Math.floor(teeth + 1e-10);
  const before = energy(clock);
  if (teeth - whole >= clickCapture) {
    // The reverse load now seats the nose. Let the click finish its
    // drop at the attained angle within the available play. Any travel
    // to the next whole pitch still requires additional winding.
    clock.clickSeatedThrough = (whole + 1) / n;
  } else {
    clock.turns = Math.max(
      whole / n,
      clock.turns - before.turns / turnsPerWind
    );
  }
  clock.turnsTarget = clock.turns;
  clock.work.returned += Math.max(0, before.stored - energy(clock).stored);
  if (!reserveSeconds(clock)) holdTrain(clock, 0);
}

export function fullyWound(clock: Clock) {
  const n = keyless.windingLeaves;
  const whole = Math.floor(clock.turns * n + 1e-10);
  const next =
    clock.turns < clock.clickSeatedThrough
      ? clock.clickSeatedThrough
      : (whole + clickCapture) / n;
  return (
    springTurns(clock) + (next - clock.turns) * turnsPerWind > capacity + 1e-12
  );
}

// Split at departure from the outgoing side so a long display frame
// chooses the same gap as a short one. The setting wheel may have moved
// by more than half a pitch since the user first touched the crown.
function advanceMovement(clock: Clock, delta: number) {
  const edge = clock.setting ? leaveWind : leaveSetting;
  const until = (clock.setting ? edge - clock.lift : clock.lift - edge) * 0.32;
  if (until >= 0 && until < delta) {
    if (until > 0) advanceStroke(clock, until);
    const winding = windingTrain(clock.turns).pinion;
    const setting = settingTurn(angles(clock).cannon);
    if (clock.setting)
      clock.settingSeat = stemSeat(
        clock.windingSeat + (winding - setting) / stemPitch,
        clock.settingSeat
      );
    else
      clock.windingSeat = stemSeat(
        clock.settingSeat + (setting - winding) / stemPitch,
        clock.windingSeat
      );
    delta -= until;
  }
  advanceStroke(clock, delta);
}
function loadedAtDetent(clock: Clock) {
  return stopLoaded(1, selectorPosition(1, clock.selector));
}

// The button selects a destination immediately. The train is held only
// after take-up and releases on reversal, even before the horn moves.
export function crownStage(clock: Clock) {
  const shifting = clock.lift !== Number(clock.setting);
  const phase = clock.setting
    ? shifting
      ? "Pulling"
      : "Setting"
    : shifting
      ? "Returning"
      : "Winding";
  return {
    phase,
    shifting,
    held: phase === "Setting" && loadedAtDetent(clock),
  };
}

function advanceStroke(clock: Clock, delta: number) {
  const travelTime = clock.setting
    ? Math.min(delta, (1 - clock.lift) * 0.32)
    : delta;
  // The fold is fitted to first reach the rim at the outer detent.
  // With no assumed preload, withdrawing the stem releases the thrust
  // immediately. The opposite flank takes up the slack later.
  const loaded = delta > travelTime && loadedAtDetent(clock);
  const runningTime = loaded ? travelTime : delta;
  // Queue a turn during insertion until the winding dogs are seated.
  const seating = Math.min(runningTime, clock.lift * 0.32);
  const turning = clock.setting
    ? 0
    : Math.min(
        Math.max(0, runningTime - seating),
        (clock.turnsTarget - clock.turns) / 4
      );
  if (seating > 0) driveTrain(clock, seating, 0);
  if (turning > 0) {
    driveTrain(clock, turning, turning * 4);
    if (clock.turnsTarget - clock.turns < 1e-12) {
      clock.turns = clock.turnsTarget;
      releaseWind(clock);
    }
  }
  const rest = runningTime - seating - turning;
  if (rest > 0) driveTrain(clock, rest, 0);
  // At full pull the balance stops. The jumper may still need time
  // beyond the interval already covered by the running train.
  if (!clock.paused && delta > runningTime)
    holdTrain(clock, (delta - runningTime) * clock.speed * beatsPerSecond);
  // A completed stroke split across frames can finish a few ulps
  // short of the detent. Use the exact seat for the contact test.
  const destination = Number(clock.setting);
  clock.lift = approach(clock.lift, destination, delta / 0.32);
  if (Math.abs(clock.lift - destination) < 1e-12) clock.lift = destination;

  // Keep the low bits of long hand adjustments. Interrupting a turn
  // can put the sliding pinion exactly between two winding seats.
  if (
    clock.setting &&
    delta > travelTime &&
    clock.offset !== clock.offsetTarget
  ) {
    const before = clock.offset;
    const sign = Math.sign(clock.offsetTarget - before);
    const step =
      sign * (delta - travelTime) * settingRate + clock.offsetRemainder;
    clock.offset = approach(
      before,
      clock.offsetTarget,
      Math.max(0, sign * step)
    );
    clock.offsetRemainder =
      clock.offset === clock.offsetTarget ? 0 : step - (clock.offset - before);
  }
}
// The command starts the stroke. Only shaft travel between tooth
// entry and separation counts. Split at the same instant even when a
// single frame spans the whole stroke, a crown shift or a queued press.
function stepClock(clock: Clock, delta: number) {
  if (delta <= 0) return;
  const rate = clock.pending ? 1 : Math.min(clock.speed, 1);
  const closing = clock.status === "Running";
  const end = approach(
    clock.engaged,
    Number(closing),
    (delta * rate) / clutchDuration
  );
  const distance = closing
    ? toothEntry - clock.engaged
    : clock.engaged - toothEntry;
  let first = 0;
  if (distance > 0) {
    const until = (distance * clutchDuration) / rate;
    first = Math.min(until, delta);
    const entry = first === until;
    // The upper pusher takes up travel before the cam lifts the brake.
    // Keep the rim still through that dwell. Spread its prescribed tooth
    // registration over the carrier swing remaining before engagement.
    // No index is applied to the hand, heart, finger or elapsed reading.
    if (closing && !entry) {
      const from = camProgress(clock.engaged);
      const swing = camProgress(end) - from;
      if (swing > 0) {
        // Recompute the destination if speed or crown position changes.
        const projected = { ...clock };
        advanceMovement(projected, until);
        const target = toothOffset(projected);
        const share = swing / (camProgress(toothEntry) - from);
        clock.rimOffset += (target - clock.rimOffset) * share;
      }
    }
    advanceMovement(clock, first);
    if (entry) {
      if (closing) clock.rimOffset = toothOffset(clock);
      clock.engaged = toothEntry;
    }
  }
  if (delta > first) advanceMovement(clock, delta - first);
  clock.engaged = end;
  const elapsed = delta * rate;
  clock.upperReturn = Math.max(0, clock.upperReturn - elapsed / pressDuration);
  if (clock.pusher === "upper") {
    clock.stroke = Math.max(0, clock.stroke - elapsed / pressDuration);
  } else if (clock.stroke > 0) {
    const t = resetTime(1 - clock.stroke) + elapsed;
    clock.stroke = t >= resetDuration - 1e-12 ? 0 : 1 - mapReset(t, 0);
    if (clock.hammer > 0) {
      clock.hammer = clock.stroke;
      if (1 - clock.hammer >= rearSeated) clock.rimOffset = 0;
    }
  }
}
function approach(from: number, to: number, step: number) {
  return from + Math.max(-step, Math.min(to - from, step));
}
const stemPitch = tau / keyless.slidingLeaves;
const settingRate = 24;
// Convert timestamp roundoff over a full reserve to sliding tooth pitches.
const seatPrecision =
  (Number.EPSILON *
    calibre.reserveHours *
    3600 *
    settingRate *
    motionWorks[0].leaves) /
  60;
function stemSeat(index: number, previous: number) {
  // At a tie, prefer the candidate nearer the previous seat of the
  // incoming wheel. Rounding both signed half pitches up would turn
  // the square one whole pitch on each otherwise stationary round trip.
  const lower = Math.floor(index);
  if (Math.abs(index - lower - 0.5) <= seatPrecision)
    return previous <= lower ? lower : lower + 1;
  return Math.round(index);
}
// Allow take-up at the stem stud, lever flank and yoke toe, referred
// to the slide. The 20-sided apothem bounds local clearance on the
// stud and toe and conservatively covers the finer follower too.
// These lever ratios estimate axial lost motion. The
// independent seated profile replay checks the actual gaps on reversal.
const pinFactor = Math.cos(Math.PI / 20);
const selectorPlay =
  (selectorFit.stemHalf - selectorFit.leverStud * pinFactor) *
    (keyless.selectorTravel / keyless.stemTravel) +
  (selectorFit.followerGap + yokeReturn.stud * (1 - pinFactor)) *
    (yokePivot[1] / -yokeReturn.follower[1]) +
  (selectorFit.grooveHalf - selectorFit.toe * pinFactor);
// The dogs must part before phase changes. Finish before the two
// addenda at the setting end can overlap, even on the return stroke.
const windEdge = 2 * selectorFit.dogReach + selectorPlay;
const settingEdge =
  keyless.selectorTravel -
  (2 * addendum * keyless.settingPair.wheel) / keyless.settingPair.teeth -
  selectorPlay;
const settingWeight = (lift: number) =>
  ease(lift * keyless.selectorTravel, windEdge, settingEdge);
// Undo the selector's cubic easing to obtain elapsed stroke fractions.
const strokeAt = (travel: number) =>
  0.5 - Math.sin(Math.asin(1 - (2 * travel) / keyless.selectorTravel) / 3);
const leaveWind = strokeAt(windEdge);
const leaveSetting = strokeAt(settingEdge);
const settingTurn = (cannon: number) =>
  (cannon * motionWorks[0].leaves) / keyless.slidingLeaves;
function stemPhase(
  clock: Clock,
  weight: number,
  winding: number,
  setting: number
) {
  const windAngle = winding + stemPitch * clock.windingSeat;
  const setAngle = setting + stemPitch * clock.settingSeat;
  if (weight === 0) return windAngle;
  if (weight === 1) return setAngle;
  // Interpolate unwrapped angles. A gap chosen modulo one tooth can
  // skip an entire pitch on the square while both meshes still pass.
  const turn = clock.neutralTurn;
  if (!turn) return windAngle + (setAngle - windAngle) * weight;
  const destination = clock.setting ? setAngle : windAngle;
  const end = Number(clock.setting);
  const progress = (weight - turn.weight) / (end - turn.weight);
  return turn.angle + (destination - turn.angle) * progress;
}
export function selectCrown(clock: Clock, setting: boolean, now: number) {
  advance(clock, now);
  if (clock.setting === setting) return;
  clock.selector = selectorPosition(ease(clock.lift, 0, 1), clock.selector);
  if (setting && clock.turnsTarget > clock.turns) releaseWind(clock);
  // Reversing a partly completed setting turn must leave the hands
  // exactly where the friction joint reached, without a final jump.
  clock.offsetTarget = clock.offset;
  clock.offsetRemainder = 0;
  // While the slider clears both meshes, repeated reversals can leave
  // the original setting gap many teeth away. Start the return at the
  // current stem angle and aim at the nearest incoming gap. Retain
  // that choice until the next reversal, even across a half pitch.
  const weight = settingWeight(ease(clock.lift, 0, 1));
  // Use shaft travel to test departure, just as in advanceMovement.
  // The eased weight can round to one short of the setting edge.
  // Check the other end in weight space so the interpolation always
  // has a positive remaining span, including a reversal at an edge.
  const inTransit = setting
    ? clock.lift >= leaveWind && weight < 1
    : clock.lift <= leaveSetting && weight > 0;
  if (inTransit) {
    const pinion = windingTrain(clock.turns).pinion;
    const gear = settingTurn(angles(clock).cannon);
    const angle = stemPhase(clock, weight, pinion, gear);
    clock.neutralTurn = { weight, angle };
    if (setting)
      clock.settingSeat = stemSeat(
        (angle - gear) / stemPitch,
        clock.settingSeat
      );
    else
      clock.windingSeat = stemSeat(
        (angle - pinion) / stemPitch,
        clock.windingSeat
      );
  } else clock.neutralTurn = null;
  if (setting) clock.settingOrigin = clock.offset;
  clock.draining = false;
  clock.setting = setting;
}
// Nominal charge follows the reconstructed winding mesh. The leaf
// count and the load curve are independent estimates.
export function turnCrown(clock: Clock, amount: number, now: number) {
  advance(clock, now);
  if (clock.setting) {
    clock.offsetTarget += amount;
  } else if (amount > 0) {
    const room = Math.max(0, capacity - springTurns(clock));
    clock.turnsTarget = Math.min(
      clock.turnsTarget + amount,
      clock.turns + room / turnsPerWind
    );
    clock.draining = false;
    if (clock.turnsTarget > clock.turns) clock.paused = false;
  }
}
export function dialReading(clock: Clock) {
  const seconds =
    startMinute * 60 +
    36 +
    (steps(clock) + Math.max(0, escapementPhase(clock).travel)) /
      beatsPerSecond +
    60 * clock.offset;
  return reading(((seconds % 86400) + 86400) % 86400).time;
}
// Wind to the nominal ceiling, then let the click hold the last captured tooth.
export function wind(clock: Clock, now: number) {
  advance(clock, now);
  if (!clock.setting) turnCrown(clock, fullWind, now);
}
// Accelerate the same escapement, including an engaged chronograph.
// No separate animation or independent spring setting exists.
export function runDown(clock: Clock, now: number) {
  advance(clock, now);
  if (clock.setting || !reserveSeconds(clock)) return;
  if (clock.turnsTarget > clock.turns) releaseWind(clock);
  if (!reserveSeconds(clock)) return;
  clock.draining = !clock.draining;
  clock.paused = false;
}
export function push(clock: Clock, action: "toggle" | "reset", now: number) {
  advance(clock, now);
  if (clock.pending || (action === "reset" && clock.status === "Running"))
    return;
  if (untilFree(clock, action) > 1e-10) {
    clock.pending = action;
    return;
  }
  actuate(clock, action);
}
function actuate(clock: Clock, action: "toggle" | "reset") {
  if (action === "reset") {
    if (clock.pusher === "upper") clock.upperReturn = clock.stroke;
    clock.stroke = 1;
    clock.pusher = "lower";
    // A repeat press moves the bolt and the hour linkage. The rear
    // hammer is already seated. Only Start can lift it off the hearts.
    if (clock.status === "Ready") return;
    clock.beforeReset = recordedSeconds(clock);
    // Both counters stay meshed on return. A whole turn dropped from
    // a hand still advances its mating wheel by that many tooth pitches.
    const index = drivenIndex(clock);
    clock.indexBeforeReset = index;
    const turns = minuteResetTurns(index);
    clock.transferHome =
      (clock.transferHome - turns * tau * minuteIndex.ratio) % tau;
    clock.hourPinionHome =
      (clock.hourPinionHome -
        (hourResetTurns(clock.beforeReset) * tau) / recorder.ratio) %
      tau;
    // The release boundary can be within rounding error of zero.
    clock.engaged = 0;
    clock.status = "Ready";
    clock.recorded = 0;
    clock.indicated = 0;
    clock.minuteCarry = 0;
    clock.hammer = 1;
  } else {
    clock.stroke = 1;
    clock.pusher = "upper";
    clock.hammer = 0;
    const fromZero = clock.status === "Ready";
    clock.status = clock.status === "Running" ? "Stopped" : "Running";
    if (clock.status === "Running") {
      if (reserveSeconds(clock)) clock.paused = false;
      clock.atStart = { fromZero };
    }
  }
}

export function beats(time: number) {
  return Math.floor(time * beatsPerSecond + 1e-8);
}
export function reading(elapsed: number) {
  const ticks = beats(elapsed),
    seconds = Math.floor(ticks / beatsPerSecond);
  return {
    time: [
      Math.floor(seconds / 3600),
      Math.floor(seconds / 60) % 60,
      seconds % 60,
    ]
      .map((x) => String(x).padStart(2, "0"))
      .join(":"),
    tick: ticks % beatsPerSecond,
  };
}
// First possible contact of the two tip circles in this reconstruction.
// This bounds the model's switching interval. A film frame cannot resolve
// the precise instant at which a particular pair of flanks takes load.
const outerSum = chronoTip("coupling") + chronoTip("runner");
export const toothEntry = (() => {
  let lo = 0,
    hi = 1;
  for (let i = 0; i < 48; i++) {
    const mid = (lo + hi) / 2;
    if (Math.hypot(...couplingCenter(mid)) > outerSum) lo = mid;
    else hi = mid;
  }
  return hi;
})();
export function transmitting(clock: Clock) {
  return (
    clock.engaged > toothEntry ||
    (clock.engaged === toothEntry && clock.status === "Running")
  );
}
function toothOffset(clock: Clock) {
  const phase =
    ((shaftTravel(clock) - clock.recorded) * chronoTeeth.runner) / beatsPerLap;
  // Splitting the carrier stroke across frames can round an exact
  // half-pitch to either side. Within the same 1e-8 beat precision as
  // steps(), keep Math.round's forward tie without exceeding half a pitch.
  const gap = phase - Math.round(phase);
  const epsilon = (1e-8 * chronoTeeth.runner) / beatsPerLap;
  return ((gap >= 0.5 - epsilon ? -0.5 : gap) * tau) / chronoTeeth.runner;
}
// As the carrier approaches, both the coupling and the contact
// normal turn. Transport the fine rim's registration to that normal
// while the teeth can reach. The displayed hand keeps its beat index.
function meshRegistration(engaged: number) {
  if (engaged === 0 || engaged === 1) return 0;
  const [x, y] = couplingCenter(engaged),
    [u, v] = couplingCenter(1);
  const turn =
    Math.atan2(y, x) -
    Math.atan2(v, u) -
    (clutchAngle(engaged) - clutchAngle(1));
  const fraction = ease(outerSum - Math.hypot(x, y), -0.023, 0);
  // As the teeth leave the mesh, their flanks have room to separate.
  // Following the contact normal beyond half a pitch would index the
  // rim toward the adjacent gap while the hand is held by the brake.
  const limit = (Math.PI - runnerBacklash) / chronoTeeth.runner;
  const roll = (turn * swingRadius) / driveRadius;
  return fraction * Math.max(-limit, Math.min(limit, roll));
}
// The nose pushes one flank. During the brief recoil it moves away
// within the pickup clearance. Assume the jumper holds the attained
// position until the finger catches up. See evidence/pickup.py.
function drivenIndex(clock: Clock) {
  const travel = Math.max(clock.indicated, clock.minuteCarry);
  return minutePosition((travel * tau) / beatsPerLap);
}
export function indicatedElapsed(clock: Clock) {
  return clock.indicated / beatsPerSecond;
}
// Positive Z faces the caseback. Each mesh reverses direction. The
// escapement constrains the drum, which in turn supplies both branches.
function goingTrain(barrel: number) {
  const center = -barrel * train[0].ratio;
  const third = -center * train[1].ratio;
  const fourth = -third * train[2].ratio;
  const intermediate = -fourth * train[3].ratio;
  return {
    barrel,
    center,
    third,
    fourth,
    intermediate,
    escape: -intermediate * train[4].ratio,
  };
}
function couplingRotation(drive: number) {
  return (-drive * driveRadius) / couplingRadius;
}
export function angles(clock: Clock) {
  const going = goingTrain(drumAngle(shaftTravel(clock)));
  // The friction fit stays seated. Turning the pulled crown changes
  // the angle between sleeve and arbor. Running preserves that angle.
  const cannon = going.center + (tau * clock.offset) / 60;
  const motion = -cannon / motionWorks[0].ratio;
  const hourWheel = -motion / motionWorks[1].ratio;
  const balance = balanceAngle(clock.releases);
  const atStart = ((startMinute + 36 / 60) * tau) / 60;
  // The lateral clutch transmits only the fourth-wheel travel during
  // timing. Count laps of the runner finger, including skipped frames.
  const transmitted = drumAngle(clock.recorded);
  const drive = goingTrain(transmitted).fourth;
  const runner = (-couplingRotation(drive) * couplingRadius) / driveRadius;
  // The brake holds the indexed rim when Reset starts. Ease out its tooth
  // offset only after release, using absolute stroke progress so a skipped
  // frame gives the same angle. The hand and heart stay on the staff.
  const rimOffset =
    clock.hammer > 0
      ? clock.rimOffset * (1 - ease(1 - clock.hammer, brakeClear, rearSeated))
      : clock.rimOffset;
  const index = drivenIndex(clock);
  const transfer = (-tau * index) / minuteIndex.leaves;
  const counter = -transfer / minuteIndex.ratio;
  // The hour drive has its own slipping pinion at the barrel. The
  // illustration synchronizes the lock to the same interval as the
  // lateral clutch. The actual difference is unresolved in the film.
  const hourClutch = drumAngle(clock.recorded);
  const hourRecorder = -hourClutch * recorder.ratio;
  return {
    ...going,
    cannon,
    motion,
    hourWheel,
    hourClutch: hourClutch + clock.hourPinionHome,
    hourRecorder,
    transfer: transfer + clock.transferHome,
    balance,
    fork: leverAngle(balance),
    // The carrier's swing also rolls the coupling around the drive gear.
    coupling:
      couplingRotation(going.fourth) +
      ((clutchAngle(clock.engaged) - clutchAngle(0)) * swingRadius) /
        couplingRadius,
    runner,
    runnerRim: runner + rimOffset + meshRegistration(clock.engaged),
    counter,
    hours: hourRecorder,
    hour: atStart / (motionWorks[0].ratio * motionWorks[1].ratio) + hourWheel,
    minute: atStart + cannon,
    second: going.fourth + (36 * tau) / 60,
  };
}

// In the movement an eccentric on the upper plate lifts the underside
// of the hammer. Fit the straight contact face through the two end
// positions expressed in the hammer frame. Its normal gives the lift
// between detents. The diagram below uses the same angle.
const liftRadius = 1.7;
const liftStart = 3.13;
function liftCenter(t: number): Point {
  const a = liftStart - switchArc * t;
  return [
    pivots.cam[0] - pivots.hammer[0] + liftRadius * Math.cos(a),
    pivots.cam[1] - pivots.hammer[1] + liftRadius * Math.sin(a),
  ];
}
const firstLift = liftCenter(0),
  lastLift = liftCenter(1);
const liftDx =
  lastLift[0] * Math.cos(fullLift) +
  lastLift[1] * Math.sin(fullLift) -
  firstLift[0];
const liftDy =
  lastLift[1] * Math.cos(fullLift) -
  lastLift[0] * Math.sin(fullLift) -
  firstLift[1];
const flat = Math.atan2(liftDy, liftDx);
const height = firstLift[1] * Math.cos(flat) - firstLift[0] * Math.sin(flat);
export const hammerLift = {
  firstLift,
  flat,
  length: Math.hypot(liftDx, liftDy),
  radius: 0.137,
};
// Angle relative to the bolt seat. While the cam is below the seat,
// the bolt carries the spring load on Stop and the next Start.
function camSupport(cam: number) {
  if (cam <= 0) return -hammerSwing;
  if (cam >= 1) return runningLift;
  const [x, y] = liftCenter(cam);
  return (
    Math.atan2(y, x) - flat - Math.asin(height / Math.hypot(x, y)) - hammerSwing
  );
}

// Inset coordinates relative to the hammer pivot. Fit a cam profile to
// the same lift as the exported metal. Rotate the underside of the bar
// into the cam frame, then intersect successive tangents. Its pivot is
// 77 pixels right and 30 down from the hammer pivot. The bar is 12 high.
function barUnderCam(t: number) {
  const rise = camSupport(t) + hammerSwing;
  const a = switchArc * t + rise;
  return {
    x: Math.sin(a),
    y: Math.cos(a),
    h: 6 - 77 * Math.sin(rise) - 30 * Math.cos(rise),
  };
}
export const diagramFace = Array.from({ length: 64 }, (_, i): Point => {
  const a = barUnderCam(i / 64),
    b = barUnderCam((i + 1) / 64);
  const det = a.x * b.y - a.y * b.x;
  return [
    101 + (a.h * b.y - a.y * b.h) / det,
    118 + (a.x * b.h - a.h * b.x) / det,
  ];
});
export function hammerDiagram(hammer: number) {
  // The pin is 140 pixels from the pivot. Its 7 pixel radius meets
  // the bar exactly when the retaining face takes the spring load.
  const pinY =
    88 + (6 + 7 - 140 * Math.sin(hammerSwing)) / Math.cos(hammerSwing);
  return { rise: hammer + hammerSwing, pinY };
}

// Slow the short strokes and compress the run between them. The replay
// scrubs the same push/advance cycle without touching live elapsed time.
export function primerClock(phase: number) {
  const c = initialClock();
  if (phase <= 0) return c;
  push(c, "toggle", 0);
  if (phase < 0.42) {
    advance(
      c,
      phase < 0.28 ? phase * 750 : 210 + ((phase - 0.28) / 0.14) * 17790
    );
  } else {
    push(c, "toggle", 18000);
    if (phase < 0.72) advance(c, 18000 + ((phase - 0.42) / 0.3) * 580);
    else {
      push(c, "reset", 18580);
      advance(c, 18580 + 1000 * resetTime((phase - 0.72) / 0.28));
    }
  }
  return c;
}
// Shared by the WebGL scene and the offline assembly audit.
export function pose(clock: Clock, replay?: number) {
  if (replay !== undefined)
    clock = {
      ...clock,
      hammer: 1 - replay,
      stroke: 1 - replay,
      upperReturn: 0,
      pending: null,
      pusher: "lower",
      transferHome: 0,
      hourPinionHome: 0,
      beforeReset: 3 * 3600 + 8 * 60 + 18,
      indexBeforeReset: 3 * 60 + 8,
      recorded: 0,
      indicated: 0,
      minuteCarry: 0,
      status: "Ready",
      rimOffset: 0,
      engaged: 0,
    };
  const { runnerRim, ...a } = angles(clock);
  const lift = ease(clock.lift, 0, 1);
  const selector = selectorPosition(lift, clock.selector);
  const leverLift =
    (-Math.sin(selector.lever) * settingPivot[1]) / keyless.stemTravel;
  const {
    pinion: windTurn,
    wheel: driver,
    ratchet,
  } = windingTrain(clock.turns);
  const click = clickAngle(
    clock.turns < clock.clickSeatedThrough ? 0 : ratchet
  );
  const cannon = a.cannon;
  // The inward stroke lasts for the entire switch throw. The lever
  // then returns without reversing the indexed cam.
  const upperStroke =
    clock.pusher === "upper" ? clock.stroke : clock.upperReturn;
  const pressure =
    upperStroke === 0
      ? 0
      : Math.min(
          1,
          ((1 - upperStroke) * pressDuration) / clutchDuration,
          upperStroke * 2.45
        );
  const cam = camProgress(clock.engaged);
  const advancing = (1 - upperStroke) * pressDuration < clutchDuration;
  const { stroke: upper, angle: pawl } = upperLink(
    clock.status === "Running",
    cam,
    pressure,
    advancing
  );
  const lower = clock.pusher === "lower" ? resetStroke(1 - clock.stroke) : 0;
  const along = (side: number, stroke: number): Point => {
    const [x, y] = pusherDirection(side);
    const r =
      pusherDistance - (side === 1 ? startTravel : buttonTravel) * stroke;
    return [x * r, y * r];
  };
  // Take up the phase difference only in the neutral part of the stroke.
  // The setting wheel has kept turning while the pinion was withdrawn.
  const stemAngle = stemPhase(
    clock,
    settingWeight(lift),
    windTurn,
    settingTurn(cannon)
  );
  const settingIdler = -a.motion / keyless.minutePair.ratio;
  const settingGear = -settingIdler / keyless.settingPair.ratio;
  // A pusher returns under spring pressure. The cam remains indexed.
  const [shiftX, shiftY] = operatingOffset(upper);
  const [socketX, socketY] = operatingOffset(upper, pawlPivot);
  const dogX = pawlPivot[0] + socketX;
  const dogY = pawlPivot[1] + socketY;
  const reset =
    clock.hammer > 0
      ? heartReset(clock.beforeReset, 1 - clock.hammer, clock.indexBeforeReset)
      : null;
  const secondReturn = reset?.seconds ?? 0,
    minuteReturn = reset?.minutes ?? 0,
    hourReturn = reset?.hours ?? 0;
  // At zero the hammer holds both hearts and the brake stays clear.
  // On a fresh start, lift the hammer before the coupling teeth can meet.
  // A resume instead releases the brake and leaves the hammer cocked.
  const starting = clock.status === "Running" && clock.atStart.fromZero;
  const support = camSupport(cam);
  const hammer =
    clock.status === "Ready"
      ? -hammerSwing * (reset?.drop ?? 1)
      : starting
        ? support
        : Math.max(0, support);
  // The hour lock is independent of the rear brake. The hour hammer
  // cams the lock clear before its face can reach the heart. As the
  // pusher returns the lock seats again, even with the hammer raised.
  const bolt = boltPosition(hammer, lower, starting ? 1 : 0);

  const rocker = operatingYokeAngle(dogX, dogY, pawl);
  const minuteJumper = jumperAngle(a.counter + minuteReturn);
  const hourYoke = followerAngle(cam);
  const hourSwitch = hourSwitchAngle(hourYoke);
  const switchStop = switchLift(hourSwitch);
  const hourOpening = reset?.hourOpening ?? hourHammerAngle(lower);
  const hourLock =
    reset || lower > 0
      ? Math.min(switchStop, lockAngle(hourOpening))
      : switchStop;
  const brakeLift =
    clock.status === "Ready"
      ? resetBrakeSwing * Math.min(1, (1 - clock.hammer) / brakeClear)
      : starting
        ? resetBrakeSwing + (brakeSwing - resetBrakeSwing) * cam
        : brakeSwing * cam;
  return {
    translation: {
      finger: reset
        ? resetFinger(
            a.runner + secondReturn,
            a.transfer - minuteReturn * minuteIndex.ratio
          )
        : ([0, 0] satisfies Point),
      upperPusher: along(1, upper),
      lowerPusher: along(-1, lower),
      upperPusherRod: along(1, upper),
      lowerPusherRod: along(-1, lower),
      // The inner flat travels with the lower plunger, including on return.
      lowerLever: [
        buttonTravel * lower * Math.cos(pusherSlope),
        buttonTravel * lower * Math.sin(pusherSlope),
      ] satisfies Point,
      hourSlide: hourSlidePosition(lower),
      upperLever: [pivots.operating[0] + shiftX, pivots.operating[1] + shiftY],
      pawl: [dogX, dogY],
      hammerBolt: bolt,
      stem: [-21.42 - lift * keyless.stemTravel, 0],
      crown: [-21.42 - lift * keyless.stemTravel, 0],
      slidingPinion: [keyless.slidingAxis + selector.travel, 0],
    },
    axial: {
      crown: stemAngle,
      stem: stemAngle,
      slidingPinion: stemAngle,
      windingPinion: windTurn,
    },
    rotation: {
      ...a,
      // Fixed angular registration of the complete wheel on its staff.
      // All travel, including release recoil, comes from the same train.
      escape: a.escape + seatPhase,
      runner: runnerRim + secondReturn,
      counter: a.counter + minuteReturn,
      minuteJumper,
      minuteLeaf: leafSeat,
      transfer: a.transfer - minuteReturn * minuteIndex.ratio,
      // Reset back-drives the slipping pinion without reversing the barrel.
      hourClutch: a.hourClutch - hourReturn / recorder.ratio,
      hourRecorder: a.hourRecorder + hourReturn,
      hourHammer: hourOpening,
      hourSwitch,
      hourLock,
      lockSpring: lockReturn(hourLock),
      drive: a.fourth,
      lid: a.barrel,
      arbor: ratchet,
      finger: a.runner + secondReturn,
      roller: a.balance,
      cannon,
      ratchet,
      windingWheel: driver,
      settingIdler,
      settingGear,
      click,
      clickSpring: clickSpringAngle(click),
      balanceStop: selector.stop,
      settingLever: selector.lever,
      settingBridge: settingSpringAngle(leverLift),
      yoke: selector.yoke,
      yokeSpring: yokeReturnAngle(selector.yoke),

      resetTrip: rocker,
      upperLever: upper * bladeSwing,
      tripSpring: 0,
      boltSpring: wireAngle(bolt),
      pawl,
      heart: a.runner + secondReturn,
      sweep: a.runner + secondReturn,
      hours: a.hours + hourReturn,
      minuteHeart: a.counter + minuteReturn,
      minutes: a.counter + minuteReturn,
      arm: yokeRotation(clock.engaged),
      clutchSpring: springAngle(yokeRotation(clock.engaged)),
      cam: cam ? -cam * switchArc : 0,
      switchTail: hourYoke,
      camJumper: camJumperAngle(cam),
      hammerSpring: hammerSpringAngle(hammer),
      brake: brakeLift,
      hammer,
      hammerFeet: hammer,
      coil: a.barrel,
    },
    coupling: couplingCenter(clock.engaged),
    compaction: springTurns(clock, a.barrel) / capacity,
  };
}

// A flat balance spring has a moving collet and a fixed stud. Solve a
// smooth radial bow for the required end angle. The cosine rule preserves
// the rest length of every centerline segment, including the terminal turns.
export const hairspring = {
  turns: 13,
  segments: 13 * 64,
  inner: 0.438,
  // DTK 22. Normalize the visible terminal against the tilted balance
  // rim. The fitting is partly occluded and the depth is inferred.
  outer: 2.445,
  width: 0.031,
  studRadius: 0.13,
  pinRadius: 0.075,
  base: 1.89,
  top: 1.976,
};
// DTK 22 shows the underside. The last gap at the stud and across the
// crown of the arc spans about 3.3–3.8 regular pitches. Redistribute
// the radial rise without moving either mounting point.
function hairRadius(t: number) {
  const { inner, outer, turns } = hairspring;
  const u = Math.min(1, Math.max(0, 2 * (1 - turns * (1 - t))));
  const terminal = u * u * (3 - 2 * u);
  return inner + (outer - inner) * t + 0.305 * (terminal - t * t);
}
const hairRest = Array.from({ length: hairspring.segments + 1 }, (_, i) => {
  const t = i / hairspring.segments;
  const r = hairRadius(t);
  const dr = i ? r - hairRadius((i - 1) / hairspring.segments) : 0;
  const chord =
    2 * Math.sin((Math.PI * hairspring.turns) / hairspring.segments);
  return {
    r,
    bow: 16 * t * t * (1 - t) * (1 - t),
    length2: dr * dr + r * (r - dr) * chord * chord,
  };
});
export function balanceRibbon(
  angle: number,
  vertices = new Float32Array(12 * hairRest.length)
) {
  const { inner, width, turns, base, top } = hairspring;
  const step = (bow: number, write: boolean) => {
    // Clockwise outward from the caseback. Solve in the winding
    // direction, then reflect Y and reverse the two ribbon edges so
    // the collet still follows the staff and the normals face out.
    let a = -angle,
      last = inner;
    for (let i = 0; i < hairRest.length; i++) {
      const rest = hairRest[i],
        r = rest.r + bow * rest.bow;
      if (i)
        a +=
          2 *
          Math.asin(
            Math.sqrt((rest.length2 - (r - last) ** 2) / (4 * r * last))
          );
      if (write) {
        const x = Math.cos(a),
          y = -Math.sin(a);
        for (let j = 0; j < 4; j++) {
          const k = i * 12 + 3 * j,
            rim = r + (j === 1 || j === 2 ? -width : width) / 2;
          vertices[k] = rim * x;
          vertices[k + 1] = rim * y;
          vertices[k + 2] = j < 2 ? base : top;
        }
      }
      last = r;
    }
    return a - tau * turns;
  };
  // The end angle decreases monotonically with outward bow.
  let lo = -0.35,
    hi = 0.35;
  for (let i = 0; i < 28; i++) {
    const mid = (lo + hi) / 2;
    if (step(mid, false) > 0) lo = mid;
    else hi = mid;
  }
  step((lo + hi) / 2, true);
  return vertices;
}

export function ribbonIndices(segments: number) {
  const indices: number[] = [];
  for (let i = 0; i < segments; i++) {
    for (let j = 0; j < 4; j++) {
      const a = 4 * i + j,
        b = 4 * i + ((j + 1) % 4);
      indices.push(a, b + 4, b, a, a + 4, b + 4);
    }
  }
  const end = segments * 4;
  indices.push(0, 1, 2, 0, 2, 3, end, end + 2, end + 1, end, end + 3, end + 2);
  return indices;
}

// A spring of fixed length winds from the barrel wall onto the arbor.
// A transition joins two tightly packed Archimedean spirals. Its position
// is solved from length. The going train gives 43/6 h per revolution.
// Dimensions, free bend and winding ratio are illustrative.
export const springSpec = {
  inner: 0.721,
  outer: 5.019,
  // The open barrel at 2:30–33 shows twelve packed ridges on each
  // side. Their first-to-last diameter ratio is 0.729–0.734. The
  // footage does not establish reserve, length or the inner bend.
  relaxedTurns: 14.5,
  pitch: 0.1225,
  width: 0.078,
  // The open drum constrains radial pitch. The axial strip and eye
  // widths are estimates within the cover and floor of the model.
  bottom: -1.205,
  top: 0.065,
  eyeBottom: -0.737,
  eyeTop: -0.403,
  // Keep the free transition inside all twelve ridges on both
  // sides at the reference wind. The hidden bend remains inferred.
  free: 2.25,
  length: 55.5 * tau,
  segments: 23 * 64,
  // Illustrative deflection for lifting the steel strip off its hooks.
  endLift: 0.03,
};
export function springRadius(turn: number, turns: number, knee: number) {
  const { inner, outer, pitch, free } = springSpec;
  return (
    inner +
    pitch * turn +
    (outer - inner - pitch * turns) *
      ease(turn, knee - free / 2, knee + free / 2)
  );
}
export function springProfile(level: number) {
  const { inner, outer, pitch, free, length } = springSpec;
  const turns =
    springSpec.relaxedTurns + capacity * Math.max(0, Math.min(1, level));
  const jump = outer - inner - pitch * turns;
  let knee =
    turns - (length / tau - turns * (inner + (pitch * turns) / 2)) / jump;
  // Correct the circumferential integral for the slope in the free span.
  for (let pass = 0; pass < 3; pass++) {
    let correction = 0;
    for (let i = 0; i < 64; i++) {
      const u = (i + 0.5) / 64;
      const r = springRadius(knee + (u - 0.5) * free, turns, knee);
      const dr = pitch + (jump * 6 * u * (1 - u)) / free;
      correction += ((Math.hypot(tau * r, dr) - tau * r) * free) / 64;
    }
    knee =
      turns -
      ((length - correction) / tau - turns * (inner + (pitch * turns) / 2)) /
        jump;
  }
  return { turns, knee };
}

// The two terminal eyes keep their lengths as the middle of the strip
// coils. These hidden fittings illustrate positive attachment in a
// hand-wound barrel. Their profiles are inferred, not measured on a 3861.
const eyeStarts = [2, springSpec.segments - 6];
const eyeSections = 5;
const stripStations = springSpec.segments + 1;
const endSpan = 8;
const innerStep = 0.045 / tau;
const outerStep = 0.012 / tau;
export const springDatum = initialClock(36).preload;
export function hookRegistration(preload: number) {
  // Each demonstration assembles its own initial reserve. The hook
  // stays indexed to that arbor throughout subsequent wind and run.
  return (springDatum - preload) * tau;
}

export function mainspringIndices() {
  const faces: number[] = [];
  const cuts = new Map<number, number>();
  for (const [eye, start] of eyeStarts.entries()) {
    const first = 4 * (stripStations + eye * eyeSections);
    const last = first + 4 * (eyeSections - 1);
    for (let k = 0; k < eyeSections; k++) cuts.set(start + k, first + 4 * k);
    faces.push(
      first,
      first + 2,
      first + 1,
      first,
      first + 3,
      first + 2,
      last,
      last + 1,
      last + 2,
      last,
      last + 2,
      last + 3
    );
  }
  const quad = (a: number, b: number, c: number, d: number) =>
    faces.push(a, c, d, a, b, c);
  for (let i = 0; i < springSpec.segments; i++) {
    const x = 4 * i,
      y = x + 4;
    const left = cuts.get(i),
      right = cuts.get(i + 1);
    quad(x, y, y + 1, x + 1);
    quad(x + 2, y + 2, y + 3, x + 3);
    if (left !== undefined && right !== undefined) {
      quad(left + 1, right + 1, right, left);
      quad(left + 3, right + 3, right + 2, left + 2);
    }
    // Split the adjoining face into a fan so there are no T junctions
    // along the shoulder of either window.
    for (const side of [1, 3]) {
      const a = x + side,
        b = y + side,
        c = y + ((side + 1) % 4),
        d = x + ((side + 1) % 4);
      const low = side,
        high = (side + 1) % 4;
      if (left !== undefined && right !== undefined) {
        quad(a, b, right + low, left + low);
        quad(left + high, right + high, c, d);
      } else if (left !== undefined) {
        faces.push(
          b,
          c,
          d,
          b,
          d,
          left + high,
          b,
          left + high,
          left + low,
          b,
          left + low,
          a
        );
      } else if (right !== undefined) {
        faces.push(
          a,
          b,
          right + low,
          a,
          right + low,
          right + high,
          a,
          right + high,
          c,
          a,
          c,
          d
        );
      } else quad(a, b, c, d);
    }
  }
  const end = 4 * springSpec.segments;
  faces.push(0, 1, 2, 0, 2, 3, end, end + 2, end + 1, end, end + 3, end + 2);
  return faces;
}
export function mainspringRibbon(
  level: number,
  vertices = new Float32Array(
    12 * (stripStations + eyeSections * eyeStarts.length)
  ),
  release = 0
) {
  const { turns, knee } = springProfile(level);
  const { segments, width } = springSpec;
  for (let i = 0; i <= segments; i++) {
    const turn =
      i <= endSpan
        ? i * innerStep
        : segments - i <= endSpan
          ? turns - (segments - i) * outerStep
          : endSpan * innerStep +
            ((turns - endSpan * (innerStep + outerStep)) * (i - endSpan)) /
              (segments - 2 * endSpan);
    const angle = (turn - turns) * tau;
    const x = Math.cos(angle),
      y = Math.sin(angle);
    // Clear both lugs radially before separating the stack. Keep the
    // angular positions of the eyes fixed until the hooks clear them.
    const lift = release * springSpec.endLift;
    const r =
      springRadius(turn, turns, knee) +
      lift * (ease(-angle, 0.1, 0.32) - ease(turn * tau, 0.48, 1.12));
    const lo = r - width / 2,
      hi = r + width / 2;
    const k = i * 12;
    vertices[k] = vertices[k + 9] = lo * x;
    vertices[k + 1] = vertices[k + 10] = lo * y;
    vertices[k + 3] = vertices[k + 6] = hi * x;
    vertices[k + 4] = vertices[k + 7] = hi * y;
    vertices[k + 2] = vertices[k + 5] = springSpec.bottom;
    vertices[k + 8] = vertices[k + 11] = springSpec.top;
  }
  let pos = 12 * stripStations;
  for (const start of eyeStarts) {
    for (let i = start; i < start + eyeSections; i++) {
      for (let j = 0; j < 4; j++) {
        vertices[pos++] = vertices[12 * i + 3 * j];
        vertices[pos++] = vertices[12 * i + 3 * j + 1];
        vertices[pos++] = j < 2 ? springSpec.eyeBottom : springSpec.eyeTop;
      }
    }
  }
  return vertices;
}
