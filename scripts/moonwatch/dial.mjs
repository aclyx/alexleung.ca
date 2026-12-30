import {
  BufferGeometry,
  Float32BufferAttribute,
  LatheGeometry,
  Path,
  Shape,
  Vector2,
  Vector3,
} from "three";

import {
  centerHandRise,
  handLevels,
  handProfile,
  registers,
  tau,
  dialScale as u,
} from "../../src/features/moonwatch/mechanism.ts";
import {
  add,
  cannonProfile,
  disc,
  omegaMark,
  part,
  registerPostRadius,
  ring,
  slab,
  slabGeometry,
} from "./geometry.mjs";

// Front faces point towards -Z. All centers stay in the movement's
// coordinates. Only the printed artwork is mirrored for the dial view.
function plate(outer, aperture, z, thickness, finish) {
  const outline = new Shape();
  outline.absarc(0, 0, outer * u, 0, tau, false);
  for (const [x, y, r] of [
    [0, 0, 1.155],
    ...registers.map(({ axis }) => [...axis, aperture]),
  ]) {
    const bore = new Path();
    bore.absarc(x, y, r, 0, tau, true);
    outline.holes.push(bore);
  }
  slab(outline, z, thickness, finish, 0.01, 0, 0, 0, 72);
}

export function dial() {
  part("subplate", -2.67, [0, 0], 0, "dial");
  plate(205, 0.19, -3.31, 0.055, "white");
  part("dial", -3.08);
  omegaMark(0.55, -3.77, 0.14, "rhodium", 130 * u, 0, true);
  plate(171, 62.65 * u, -3.63, 0.3, "lacquer");
  ring(0, 0, -3.49, 211.35 * u, 170.85 * u, 0.16, "lacquer", 0.027);
  ring(0, 0, -3.61, 171.4 * u, 170.6 * u, 0.11, "lacquer", 0.016);
  for (const { axis } of registers) {
    ring(...axis, -3.62, 62.83 * u, 61.5 * u, 0.3, "rhodium", 0.04);
    ring(...axis, -3.39, 61.53 * u, 60.8 * u, 0.07, "rhodium", 0.02);
  }
  // Polished batons bridge the step. Twin round plots flank twelve.
  for (let i = 0; i < 12; i++) {
    const a = (i * tau) / 12;
    const baton = (w, from, to, z, h, material) =>
      slab(
        [
          [-w, from],
          [w, from],
          [w, to],
          [-w, to],
        ].map(([x, y]) => [u * x, u * y]),
        z,
        h,
        material,
        0.012,
        0,
        0,
        a
      );
    // The three batons beside the registers end about two catalogue
    // pixels farther out. Their outer edges and luminous plots line up.
    const inner = [3, 6, 9].includes(i) ? 159.4 : 157.3;
    baton(3.65, inner, 204.5, -3.737, 0.108, "rhodium");
    baton(3.25, 196.8, 203.7, -3.754, 0.019, "lume");
  }
  for (const x of [-10.5, 10.5]) {
    disc(x * u, 163.5 * u, -3.717, 4.5 * u, 0.088, "rhodium");
    disc(x * u, 163.5 * u, -3.745, 3.25 * u, 0.03, "lume");
  }

  part("bezel", -2.97, [0, 0], 0, "dial");
  ring(0, 0, -4.14, 16.97, 15.32, 1.02, "dark", 0.2);
  ring(0, 0, -4.82, 17.33, 15.85, 1.15, "steel", 0.15);
  ring(0, 0, -4.95, 19.81, 16.89, 1.53, "polish", 0.15);
  ring(0, 0, -5.02, 19.59, 17.06, 0.22, "ceramic", 0.055);
  ring(0, 0, -4.28, 16.53, 16.08, 0.23, "dark");
  ring(0, 0, -3.59, 15.43, 15.31, 0.27, "polish");

  // Each hand carries a hollow collet over the end of its own staff.
  // These are illustrative seats. Allow a small radial gap between the
  // tessellated surfaces, as on the friction fit inside the cannon.
  for (const { id, axis } of registers) {
    part(id, -3.32, axis, 0, "dial");
    // Dark bevel keeps the polished hand legible against white lacquer.
    hand(
      [
        [-1.92, -7],
        [1.92, -7],
        [1.92, 48],
        [0.64, 56],
        [-0.64, 56],
        [-1.92, 48],
      ],
      -3.805,
      0.036,
      "dark"
    );
    hand(handProfile(id), -3.825, 0.052, "rhodium");
    // Retain the 28-sided profile and bevel when widening the three
    // polished hubs. The pin and socket keep their own radii (DIAL-FIT).
    ring(0, 0, -3.86, 0.65, 0, 0.09, "chrome", 0.036, 28);
    ring(
      0,
      0,
      -3.782,
      0.21,
      registerPostRadius + 0.0005,
      0.16,
      "steel",
      0.005,
      120
    );
    disc(0, 0, -3.886, 0.24, 0.035, "steel");
    disc(0, 0, -3.899, 0.092, 0.018, "dark");
  }
  for (const [id, z] of [
    ["hour", handLevels.hour],
    ["minute", handLevels.minute],
  ]) {
    const profile = handProfile(id);
    const l = Math.max(...profile.map(([, y]) => y));
    const w = Math.max(...profile.map(([x]) => x));
    part(id, -3.45, [0, 0], 0, "dial");
    // The forward band sets the through clearance of the hour hub.
    // Keep even the bevel of the blade root outside its through hole.
    const hourEye = cannonProfile.forward + 0.02;
    const root = id === "hour" ? (hourEye + 0.01) / u : 8;
    hand(
      profile.map(([x, y]) => [x, Math.max(y, root)]),
      z,
      0.1,
      "rhodium",
      id
    );
    // The photo fit calls for 0.40 model mm more bare metal at both
    // points. Keep the insert root, one-unit taper and blade bend.
    const insertTip = l - 12 - 0.4 / u;
    hand(
      [
        [-w * 0.42, 31],
        [-w * 0.42, insertTip - 1],
        [0, insertTip],
        [w * 0.42, insertTip - 1],
        [w * 0.42, 31],
      ],
      z - 0.023,
      0.023,
      "lume",
      id
    );
    if (id === "hour") {
      ring(0, 0, z - 0.04, 1.44, hourEye, 0.157, "rhodium", 0.045, 96);
      ring(
        0,
        0,
        -3.97 - centerHandRise,
        1.19,
        1.0975,
        0.11,
        "steel",
        0.005,
        192
      );
    } else {
      // Seat the longer cannon inside the minute hub. Preserve the
      // visible top, outside bevel and blade height.
      // The sweep socket can enter the cap as the staff rises. Allow
      // the same 0.030 radial clearance around the 0.160 socket as
      // previously allowed around the bare staff. The bore is inferred.
      const cap = new LatheGeometry(
        [
          [0.19, -4.338],
          [1.105, -4.338],
          [1.15, -4.293],
          [1.15, -4.226],
          [1.105, -4.181],
          [0.595, -4.181],
          [0.595, -4.287],
          [0.19, -4.287],
          [0.19, -4.338],
        ].map(([r, h]) => new Vector2(r, h - centerHandRise)),
        39
      );
      // Match the turned annuli on the other hands. Smooth lathe
      // normals would round off the broad flat and its outside edge.
      const normal = cap.getAttribute("normal");
      const { points, segments } = cap.parameters;
      for (let i = 0; i < normal.count; i++) {
        const edge = i % points.length;
        const a = (tau * Math.floor(i / points.length)) / segments;
        if (edge < 2) normal.setXYZ(i, 0, -1, 0);
        else if (edge < 4) normal.setXYZ(i, Math.sin(a), 0, Math.cos(a));
        else if (edge < 8) normal.setXYZ(i, 0, 1, 0);
        else normal.setXYZ(i, -Math.sin(a), 0, -Math.cos(a));
      }
      add(cap.rotateX(Math.PI / 2), "rhodium");
      ring(
        0,
        0,
        -4.292 - centerHandRise,
        0.62,
        0.5355,
        0.163,
        "steel",
        0.005,
        192
      );
    }
  }
  part("sweep", -3.45, [0, 0], 0, "dial");
  // In the catalogue image the chronograph is stopped near 37 s.
  // The lume sits on the long pointer. A narrow needle continues beyond
  // it to the seconds track. The short opposite end is solid metal.
  hand(handProfile("sweep"), handLevels.sweep, 0.09, "rhodium", "sweep");
  hand(
    [
      [0, 116],
      [4.82, 122],
      [0, 145],
      [-4.82, 122],
    ],
    -4.559 - centerHandRise,
    0.019,
    "lume"
  );
  ring(0, 0, -4.468 - centerHandRise, 0.16, 0.0975, 0.096, "steel", 0.005, 120);
  disc(0, 0, -4.585 - centerHandRise, 0.67, 0.13, "polish");
  disc(0, 0, -4.62 - centerHandRise, 0.39, 0.038, "steel");
  disc(0, 0, -4.638 - centerHandRise, 0.242, 0.025, "chrome");
  disc(0, 0, -4.647 - centerHandRise, 0.09, 0.012, "dark");
}
// The 3861 oblique comparison in WebChronos 66767/2 shows both long
// pointers turning down. These drops are estimates for the steel .004.
// The luminous insert and blade use exactly the same bending stations.
function hand(points, z, h, finish, id) {
  const outline = points.map(([x, y]) => [x * u, y * u]);
  if (id !== "minute" && id !== "sweep") {
    slab(outline, z, h, finish, 0.006);
    return;
  }
  const { geo, bevel } = slabGeometry(outline, h, 0.006);
  const end = Math.max(...handProfile(id).map(([, y]) => y));
  const drop = id === "minute" ? 0.24 : 0.32;
  const start = 150;
  // Linear interpolation within each strip keeps coincident surfaces
  // together even when their original tessellations differ.
  function height(y) {
    const r = Math.max(0, y / u - start);
    const a = Math.floor(r / 4) * 4;
    return (drop * (a * a + (r - a) * (2 * a + 4))) / (end - start) ** 2;
  }
  const stations = Array.from({ length: 14 }, (_, i) => (start + 4 * i) * u);
  const p = geo.attributes.position;
  const out = [];
  // A flat extrusion has triangles reaching from the hub to the tip.
  // Slice them across the blade first so the bevel follows both faces.
  function emit(poly) {
    for (let i = 2; i < poly.length; i++) {
      for (const v of [poly[0], poly[i - 1], poly[i]])
        out.push(v.x, v.y, v.z + height(v.y));
    }
  }
  for (let i = 0; i < p.count; i += 3) {
    let face = [0, 1, 2].map((j) =>
      new Vector3().fromBufferAttribute(p, i + j)
    );
    for (const y of stations) {
      if (face.every((a) => a.y <= y)) break;
      if (face.every((a) => a.y >= y)) continue;
      const low = [],
        high = [];
      for (const [j, a] of face.entries()) {
        const b = face[(j + 1) % face.length];
        if (a.y <= y) low.push(a);
        if (a.y >= y) high.push(a);
        if ((a.y - y) * (b.y - y) < 0) {
          const hit = a.clone().lerp(b, (y - a.y) / (b.y - a.y));
          low.push(hit);
          high.push(hit);
        }
      }
      emit(low);
      face = high;
    }
    emit(face);
  }
  const bent = new BufferGeometry();
  bent.setAttribute("position", new Float32BufferAttribute(out, 3));
  bent.computeVertexNormals();
  add(bent, finish, 0, 0, z + bevel);
}
