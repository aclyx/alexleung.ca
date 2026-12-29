// Compare identified lands rather than the closest vertex in the group.
// Pixel space is local to each crop. The two fitted anchors never score.
import fs from "node:fs";

import {
  initialClock,
  innerGuide,
  keyless,
  pivots as p,
  pose,
  switchHead,
} from "../../../src/features/moonwatch/mechanism.ts";

const b = fs.readFileSync("public/assets/moonwatch/movement.glb");
const gltf = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)));
const part = (key) => gltf.nodes.find((n) => n.name === key);
const fitting = (key, i) => {
  // Fittings are local to their exported groups. The fixed screws of the
  // setting bridge share the offset origin at the spring's root.
  const group = part(key);
  const { x, y } = group.extras.fittings[i];
  const [u, v] = group.matrix?.slice(12, 14) ?? [0, 0];
  return [x + u, y + v];
};
const offset = ([x, y], [u, v], a = 0) => [
  x + u * Math.cos(a) - v * Math.sin(a),
  y + u * Math.sin(a) + v * Math.cos(a),
];
const ready = pose(initialClock(36));
const point = {
  ...p,
  guide: innerGuide,
  tip: ready.translation.pawl,
  post: offset(ready.translation.pawl, [1.12, -0.68], ready.rotation.pawl),
  screw: offset(p.hourSwitch, switchHead, ready.rotation.hourSwitch),
  keyA: fitting("settingBridge", 0),
  keyB: fitting("settingBridge", 1),
  foot: fitting("hourBridge", 0),
  wing: fitting("hourBridge", 1),
  dialA: fitting("dialSupport", 0),
  dialC: fitting("dialSupport", 1),
  dialB: fitting("dialSupport", 2),
  wind: part("windingPinion").matrix.slice(12, 14),
  slide: part("slidingPinion").matrix.slice(12, 14),
  click: part("click").matrix.slice(12, 14),
  crown: keyless.crownAxis,
  clutch: ready.coupling,
};
const old = {
  ...point,
  hourSwitch: [9.2, -2.84],
  screw: [7.25004, -7.30048],
  click: [-0.92, -13.3928074289],
  tip: [-5.36, -5.14],
  post: [-4.27168, -5.86963],
  wind: [-13.135, 0],
  slide: [-9.5, 0],
  crown: [-11.38, 0],
  dialA: [5.95, 8.81],
  dialB: [-2.69, 9.72],
  dialC: [6.7, -3.08],
  keyA: [-6.86, 3.62],
  keyB: [-7.7, -3.52],
  foot: [2.14, -11.26],
  wing: [-9.24, -7.32],
};
const rear = ["cam", "operating", "guide", "center", "resetTrip", "brake"];
const face = ["center", "hourRecorder"];
const plate = {
  cam: [341, 126],
  guide: [534, 146],
  operating: [684, 160],
  resetTrip: [471, 82],
  center: [451, 316],
  counter: [604, 228],
  fourth: [293, 410],
  brake: [379, 211],
  tip: [498, 149],
  post: [462, 148],
  clutch: [309, 275],
  balance: [505, 512],
};
const second = {
  cam: [174, 118],
  guide: [351, 236],
  operating: [488, 324],
  resetTrip: [330, 134],
  center: [166, 372],
  brake: [164, 219],
  tip: [325, 222],
  post: [291, 201],
  clutch: [60, 247],
};
const records = [
  ["dtk12", "rear", rear, plate],
  ["BV118", "rear", rear, second],
  [
    "BV118-frozen",
    "rear",
    rear,
    {
      cam: [175, 156],
      guide: [356, 276],
      operating: [493, 355],
      resetTrip: [334, 172],
      center: [165, 410],
      brake: [163, 259],
      tip: [323, 259],
      post: [294, 239],
    },
  ],
  [
    "BV120",
    "rear",
    ["guide", "operating", "brake", "center"],
    {
      guide: [360, 87],
      operating: [497, 169],
      brake: [175, 65],
      center: [180, 220],
      tip: [332, 75],
      post: [300, 54],
    },
  ],
  [
    "dtk0",
    "front",
    face,
    {
      center: [440, 318],
      hourRecorder: [370, 485],
      dialA: [377, 68],
      dialB: [583, 126],
      dialC: [245, 364],
      barrel: [449, 505],
      wing: [630, 594],
      keyB: [647, 485],
      foot: [266, 601],
      hourSwitch: [184, 294],
      screw: [186, 423],
      hourLock: [239, 495],
    },
  ],
  [
    "dtk0-repeat",
    "front",
    face,
    {
      center: [391, 283],
      hourRecorder: [330, 431],
      dialA: [336, 61],
      dialB: [518, 113],
      dialC: [217, 324],
      barrel: [399, 450],
      wing: [561, 527],
      keyB: [575, 432],
      keyA: [561, 262],
      foot: [236, 535],
      hourSwitch: [163, 261],
      screw: [166, 376],
      hourLock: [213, 441],
    },
  ],
  [
    "BV488",
    "front",
    face,
    {
      center: [395, 238],
      hourRecorder: [403, 359],
      hourSwitch: [214, 294],
      screw: [256, 377],
      hourLock: [324, 401],
    },
  ],
  [
    "BV489",
    "front",
    face,
    {
      center: [385, 202],
      hourRecorder: [393, 313],
      dialA: [260, 64],
      dialB: [407, 46],
      dialC: [273, 278],
      barrel: [446, 303],
      wing: [577, 304],
      keyB: [551, 241],
      hourSwitch: [208, 254],
      screw: [250, 334],
      hourLock: [313, 357],
    },
  ],
  [
    "dtk30",
    "front",
    ["center", "barrel", "fourth", "third"],
    {
      center: [369, 317],
      barrel: [281, 246],
      fourth: [472, 270],
      third: [413, 262],
      crown: [244, 367],
      click: [336, 167],
    },
  ],
  [
    "dtk31",
    "rear",
    ["center", "barrel", "fourth", "third"],
    {
      center: [404, 282],
      barrel: [360, 133],
      third: [303, 310],
      fourth: [280, 399],
      wind: [594, 144],
      slide: [560, 169],
    },
  ],
  [
    "dtk34",
    "rear",
    ["center", "barrel", "fourth", "third"],
    {
      center: [405, 298],
      barrel: [369, 168],
      third: [307, 322],
      fourth: [281, 398],
      wind: [604, 144],
      slide: [564, 178],
      intermediate: [328, 463],
      balance: [472, 458],
    },
  ],
  [
    "BV143",
    "rear",
    ["center", "barrel", "fourth", "third"],
    {
      center: [399, 164],
      barrel: [446, 89],
      fourth: [297, 175],
      third: [343, 151],
      intermediate: [290, 218],
      balance: [361, 277],
      wind: [555, 184],
      slide: [527, 180],
    },
  ],
  [
    "BV148",
    "rear",
    ["center", "barrel"],
    {
      center: [324, 235],
      barrel: [374, 160],
      fourth: [230, 255],
      intermediate: [221, 290],
    },
  ],
];
const sub = ([a, b], [c, d]) => [a - c, b - d];
const dist = (a, b) => Math.hypot(...sub(a, b));
function fit(keys, side, observed) {
  const mean = (src) =>
    [0, 1].map((i) => keys.reduce((s, k) => s + src[k][i], 0) / keys.length);
  const origin = mean(point),
    camera = mean(observed),
    hand = side === "rear" ? -1 : 1;
  let a = 0,
    b = 0,
    den = 0;
  for (const k of keys) {
    const [x, y] = sub(point[k], origin),
      [u, v] = sub(observed[k], camera);
    a += x * u + hand * y * v;
    b += x * v - hand * y * u;
    den += x * x + y * y;
  }
  const project = (pt) => {
    const [x, y] = sub(pt, origin);
    return [
      camera[0] + (a * x - hand * b * y) / den,
      camera[1] + (b * x + hand * a * y) / den,
    ];
  };
  const rms = Math.sqrt(
    keys.reduce((s, k) => s + dist(project(point[k]), observed[k]) ** 2, 0) /
      keys.length
  );
  return { project, rms };
}
const rows = [];
for (const [id, side, keys, obs] of records) {
  const { project, rms } = fit(keys, side, obs);
  for (const [k, xy] of Object.entries(obs)) {
    if (keys.includes(k)) continue;
    const pred = project(point[k]),
      prev = project(old[k]);
    // Also withhold each pair of control points in turn, when possible.
    let spread = 0;
    if (keys.length >= 4)
      for (let i = 0; i < keys.length; i++)
        for (let j = i + 1; j < keys.length; j++) {
          const subset = keys.filter((_, n) => n !== i && n !== j);
          spread = Math.max(
            spread,
            dist(pred, fit(subset, side, obs).project(point[k]))
          );
        }
    rows.push([
      id,
      side,
      k,
      keys.join("+"),
      ...xy,
      ...prev,
      ...pred,
      dist(xy, prev),
      dist(xy, pred),
      rms,
      keys.length >= 4 ? spread : "",
    ]);
  }
}
console.log(
  "source,side,landmark,anchors,x,y,old_x,old_y,new_x,new_y,old_px,new_px,fit_rms_px,max_leave_two_shift_px"
);
for (const row of rows)
  console.log(
    row.map((x) => (typeof x === "number" ? x.toFixed(3) : x)).join(",")
  );
