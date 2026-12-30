// Measure the exported asset, including the actual screw caps, rather than
// reusing the generator's pivot table as the observation.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

import {
  Box3,
  DoubleSide,
  FrontSide,
  Raycaster,
  Triangle,
  Vector3,
} from "three";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

import {
  addendum,
  advance,
  backOffset,
  bladeStud,
  couplingCenter,
  dialScale,
  dogFace,
  escapeLevels,
  rearSeat as flatDistance,
  initialClock,
  innerGuide,
  keyless,
  minuteSeatAngle,
  minutesEdge,
  pawlPivot,
  pivots,
  plunger,
  pose,
  push,
  pusherDirection,
  rearContact,
  rearSeatAngle,
  secondsEdge,
  startTravel,
  trainLevels,
  trainPinions,
} from "../../src/features/moonwatch/mechanism.ts";
import { control, original, viewer } from "./pack.mjs";
import { compareScenes } from "./verify-viewer.mjs";

async function load(path) {
  const bytes = await readFile(path);
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  return loader.parseAsync(
    bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength),
    ""
  );
}

const exact = process.argv.includes("--exact");
const file = exact
  ? control
  : process.argv.includes("--viewer")
    ? viewer
    : original;
const model = await load(file);
if (file !== original) compareScenes(await load(original), model, exact);
const { scene } = model;
scene.updateMatrixWorld();

// R72 regression dimensions in model mm. Float32 rounding at this scale
// is below 0.000002 mm. Allow 0.00001 for transformed planar surfaces.
function nearSurface(actual, expected, label, tolerance = 1e-5) {
  assert(
    Math.abs(actual - expected) < tolerance,
    `${label}: ${actual} expected ${expected}`
  );
}

function axialHit(meshes, [x, y], up = false) {
  const ray = new Raycaster(
    new Vector3(x, y, up ? 0 : 4),
    new Vector3(0, 0, up ? 1 : -1)
  );
  const hit = ray.intersectObjects(meshes, false)[0];
  assert(hit, "Missing surface at " + [x, y]);
  return hit;
}

function checkSplitEye() {
  const bridge = scene.getObjectByName("bridge");
  const eye = scene.getObjectByName("arm");
  const pin = bridge.children.filter((m) => m.userData.seat === "arm");
  assert.deepEqual(pin.map((m) => m.material.name).sort(), [
    "black",
    "dark",
    "polish",
    "steel",
  ]);
  assert(pin.every((m) => m.userData.fixed === true && !m.userData.contact));
  const at = (r) => [
    eye.position.x - r * Math.sin(-0.748),
    eye.position.y + r * Math.cos(-0.748),
  ];
  const groove = axialHit(pin, at(0));
  assert.equal(groove.object.material.name, "black");
  nearSurface(groove.point.z, 2.283, "Pivot groove floor");
  for (const sign of [-1, 1]) {
    const flat = axialHit(pin, at(sign * 0.25));
    const rim = axialHit(eye.children, at(sign * 0.85));
    assert.equal(flat.object.material.name, "polish");
    assert.equal(rim.object.material.name, "brushed");
    nearSurface(flat.point.z, 2.37, "Pivot head flat");
    nearSurface(rim.point.z, 2.383, "Split eye face");
    nearSurface(rim.point.z - flat.point.z, 0.013, "Pivot recess");
    nearSurface(flat.point.z - groove.point.z, 0.087, "Pivot slot depth");
  }
  const screw = axialHit(
    scene.getObjectByName("levers").children,
    [7.155, -4.32]
  );
  assert.equal(screw.object.userData.contact, "carrierScrew");
  assert.equal(screw.object.userData.fixed, true);
}

function checkOperatingSurfaces() {
  const lever = scene.getObjectByName("upperLever");
  const pawl = scene.getObjectByName("pawl");
  const blade = lever.children.filter((m) => m.material.name === "brushed");
  const web = pawl.children.filter((m) => m.material.name === "brushed");
  const shoe = lever.children.filter((m) => m.userData.seat === "bridge");
  const link = shoe.filter((m) => m.material.name === "steel");
  const steel = lever.children.filter(
    (m) => m.material.name === "steel" && !m.userData.seat
  );
  assert.deepEqual(shoe.map((m) => m.material.name).sort(), [
    "polish",
    "steel",
  ]);
  assert(
    lever.children.every((m) => !m.userData.fixed),
    "Shoe and blade move together"
  );
  assert.equal(blade.length, 1);
  assert.equal(web.length, 1);
  assert.equal(steel.length, 1);
  // Resolve the two solids by their indexed triangle ranges, in either
  // order. The pusher lies entirely at positive Y and the fork at negative Y.
  const [mesh] = steel;
  const {
    index,
    attributes: { position },
  } = mesh.geometry;
  let start = 0;
  const boxes = mesh.userData.solidFaces.map((count) => {
    const box = new Box3();
    const end = start + 3 * count;
    for (; start < end; start++) {
      box.expandByPoint(
        new Vector3()
          .fromBufferAttribute(position, index.getX(start))
          .applyMatrix4(mesh.matrixWorld)
      );
    }
    return box;
  });
  assert.equal(start, index.count);
  assert.equal(boxes.length, 2);
  const stud = boxes.find((b) => b.min.y > 0);
  const cup = boxes.find((b) => b.max.y < 0);
  assert(stud && cup, "Separate pusher stud and fork socket");
  nearSurface(stud.min.z, 0.852, "Stud base");
  nearSurface(stud.max.z, 2.53, "Stud top");
  nearSurface(cup.min.z, 2.168, "Socket floor");
  nearSurface(cup.max.z, 2.543, "Socket top");
  const body = new Box3().setFromObject(web[0], true);
  const plate = new Box3().setFromObject(blade[0], true);
  nearSurface(body.min.z, 2.191, "Pawl web underside");
  nearSurface(body.max.z, 2.446, "Pawl web face");
  nearSurface(plate.min.z - body.max.z, 0.084, "Blade over pawl");
  assert(cup.min.z < body.min.z && cup.max.z > body.max.z);
  // Opposing rays on common footprints prove the pieces meet laterally
  // as well as axially. The shoe separates at the bottom of the stud.
  for (const dx of [-0.1, 0.1]) {
    const point = [bladeStud[0] + dx, bladeStud[1]];
    const bottom = axialHit(steel, point, true).point.z;
    const top = axialHit(steel, point).point.z;
    nearSurface(bottom, stud.min.z, "Stud underside");
    nearSurface(top, stud.max.z, "Stud face");
    nearSurface(axialHit(link, point).point.z, bottom, "Stud to shoe link");
    nearSurface(axialHit(blade, point, true).point.z, top, "Stud to blade");
  }

  checkProngProfile(blade, steel, cup);
  checkBladeWalls(blade[0]);
}

// Test the same one-sided triangles as the viewer. A two-sided reference
// locates the first wall even if a reversed face would otherwise be culled.
function checkBladeWalls(blade) {
  assert.equal(blade.material.side, FrontSide);
  const reference = blade.clone();
  reference.material = blade.material.clone();
  reference.material.side = DoubleSide;
  const ray = new Raycaster();
  for (const [label, x, y] of [
    ["inner slot", -6.777, -4.347],
    ["outer slot", -11.394, -1.08],
    ["round bore", -12.34876, 1.73686],
  ]) {
    for (let i = 0; i < 120; i++) {
      // Offset the spokes to avoid hitting a seam between facets.
      const a = ((i + 0.37) * Math.PI) / 60;
      const direction = new Vector3(Math.cos(a), Math.sin(a), 0);
      ray.set(new Vector3(x, y, 2.645), direction);
      const wall = ray.intersectObject(reference, false)[0];
      assert(wall && wall.distance < 1.4, "Missing " + label);
      for (const z of [0, 1, -1]) {
        if (z) {
          const origin = wall.point.clone().addScaledVector(direction, -1);
          origin.z += z;
          ray.set(origin, wall.point.clone().sub(origin).normalize());
        }
        const hit = ray.intersectObject(blade, false)[0];
        assert(
          hit && hit.point.distanceTo(wall.point) < 1e-5,
          "Culled operating lever wall at " + label
        );
      }
    }
  }
  // Also check the bevels and the authored normals. Three.js can flip
  // an interpolated hit normal toward the ray, hiding a shading error.
  const {
    index,
    attributes: { position, normal },
  } = blade.geometry;
  const tri = new Triangle(),
    face = new Vector3(),
    n = new Vector3();
  for (let i = 0; i < index.count; i += 3) {
    const corners = [index.getX(i), index.getX(i + 1), index.getX(i + 2)];
    tri.setFromAttributeAndIndices(position, ...corners).getNormal(face);
    for (const j of corners)
      assert(
        n.fromBufferAttribute(normal, j).dot(face) > 0.9999,
        "Operating lever normal disagrees with winding"
      );
  }
  console.log("Operating lever plate normals and 1080 front-face wall rays");
}

function checkProngProfile(blade, steel, cup) {
  const angle = Math.atan2(
    pawlPivot[1] - innerGuide[1],
    pawlPivot[0] - innerGuide[0]
  );
  const c = Math.cos(angle),
    s = Math.sin(angle);
  const point = (u, v) => [
    pawlPivot[0] + u * c - v * s,
    pawlPivot[1] + u * s + v * c,
  ];
  for (const side of [-1, 1]) {
    const seat = point(-0.47, side * 0.1);
    nearSurface(
      axialHit(steel, seat, true).point.z,
      cup.min.z,
      "Socket underside"
    );
    const top = axialHit(steel, seat).point.z;
    nearSurface(top, cup.max.z, "Socket face");
    nearSurface(
      top - axialHit(blade, seat, true).point.z,
      0.013,
      "Socket to blade overlap"
    );
  }

  // Independent section of the exported R72 plate at half thickness.
  // u points away from the inner guide, v to the left, origin at the pawl.
  // Allow 0.001 mm for rounded samples and chord interpolation on the
  // tessellated curves. Each lateral ray starts in air, clear of the bevels.
  const section = (u, v, du, dv) => {
    const ray = new Raycaster(
      new Vector3(...point(u, v), 2.645),
      new Vector3(du * c - dv * s, du * s + dv * c, 0)
    );
    const hit = ray.intersectObject(blade[0], false)[0];
    assert(hit, "Missing prong section at " + [u, v] + " toward " + [du, dv]);
    return hit.distance;
  };
  const root = -section(0, 0, -1, 0);
  const slotCenter = -Math.hypot(
    pawlPivot[0] - innerGuide[0],
    pawlPivot[1] - innerGuide[1]
  );
  const edge = slotCenter + section(slotCenter, 0, 1, 0);
  nearSurface(root, -0.31595, "Notch root", 0.001);
  nearSurface(root - edge, 0.73869, "Slot to notch", 0.001);
  // u, half opening, outside distance on the negative and positive sides.
  for (const [u, inside, minus, plus] of [
    [-0.28, 0.14584, 0.89447, 0.96445],
    [-0.2, 0.23452, 0.89811, 0.95509],
    [-0.11, 0.28363, 0.9022, 0.94457],
    [0, 0.32606, 0.9072, 0.93171],
    [0.1, 0.36399, 0.91175, 0.92001],
    [0.24, 0.41933, 0.9007, 0.9007],
    [0.32, 0.46578, 0.87292, 0.87292],
    [0.39, 0.5328, 0.81836, 0.81836],
    [0.416, 0.57776, 0.7773, 0.7773],
  ]) {
    for (const side of [-1, 1]) {
      nearSurface(section(u, 0, 0, side), inside, "Prong inner wall", 0.001);
      nearSurface(
        1.2 - section(u, side * 1.2, 0, -side),
        side < 0 ? minus : plus,
        "Prong outside flank",
        0.001
      );
    }
  }
  for (const side of [-1, 1]) {
    for (const [v, end] of [
      [0.5, 0.3613],
      [0.6, 0.42529],
      [0.69, 0.43633],
      [0.8, 0.40462],
      [0.87, 0.32648],
    ]) {
      nearSurface(
        0.6 - section(0.6, side * v, -1, 0),
        end,
        "Rounded prong end",
        0.001
      );
    }
  }
  const ray = new Raycaster(new Vector3(), new Vector3(0, 0, -1));
  // Keep the original transverse occupancy probes as well.
  for (const v of [-0.64, 0, 0.64]) {
    ray.ray.origin.set(...point(0.24, v), 3);
    assert.equal(
      ray.intersectObjects(blade, false).length > 0,
      v !== 0,
      "Pawl notch"
    );
  }
  for (let i = -50; i <= 50; i++) {
    ray.ray.origin.set(...point(0.45, i / 50), 3);
    assert(!ray.intersectObjects(blade, false).length, "Closed prong end");
  }
}
// Fixed sections of the exported bridge in model mm. The upper ray
// sits 0.0001 below the face to avoid grazing its shared triangle edges.
function checkBridgeBevel() {
  const rim = scene
    .getObjectByName("works")
    .children.filter((mesh) => mesh.material.name === "stripes");
  for (const [y, face, bevel, wall] of [
    [2.8, -0.853558, -0.825556, -0.825556],
    [3.75, -0.925584, -0.865616, -0.837587],
    [4.5, -1.120625, -1.060237, -0.972109],
    [5.25, -1.621642, -1.556451, -1.551203],
    [6.1, -2.427493, -2.389499, -2.389499],
  ]) {
    for (const [z, x] of [
      [3.7999, face],
      [3.74, bevel],
      [3.5, wall],
    ]) {
      const ray = new Raycaster(new Vector3(0, y, z), new Vector3(-1, 0, 0));
      const hit = ray.intersectObjects(rim, false)[0];
      assert(hit, "Missing bridge edge at " + [y, z]);
      nearSurface(hit.point.x, x, "Bridge profile at " + [y, z]);
    }
  }
  // Look north at the straight side between the jewels and both returns.
  // The top moves inward. The wall and lower bevel stay on the old trace.
  const ray = new Raycaster(new Vector3(), new Vector3(0, 1, 0));
  for (const [x, face, bevel, wall, base] of [
    [-5.16, 1.313172, 1.295532, 1.277766, 1.313172],
    [-4.6, 1.516333, 1.433686, 1.345294, 1.37597],
    [-4, 1.26911, 1.120885, 0.971595, 1.005185],
    [-3, 0.598655, 0.450431, 0.30114, 0.33473],
    [-1, -0.742254, -0.890479, -1.039769, -1.006179],
    [-0.66, -1.015485, -1.116777, -1.19295, -1.163739],
    [-0.36, -1.239257, -1.253359, -1.267573, -1.239458],
  ]) {
    for (const [z, y] of [
      [3.7999, face],
      [3.786, bevel],
      [3.5, wall],
      [3.3701, base],
    ]) {
      ray.ray.origin.set(x, -3, z);
      const hit = ray.intersectObjects(rim, false)[0];
      assert(hit, "Missing bridge diagonal at " + [x, z]);
      nearSurface(hit.point.y, y, "Bridge diagonal at " + [x, z]);
    }
  }
}
checkBridgeBevel();

// The polished port and the striped deck share a wall between the two
// bevels. Check both ends of each wall so a single contact cannot hide
// a gap elsewhere. The viewer pack preserves Float32 positions exactly.
function checkSidePort() {
  const bridge = scene.getObjectByName("centerBridge");
  function profile(finish, z) {
    const points = new Set();
    const p = new Vector3();
    for (const mesh of bridge.children) {
      if (mesh.material.name !== finish) continue;
      const { position } = mesh.geometry.attributes;
      for (let i = 0; i < position.count; i++) {
        p.fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld);
        if (Math.abs(p.z - z) > 1e-6) continue;
        const r = Math.hypot(p.x - 12.16, p.y - 1.61);
        if (Math.abs(r - 0.861) < 1e-6) points.add([p.x, p.y].join());
      }
    }
    assert.equal(points.size, 80, `Side port ${finish} at ${z}`);
    return points;
  }
  const wall = profile("polish", 2.087);
  assert.deepEqual(profile("polish", 2.1), wall);
  for (const z of [2.066, 2.121]) assert.deepEqual(profile("stripes", z), wall);
}
checkSidePort();

// DTK 14 and 16–18. Cast through the detached deck independently of
// the fastener. A solid plate hidden by a head must fail this check.
function checkChronographFixing() {
  const works = scene.getObjectByName("works");
  const deck = works.children.filter(
    (mesh) => mesh.material.name === "stripes"
  );
  const steel = works.children.filter(
    (mesh) =>
      mesh.userData.contact === "chronographScrew" &&
      mesh.material.name === "steel"
  );
  const land = works.children.filter(
    (mesh) => mesh.material.name === "brushed"
  );
  const center = [-4.914, 5.103];
  const ray = new Raycaster(new Vector3(...center, 0), new Vector3(0, 0, 1));
  assert.equal(ray.intersectObjects(deck, false).length, 0, "Blocked fixing");
  assert.equal(ray.intersectObjects(land, false).length, 0, "Blocked land");
  nearSurface(
    axialHit(land, [-2.16, 4.74], true).point.z,
    1.9,
    "Round projection"
  );
  nearSurface(
    axialHit(land, [-8.14, 7.375], true).point.z,
    1.81,
    "Projection into elongated socket"
  );
  nearSurface(axialHit(land, [-7.5, 7.365], true).point.z, 2.125, "End land");
  const seats = scene.getObjectByName("jumperSeat").children;
  for (const name of ["minuteJumper", "minuteLeaf"]) {
    const { x, y } = scene.getObjectByName(name).position;
    for (const dx of [-0.09, 0.09]) {
      const point = [x + dx, y];
      nearSurface(axialHit(deck, point, true).point.z, 3.37, name + " deck");
      nearSurface(axialHit(seats, point).point.z, 3.37, name + " seat");
    }
  }
  for (const name of ["bridge", "centerBridge"]) {
    const receiver = scene.getObjectByName(name);
    assert.equal(ray.intersectObject(receiver, true).length, 0, name + " bore");
  }
  for (const sign of [-1, 1]) {
    const at = (r) => [center[0] + sign * r, center[1]];
    const low = axialHit(steel, at(0.33), true).point.z;
    const top = new Raycaster(
      new Vector3(...at(0.33), 3.41),
      new Vector3(0, 0, -1)
    );
    nearSurface(low, 1.14, "Shank inside train bridge");
    nearSurface(
      top.intersectObjects(steel, false)[0].point.z,
      3.398,
      "Shank below head"
    );
    nearSurface(axialHit(deck, at(0.65), true).point.z, 3.37, "Fixing deck");
    nearSurface(axialHit(deck, at(0.65)).point.z, 3.398, "Screw recess");
    nearSurface(axialHit(steel, at(0.65), true).point.z, 3.398, "Head contact");
    nearSurface(axialHit(land, at(0.65), true).point.z, 2.125, "Fixing land");
    nearSurface(axialHit(land, at(0.65)).point.z, 3.37, "Land meets deck");
  }
}
checkChronographFixing();

// Fixed stations along the jewel-to-screw diagonal. Cast back along
// its normal at the face, halfway down the bevel, on the straight wall
// and just above the underside. Offsets are signed model mm.
function checkCouplingCap() {
  const cap = scene
    .getObjectByName("arm")
    .children.filter((mesh) => mesh.material.name === "stripes");
  const outward = new Vector3(0.63714689, 0.7707424, 0).normalize();
  for (const [x, y, face, bevel] of [
    [4.257853, -3.530363, 0.0001, 0.042],
    [5.087689, -4.216361, -0.043741, 0.018923],
    [5.68043, -4.70636, -0.119343, -0.019971],
    [6.273171, -5.196358, -0.159709, -0.038],
    [6.717726, -5.563857, -0.159709, -0.038],
    [6.954822, -5.759857, -0.159709, -0.038],
  ]) {
    for (const [z, offset] of [
      [3.2099, face],
      [3.168, bevel],
      [3.1, 0.084],
      [2.9101, 0.0001],
    ]) {
      const start = new Vector3(x, y, z).addScaledVector(outward, 0.3);
      const ray = new Raycaster(start, outward.clone().negate());
      const hit = ray.intersectObjects(cap, false)[0];
      assert(hit, "Missing coupling cap at " + [x, y, z]);
      nearSurface(0.3 - hit.distance, offset, "Coupling cap at " + [x, y, z]);
    }
  }

  // Past the diagonal, cut the rounded end across X. The upper face
  // eases back to its original outline. The lower two rays stay put.
  for (const [y, face, bevel, wall, base] of [
    [-5.98, 6.942561, 7.070563, 7.165574, 7.081335],
    [-6.14, 6.997326, 7.082586, 7.147065, 7.061071],
    [-6.32, 6.976123, 7.027953, 7.078542, 6.984158],
    [-6.5, 6.869092, 6.920854, 6.972741, 6.869092],
  ]) {
    for (const [z, x] of [
      [3.2099, face],
      [3.168, bevel],
      [3.1, wall],
      [2.9101, base],
    ]) {
      const ray = new Raycaster(new Vector3(8, y, z), new Vector3(-1, 0, 0));
      const hit = ray.intersectObjects(cap, false)[0];
      assert(hit, "Missing coupling cap turn at " + [y, z]);
      nearSurface(hit.point.x, x, "Coupling cap turn at " + [y, z]);
    }
  }
}
checkCouplingCap();

// Use the exported lower post axes to locate each pair of upper rims.
// Their centers must agree even if the two parts are batched by finish.
function checkJumperFitting(name, center, metal) {
  const pivot = scene.getObjectByName(name).position;
  nearSurface(pivot.x, center[0], name + " X");
  nearSurface(pivot.y, center[1], name + " Y");
  const works = scene.getObjectByName("works");
  const point = new Vector3();
  for (const [finish, sides, levels] of [
    [
      "dark",
      22,
      [
        [3.8, 0.324],
        [3.826, 0.35],
        [3.839, 0.35],
        [3.865, 0.324],
      ],
    ],
    [
      metal,
      20,
      [
        [3.862, 0.2266],
        [3.8924, 0.257],
        [3.9076, 0.257],
        [3.938, 0.2266],
      ],
    ],
  ]) {
    for (const [z, expected] of levels) {
      const angles = new Set();
      for (const mesh of works.children) {
        if (mesh.material.name !== finish) continue;
        const { position } = mesh.geometry.attributes;
        for (let i = 0; i < position.count; i++) {
          point.fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld);
          if (Math.abs(point.z - z) > 1e-5) continue;
          const x = point.x - pivot.x,
            y = point.y - pivot.y;
          const radius = Math.hypot(x, y);
          if (radius < 1e-5 || radius > 0.5) continue;
          nearSurface(
            radius,
            expected,
            name + " fitting " + finish + " at " + z
          );
          angles.add(Math.atan2(y, x));
        }
      }
      // Seams repeat vertices. Check distinct directions all the way around.
      const rim = [...angles].sort((a, b) => a - b);
      assert.equal(rim.length, sides, name + " missing rim at " + z);
      rim.push(rim[0] + 2 * Math.PI);
      for (let i = 0; i < sides; i++)
        nearSurface(
          rim[i + 1] - rim[i],
          (2 * Math.PI) / sides,
          name + " rim pitch at " + z
        );
    }
  }
}
checkJumperFitting("minuteJumper", [-9.17, 2.84], "steel");
checkJumperFitting("minuteLeaf", [-5.346, 7.263], "brass");

// Fixed cross-sections of the rib spanning the runner's crescent.
// Stay inside both openings and just below the top to avoid edge hits.
function checkRunnerRib() {
  const brass = scene
    .getObjectByName("runner")
    .children.filter((mesh) => mesh.material.name === "brass");
  // Probe both radial end walls in the rest assembly, at two distances
  // from the staff. Cast from inside the opening toward the solid web.
  for (const [degrees, side] of [
    [122.82, 1],
    [-35.93, -1],
  ]) {
    const angle = (degrees * Math.PI) / 180;
    const radial = new Vector3(Math.cos(angle), Math.sin(angle), 0);
    const direction = new Vector3(-radial.y, radial.x, 0).multiplyScalar(side);
    for (const r of [1.75, 2.35]) {
      const start = radial
        .clone()
        .multiplyScalar(r)
        .setZ(2.72)
        .addScaledVector(direction, -0.25);
      const hit = new Raycaster(start, direction).intersectObjects(
        brass,
        false
      )[0];
      const label = "Runner crescent wall at " + [degrees, r];
      assert(hit, label);
      nearSurface(hit.distance, 0.25, label);
    }
  }
  // The end nearest the far wall turns inward, then opens again.
  for (const [degrees, radius] of [
    [-5.43, 2.48],
    [-13.43, 2.155],
    [-21.43, 2.48],
  ]) {
    const a = (degrees * Math.PI) / 180;
    const d = new Vector3(Math.cos(a), Math.sin(a), 0);
    const origin = d.clone().multiplyScalar(1.9).setZ(2.72);
    const hit = new Raycaster(origin, d).intersectObjects(brass)[0];
    assert(hit && Math.abs(hit.distance + 1.9 - radius) < 0.001);
  }
  const axis = new Vector3(0.7602914, 0.64958215, 0).normalize();
  for (const along of [-0.25, 0, 0.25]) {
    for (const side of [-1, 1]) {
      const normal = new Vector3(-axis.y, axis.x, 0).multiplyScalar(side);
      for (const [z, halfWidth] of [
        [2.7709, 0.1401],
        [2.67, 0.1652],
        [2.5601, 0.1401],
      ]) {
        const start = new Vector3(1.54915286, 1.35322771, z)
          .addScaledVector(axis, along)
          .addScaledVector(normal, 0.25);
        const ray = new Raycaster(start, normal.clone().negate());
        const hit = ray.intersectObjects(brass, false)[0];
        assert(hit, "Missing runner rib at " + [along, side, z]);
        nearSurface(
          0.25 - hit.distance,
          halfWidth,
          "Runner rib at " + [along, side, z]
        );
      }
    }
  }
}
checkRunnerRib();

// Inspect one closed plate at a time, keeping co-batched solids separate.
// Match the local axial limits in model mm instead of relying on mesh
// order. Joining exact Float32 positions reconnects sharp normal seams.
function checkBoreWalls() {
  const fixtures = [
    // Part, material, lower and upper faces, number of through openings.
    ["works", "stripes", 3.37, 3.8, 5],
    ["arm", "brushed", 2.164, 2.383, 2],
    ["arm", "stripes", 2.91, 3.21, 1],
    ["minuteJumper", "brushed", 2.68, 2.778, 1],
    ["heart", "brushed", 2.88, 3.11, 1],
    ["minuteHeart", "brushed", 2.88, 3.11, 1],
    ["cam", "steel", 2.35, 2.81, 3],
    ["cam", "steel", 2.82, 3.06, 1],
    ["hammer", "brushed", 3.22, 3.36, 1],
    ["brake", "steel", 2.64, 2.887, 2],
    ["brake", "brushed", 2.89, 3.13, 1],
    ["resetTrip", "brushed", 2.717, 2.878, 1],
    ["switchTail", "brushed", 2.74, 3.09, 1],
    ["dialSupport", "silver", -3.163, -3.075, 8],
  ];
  for (const [part, finish, low, high, holes] of fixtures) {
    const label = [part, finish, low].join(" ");
    let matches = 0;
    for (const mesh of scene.getObjectByName(part).children) {
      if (mesh.material.name !== finish) continue;
      const {
        index,
        attributes: { position, normal },
      } = mesh.geometry;
      let end = 0;
      for (const size of mesh.userData.solidFaces) {
        const start = end;
        end += 3 * size;
        let lo = Infinity,
          hi = -Infinity;
        for (let i = start; i < end; i++) {
          const z = position.getZ(index.getX(i));
          lo = Math.min(lo, z);
          hi = Math.max(hi, z);
        }
        if (Math.abs(lo - low) > 1e-5 || Math.abs(hi - high) > 1e-5) continue;
        matches++;
        assert.equal(mesh.material.side, FrontSide, label);
        const vertices = new Map(),
          sides = new Set();
        const triangle = new Triangle(),
          face = new Vector3(),
          n = new Vector3();
        let volume = 0;
        for (let i = start; i < end; i += 3) {
          const corners = [index.getX(i), index.getX(i + 1), index.getX(i + 2)];
          triangle
            .setFromAttributeAndIndices(position, ...corners)
            .getNormal(face);
          const { a, b, c } = triangle;
          volume += a.dot(n.crossVectors(b, c));
          const ids = corners.map((j) => {
            assert(
              n.fromBufferAttribute(normal, j).dot(face) > 0.9999,
              "Mismatched bore normal " + label
            );
            const key = [
              position.getX(j),
              position.getY(j),
              position.getZ(j),
            ].join();
            if (!vertices.has(key)) vertices.set(key, vertices.size);
            return vertices.get(key);
          });
          for (let k = 0; k < 3; k++) {
            const edge = ids[k] * position.count + ids[(k + 1) % 3];
            assert(!sides.has(edge), "Reversed bore wall " + label);
            sides.add(edge);
          }
        }
        for (const edge of sides) {
          const from = Math.floor(edge / position.count),
            to = edge % position.count;
          assert(sides.has(to * position.count + from), "Open plate " + label);
        }
        assert(volume > 0, "Inverted plate " + label);
        // Euler characteristic of a closed plate with h through holes.
        assert.equal(
          vertices.size - sides.size / 2 + size,
          2 - 2 * holes,
          "Opening count " + label
        );
      }
    }
    assert.equal(matches, 1, "Expected one pierced plate " + label);
  }
  console.log(
    "Closed bore walls and bevels on",
    fixtures.length,
    "pierced plates"
  );
}
checkBoreWalls();
checkSplitEye();
checkOperatingSurfaces();
console.log(
  "Split-eye flats and groove, stud and socket joints, pawl web and fork profile"
);

// Separated parts expose faces that are normally buried. Within one
// rigid group, two finishes on the same outward plane can fight for
// depth. Sample the centroid of each flat triangle in both directions.
// This is a rendering check. Joint clearances are tested separately.
function checkFinishes(group) {
  const planes = new Map();
  const normal = new Vector3(),
    point = new Vector3();
  group.traverse((mesh) => {
    if (!mesh.isMesh) return;
    const {
      index,
      attributes: { position },
    } = mesh.geometry;
    for (let i = 0; i < (index?.count ?? position.count); i += 3) {
      const read = (k) =>
        new Vector3()
          .fromBufferAttribute(position, index ? index.getX(k) : k)
          .applyMatrix4(mesh.matrixWorld);
      const tri = new Triangle(read(i), read(i + 1), read(i + 2));
      if (
        Math.abs(tri.a.z - tri.b.z) > 1e-5 ||
        Math.abs(tri.a.z - tri.c.z) > 1e-5 ||
        tri.getArea() < 5e-6
      )
        continue;
      const key = tri.a.z.toFixed(4) + Math.sign(tri.getNormal(normal).z);
      if (!planes.has(key)) planes.set(key, new Map());
      const faces = planes.get(key);
      const finish = mesh.material.name;
      if (!faces.has(finish)) faces.set(finish, []);
      const bounds = new Box3().setFromPoints([tri.a, tri.b, tri.c]);
      for (const [other, candidates] of faces) {
        if (other === finish) continue;
        for (const candidate of candidates) {
          if (!bounds.intersectsBox(candidate.bounds)) continue;
          if (
            tri.containsPoint(candidate.tri.getMidpoint(point)) ||
            candidate.tri.containsPoint(tri.getMidpoint(point))
          )
            assert.fail(
              group.name +
                " coplanar finishes " +
                other +
                " and " +
                finish +
                " at " +
                tri.a.z
            );
        }
      }
      faces.get(finish).push({ tri, bounds });
    }
  });
}
scene.traverse((node) => {
  if (node.userData.part) checkFinishes(node);
});
console.log("No overlapping flat finish samples within the exported groups");

// Look through a transverse slice of the assembled hand stack. The
// center arbor must extend inside the cannon tube around the runner.
function radialSpan(name, z, cx = 0, cy = 0) {
  let inner = Infinity,
    outer = 0;
  const point = new Vector3();
  scene.getObjectByName(name).traverse((mesh) => {
    if (!mesh.isMesh) return;
    const {
      attributes: { position },
      index,
    } = mesh.geometry;
    for (let i = 0; i < (index?.count ?? position.count); i += 3) {
      const radii = [];
      let low = Infinity,
        high = -Infinity;
      for (let j = i; j < i + 3; j++) {
        point
          .fromBufferAttribute(position, index ? index.getX(j) : j)
          .applyMatrix4(mesh.matrixWorld);
        low = Math.min(low, point.z);
        high = Math.max(high, point.z);
        radii.push(Math.hypot(point.x - cx, point.y - cy));
      }
      if (low <= z && z <= high) {
        inner = Math.min(inner, ...radii);
        outer = Math.max(outer, ...radii);
      }
    }
  });
  assert(inner < Infinity, name + " missing at " + z);
  return { inner, outer };
}
for (const z of [-3.16, -2.94, -2.71]) {
  const staff = radialSpan("runner", z);
  const arbor = radialSpan("center", z);
  const pipe = radialSpan("cannon", z);
  const gap = pipe.inner - arbor.outer;
  assert(
    staff.outer < arbor.inner && gap > 0 && gap < 0.001,
    "Check center friction fit at " + z
  );
}
// Resolve the steps independently on the exported solids. A thin
// wire reaches both hands but misses most of the receiving surfaces.
for (const [name, z, radius] of [
  ["runner", -5.51, 0.097],
  ["runner", -5.43, 0.133],
  ["runner", -2.52, 0.133],
  ["runner", -2.44, 0.21],
  ["runner", -0.45, 0.21],
  ["runner", 2.12, 0.21],
  ["center", -3.32, 0.372],
  ["center", -3, 0.3836],
  ["center", -2.31, 0.375],
  ["center", -1.8, 0.389],
  ["counter", -1.05, 0.129],
  ["counter", -0.99, 0.222],
  ["counter", 0.08, 0.222],
  ["counter", 1.38, 0.222],
]) {
  const { x, y } = scene.getObjectByName(name).position;
  const section = radialSpan(name, z, x, y);
  assert(Math.abs(section.outer - radius) < 0.00001, name + " shaft at " + z);
}
console.log("Stepped counter, runner and center arbor inside cannon pinion");
// Measure the exposed pipe ends separately from the full tooth rings.
// The service photograph gives proportions, not a scale in millimetres.
const cannonTip = radialSpan("cannon", -5.48).outer;
const hourLip = radialSpan("hourWheel", -5.23).outer;
const cannonRatio = cannonTip / radialSpan("cannon", -2.23).outer;
const collarRatio = hourLip / radialSpan("hourWheel", -2.44).outer;
assert(cannonRatio > 0.438 && cannonRatio < 0.538, "Cannon end width");
assert(collarRatio > 0.326 && collarRatio < 0.359, "Hour collar width");
// Bracket each of the three DTK 5 shoulders on the exported body.
// A passing lip ratio alone cannot distinguish the two short bands.
for (const [z, radius] of [
  [-5.255, 0.535],
  [-5.215, 0.65],
  [-3.96, 0.65],
  [-3.92, 0.578],
  [-3.094, 0.578],
  [-3.054, 0.658],
]) {
  nearSurface(radialSpan("cannon", z).outer, radius, "Cannon band at " + z);
}

// A static clearance at the neck can hide an assembly that cannot pass
// over its own flared lip. Test the approach along the axis as well.
const pass = new Raycaster(new Vector3(), new Vector3(0, 0, 1));
for (const [name, radius] of [
  ["hourWheel", 0.602],
  ["hourWheel", 0.663],
  ["dialSupport", hourLip + 0.02],
  ["subplate", hourLip + 0.02],
  ["dial", hourLip + 0.02],
  ["hour", cannonTip + 0.02],
  ["hour", 0.66],
  ["minute", 0.105],
]) {
  const body = scene.getObjectByName(name);
  for (let i = 0; i < 180; i++) {
    const a = (Math.PI * i) / 90;
    pass.ray.origin.set(Math.cos(a) * radius, Math.sin(a) * radius, -6.5);
    assert.equal(pass.intersectObject(body, true).length, 0, name + " passage");
  }
}
console.log(
  "Hand stack, 1440 insertion rays, pipe ratios",
  cannonRatio,
  collarRatio
);
const project = (point) => [500 + point.x / 0.027, 500 - point.y / 0.027];
const pivot = (name) =>
  project(scene.getObjectByName(name).getWorldPosition(new Vector3()));
// Isolate one screw by an approximate search window. Its measured center
// comes from the 3D bounds of its cap, including the parent transform.
function cap(name, x, y, r) {
  const bounds = new Box3();
  const point = new Vector3();
  scene.getObjectByName(name).traverse((mesh) => {
    if (mesh.material?.name !== "polish") return;
    const vertices = mesh.geometry.attributes.position;
    for (let i = 0; i < vertices.count; i++) {
      point.fromBufferAttribute(vertices, i).applyMatrix4(mesh.matrixWorld);
      const [u, v] = project(point);
      if (Math.hypot(u - x, v - y) < r) bounds.expandByPoint(point);
    }
  });
  assert(!bounds.isEmpty(), "Missing screw on " + name);
  return project(bounds.getCenter(point));
}

// Source A, after the 180-degree rotation and crop described in README.
// Rectify the rim ellipse, orient by the two register centers and put the
// central runner at (500,500). This image was used to construct the model.
function first([x, y]) {
  const dx = x - 376.5,
    dy = y - 286;
  return [
    500 + 1.78455785 * dx - 0.86696167 * dy,
    500 + 0.69323746 * dx + 1.93461616 * dy,
  ];
}
// Source B. Affine least-squares registration on six separate controls.
// The controls are excluded from the second-photo comparison below.
function second([x, y]) {
  return [
    1.88955229 * x - 0.00994651 * y - 124.032431,
    -0.06973271 * x + 1.72433933 * y - 124.004511,
  ];
}
function report(name, entries, transform, limit) {
  const distances = entries.map(([part, model, pixel]) => {
    const q = transform(pixel);
    const error = Math.hypot(q[0] - model[0], q[1] - model[1]);
    console.log(
      part.padEnd(26),
      model
        .map((v) => v.toFixed(1))
        .join(", ")
        .padEnd(16),
      q
        .map((v) => v.toFixed(1))
        .join(", ")
        .padEnd(16),
      error.toFixed(2)
    );
    return error;
  });
  const rms = Math.sqrt(
    distances.reduce((sum, v) => sum + v * v, 0) / entries.length
  );
  console.log(
    name,
    entries.length,
    "points. RMS",
    rms.toFixed(2),
    "max",
    Math.max(...distances).toFixed(2),
    "per 1000"
  );
  // Regression limits are in image space, not manufacturing tolerances.
  if (limit === null) return;
  assert(
    rms < limit && Math.max(...distances) < limit * 2,
    "Recheck the projected positions"
  );
}
// A was a construction input. Keep its original balance observation in
// the report even when a different camera constrains the oscillator.
const oldBalance = first([358, 141]);
const newBalance = pivot("balance");
const drift = Math.hypot(...oldBalance.map((v, i) => v - newBalance[i]));
console.log("Original construction balance offset per 1000", drift);
assert(drift < 21, "Construction balance displacement");
const arm = cap("arm", 690, 760, 30),
  brake = cap("brakePivot", 505, 680, 56),
  lowerLeft = cap("buttonScrews", 295, 790, 45),
  lowerRight = cap("hammerSpring", 820, 800, 36);
const construction = [
  ["Runner", pivot("runner"), [376.5, 286]],
  ["Driving wheel", pivot("drive"), [497.5, 241]],
  ["Minute counter", pivot("counter"), [257.5, 327]],
  ["Coupling", pivot("coupling"), [468, 327]],
  ["Cap screw", arm, [524, 367]],
  ["Hammer", pivot("hammer"), [389, 466]],
  ["Switching cam", pivot("cam"), [440, 429]],
  ["Brake screw", brake, [418, 364]],
  ["Chronograph bridge screw", cap("works", 318, 310, 38), [249, 234]],
  ["Balance cock screw", cap("balanceCock", 339, 71, 34), [215, 110]],
  ["Lower left screw", lowerLeft, [340, 449]],
  ["Lower right screw", lowerRight, [595, 363]],
  ["Lower lever screw", cap("supports", 855, 680, 39), [585, 306]],
];
// Keep reporting all 13 original observations. The banner projection of
// the cock screw lies outside its physical receiver. Test it independently
// against the uncased photo using the same registration as the balance.
const cockHead = construction.find(([name]) => name === "Balance cock screw");
report("Construction view", construction, first, null);
// The banner also puts the brake screw above its measured position in
// the mounted services. Keep the old score visible, and check the actual
// screw against DTK 11/12/14 and the exposed post in 23 and 28.
// brake_axes.py computes these points independently of the brake.
const other = construction.filter((row) => row !== cockHead);
report("Construction without cock screw", other, first, null);
report(
  "Construction, remaining landmarks",
  other.filter(([name]) => name !== "Brake screw"),
  first,
  4
);
const brakeAxis = [(brake[0] - 500) * 0.027, (500 - brake[1]) * 0.027];
const brakeGaps = [
  [0.07, -5.02],
  [0.08, -5.07],
  [0.1, -5.05],
  [0.04, -5.13],
  [0.02, -5.24],
].map(([x, y]) => Math.hypot(brakeAxis[0] - x, brakeAxis[1] - y));
console.log("Service brake axis gaps in model units", brakeGaps);
assert(
  Math.max(...brakeGaps) < 0.17 && brakeGaps.every((d, i) => i >= 3 || d < 0.1)
);
{
  const x = (cockHead[1][0] - 500) * 0.027,
    y = (500 - cockHead[1][1]) * 0.027;
  const miss = (x, y) =>
    Math.hypot(
      434 + (-191 * x + 3 * y) / 6.777 - 555,
      411 + (3 * x + 191 * y) / 6.777 - 734
    );
  console.log(
    "Uncased cock screw, previous and current px",
    miss(-3.672, 12.204),
    miss(x, y)
  );
  assert(
    miss(x, y) < 9 && Math.hypot(x + 4.35, y - 11.58) < 0.002,
    "Cock screw misses receiver"
  );
}
report(
  "Second view",
  [
    ["Coupling", pivot("coupling"), [415, 462]],
    ["Cap screw", arm, [448, 528]],
    ["Hammer", pivot("hammer"), [259, 583]],
    ["Brake screw", brake, [339, 482]],
    ["Lower left screw", lowerLeft, [217, 547]],
    ["Lower right screw", lowerRight, [493, 558]],
    ["Left bridge screw", cap("bridge", 208, 296, 38), [176, 253]],
    ["Intermediate screw", cap("startPivot", 249, 666, 32), [200, 466]],
  ],
  second,
  23
);
// Reverse panda rear view. Register on the minute counter, drive,
// balance cock screw and switching cam. Test the remaining landmarks.
const reversePanda = [
  ["Runner", pivot("runner"), [557, 522]],
  ["Balance", pivot("balance"), [676, 538]],
  ["Coupling", pivot("coupling"), [486, 579]],
  ["Cap screw", arm, [438, 610]],
  ["Hammer", pivot("hammer"), [384, 464]],
  ["Brake screw", brake, [465, 519]],
  ["Chronograph bridge screw", cap("works", 318, 310, 38), [644, 442]],
  ["Lower left screw", lowerLeft, [411, 425]],
  ["Lower right screw", lowerRight, [410, 660]],
  ["Lower lever screw", cap("supports", 855, 680, 39), [474, 665]],
  ["Small bridge jewel", pivot("transfer"), [590, 468]],
  ["Left bridge screw", cap("bridge", 208, 296, 38), [635, 373]],
  ["Upper right screw", cap("intermediateBridge", 877, 256, 37), [663, 655]],
];
report(
  "Reverse panda, steel",
  reversePanda,
  ([x, y]) => [
    0.200073897 * x + 2.36750028 * y - 830.561681,
    -2.22279775 * x + 0.0478191692 * y + 1702.34324,
  ],
  30
);
// Uncased oblique photo C. The chronograph bridge and the lower
// train bridge need separate registrations because of parallax.
// See README for all controls. Neither target was a control.
report(
  "C, upper bridge",
  [
    ["Small bridge jewel", pivot("transfer"), [151.5, 72.5]],
    ["Opening by the runner", cap("works", 434, 458, 23), [158.5, 86.5]],
  ],
  ([x, y]) => [
    2.63613793 * x + 2.89296552 * y - 235.83117241,
    -1.72055172 * x + 3.07613793 * y + 463.97268966,
  ],
  7
);
report(
  "C, lower plane (independent residual)",
  [["Train jewel", pivot("intermediate"), [259, 126]]],
  ([x, y]) => [
    2.58585641 * x + 3.02637314 * y - 260.11126571,
    -1.86382698 * x + 3.28120586 * y + 425.35985009,
  ],
  null
);
// Compare the exported axes to the two independent seat registrations.
// Keep source C visible above because its oblique fit disagrees with DTK.
for (const [name, target, max] of [
  ["third", [3.92585, -1.807225], 0.03],
  // DTK 34 bend with the DTK 27 escape ratio. Retain both earlier
  // observations as residual bounds. See TRAIN-BEARINGS.md.
  ["intermediate", [7.063, 3.595], 0.003],
  ["intermediate", [6.866, 3.61], 0.2],
  ["intermediate", [7.003255, 3.347415], 0.31],
]) {
  const [x, y] = pivot(name);
  const error = Math.hypot(
    (x - 500) * 0.027 - target[0],
    (500 - y) * 0.027 - target[1]
  );
  assert(error < max, name + " bearing registration " + error);
}
// Crop the 1600 x 2000 straight view at 435,608 to 730 x 730.
// Register on the drive and minute counter centers 343 px apart.
// Report the other control points separately from the aperture fits.
report(
  "Straight view, control hardware",
  [
    ["Outer guide", cap("startPivot", 78, 540, 37), [77, 398]],
    ["Reset pivot", lowerLeft, [212, 580]],
    ["Hammer", pivot("hammer"), [269, 619]],
    ["Brake", brake, [365, 504]],
    ["Switching cam", pivot("cam"), [354, 595]],
    ["Follower screw", cap("supports", 855, 680, 39), [607, 497]],
    ["Coupling", pivot("coupling"), [455, 476]],
    ["Bridge aperture", cap("works", 434, 458, 23), [320, 343]],
  ],
  ([x, y]) => [500 + ((x - 365.5) * 502) / 343, 500 + ((y - 371) * 502) / 343],
  19
);
const aperture = new Raycaster(
  new Vector3((434 - 500) * 0.027, (500 - 458) * 0.027, 4.4),
  new Vector3(0, 0, -1)
);
assert.equal(
  aperture.intersectObject(scene.getObjectByName("works"), true).length,
  0
);
for (const [a, b] of [
  ["upperPusher", "upperPusherRod"],
  ["brake", "brakePivot"],
  ["hammer", "hammerFeet"],
  ["barrel", "hourClutch"],
  ["hourRecorder", "hours"],
  ["runner", "cannon"],
  ["runner", "hourWheel"],
  ["runner", "finger"],
  ["balance", "roller"],
  ["fourth", "drive"],
  ["drive", "second"],
  ["counter", "minutes"],
  ["runner", "sweep"],
  ["runner", "minute"],
  ["runner", "hour"],
]) {
  assert.deepEqual(pivot(a), pivot(b));
}

// Independently recover the stepped head from the GLB, excluding the
// vertical pin. The face locations are pinned to the four-view study.
{
  const [x, y] = pusherDirection(1);
  const along = [],
    width = [];
  const rod = scene.getObjectByName("upperPusherRod");
  const pos = new Vector3();
  rod.traverse((o) => {
    if (!o.geometry) return;
    const a = o.geometry.attributes.position;
    for (let i = 0; i < a.count; i++) {
      pos.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld);
      const r = x * pos.x + y * pos.y,
        w = Math.abs(y * pos.x - x * pos.y);
      if (w < 0.51) continue;
      along.push(r);
      width.push(w);
    }
  });
  const inner = Math.min(...along),
    outer = Math.max(...along),
    half = Math.max(...width);
  assert(
    Math.abs(inner - 13.71) < 0.002 && Math.abs(outer - 14.77) < 0.002,
    "Upper plunger shoulder position"
  );
  assert(half > 0.635 && half < 0.652, "Upper plunger diameter");
  const plate = scene.getObjectByName("plate");
  // A clear track at the crown of the rod, a floor beneath and walls on
  // both sides. Casting these rays also catches a through-cut in the bed.
  const at = (r, w) =>
    new Raycaster(
      new Vector3(r * x - w * y, r * y + w * x, 4),
      new Vector3(0, 0, -1)
    ).intersectObject(plate, true)[0]?.point.z;
  for (const r of [inner - startTravel, 13.16, 13.32]) {
    const floor = at(r, 0);
    assert(
      floor <= plunger.z - plunger.shoulder - 0.035 && floor > -1.13,
      "Plunger recess floor"
    );
    for (const side of [-1, 1])
      assert(at(r, side * 0.77) > -0.66, "Plunger recess side wall");
  }
  console.log("Upper plunger shoulder, bed floor and both walls verified");
}
// Look through the open caseback along the optical axis in the upright
// reference. Check silhouettes and actual aperture depths, not just axes.
const rearGroups = scene
  .getObjectByName("runner")
  .parent.children.filter(
    (node) =>
      node.userData.part &&
      !node.userData.section &&
      !["rearGlass", "frontGlass", "rim"].includes(node.name)
  );
const sightLine = new Raycaster(new Vector3(), new Vector3(0, 0, -1));
const sight = (x, y, groups = rearGroups) => {
  const scale = (0.027 * 502) / 343;
  sightLine.ray.origin.set((x - 365.5) * scale, (371 - y) * scale, 5.5);
  return sightLine.intersectObjects(groups, true);
};
const owner = (x, y) => sight(x, y)[0]?.object.parent.name;
// Check both position and occlusion. Register the supplied 880 px
// caseback photograph on the runner and drive. The two anchors exclude the bearing and rim.
// The rim itself helped fit this reconstruction. The camera is a similarity approximation.
{
  const balance = scene.getObjectByName("balance");
  const [x, y] = balance.position.toArray();
  const radius = balance.children
    .filter((m) => m.material.name === "gold")
    .reduce((r, m) => {
      m.geometry.computeBoundingBox();
      return Math.max(r, m.geometry.boundingBox.max.x);
    }, 0);
  const unit = Math.hypot(191, 3) / 6.777;
  const bx = 434 + (-191 * x + 3 * y) / 6.777;
  const by = 411 + (3 * x + 191 * y) / 6.777;
  const bearingError = Math.hypot(bx - 380, by - 621);
  // At this resolution the width of the gold band is about nine pixels.
  const edges = [
    [221, 627],
    [245, 710],
    [317, 771],
    [379, 784],
    [435, 775],
    [465, 760],
  ];
  const errors = edges.map(([u, v]) =>
    Math.abs(Math.hypot(u - bx, v - by) - radius * unit)
  );
  console.log(
    "Uncased 3861 balance, bearing and rim residuals (px)",
    bearingError,
    errors
  );
  assert(bearingError < 9 && Math.max(...errors) < 9);
  // Clockwise from the top of the photographed balance. The sector
  // centers avoid the blurred boundary between the two gold wheels.
  const scale = (0.027 * 502) / 343;
  const sectors = [
    [5, 9, "runner"],
    [45, 83, "works"],
    [110, 133, "balanceCock"],
    [154, 285, "balance"],
    [302, 311, "intermediateBridge"],
    [324, 340, "balance"],
    [353, 357, "center"],
  ];
  let observations = 0;
  for (const [from, to, part] of sectors) {
    for (let degrees = from; degrees <= to; degrees += 2) {
      const a = (degrees * Math.PI) / 180;
      const hits = sight(
        365.5 + (x - (radius - 0.16) * Math.sin(a)) / scale,
        371 - (y - (radius - 0.16) * Math.cos(a)) / scale
      );
      const order = hits.map((h) => h.object.parent.name);
      assert.equal(
        order[0],
        part,
        "Top face over balance at " + degrees + " degrees"
      );
      assert(order.includes("balance"), "Missing rim behind " + part);
      observations++;
    }
  }
  console.log(
    observations,
    "rim sightlines through seven photographed sectors"
  );
}
// In the exported braked pose the dark shoe must reach the underside of
// the arm. Measure its position independently of the profile generator.
const brakeArm = scene.getObjectByName("brake");
const shoeBounds = new Box3();
brakeArm.traverse((mesh) => {
  if (mesh.material?.name !== "dark") return;
  const points = mesh.geometry.attributes.position;
  const point = new Vector3();
  for (let i = 0; i < points.count; i++) {
    point.fromBufferAttribute(points, i).applyMatrix4(mesh.matrixWorld);
    if (point.z < 3) shoeBounds.expandByPoint(point);
  }
});
assert(!shoeBounds.isEmpty(), "Missing brake shoe");
const throughShoe = new Raycaster(
  shoeBounds.getCenter(new Vector3()),
  new Vector3(0, 0, 1)
);
const underside = throughShoe
  .intersectObject(brakeArm, true)
  .find((hit) => hit.object.material.name === "brushed");
assert(
  underside && underside.point.z <= shoeBounds.max.z,
  "Detached brake shoe"
);

// The upright reference shows the cam returned with the hammer still
// raised. Use the stopped state for its surface probes (hammer_states.py).
const photoClock = initialClock();
push(photoClock, "toggle", 0);
push(photoClock, "toggle", 1000);
advance(photoClock, 1800);
const photoPose = pose(photoClock);
for (const name of [
  "hammer",
  "hammerFeet",
  "brake",
  "camJumper",
  "hammerSpring",
]) {
  const part = scene.getObjectByName(name);
  part.rotation.z = photoPose.rotation[name];
  part.updateMatrixWorld(true);
}
// Compare the actual exported rims. The hammer hides part of the inner
// head in the assembled view. Isolate the fixed guides as in DTK 11–12.
const guides = scene.getObjectByName("startPivot");
const radii = [0, 0];
guides.traverse((mesh) => {
  if (mesh.material?.name !== "steel") return;
  const positions = mesh.geometry.attributes.position;
  for (let i = 0; i < positions.count; i++) {
    const point = new Vector3()
      .fromBufferAttribute(positions, i)
      .applyMatrix4(mesh.matrixWorld);
    const inner = point.x > -9;
    const distance = inner
      ? Math.hypot(point.x + 6.777, point.y + 4.347)
      : Math.hypot(point.x + 11.394, point.y + 1.08);
    const index = inner ? 1 : 0;
    radii[index] = Math.max(radii[index], distance);
  }
});
assert(Math.abs(radii[0] - 0.945) < 0.001, "Outer guide scale");
assert(Math.abs(radii[1] / radii[0] - 1) < 0.03, "Paired guide rims");
console.log("Operating guide radii", ...radii);
// A clear ray through the fork must reach a separate component.
// At reset the guide remains stationary and the two tips move away.
const forkPlate = scene.getObjectByName("hammer");
for (const x of [171, 176, 181, 186, 191, 196, 201]) {
  for (const y of [450, 454, 458, 462]) {
    assert(!sight(x, y, [forkPlate]).length, "Solid web across open fork");
  }
}
// The lower button ends at the socket.
const stemEnd = scene.getObjectByName("lowerLever");
for (const [x, y] of [
  [117, 520],
  [147, 529],
  [180, 554],
  [198, 601],
  [219, 572],
]) {
  assert(
    !sight(x, y, [stemEnd]).length,
    "Extra arm or loop on the operating screw"
  );
}
console.log("Open fork, 33 sight lines");
// Test actual triangle hits on both rear faces. For each direction
// of the cam find its contact point, locate the first contact
// and bring that point back to the plane of the seated hammer.
{
  const feet = scene.getObjectByName("hammerFeet");
  const previous = feet.rotation.z;
  forkPlate.rotation.z = feet.rotation.z =
    pose(initialClock()).rotation.hammerFeet;
  forkPlate.updateMatrixWorld(true);
  feet.updateMatrixWorld(true);
  for (const id of ["heart", "minuteHeart"]) {
    const angle = id === "minuteHeart" ? minuteSeatAngle : rearSeatAngle;
    const c = Math.cos(angle),
      s = Math.sin(angle);
    const ray = new Raycaster(new Vector3(), new Vector3(-c, -s, 0));
    const axis = scene.getObjectByName(id).position;
    const center = [axis.x, axis.y];
    const x = axis.x - feet.position.x,
      y = axis.y - feet.position.y;
    const edge = id === "heart" ? secondsEdge : minutesEdge;
    let low = Infinity,
      high = -Infinity,
      corners = 0;
    const checkBlade = (tangent) => {
      // Inset slightly to avoid a shared triangle edge.
      const t = Math.max(edge.start + 1e-6, Math.min(edge.end - 1e-6, tangent));
      // Cast against the whole hammer. A separate lip in front of the
      // solver face must fail even if a second, hidden plane is correct.
      for (const z of [2.91, 3, 3.09, 3.25, 3.35]) {
        ray.ray.origin.set(axis.x - t * s, axis.y + t * c, z);
        const hit = ray.intersectObjects([forkPlate, feet], true)[0];
        assert(
          hit &&
            hit.object.parent === feet &&
            Math.abs(hit.distance - flatDistance) < 2e-5,
          id + " missed the visible edge at " + [t, z, hit?.distance]
        );
      }
    };
    const cam = scene.getObjectByName(id);
    const radial = new Raycaster();
    for (let i = 0; i < 1440; i++) {
      const direction = (i * Math.PI) / 720;
      let a = 0,
        b = -feet.rotation.z;
      assert(
        rearContact(center, direction, b).gap > 0,
        "Heart obstructed at Stop"
      );
      for (let step = 0; step < 36; step++) {
        const h = (a + b) / 2;
        if (rearContact(center, direction, h).gap < 0) a = h;
        else b = h;
      }
      const { gap, tangent } = rearContact(center, direction, b);
      assert(Math.abs(gap) < 1e-7, id + " lost contact at " + i);
      low = Math.min(low, tangent);
      high = Math.max(high, tangent);
      if (Math.abs(tangent - edge.start) < 1e-7) corners++;
      checkBlade(tangent);
      // Move the exact witness back into the unrotated cam. Verify it
      // lands on the first exported wall, including during corner contact.
      const u = x - flatDistance * c - tangent * s;
      const v = y - flatDistance * s + tangent * c;
      const wx = u * Math.cos(b) - v * Math.sin(b) - x;
      const wy = u * Math.sin(b) + v * Math.cos(b) - y;
      const r = Math.hypot(wx, wy);
      const dx = (wx * Math.cos(direction) + wy * Math.sin(direction)) / r;
      const dy = (wy * Math.cos(direction) - wx * Math.sin(direction)) / r;
      radial.ray.origin.set(axis.x + 3 * dx, axis.y + 3 * dy, 3);
      radial.ray.direction.set(-dx, -dy, 0);
      const wall = radial.intersectObject(cam, true)[0];
      assert(
        wall && Math.abs(3 - wall.distance - r) < 2e-5,
        id + " contact misses exported cam at " + i
      );
    }
    // Both shoulders of the flat must be supported, including at zero.
    const halfFlat = id === "minuteHeart" ? 0.82 : 0.5;
    assert(corners > 0 && corners < 1440);
    checkBlade(-halfFlat);
    checkBlade(halfFlat);
    for (let j = -19; j <= 19; j++) {
      const t = (halfFlat * j) / 20;
      checkBlade(t);
      const along = new Raycaster(
        new Vector3(axis.x - t * s - 2 * c, axis.y + t * c - 2 * s, 3),
        new Vector3(c, s, 0)
      );
      const camHit = along.intersectObject(scene.getObjectByName(id), true)[0];
      assert(
        camHit && Math.abs(camHit.distance + flatDistance - 2) < 2e-5,
        id + " seat gap at " + t
      );
    }
    console.log(
      "Rear hammer track",
      id,
      1440,
      low,
      high,
      "corner contacts",
      corners
    );
  }
  forkPlate.rotation.z = feet.rotation.z = previous;
  forkPlate.updateMatrixWorld(true);
  feet.updateMatrixWorld(true);
}
// Match the wheel in the stationary reference by its round port.
// Rotate the heart and web together, leaving the seat tests at zero.
const webParts = ["heart", "runner"].map((name) => scene.getObjectByName(name));
const previousWeb = webParts.map((q) => q.rotation.z);
const portRotation = Math.atan2(0.39, 1.74) - ((41.57 + 117) * Math.PI) / 180;
for (const part of webParts) {
  part.rotation.z = portRotation;
  part.updateMatrixWorld(true);
}
const surfaceChecks = [
  ["Web above runner", 354, 318, "runner", "brass"],
  ["Runner port", 405, 369, "runner", "polish"],
  ["Left crescent", 332, 412, "centerBridge", "stripes"],
  ["Right crescent", 389, 416, "centerBridge", "stripes"],
  ["Cam over runner web", 358, 408, "heart", "brushed"],
  ["Cam over inner rib", 353, 412, "heart", "brushed"],
  ["Exposed rib in crescent", 352.5, 421, "runner", "brass"],
  ["Opening beside relocated rib", 359.5, 421, "centerBridge", "stripes"],
  ["Coarse rim below runner", 365, 290, "center", "gold"],
  ["Coarse rim near drive", 428, 322, "center", "gold"],
  // DTK 23 and 28. The bore exposes a circular insert through the
  // top ledge. Beyond the trimmed cock seat the mainplate shows.
  ["Blade bore", 53, 327, "bridge", "steel"],
  ["Operating blade stud", 74, 240, "upperLever", "polish"],
  ["Upper lever body", 70, 286, "upperLever", "brushed"],
  ["Outer guide screw", 77, 398, "startPivot", "black"],
  ["Lever below screw", 110, 447, "upperLever", "brushed"],
  // DTK 11–15. The yoke ends before the catch. Retain the earlier
  // sample and explicitly check both the deck and the pin under the hook.
  ["Bare channel beyond the yoke", 108, 473, "bridge", "silver"],
  ["Web over the seated wire", 119, 450, "upperLever", "brushed"],
  ["Split yoke shoulder", 622, 269, "arm", "brushed"],
  // The revised support uncovers the intermediate wheel at the old
  // lip sample. Keep both rays and the adjacent land (REVISION-71).
  ["Wheel beside the balance well", 560, 226, "intermediate", "brass"],
  ["Spoke over the former floor sample", 564, 226, "intermediate", "brass"],
  ["Floor beside the balance well", 556, 226, "plate", "silver"],
  ["Balance well lip", 570, 226, "intermediateBridge", "chrome"],
  ["Balance well land", 581, 226, "intermediateBridge", "stripes"],
  ["Former slot now on pivot flat", 606, 289, "bridge", "polish"],
  ["Split-eye pivot slot", 611.54, 282.74, "bridge", "black"],
  ["Recessed train jewel", 547, 285, "intermediateBridge", "ruby"],
  ["Split-eye pivot flat", 617.54, 279.74, "bridge", "polish"],
  ["Deck beside split pivot", 646, 285, "centerBridge", "stripes"],
  ["Deck toward side port", 655, 287, "centerBridge", "stripes"],
  ["Rail by driving wheel", 622, 359, "arm", "brushed"],
  ["Chronograph bridge elbow", 328, 259, "works", "stripes"],
  ["Beyond cock seat", 233, 157, "plate", "pearls"],
  ["Screw under upper balance arm", 471, 79, "escapeBridge", "polish"],
  ["Flat under lower balance arm", 427, 245, "escapeBridge", "polish"],
  ["Recessed flat below slot", 427, 238, "escapeBridge", "polish"],
  ["Balance well floor", 458, 117, "escapeBridge", "silver"],
  ["Blade below the fork", 185, 449, "upperLever"],
  ["Inner guide in open fork", 183, 463, "startPivot", "polish"],
  // The rectangular end extends past the old semicircle. Check the
  // exposed bridge and the metal just outside the slot separately.
  ["Through inner guide slot", 175, 459, "bridge"],
  ["Edge beside inner guide", 173, 459, "upperLever", "brushed"],
  ["Reset heel", 179, 487, "hammer", "brushed"],
  ["Brake stud", 292, 478, "brake", "chrome"],
  ["Right mounting screw", 658, 482, "levers", "black"],
  ["Lower spring", 386, 673, "camJumper", "polish"],
  ["Follower tip", 377, 632, "switchTail", "brushed"],
  ["Follower shoulder", 672, 338, "switchTail"],
  ["Follower seat", 641, 393, "switchTail", "brushed"],
  ["Coupling cap", 480, 547, "arm", "stripes"],
  ["Lower trip screw", 210, 579, "buttonScrews", "polish"],
];
assert.equal(
  sight(125.1, 477.1, [scene.getObjectByName("hammerBolt")])[0]?.object.material
    .name,
  "polish",
  "catch shoulder"
);
assert.equal(
  sight(119, 448.3, [scene.getObjectByName("boltGuide")])[0]?.object.material
    .name,
  "steel",
  "stationary wire"
);
for (const [label, x, y, group, finish] of surfaceChecks) {
  assert.equal(owner(x, y), group, label);
  if (finish) assert.equal(sight(x, y)[0].object.material.name, finish, label);
}
console.log(
  surfaceChecks.length,
  "caseback rays through exposed solids and openings"
);
assert(
  sight(358, 408, [webParts[1]])[0]?.object.material.name === "brass",
  "Web below cam"
);
nearSurface(sight(353, 412, [webParts[1]])[0].point.z, 2.771, "Rib below cam");
for (const [x, y] of [
  [405, 369],
  [332, 412],
  [389, 416],
  [359.5, 421],
]) {
  const ray = sight(x, y, [scene.getObjectByName("runner")]);
  assert(
    !ray.some(
      (hit) => hit.point.z >= 2.56 && hit.object.material.name === "brass"
    ),
    "Blocked runner opening"
  );
}

webParts.forEach((part, i) => {
  part.rotation.z = previousWeb[i];
  part.updateMatrixWorld(true);
});

// Ray through the fixing screw axis. The heel, support and cock must
// span the space between the two plates. A free-floating cap fails here.
const couplingFork = scene.getObjectByName("arm");
function topAt(node, x, y, start = 6) {
  sightLine.ray.origin.set(x, y, start);
  const hit = sightLine.intersectObject(node, true)[0];
  assert(hit, node.name + " missing at " + [x, y].join(","));
  return hit;
}
// Sample the carrier support and train screw seat through the exported
// mesh. A visible cap does not establish whether the bridge lies under it.
const trainBridge = scene.getObjectByName("bridge");
const support = scene.getObjectByName("intermediateBridge");
// The exposed barrel tips in the earlier bridge appeared in the gap
// below the rim. Sample beyond every tooth phase using the exported
// addendum circle, with a safety margin at the outer edge.
{
  const barrel = scene.getObjectByName("barrel");
  const { x, y } = barrel.position;
  const tip = radialSpan("barrel", -0.035, x, y).outer;
  assert(tip > 6.17 && tip < 6.19, "Missing barrel tooth band");
  let samples = 0;
  for (let i = -1450; i <= -850; i++) {
    const angle = (i * Math.PI) / 1800,
      u = Math.cos(angle),
      v = Math.sin(angle);
    const d = x * u + y * v;
    const outer = d + Math.sqrt(d * d + tip * tip - x * x - y * y);
    if (outer < 12.4) continue;
    for (const r of [outer - 0.45, outer, outer + 0.26]) {
      sightLine.ray.origin.set(r * u, r * v, 1.78);
      const hit = sightLine
        .intersectObject(trainBridge, true)
        .find((h) => h.object.material.name === "silver");
      assert(hit && hit.point.z > 1.03, "Open bridge above barrel at " + i);
    }
    samples++;
  }
  assert.equal(samples, 348);
  console.log(
    "Train bridge spans the barrel tip circle at",
    samples,
    "directions"
  );
}
// DTK 23 and 28. Test the two stepped channels at their open and
// recessed ends, then the narrow curved port and peripheral drills.
// Probe the exported solids so an uncut ledge cannot cover a channel.
{
  const faces = [trainBridge, scene.getObjectByName("centerBridge")];
  const ray = new Raycaster(new Vector3(), new Vector3(0, 0, -1));
  const levels = [
    [11.57, -5.43, null],
    [11.759, -4.355, null],
    [10.925, -3.705, null],
    [-10.561, 0.723, null],
    [6.65, -10.13, null],
    [6.55, -7.66, null],
    [4.69, -6.71, null],
    [1.78, -5.54, 1.37],
    // Follow the full width of the guide land down the slot.
    // Move the floor sample 0.058 along the outward normal so it
    // still tests the flat 1.300 ledge clear of the widened bevel.
    [-9.5, -4.19, null, 0.152],
    [-9.677, -3.843, null, 0.152],
    [-9.857, -3.4895, null, 0.152],
    [-9.4383, -3.7837, 1.3, 0.05],
    [-6.47, -2.61, 1.37],
    [3.13, -9.74, null],
    [1.73, -10.53, null],
    [-2.27, 4.7, null],
    [-4.914, 5.103, null],
    [9.61, -5.42, null],
    [8.25, -8.25, null],
    [7.94, -9.64, null],
    [8.34, -6.66, null],
    [-7.73, -1.17, null],
    [-8.79, 0.036, null],
    [-7.78, 1.196, null],
    [-3.596, -3.145, null],
  ];
  for (const [x, y, level, radius = 0.12] of levels) {
    for (let i = 0; i < 24; i++) {
      const a = (i * Math.PI) / 12;
      ray.ray.origin.set(x + radius * Math.cos(a), y + radius * Math.sin(a), 4);
      const hit = ray.intersectObjects(faces, true)[0];
      assert(
        level === null ? !hit : hit && Math.abs(hit.point.z - level) < 1e-5,
        "Train bridge channel or port " + [x, y, i, hit?.point.z]
      );
    }
  }
  // DTK 29 and 30. A clear centre ray can still pass through an
  // unintended notch at the edge. Sweep the wall around each mouth.
  for (const [x, y, radius] of [
    [11.57, -5.43, 0.323],
    [11.759, -4.355, 0.405],
    [10.925, -3.705, 0.269],
    [-10.561, 0.723, 0.74],
    [10.62, -6.76, 0.46],
    [12.16, 1.61, 0.792],
  ]) {
    for (let i = 0; i < 48; i++) {
      const angle = (i * Math.PI) / 24;
      for (const r of [radius - 0.04, radius + 0.04]) {
        ray.ray.origin.set(x + r * Math.cos(angle), y + r * Math.sin(angle), 4);
        const hits = ray.intersectObjects(faces, true);
        const wall = hits.some(
          (hit) =>
            hit.object.userData.contact !== "bridgeRecess" &&
            hit.point.z <= 2.12101
        );
        assert.equal(wall, r > radius, "Bridge rim or bore " + [x, y, i, r]);
      }
    }
  }
  // DTK 23, 28 and 29. Sample the same face on both sides of
  // the former centre step, including the arc above the barrel.
  const field = [
    [-0.66, -10.02],
    [-11.23, 1.33],
    [-4.84, -5.16],
    [-2.15, -4.83],
    [-4.57, 0.44],
    [-8.14, 1.99],
    [4.96, -4.54],
    [-6.14, -9.47],
    [1.44, -2.92],
    [-0.71, -7.59],
    [-4.69, -6.6],
    [-7.99, 0.96],
    // Follow the striped face beneath the coupling yoke, around the
    // pivot and across the former rectangular step beside the port.
    [8.72, 1.84],
    [9.74, 2.48],
    [10.56, 3.22],
    [10.82, 1.28],
    [11.06, 3.92],
    [11.32, 3.64],
    [12.14, 3.47],
  ];
  for (const [x, y] of field) {
    ray.ray.origin.set(x, y, 4);
    const hit = ray.intersectObjects(faces, true)[0];
    assert(
      hit?.object.material.name === "stripes" &&
        Math.abs(hit.point.z - 2.121) < 1e-5,
      "Train bridge face at " + [x, y, hit?.point.z, hit?.object.material.name]
    );
  }
  // The two slot floors and the shoulder on the adjacent post
  // must still be distinct from the broad polished surface.
  for (const [x, y, z] of [
    [5.38, -7.88, 1.37],
    [-7.94, -3.58, 1.37],
    [9.05, -4.8, 1.963],
  ]) {
    ray.ray.origin.set(x, y, 4);
    const hit = ray.intersectObjects(faces, true)[0];
    assert(
      hit && Math.abs(hit.point.z - z) < 1e-5,
      "Covered opening or shoulder at " + [x, y]
    );
  }
  console.log("Continuous train bridge face", field.length, "sites");
  // The old surface sample lies inside the tooth window in DTK
  // 28 at (816,202). Retain it as a negative control.
  ray.ray.origin.set(-11.05, 1.12, 4);
  assert(!ray.intersectObjects(faces, true).length, "Covered winding wheel");
  // DTK 23 and 29. The centre and the narrow neck under the
  // friction spring have a different grain, with no measured lip.
  // Both sides of the old diagonal must meet on the same plane.
  for (const [x, y] of [
    [-6.2, 7.46],
    [-6.2, 6.86],
    [-7.14, 7.31],
    [-7.14, 6.74],
    [-9.07, 7.15],
    [-9.07, 6.64],
    [-1.76, 0],
    [-2.34, 0],
    [-2.78, -1.47],
    [-2.78, -0.42],
  ]) {
    ray.ray.origin.set(x, y, 4);
    const hit = ray.intersectObjects(faces, true)[0];
    assert(
      hit?.object.material.name === "stripes" &&
        Math.abs(hit.point.z - 2.121) < 1e-5,
      "Unbroken bridge at " + [x, y, hit?.point.z]
    );
  }
  const bearingFace = faces[1];
  // The open side of the centre bearing must leave the wheel exposed.
  for (let i = 0; i < 23; i++) {
    const angle = 1 + i * 0.02;
    for (const a of [angle, angle + Math.PI]) {
      ray.ray.origin.set(2.124 * Math.cos(a), 2.124 * Math.sin(a), 3);
      const hit = ray.intersectObject(bearingFace, true)[0];
      if (a < Math.PI) assert(!hit, "Bridge spans the balance opening");
      else
        assert.equal(
          hit?.object.material.name,
          "stripes",
          "Missing bridge face"
        );
    }
  }
  const seat = sight(231, 170, faces)[0];
  assert.equal(seat.object.material.name, "stripes");
  assert(Math.abs(seat.point.z - 2.121) < 1e-5);
  const blade = sight(53, 327, [trainBridge]);
  assert(Math.abs(blade[0].point.z - 2.149) < 1e-5);
  assert(!blade.some((h) => h.point.z > 2.15));
  console.log(
    "Train bridge",
    levels.length * 24,
    "channel and port rays, cock seat and blade bore"
  );
}

const fixing = support.userData.fittings.find(
  (f) => f.title === "Train bridge screw"
);
const shoulder = trainBridge.userData.fittings.find(
  (f) => f.title === "Coupling yoke pivot"
);
assert(
  Math.hypot(
    shoulder.x - couplingFork.position.x,
    shoulder.y - couplingFork.position.y
  ) < 1e-6
);
const [fx, fy] = reversePanda.find(([name]) => name === "Upper right screw")[1];
assert(
  Math.hypot((fx - 500) * 0.027 - fixing.x, (500 - fy) * 0.027 - fixing.y) <
    0.002,
  "Train screw search window clipped the cap"
);
for (const [f, r, z, material] of [
  [fixing, 0.935, 2.393, "stripes"],
  [shoulder, 0.65, 2.075, "steel"],
]) {
  for (const radius of f === fixing ? [r, 0.99] : [0.5, r]) {
    for (let j = 0; j < 120; j++) {
      const a = (Math.PI * j) / 60;
      const hit = topAt(
        f === fixing ? support : trainBridge,
        f.x + radius * Math.cos(a),
        f.y + radius * Math.sin(a),
        z + 0.0005
      );
      assert.equal(hit.object.material.name, material, f.title);
      assert(Math.abs(hit.point.z - z) < 0.0001, f.title);
    }
  }
}
console.log("Train screw bed and split pivot shelf, 480 support rays");
const screwX = (693 - 500) * 0.027,
  screwY = (500 - 759) * 0.027;
for (const [start, limit] of [
  [2.395, 2.38],
  [2.96, 2.91],
  [3.22, 3.209],
]) {
  assert(
    topAt(couplingFork, screwX, screwY, start).point.z > limit,
    "Open carrier foot"
  );
}
for (const sign of [-1, 1]) {
  const hit = topAt(couplingFork, screwX, screwY + sign * 0.206);
  assert.equal(hit.object.material.name, "polish");
  assert(
    hit.point.z - topAt(couplingFork, screwX, screwY).point.z > 0.075,
    "Shallow or painted slot"
  );
}
for (const name of ["coupling", "drive"]) {
  const { x, y } = scene.getObjectByName(name).position;
  sightLine.ray.origin.set(x, y, 3.19);
  assert.equal(
    sightLine.intersectObject(couplingFork, true).length,
    0,
    "Blocked " + name + " pivot"
  );
}
const rim = scene.getObjectByName("rim");
for (let i = 0; i < 6; i++) {
  const a = ((i + 0.5) * Math.PI) / 3 + backOffset;
  const recess = (t) => topAt(rim, 16.8 * Math.sin(t), 16.8 * Math.cos(t));
  const floor = recess(a);
  assert.equal(floor.object.material.name, "steel");
  for (const side of [-0.11, 0.11]) {
    const lip = recess(a + side);
    assert.equal(lip.object.material.name, "bezel");
    assert(lip.point.z - floor.point.z > 0.4, "Spanner recess depth");
  }
}
console.log(
  "Coupling foot, both bores, slotted screw and six recessed notches verified"
);

// Check both plate cuts using the exported vertices in front projection.
// The reference image scale and centers are documented in CONTROLS.md.
const scale = 6.777 / 93.7;
for (const [name, px, py] of [
  ["second", 165.8, 300.4],
  ["minutes", 353.1, 300.5],
  ["hours", 259.5, 394.6],
]) {
  const axis = scene.getObjectByName(name).getWorldPosition(new Vector3());
  const projectionError = Math.hypot(
    259.5 - axis.x / scale - px,
    300.5 - axis.y / scale - py
  );
  assert(projectionError < 0.5, name + " dial projection");
  for (const [plate, finish, radius] of [
    ["subplate", "white", 0.19],
    ["dial", "lacquer", 62.65 * scale],
  ]) {
    const bounds = new Box3();
    const point = new Vector3();
    const holes = new Set();
    scene.getObjectByName(plate).traverse((mesh) => {
      if (mesh.material?.name !== finish) return;
      const attr = mesh.geometry.attributes.position;
      for (let i = 0; i < attr.count; i++) {
        point.fromBufferAttribute(attr, i).applyMatrix4(mesh.matrixWorld);
        const r = Math.hypot(point.x - axis.x, point.y - axis.y);
        if (Math.abs(r - radius) < 0.03) {
          bounds.expandByPoint(point);
          holes.add([point.x, point.y].join(","));
        }
      }
    });
    assert(holes.size >= 128, plate + " opening at " + name);
    const center = bounds.getCenter(point);
    assert(
      Math.hypot(center.x - axis.x, center.y - axis.y) < 0.001,
      name + " off-center in " + plate
    );
    if (plate === "dial") {
      const measured = (bounds.max.x - bounds.min.x) / (2 * scale);
      console.log(
        name,
        "dial center error",
        projectionError.toFixed(2),
        "px, opening radius",
        measured.toFixed(2),
        "px"
      );
      assert(Math.abs(measured - 62.3) < 0.7);
    }
  }
}

// Recover the number of teeth and the pitch radii from the actual corner
// vertices in the exported solids. This checks the asset independently of
// the timing code. The angular envelope does not certify contact profiles.
function wheel(name, material, base, count) {
  const node = scene.getObjectByName(name);
  const corners = new Map();
  node.traverse((mesh) => {
    if (mesh.material?.name !== material) return;
    const positions = mesh.geometry.attributes.position;
    for (let i = 0; i < positions.count; i++) {
      const v = new Vector3()
        .fromBufferAttribute(positions, i)
        .applyMatrix4(mesh.matrixWorld);
      if (Math.abs(v.z - base) > 1e-5) continue;
      corners.set(
        [v.x, v.y].join(","),
        Math.hypot(v.x - node.position.x, v.y - node.position.y)
      );
    }
  });
  const radii = Array.from(corners.values());
  if (name === "fourth" && material === "silver") {
    // At both ends of this pinion, each of the 20 flanks has a root
    // and 15 points on the involute. These are exported radii in mm.
    const levels = [
      0.31451, 0.35383, 0.35773, 0.36225, 0.3674, 0.37318, 0.37959, 0.38662,
      0.39428, 0.40256, 0.41147, 0.421, 0.43117, 0.44196, 0.45337, 0.46541,
    ];
    assert.equal(radii.length, 320, "Fourth pinion profile");
    radii.sort((a, b) => a - b);
    for (const [i, radius] of radii.entries())
      assert(
        Math.abs(radius - levels[Math.floor(i / 20)]) < 1e-5,
        "Fourth pinion flank at " + base
      );
  }
  const max = Math.max(...radii);
  const counterRim = name === "counter" && material === "gold";
  const tips = radii.filter((r) => max - r < 1e-5);
  const measured = tips.length / (counterRim ? 1 : 2);
  if (counterRim) {
    // A single apex replaces the former chord's pair of equal-radius
    // corners. Check all 30 peaks, both shoulders and the intervening
    // arc vertices on every tooth, independent of the generator.
    const polar = [...corners.entries()].map(([key, radius]) => {
      const [x, y] = key.split(",").map(Number);
      return {
        radius,
        angle: Math.atan2(y - node.position.y, x - node.position.x),
      };
    });
    const apices = polar
      .filter(({ radius }) => max - radius < 1e-5)
      .sort((a, b) => a.angle - b.angle);
    assert.equal(apices.length, 30);
    const crest = polar.filter(({ radius }) => radius > 2.37);
    assert.equal(crest.length, 30 * 33);
    for (let i = 0; i < 30; i++) {
      const { radius, angle } = apices[i];
      nearSurface(radius, 2.41500715, "Counter apex");
      nearSurface(angle - apices[0].angle, (i * Math.PI) / 15, "Counter pitch");
      const local = crest
        .map((p) => [
          p.radius,
          Math.atan2(Math.sin(p.angle - angle), Math.cos(p.angle - angle)),
        ])
        .filter(([, a]) => Math.abs(a) < 0.03);
      for (const side of [-1, 1]) {
        const shoulder = local
          .filter(([, a]) => a * side > 0)
          .sort(([, a], [, b]) => side * (a - b));
        assert.equal(shoulder.length, 16);
        nearSurface(shoulder[15][0], 2.37546594, "Counter shoulder radius");
        nearSurface(
          shoulder[15][1],
          side * 0.02949373,
          "Counter shoulder angle"
        );
        let last = radius;
        for (const [r, a] of shoulder) {
          assert(r < last, "Counter crown must fall away from the apex");
          nearSurface(
            Math.hypot(r * Math.cos(a) - 2.33424863, r * Math.sin(a)),
            0.08075852,
            "Counter crown arc"
          );
          last = r;
        }
      }
    }
  }
  assert.equal(measured, count, name + " at z=" + base);
  // Independent of the profile generator. These are model dimensions.
  const height =
    {
      "fourth/gold": 0.95,
      "intermediate/steel": 1.18,
      "intermediate/brass": 1.2,
      "escape/steel": 1.13,
    }[name + "/" + material] ?? addendum;
  const expected = {
    drive: 2.9376 + 5.56 * 0.01836,
    coupling: 2.2032 + 2.7 * 0.01836,
    runner: 2.9376 + 1.48 * 0.01836,
  }[name];
  if (expected) assert(Math.abs(max - expected) < 1e-5, name + " tip radius");
  return {
    name,
    base,
    teeth: measured,
    center: node.position,
    outer: max,
    radius: expected
      ? name === "coupling"
        ? 2.2032
        : 2.9376
      : max / (1 + height / measured),
  };
}
// Verify both ends of the longer pinions, including the material
// between them. Each has to cover the full face of its driving rim.
function trainContact(
  driver,
  follower,
  finish,
  pinionFinish,
  teeth,
  leaves,
  width
) {
  const base = trainLevels[driver];
  const [low, high] = trainPinions[follower];
  const rim = wheel(driver, finish, base, teeth);
  const rimEnd = wheel(driver, finish, base + width, teeth);
  const pinion = wheel(follower, pinionFinish, low, leaves);
  const end = wheel(follower, pinionFinish, high, leaves);
  assert(low <= base && high >= base + width, follower + " mesh coverage");
  assert(Math.abs(rimEnd.outer - rim.outer) < 1e-5);
  assert(Math.abs(pinion.outer - end.outer) < 1e-5);
  const { x, y } = pinion.center;
  for (const z of [
    low + 0.002,
    base + 0.002,
    base + width - 0.002,
    high - 0.002,
  ]) {
    const { outer } = radialSpan(follower, z, x, y);
    assert(Math.abs(pinion.outer - outer) < 1e-5, follower + " pinion at " + z);
  }
  contact(rim, pinion);
}
function contact(a, b, step = 1) {
  if (step === 1) {
    if (Object.hasOwn(trainPinions, b.name)) {
      assert.equal(b.base, trainPinions[b.name][0]);
      assert(b.base <= a.base && trainPinions[b.name][1] > a.base);
    } else assert.equal(a.base, b.base);
  } else assert(a.base < b.base && a.top > b.base, "no shared height");
  const distance = a.center.distanceTo(b.center);
  assert(
    Math.abs(distance - a.radius - b.radius) < 1e-5,
    a.name + " to " + b.name + " center distance"
  );
  assert(
    Math.abs(a.radius / (a.teeth * step) - b.radius / b.teeth) < 1e-5,
    "inconsistent pitch"
  );
  console.log(
    a.name,
    a.teeth,
    "↔",
    b.name,
    b.teeth,
    "distance",
    distance.toFixed(4),
    "z",
    Math.max(a.base, b.base)
  );
}
console.log("Exported pitch circles, model units");
trainContact("barrel", "center", "gold", "silver", 86, 12, 0.21);
trainContact("center", "third", "gold", "silver", 80, 10, 0.12);
trainContact("third", "fourth", "brass", "silver", 75, 10, 0.15);
// DTK 33. Probe both edges of each third-wheel spoke away from
// the hub and tooth ring. A thinner web can still pass both mesh tests.
{
  const third = wheel("third", "brass", trainLevels.third, 75);
  const web = scene
    .getObjectByName("third")
    .children.find((m) => m.material.name === "brass");
  const ray = new Raycaster();
  ray.ray.direction.set(0, 0, -1);
  for (let i = 0; i < 5; i++) {
    const angle = (2 * Math.PI * i) / 5;
    const c = Math.cos(angle),
      s = Math.sin(angle);
    for (const radius of [0.51, 0.56, 0.61]) {
      for (const offset of [-0.0751, -0.0749, 0, 0.0749, 0.0751]) {
        ray.ray.origin.set(
          third.center.x + third.outer * (radius * c - offset * s),
          third.center.y + third.outer * (radius * s + offset * c),
          third.base + 0.2
        );
        assert.equal(
          ray.intersectObject(web, false).length > 0,
          Math.abs(offset) < 0.075,
          "Third wheel spoke " + i + " at " + [radius, offset]
        );
      }
    }
  }
}
trainContact("fourth", "intermediate", "gold", "steel", 60, 16, 0.15);
contact(
  wheel("intermediate", "brass", trainLevels.intermediate, 78),
  wheel("escape", "steel", trainLevels.intermediate, 13)
);
contact(
  wheel("counter", "gold", 2.28, 30),
  wheel("transfer", "brass", 2.28, 20)
);
contact(
  wheel("cannon", "steel", -2.29, 12),
  wheel("motion", "brass", -2.29, 36)
);
contact(
  wheel("motion", "steel", -2.51, 12),
  wheel("hourWheel", "gold", -2.51, 48)
);
contact(
  wheel("hourClutch", "brass", -2.75, 43),
  wheel("hourRecorder", "steel", -2.75, 72)
);
const crownWheel = wheel("windingWheel", "silver", 0.151, 43);
const ratchet = wheel("ratchet", "steel", 0.151, 56);
contact(crownWheel, ratchet);

assert(Math.abs(crownWheel.radius - keyless.crownRadius) < 1e-5);

const setting = wheel("settingGear", "steel", -2.29, 14);
const idler = wheel("settingIdler", "steel", -2.29, 14);
const cannon = wheel("cannon", "steel", -2.29, 12);
contact(setting, idler);
const minuteWheel = wheel("motion", "brass", -2.29, 36);
contact(idler, minuteWheel);
// Count the radial lands on the end face of each axial pinion. The
// seven radial sections of a land share the same angular neighborhood.
function faceTeeth(id, material, expected) {
  // The winding clutch collar and the crown-wheel teeth share brass.
  // Only the teeth and their scalloped web reach beyond radius 0.90.
  // The setting end is smaller and has no clutch in its finish.
  const minimumRadius = id === "windingPinion" ? 0.9 : 0.6;
  const obj = scene.getObjectByName(id);
  const angles = [];
  obj.traverse((m) => {
    if (m.material?.name !== material) return;
    const xyz = m.geometry.attributes.position;
    let front = -Infinity;
    for (let i = 0; i < xyz.count; i++)
      if (Math.hypot(xyz.getY(i), xyz.getZ(i)) > minimumRadius)
        front = Math.max(front, xyz.getX(i));
    for (let i = 0; i < xyz.count; i++)
      if (Math.abs(xyz.getX(i) - front) < 1e-5)
        angles.push(Math.atan2(xyz.getY(i), -xyz.getZ(i)));
  });
  angles.sort((a, b) => a - b);
  const pitch = (2 * Math.PI) / expected;
  let teeth = 0;
  for (let i = 0; i < angles.length; i++)
    if ((angles[i + 1] ?? angles[0] + 2 * Math.PI) - angles[i] > pitch / 2)
      teeth++;
  assert.equal(teeth, expected, id + " face teeth");
  return { teeth };
}
const winding = faceTeeth("windingPinion", "brass", keyless.windingLeaves);
const sliding = faceTeeth("slidingPinion", "chrome", 12);
assert(
  Math.abs(crownWheel.center.x - pivotX("windingPinion") - crownWheel.radius) <
    1e-5
);
function pivotX(name) {
  return scene.getObjectByName(name).position.x;
}
const star = wheel("escape", "gold", escapeLevels.long, 8);
const shortStar = wheel("escape", "brass", escapeLevels.short, 8);
// Compare every tip in the exported lower faces. Absolute wheel rotation
// cancels, so a changed home pose cannot hide a phase or width regression.
{
  const node = scene.getObjectByName("escape");
  function tips(wheel, finish) {
    const angles = new Set();
    node.traverse((mesh) => {
      if (mesh.material?.name !== finish) return;
      const points = mesh.geometry.attributes.position;
      for (let i = 0; i < points.count; ++i) {
        const point = new Vector3()
          .fromBufferAttribute(points, i)
          .applyMatrix4(mesh.matrixWorld);
        if (Math.abs(point.z - wheel.base) > 1e-5) continue;
        point.sub(node.position);
        if (Math.abs(Math.hypot(point.x, point.y) - wheel.outer) < 1e-5)
          angles.add(Math.atan2(point.y, point.x));
      }
    });
    assert.equal(angles.size, 16);
    return [...angles];
  }
  const short = tips(shortStar, "brass");
  const long = tips(star, "gold");
  const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
  let pairs = 0;
  for (const start of long) {
    if (!long.some((a) => Math.abs(wrap(a - start) - 0.05) < 1e-5)) continue;
    const offsets = short
      .map((a) => wrap(a - start - 0.025))
      .filter((a) => Math.abs(a) < Math.PI / 8)
      .sort((a, b) => a - b);
    assert.equal(offsets.length, 2);
    const [lo, hi] = offsets;
    assert(Math.abs(hi - lo - 0.036) < 1e-5, "Short tip width");
    assert(Math.abs(((hi + lo) * 90) / Math.PI - 6.18) < 0.001, "Tip lead");
    ++pairs;
  }
  assert.equal(pairs, 8, "Long tips paired with short tips");
}
// Reconstruct the fork frame in the export. Check the long edge of
// the centre stone independently of the tooth profile and home angle.
{
  const fork = scene.getObjectByName("fork");
  const axis = scene
    .getObjectByName("escape")
    .position.clone()
    .sub(fork.position);
  axis.z = 0;
  axis.normalize();
  const across = new Vector3(-axis.y, axis.x, 0);
  const face = [];
  fork.traverse((mesh) => {
    if (mesh.userData.contact !== "middle") return;
    const p = mesh.geometry.attributes.position;
    for (let i = 0; i < p.count; ++i) {
      const v = new Vector3()
        .fromBufferAttribute(p, i)
        .applyMatrix4(mesh.matrixWorld)
        .sub(fork.position);
      const y = v.dot(across);
      if (Math.abs(v.dot(axis) + 0.055 * y - 0.927) < 1e-5) face.push(y);
    }
  });
  assert(Math.abs(Math.min(...face) + 0.224) < 1e-5, "Middle pallet start");
  assert(Math.abs(Math.max(...face) + 0.048) < 1e-5, "Middle pallet end");
}

// From the open channel, intersect the hour bridge and setting plate
// in opposite directions at the same height as the service sections.
{
  const ray = new Raycaster();
  const section = (id, x, y, direction) => {
    ray.set(new Vector3(x, y, -3.145), new Vector3(0, direction, 0));
    return ray.intersectObject(scene.getObjectByName(id), true)[0].point.y;
  };
  for (const [x, hour, plate] of [
    [-8, -3.527771, -2.490051],
    [-8.6, -3.713323, -3.437471],
    [-8.9, -3.780927, -3.576324],
    [-10.4, -3.319333, -3.143197],
  ]) {
    const y = (hour + plate) / 2;
    assert(
      Math.abs(section("hourBridge", x, y, -1) - hour) < 1e-5,
      "Hour bridge lip at " + x
    );
    assert(
      Math.abs(section("settingBridge", x, y, 1) - plate) < 1e-5,
      "Setting plate edge at " + x
    );
  }
}
// A top-down ray on either side of the measured free edge distinguishes
// the narrower yoke from the old outline without assuming a vertex order.
{
  const yoke = scene.getObjectByName("resetTrip");
  const ray = new Raycaster();
  for (const t of [0.15, 0.5, 0.85]) {
    for (const dx of [-0.01, 0.01]) {
      const origin = new Vector3(1.068 + 1.636 * t + dx, -0.685 + 2.359 * t, 4);
      origin.x += yoke.position.x;
      origin.y += yoke.position.y;
      ray.set(origin, new Vector3(0, 0, -1));
      const plate = ray
        .intersectObject(yoke, true)
        .some((hit) => hit.object.material.name === "brushed");
      assert.equal(plate, dx < 0, "Yoke outer edge at " + t);
    }
  }
}
// The tooth ratio alone cannot detect an inverted wheel and pinion.
// On the back, DTK 25 shows steel teeth over the intermediate web.
// Check the exported sections in both directions, clear of the boss.
{
  const node = scene.getObjectByName("intermediate");
  const ray = new Raycaster();
  const z = (i, r, direction) => {
    const a = (i * Math.PI) / 360;
    ray.set(
      new Vector3(
        node.position.x + r * Math.cos(a),
        node.position.y + r * Math.sin(a),
        -direction * 3
      ),
      new Vector3(0, 0, direction)
    );
    return ray.intersectObject(node, true)[0];
  };
  let teeth = 0;
  for (let i = 0; i < 720; ++i) {
    const face = z(i, 0.56, -1);
    const back = z(i, 0.56, 1);
    assert.equal(face.object.material.name, "steel");
    assert.equal(back.object.material.name, "brass");
    assert(face.point.z > back.point.z);
    const here = z(i, 0.79, -1).object.material.name;
    const next = z(i + 1, 0.79, -1).object.material.name;
    if (here === "brass" && next === "steel") ++teeth;
  }
  assert.equal(teeth, 16, "Visible intermediate leaves");
  // Test the entire pipe through the gold hub. A correct upper rim
  // can still hide a shelf of brass blocking the apparent opening.
  for (const plane of [1.32, 1.86, 1.94, 2.007, 2.034, 2.1]) {
    const section = radialSpan("center", plane);
    assert(
      Math.abs(section.inner - 0.3) < 1e-5,
      "Blocked center pipe at " + plane
    );
  }
  const pipe = radialSpan("center", 2.1);
  const rim = radialSpan("center", 1.94).outer;
  assert(Math.abs(pipe.inner / rim - 0.076) < 0.005);
  assert(Math.abs(pipe.outer / rim - 0.111) < 0.006);
  console.log(
    "DTK 25 and 31, 720 intermediate sections, 16 exposed leaves and open center pipe"
  );
}
// With the bridge removed a back view has to encounter the working
// pinion before either star. With the pinion facing the plate, these
// same sight lines reached the short star or the smooth hub first.
{
  const escape = scene.getObjectByName("escape");
  const ray = new Raycaster();
  for (let i = 0; i < 144; i++) {
    const a = (i * Math.PI) / 72;
    ray.set(
      new Vector3(
        escape.position.x + 0.35 * Math.cos(a),
        escape.position.y + 0.35 * Math.sin(a),
        2
      ),
      new Vector3(0, 0, -1)
    );
    const hits = ray.intersectObject(escape, true);
    assert.equal(
      hits[0]?.object.userData.contact,
      "escapePinion",
      "Hidden escape pinion"
    );
    assert(
      Math.abs(hits[0].point.z - 0.221) < 1e-5,
      "Escape pinion face at ray " + i
    );
    for (const tag of ["long", "short"])
      assert(
        hits.some(
          (h) =>
            h.object.userData.contact === tag && h.point.z < hits[0].point.z
        ),
        "Missing escape level " + tag
      );
  }
  console.log("Escape pinion above both stars, 144 caseback rays");
}
console.log(
  "Escape star",
  star.teeth,
  "teeth. Axial pinions",
  winding.teeth,
  sliding.teeth
);
// Count tooth passages using the exported meshes and the animation. Test
// increments so the initial positions and ongoing ordinary time cancel.
const turns = pose({ ...initialClock(), turns: 1, turnsTarget: 1 });
assert(
  Math.abs(
    turns.axial.windingPinion * winding.teeth -
      turns.rotation.windingWheel * crownWheel.teeth
  ) < 1e-8
);
assert(
  Math.abs(
    turns.rotation.windingWheel * crownWheel.teeth +
      turns.rotation.ratchet * ratchet.teeth
  ) < 1e-8
);
const held = initialClock();
advance(held, 204500);
held.setting = true;
held.lift = 1;
for (const offset of [-60, -15, 1, 15, 60]) {
  const a = pose(held);
  const b = pose({ ...held, offset, offsetTarget: offset });
  const teeth = (b.axial.slidingPinion - a.axial.slidingPinion) * sliding.teeth;
  for (const [gear, sign] of [
    [setting, -1],
    [idler, 1],
    [minuteWheel, -1],
    [cannon, 1],
  ]) {
    const angle = b.rotation[gear.name] - a.rotation[gear.name];
    assert(
      Math.abs(teeth - sign * angle * gear.teeth) < 1e-8,
      "Stem mismatch at " + gear.name
    );
  }
}
console.log("Crown tooth passage agrees through winding and five settings");
const drive = wheel("drive", "brass", 2.56, 80);
const coupling = wheel("coupling", "gold", 2.56, 60);
const top = wheel("coupling", "gold", 2.77, 60);
const elevations = new Set();
const carrierWheel = scene.getObjectByName("coupling");
carrierWheel.traverse((m) => {
  if (m.material?.name !== "gold") return;
  const v = m.geometry.attributes.position;
  for (let i = 0; i < v.count; i++) {
    const point = new Vector3()
      .fromBufferAttribute(v, i)
      .applyMatrix4(m.matrixWorld);
    if (
      Math.hypot(
        point.x - carrierWheel.position.x,
        point.y - carrierWheel.position.y
      ) > 1
    )
      elevations.add(+point.z.toFixed(4));
  }
});
assert.deepEqual([...elevations].sort(), [2.56, 2.77], "single coupling rim");
contact(drive, coupling);
const runner = wheel("runner", "brass", 2.678, 160);
contact(
  { ...coupling, top: top.base, center: new Vector3(...couplingCenter(1), 0) },
  runner,
  2
);
assert(Math.abs(drive.radius - runner.radius) < 1e-5);
console.log(
  "Central runner",
  runner.teeth,
  "fine points, equal effective radius to drive"
);

// Isolate the steel pin above both plates. Compare its bearing to the
// photographed angles, independently of the colored teaching index.
const pinBounds = new Box3();
scene.getObjectByName("cam").traverse((mesh) => {
  if (mesh.material?.name !== "steel") return;
  const coords = mesh.geometry.attributes.position;
  for (let i = 0; i < coords.count; i++) {
    const v = new Vector3().fromBufferAttribute(coords, i);
    if (v.z > 3.07 && v.y < -1) pinBounds.expandByPoint(v);
  }
});
assert(!pinBounds.isEmpty());
const camPin = pinBounds.getCenter(new Vector3());
const demo = initialClock();
function pinBearing() {
  const angle = pose(demo).rotation.cam;
  return ((Math.atan2(-camPin.y, camPin.x) - angle) * 180) / Math.PI;
}
const before = pinBearing();
push(demo, "toggle", 0);
advance(demo, 700);
const during = pinBearing();
push(demo, "toggle", 700);
advance(demo, 1400);
const after = pinBearing();
console.log(
  "Cam pin, clockwise from right",
  before.toFixed(2),
  during.toFixed(2),
  after.toFixed(2)
);
assert(
  Math.abs(before - 113) < 1 &&
    Math.abs(during - 134.5) < 1 &&
    Math.abs(before - after) < 1e-6
);

// Test each local hit region against the exported geometry. In
// particular, the yoke cap must move and its two restraints must stay put.
const fittings = new Map();
let headCount = 0;
for (const group of scene.getObjectByName("arm").parent.children) {
  for (const f of group.userData.fittings ?? []) {
    assert(f.title && f.role && f.height > 0 && f.r > 0);
    const v = new Vector3();
    let found = false;
    for (const mesh of group.children) {
      const pos = mesh.geometry.attributes.position;
      for (let i = 0; i < pos.count; i++) {
        v.fromBufferAttribute(pos, i);
        if (
          v.z >= f.z - 0.001 &&
          v.z <= f.z + f.height + 0.001 &&
          Math.hypot(v.x - f.x, v.y - f.y) <= f.r + 0.001
        ) {
          found = true;
          break;
        }
      }
      if (found) break;
    }
    assert(found, "Unattached fitting: " + f.title);
    fittings.set(f.title, group.name);
    headCount++;
  }
}
assert.equal(headCount, 48);
assert.equal(fittings.get("Dial blade screw"), "dialBlade");
assert(!fittings.has("Recessed support screw"));
assert.equal(fittings.get("Inner yoke guide"), "startPivot");
assert.equal(fittings.get("Outer yoke guide"), "startPivot");
// Only the shoe below the train bridge stays behind when the lever lifts.
// Check both sides of the joint so the slotted arm and its cup lift together.
const lever = scene.getObjectByName("upperLever");
const blade = lever.children.filter((m) => m.material.name === "brushed");
assert.equal(blade.length, 1);
assert.equal(
  blade[0].userData.solidFaces.length,
  1,
  "Overlapping lever plates"
);
for (const [x, y] of [pivots.operating, innerGuide]) {
  sightLine.ray.origin.set(x, y, 3);
  assert(
    !sightLine.intersectObjects(blade, false).length,
    "Blocked guide slot"
  );
}
// Follow the flat between the two slots across the former step.
for (let i = 2; i <= 6; i++) {
  const [x, y] = pivots.operating.map(
    (p, j) => p + ((innerGuide[j] - p) * i) / 10
  );
  assert(
    Math.abs(topAt(lever, x, y).point.z - 2.76) < 1e-5,
    "Split lever face"
  );
}
for (const mesh of lever.children) {
  const { min, max } = new Box3().setFromObject(mesh);
  if (mesh.userData.seat === "bridge")
    assert(max.z <= 0.852 + 1e-5, "Operating lever left on the train bridge");
  else {
    assert.equal(mesh.userData.seat, undefined);
    assert(min.z >= 0.852 - 1e-5, "Pusher shoe lifted through the bridge");
  }
}
const supports = scene.getObjectByName("levers").children;
assert(
  !supports.some((mesh) => mesh.userData.contact === "boltGuide"),
  "unattached wedge beside the wire"
);
for (const key of ["boltSpring", "boltGuide"]) {
  const wire = scene.getObjectByName(key).children;
  assert(wire.length && wire.every((m) => m.userData.seat === "bridge"), key);
}
assert(
  supports.every((mesh) => mesh.userData.contact),
  "Untagged fixed hardware"
);
for (const tag of ["runnerSpring", "bridgeStop", "camStop"]) {
  const hardware = supports.filter((mesh) => mesh.userData.contact === tag);
  assert(
    hardware.length &&
      hardware.every((mesh) => mesh.userData.seat === "bridge"),
    tag
  );
}
assert.equal(fittings.get("Click pivot screw"), "click");
assert.equal(fittings.get("Click spring post"), "clickSpring");
assert.equal(fittings.get("Outer yoke guide"), "startPivot");
assert.equal(fittings.get("Inner yoke guide"), "startPivot");
assert.equal(fittings.get("Hour switch end screw"), "hourSwitch");
// The dial faces -Z. Probe the first exported surfaces, including the
// moving leaf behind the spring screw. Its edge must not fill the slot.
function checkHourSlots() {
  const caster = new Raycaster();
  const { ray } = caster;
  for (const [name, title, fixed, finish, angle, width, face, depth] of [
    [
      "hourSwitch",
      "Hour switch end screw",
      false,
      "silver",
      75.6,
      0.087,
      -2.891,
      0.082,
    ],
    [
      "hourSwitch",
      "Hour switch pivot",
      true,
      "polish",
      88.1,
      0.11,
      -2.81,
      0.055,
    ],
    [
      "hourLock",
      "Hour lock pivot",
      true,
      "silver",
      -44.4,
      0.112,
      -3.172,
      0.024,
    ],
    [
      "lockSpring",
      "Hour lock spring screw",
      true,
      "chrome",
      32.2,
      0.102,
      -3.229,
      0.024,
    ],
  ]) {
    const part = scene.getObjectByName(name);
    const { x, y } = part.userData.fittings.find((f) => f.title === title);
    const a = (angle * Math.PI) / 180;
    const along = new Vector3(Math.cos(a), Math.sin(a), 0);
    const across = new Vector3(-along.y, along.x, 0);
    const hit = (material) => {
      const first = caster.intersectObject(part, true)[0];
      assert(first, title);
      assert.equal(first.object.material.name, material, title);
      assert.equal(Boolean(first.object.userData.fixed), fixed, title);
      return first;
    };
    for (const offset of [-0.2, 0, 0.2]) {
      const point = part
        .localToWorld(new Vector3(x, y, -4))
        .addScaledVector(along, offset);
      caster.set(point, new Vector3(0, 0, 1));
      nearSurface(hit("dark").point.z, face + depth, title + " floor");
      for (const sign of [-1, 1]) {
        ray.origin.copy(point).addScaledVector(across, sign * 0.16);
        ray.direction.set(0, 0, 1);
        nearSurface(hit(finish).point.z, face, title + " flat");
        ray.origin.copy(point);
        ray.origin.z = face + depth / 2;
        ray.direction.copy(across).multiplyScalar(sign);
        // Angles rounded to 0.1 degree can move the wall by 0.00018 mm.
        nearSurface(hit(finish).distance, width / 2, title + " wall", 0.0003);
      }
    }
  }
}
checkHourSlots();
// The installed 3861 views have two different heads. Test the cap
// edges in the saved mesh and distinguish stationary from moving faces.
{
  const rocker = scene.getObjectByName("hourSwitch");
  const [end, pivot] = rocker.userData.fittings;
  const span = Math.hypot(end.x - pivot.x, end.y - pivot.y);
  const probe = new Raycaster(new Vector3(), new Vector3(0, 0, 1));
  for (const [f, fixed, ratio] of [
    [pivot, true, 0.192],
    [end, false, 0.14],
  ]) {
    assert(Math.abs(f.r / span - ratio) < 0.009, f.title);
    for (let i = 0; i < 72; i++) {
      const a = (i * Math.PI) / 36;
      for (const offset of [-0.041, 0.016]) {
        const r = f.r + offset;
        probe.ray.origin.set(
          rocker.position.x + f.x + r * Math.cos(a),
          rocker.position.y + f.y + r * Math.sin(a),
          -3.2
        );
        const cap = probe
          .intersectObject(rocker, true)
          .find((hit) => hit.point.z <= f.z + 0.05);
        assert.equal(Boolean(cap), offset < 0, f.title);
        if (cap)
          assert.equal(Boolean(cap.object.userData.fixed), fixed, f.title);
      }
    }
  }
  // A collision-free support can still cover the head in projection.
  // Keep a band clear around the pivot and locate the nearby edge.
  const support = scene.getObjectByName("dialSupport");
  function covered(x, y) {
    probe.ray.origin.set(rocker.position.x + x, rocker.position.y + y, -3.5);
    return probe.intersectObject(support, true).length > 0;
  }
  for (let i = 0; i < 180; i++) {
    const a = (Math.PI * i) / 90;
    for (const r of [pivot.r * 0.5, pivot.r, pivot.r + 0.2]) {
      assert(!covered(r * Math.cos(a), r * Math.sin(a)), "Covered pivot");
    }
  }
  // Unit direction along an image row towards the support.
  const supportAt = (r) => covered(-0.925 * r, 0.38 * r);
  assert(!supportAt(1.16) && supportAt(1.48), "Dial support silhouette");
  // Check the pierced plate independently of the dark ring under each cap.
  // Its face is just behind the cap, at z = -3.163. Test the actual face.
  const webAt = (x, y, radius, i) => {
    const angle = (i * Math.PI) / 180;
    probe.ray.origin.set(
      x + radius * Math.cos(angle),
      y + radius * Math.sin(angle),
      -3.5
    );
    return probe
      .intersectObject(support, true)
      .some(
        (hit) =>
          hit.object.material.name === "silver" &&
          Math.abs(hit.point.z + 3.163) < 0.001
      );
  };
  assert.equal(support.userData.fittings.length, 3);
  for (const { x, y, r } of support.userData.fittings) {
    for (let i = 0; i < 360; i++) {
      // The middle of the cap now has a real counterbore. Its narrower
      // annular floor is sampled separately below.
      assert(!webAt(x, y, r / 2, i), "Unbored dial screw");
      for (const radius of [r, r + 0.03]) {
        assert(webAt(x, y, radius, i), "Unsupported dial screw");
      }
    }
  }
  // The screw shoulder masks a sector of the escape jewel at its rim.
  for (const [name, r] of [
    ["fork", 0.54],
    ["balance", 0.83],
    ["escape", 0.432],
  ]) {
    const { x, y } = scene.getObjectByName(name).position;
    for (let i = 0; i < 360; i++) {
      for (const radius of [r / 2, r]) {
        assert(!webAt(x, y, radius, i), "Dial window covers " + name);
      }
    }
  }
  console.log("Dial support, 3240 seat rays and 2160 window rays");
  console.log("Dial support, 540 clear sightlines and two edge limits");
  console.log("Hour switch, 288 edge probes on the fixed and moving screws");
}

assert.equal(fittings.get("Coupling yoke pivot"), "bridge");
assert.equal(fittings.get("Coupling yoke retaining screw"), "levers");
assert.equal(fittings.get("Coupling bridge screw"), "arm");
assert.equal(fittings.get("Runner friction spring screw"), "levers");
for (const id of [
  "windingWheel",
  "click",
  "clickSpring",
  "hourLock",
  "hourSwitch",
  "settingBridge",
]) {
  const meshes = scene.getObjectByName(id).children;
  assert(
    meshes.some((m) => m.userData.fixed) &&
      meshes.some((m) => !m.userData.fixed)
  );
}
console.log(
  headCount,
  "fittings on",
  new Set(fittings.values()).size,
  "assemblies"
);
// Verify the case envelope against the exported solids, not just the design inputs.
const bounds = (id) => new Box3().setFromObject(scene.getObjectByName(id));
// Check the complete rotating envelope, including the shaft formerly
// drawn by the viewer alone. A camera angle can hide an intersection.
function envelope(mesh) {
  const p = mesh.geometry.attributes.position;
  let radius = 0;
  for (let i = 0; i < p.count; i++)
    radius = Math.max(radius, Math.hypot(p.getX(i), p.getY(i)));
  return radius;
}
// Check the actual hands in the zero pose in reference photo pixels.
for (const [name, length, tail] of [
  ["sweep", 205, 55],
  ["minute", 196, 0],
  ["hour", 133, 0],
  ["minutes", 56, 9],
  ["hours", 56, 9],
  ["second", 56, 9],
]) {
  const hand = scene.getObjectByName(name);
  const box = bounds(name);
  const reach = (box.max.y - hand.position.y) / dialScale;
  const back = (hand.position.y - box.min.y) / dialScale;
  console.log("Hand", name, reach.toFixed(2), "tail", back.toFixed(2));
  assert(Math.abs(reach - length) < 0.7);
  if (tail) assert(Math.abs(back - tail) < 1.2);
}
// Check the exported tips separately from the inlays. Both silhouettes
// include their bevels, and the minute insert also follows the blade bend.
for (const [name, tip, halfWidth, endZ] of [
  ["hour", 9.627919, 0.198895, -5.415],
  ["minute", 14.184493, 0.168518, -5.555882],
]) {
  const hand = scene.getObjectByName(name);
  const span = (finish) =>
    new Box3().setFromObject(
      hand.children.find((m) => m.material.name === finish)
    );
  const blade = span("rhodium");
  const insert = span("lume");
  nearSurface(blade.max.y, tip, name + " metal point");
  nearSurface(blade.max.y - insert.max.y, 1.27, name + " bare tip", 0.0002);
  nearSurface(insert.min.y, 2.236124, name + " insert root");
  nearSurface(insert.min.x, -halfWidth, name + " insert left");
  nearSurface(insert.max.x, halfWidth, name + " insert right");
  nearSurface(insert.max.z, endZ, name + " insert underside");
}
const luminous = scene
  .getObjectByName("sweep")
  .children.find((m) => m.material.name === "lume");
const kite = new Box3().setFromObject(luminous);
assert(kite.min.y > 110 * dialScale && kite.max.y < 150 * dialScale);
// A downturned tip can be lower than a hub it never passes over.
// Bound every triangle by its full Z range and a conservative radial
// interval. The nearest point of its XY box is at least as close as
// any point of the triangle. Rotation preserves radius and height.
function radialBands(id) {
  const bands = [];
  const box = new Box3();
  const v = new Vector3();
  const origin = new Vector3();
  scene.getObjectByName(id).traverse((mesh) => {
    if (!mesh.isMesh) return;
    const {
      index,
      attributes: { position: p },
    } = mesh.geometry;
    for (let i = 0; i < (index || p).count; i += 3) {
      box.makeEmpty();
      let maxRadius = 0;
      for (let j = i; j < i + 3; j++) {
        v.fromBufferAttribute(p, index ? index.getX(j) : j).applyMatrix4(
          mesh.matrixWorld
        );
        maxRadius = Math.max(maxRadius, Math.hypot(v.x, v.y));
        box.expandByPoint(v);
      }
      box.clampPoint(origin, v);
      for (
        let k = Math.floor(Math.hypot(v.x, v.y) * 25);
        k <= Math.floor(maxRadius * 25);
        k++
      ) {
        if (!bands[k]) bands[k] = box.clone();
        else bands[k].union(box);
      }
    }
  });
  return bands;
}
const profiles = Object.fromEntries(
  ["sweep", "minute", "hour"].map((id) => [id, radialBands(id)])
);
for (const [a, b] of [
  ["sweep", "minute"],
  ["minute", "hour"],
  ["sweep", "hour"],
]) {
  const gaps = profiles[a].flatMap((band, k) =>
    profiles[b][k] ? [profiles[b][k].min.z - band.max.z] : []
  );
  const gap = Math.min(...gaps);
  console.log("Rotating hands", a, b, gap.toFixed(4));
  assert(Number.isFinite(gap) && gap > 0);
}
for (const [id, drop] of [
  ["sweep", 0.32],
  ["minute", 0.24],
]) {
  const bands = profiles[id];
  const measured = bands.at(-1).max.z - bands[240].max.z;
  assert(Math.abs(measured - drop) < 0.004);
  for (const target of ["second", "minutes", "hours", "dial"]) {
    const gap = bounds(target).min.z - bounds(id).max.z;
    console.log("Hand clearance", id, target, gap.toFixed(4));
    assert(gap > 0);
  }
}
// The long pipes raise all three hands into the curved crystal.
// Compare complete radial envelopes, including both bent ends,
// bezels and inserts. Cover all rotation angles, even reversals.
const glass = radialBands("frontGlass");
for (const [id, bands] of Object.entries(profiles)) {
  const gap = Math.min(
    ...bands.flatMap((band, k) => band.min.z - glass[k].max.z)
  );
  console.log("Glass to rotating", id, gap.toFixed(4));
  assert(Number.isFinite(gap) && gap > 0, id + " inside front sapphire");
}
for (const target of ["second", "minutes", "hours", "dial"]) {
  assert(bounds(target).min.z - bounds("hour").max.z > 0);
}
nearSurface(
  bounds("second").min.z - bounds("sweep").min.z,
  2.098,
  "Center cap above registers"
);
// Check the visible register discs independently of the smaller center
// pins and the sockets underneath. Aim at facet midpoints of the 28-sided
// rim, 0.0001 mm inside each end of the bevel.
function checkRegisterHubs() {
  const ray = new Raycaster();
  for (const id of ["second", "minutes", "hours"]) {
    const hand = scene.getObjectByName(id);
    // The hub now extends behind the seven-pixel blade tail. Check both
    // layers separately from the complete nine-pixel envelope above.
    for (const finish of ["dark", "rhodium"]) {
      const layer = hand.children.find((m) => m.material.name === finish);
      assert(layer, id + " missing " + finish + " blade");
      const box = new Box3().setFromObject(layer);
      const tail = (hand.position.y - box.min.y) / dialScale;
      assert(Math.abs(tail - 7) < 1.2, id + " " + finish + " tail " + tail);
    }
    const hubs = hand.children.filter((m) => m.material.name === "chrome");
    for (let i = 0; i < 4; i++) {
      const angle = (i * Math.PI) / 2 + Math.PI / 28;
      const x = Math.cos(angle),
        y = Math.sin(angle);
      ray.ray.direction.set(-x, -y, 0);
      for (const [z, radius] of [
        [-3.8599, 0.6141],
        [-3.815, 0.65],
        [-3.7701, 0.6141],
      ]) {
        ray.ray.origin.set(hand.position.x + x, hand.position.y + y, z);
        const hit = ray.intersectObjects(hubs, false)[0];
        const label = id + " register hub at " + [i, z];
        assert(hit, "Missing " + label);
        nearSurface(1 - hit.distance, radius * Math.cos(Math.PI / 28), label);
      }
    }
  }
}
checkRegisterHubs();

// A hand can clear all five others while floating just above its staff.
// Require a receiving socket under each hub and measure the exported
// radial clearance from inside the joint, including the closing seam.
for (const [id, drive, radius] of [
  ["hour", "hourWheel", 1.097],
  ["minute", "cannon", 0.535],
  ["sweep", "runner", 0.097],
  ["second", "fourth", 0.129],
  ["minutes", "counter", 0.129],
  ["hours", "hourRecorder", 0.129],
]) {
  const hand = scene.getObjectByName(id);
  const shaft = scene.getObjectByName(drive);
  const { x, y } = hand.position;
  assert(Math.hypot(x - shaft.position.x, y - shaft.position.y) < 1e-6);
  const end = bounds(drive).min.z;
  let overlap = Infinity;
  const depths =
    id === "minute" || id === "hour"
      ? [0.018, 0.025, 0.034]
      : [0.05, 0.054, 0.058];
  const ray = new Raycaster();
  let largest = 0;
  let smallest = Infinity;
  for (let i = 0; i < 180; i++) {
    const angle = (i * Math.PI) / 90;
    const out = new Vector3(Math.cos(angle), Math.sin(angle), 0);
    const point = new Vector3(x, y, end).addScaledVector(out, radius + 0.0001);
    // The hand approaches from the dial side. No part of its receiving
    // tube may obstruct the path of the shaft before the final position.
    ray.set(new Vector3(point.x, point.y, end + 0.3), new Vector3(0, 0, -1));
    const ceiling = ray.intersectObject(hand, true)[0];
    assert(ceiling && ceiling.point.z < end, id + " obstructed insertion");
    const lip = new Vector3(x, y, end + 0.3).addScaledVector(
      out,
      radius + 0.02
    );
    ray.set(lip, new Vector3(0, 0, -1));
    const rim = ray.intersectObject(hand, true)[0];
    assert(rim, id + " missing sleeve");
    overlap = Math.min(overlap, rim.point.z - end);
    for (const depth of depths) {
      point.z = end + depth;
      ray.set(point, out);
      const outer = ray.intersectObject(hand, true)[0];
      ray.set(point, out.clone().negate());
      const inner = ray.intersectObject(shaft, true)[0];
      assert(outer && inner, id + " missing socket or pin");
      const gap = outer.distance + inner.distance;
      smallest = Math.min(smallest, gap);
      largest = Math.max(largest, gap);
    }
  }
  assert(overlap >= 0.04, id + " suspended above " + drive);
  assert(smallest > 0 && largest < 0.0023, id + " loose fit");
  console.log("Hand socket", id, drive, overlap, smallest, largest);
}
// Also test the hour hand independently of central socket depth. Compare
// axial limits where their full swept radial envelopes also overlap.
for (const id of ["hours", "minutes", "second"]) {
  const hand = scene.getObjectByName(id);
  const reach = Math.max(...hand.children.map(envelope));
  const near = Math.hypot(hand.position.x, hand.position.y) - reach;
  const common = profiles.hour.slice(Math.floor(near * 25)).filter(Boolean);
  const top = bounds(id).min.z;
  assert(common.length && common.every((band) => band.max.z < top));
}
const drum = scene.getObjectByName("barrel");
// The barrel floor must clear both the mainspring
// below it and the visible ratchet wheel above it.
const cover = scene
  .getObjectByName("lid")
  .children.find((m) => m.material.name === "brass");
const shell = new Box3().setFromObject(cover);
assert(
  shell.min.z > bounds("coil").max.z && shell.max.z < bounds("ratchet").min.z
);

assert(
  bounds("arbor").min.z < shell.min.z &&
    bounds("arbor").max.z > bounds("ratchet").max.z
);
const minuteCounter = scene.getObjectByName("counter");
const staff = minuteCounter.children.find((m) => m.material.name === "chrome");
const staffBox = new Box3().setFromObject(staff);
const clearance =
  drum.position.distanceTo(minuteCounter.position) -
  Math.max(...drum.children.map(envelope)) -
  envelope(staff);
// Include the broad upper shank visible in DTK 19. The full-turn
// envelopes clear by 0.92897 mm at the existing centers.
assert(drum.position.y < 0 && Math.abs(clearance - 0.92897) < 0.00002);
assert(
  Math.abs(bounds("minutes").max.z - staffBox.min.z - 0.143) < 0.001 &&
    staffBox.max.z >= 1.53
);
assert(bounds("transfer").min.z > bounds("lid").max.z);
console.log(
  "Minute staff to barrel teeth, minimum radial clearance",
  clearance.toFixed(3)
);
// Conservative radial bounds for an entire revolution. Include any
// triangle touching the band. Use its furthest vertex for outer reach
// and its closest projected point for an aperture, including the face.
function drumBand(group, low, high) {
  let outer = 0,
    inner = Infinity;
  const origin = new Vector3(),
    nearest = new Vector3();
  for (const mesh of group.children) {
    const {
      index,
      attributes: { position },
    } = mesh.geometry;
    for (let i = 0; i < (index?.count ?? position.count); i += 3) {
      const tri = [i, i + 1, i + 2].map((j) =>
        new Vector3()
          .fromBufferAttribute(position, index ? index.getX(j) : j)
          .applyMatrix4(mesh.matrixWorld)
      );
      if (tri.every((p) => p.z < low) || tri.every((p) => p.z > high)) continue;
      for (const p of tri) {
        p.sub(drum.position).setZ(0);
        outer = Math.max(outer, p.length());
      }
      const face = new Triangle(...tri);
      if (face.getArea() > 1e-12) {
        face.closestPointToPoint(origin, nearest);
        inner = Math.min(inner, nearest.length());
      }
      // Edge-on faces project onto lines.
      for (const [j, a] of tri.entries()) {
        const delta = tri[(j + 1) % 3].clone().sub(a);
        const t = Math.max(
          0,
          Math.min(1, -a.dot(delta) / (delta.lengthSq() || 1))
        );
        inner = Math.min(inner, delta.multiplyScalar(t).add(a).length());
      }
    }
  }
  assert(outer > 0 && Number.isFinite(inner));
  return { outer, inner };
}
const plateGroup = scene.getObjectByName("plate");
const pinion = scene.getObjectByName("hourClutch");
const floor = -1.85;
const staffGap = bounds("barrel").min.z - bounds("hourRecorder").max.z;
const floorGap = bounds("barrel").min.z - floor;
const pocketGap =
  drumBand(plateGroup, floor, -0.55).inner - drumBand(drum, floor, -0.55).outer;
const exitGap =
  Math.min(
    drumBand(plateGroup, -2.06, floor).inner,
    drumBand(scene.getObjectByName("dialPlate"), -2.16, -2.06).inner
  ) - drumBand(pinion, -3.22, floor).outer;
const neckGap =
  drumBand(drum, -1.72, -1.598).inner - drumBand(pinion, -1.72, -1.598).outer;
for (const [gap, minimum] of [
  [staffGap, 0.3],
  [floorGap, 0.02],
  [pocketGap, 0.09],
  [exitGap, 1.2],
  [neckGap, 0.45],
])
  assert(gap > minimum, "Barrel clearance " + gap + " <= " + minimum);
console.log(
  "Full-turn barrel bounds, staff, floor, pocket, exit, neck",
  ...[staffGap, floorGap, pocketGap, exitGap, neckGap].map((g) => g.toFixed(5))
);
// The dial-side arbor crosses the loose wheel, sleeve, flange,
// pierced cover and into the chamber. The winding land steps out just
// inside the cover. Project triangles over the full length of each band.
const windingArbor = scene.getObjectByName("arbor");
const journalRadius = drumBand(windingArbor, -2.8, -1.22).outer;
assert(Math.abs(journalRadius - 0.512) < 1e-4);
const passage = [pinion, drum].map(
  (part) => drumBand(part, -2.8, -1.22).inner - journalRadius
);
for (const gap of passage) assert(gap > 0.016 && gap < 0.03);
const driveRay = new Raycaster();
function scanDrive(part, x, y, z, direction) {
  driveRay.set(
    new Vector3(drum.position.x + x, drum.position.y + y, z),
    direction
  );
  return driveRay.intersectObject(part, true)[0]?.distance ?? Infinity;
}
const deep = new Vector3(0, 0, 1);
const shallow = new Vector3(0, 0, -1);
for (const side of [-1, 1]) {
  const y = side * 1.9;
  for (const x of [-0.28, 0, 0.28]) {
    const floor = scanDrive(drum, x, y, -1.85, deep);
    for (const offset of [-0.13, 0.13]) {
      const cap = scanDrive(drum, x, y + offset, -1.85, deep);
      assert(Math.abs(floor - cap - 0.078) < 1e-5);
    }
  }
  // Probe the shank from inside the annular clearance. Its hole
  // continues through the spring, support shoulder and cover.
  for (const z of [-1.637, -1.54, -1.326]) {
    for (let i = 0; i < 36; i++) {
      const a = (i * Math.PI) / 18;
      const d = new Vector3(Math.cos(a), Math.sin(a), 0);
      const x = d.x * 0.23,
        v = y + d.y * 0.23;
      const out = scanDrive(drum, x, v, z, d);
      const into = scanDrive(drum, x, v, z, d.negate());
      assert(
        out > 0.003 && out < 0.023 && into > 0.004 && into < 0.009,
        JSON.stringify({ side, z, i, out, into })
      );
    }
  }
}
for (let i = 0; i < 72; i++) {
  const a = (i * Math.PI) / 36;
  const x = Math.cos(a),
    y = Math.sin(a);
  const gap =
    scanDrive(pinion, x, y, -1.3985, shallow) +
    scanDrive(drum, x, y, -1.3985, deep);
  assert(Math.abs(gap - 0.001) < 1e-5);
  for (const z of [-2.7, -2, -1.46, -1.25, -0.26, -0.02]) {
    const direction = new Vector3(-x, -y, 0);
    const radius = z < -1.22 ? 0.52 : 0.688;
    const shaft = scanDrive(windingArbor, x * radius, y * radius, z, direction);
    assert(shaft > 0.007 && shaft < 0.013);
  }
}
console.log(
  "Hour drive, two recessed slots, two pierced seats, cover thrust face and pinion/drum radial gaps",
  ...passage.map((x) => x.toFixed(5))
);
// Verify the pivots at both ends of the seven train and regulator
// axes, including the two stations on the projecting drive journal.
const seats = [
  ["center", "plate", -0.7, 0.392, 0.408],
  ["runner", "center", -3, 0.133, 0.151],
  ["runner", "center", -2.3, 0.21, 0.228],
  ["runner", "center", -0.05, 0.21, 0.228],
  ["counter", "plate", -0.72, 0.222, 0.24],
  ["counter", "plate", -2.3, 0.129, 0.154],
  ["third", "plate", -1.375, 0.124, 0.142],
  ["fourth", "plate", -0.7, 0.27, 0.286],
  ["intermediate", "plate", -0.7, 0.112, 0.13],
  ["escape", "plate", -0.7, 0.095, 0.113],
  ["fork", "plate", -0.7, 0.076, 0.094],
  ["balance", "plate", -0.84, 0.095, 0.113],
  ["balance", "plate", -1.78, 0.095, 0.113],
  ["center", "centerBridge", 2.1, 0.43, 0.448],
  ["third", "centerBridge", 2.1, 0.151, 0.169],
  ["fourth", "bridge", 1.74, 0.173, 0.191],
  ["intermediate", "intermediateBridge", 2.446, 0.128, 0.147],
  ["escape", "escapeBridge", 1.427, 0.076, 0.094],
  ["fork", "escapeBridge", 1.427, 0.076, 0.094],
  ["balance", "balanceCock", 2.476, 0.235, 0.254],
  ["balance", "balanceCock", 2.815, 0.235, 0.254],
  ["fourth", "drive", 2.442, 0.173, 0.19],
  ["fourth", "drive", 2.865, 0.173, 0.19],
  ["arbor", "bridge", 1.21, 0.218, 0.243],
  ["transfer", "centerBridge", 2.1, 0.056, 0.074],
  ["transfer", "works", 3.91, 0.056, 0.074],
  ["runner", "works", 3.94, 0.083, 0.101],
  ["counter", "works", 3.94, 0.083, 0.101],
  ["coupling", "arm", 3.31, 0.103, 0.121],
];
const journalRay = new Raycaster();
const arbor = scene.getObjectByName("fourth");
const wheelDrive = scene.getObjectByName("drive");
let minSeat = Infinity,
  maxSeat = 0;
for (const [name, holder, z, shaft, bore] of seats) {
  const shaftPart = scene.getObjectByName(name),
    sleeve = scene.getObjectByName(holder);
  for (let i = 0; i < 120; i++) {
    const a = (i * Math.PI) / 60;
    const dir = new Vector3(Math.cos(a), Math.sin(a), 0);
    const pt = new Vector3(
      shaftPart.position.x,
      shaftPart.position.y,
      z
    ).addScaledVector(dir, (shaft + bore) / 2);
    journalRay.set(pt, dir);
    const outer = journalRay.intersectObject(sleeve, true)[0]?.distance;
    journalRay.set(pt, dir.negate());
    const inner = journalRay.intersectObject(shaftPart, true)[0]?.distance;
    const gap = inner + outer;
    assert(
      inner > 0.003 && outer > 0.003 && gap > 0.01 && gap < 0.03,
      name + " in " + holder + " " + i + " " + z + " " + inner + " " + outer
    );
    minSeat = Math.min(minSeat, gap);
    maxSeat = Math.max(maxSeat, gap);
  }
}
console.log(
  `${seats.length} shaft stations, ${seats.length * 240} seat rays`,
  minSeat.toFixed(6),
  maxSeat.toFixed(6)
);
// A radial seat at rest cannot detect a pivot escaping during endshake.
// Probe the two actual thrust gaps, then recheck the opposite straight
// bearing in the wheel frame at each limit. The upper shoulder used to
// clear the lower entrance of the stone altogether.
{
  const wheel = scene.getObjectByName("transfer");
  const upper = scene.getObjectByName("works");
  const lower = scene.getObjectByName("centerBridge");
  const along = (mesh, pt, direction) => {
    journalRay.set(pt, direction);
    return journalRay.intersectObject(mesh, true)[0]?.distance ?? Infinity;
  };
  let rise = 0,
    fall = 0;
  for (let i = 0; i < 120; ++i) {
    const a = (i * Math.PI) / 60;
    const radial = new Vector3(Math.cos(a), Math.sin(a), 0);
    const at = (r, z) =>
      new Vector3(wheel.position.x, wheel.position.y, z).addScaledVector(
        radial,
        r
      );
    const hi = at(0.18, 3.4);
    const lo = at(0.18, 2.15);
    const up = along(wheel, hi, shallow) + along(upper, hi, deep);
    const down = along(wheel, lo, deep) + along(lower, lo, shallow);
    assert(
      up > 0.038 && up < 0.041 && down > 0.028 && down < 0.03,
      "Transfer thrust faces"
    );
    rise = Math.max(rise, up);
    fall = Math.max(fall, down);
    for (const [seat, z, dz] of [
      [lower, 2.12, up],
      [upper, 3.91, -down],
    ]) {
      const shaft = along(wheel, at(0.065, z - dz), radial.clone().negate());
      const wall = along(seat, at(0.065, z), radial);
      assert(
        shaft > 0.0089 && shaft < 0.01 && wall > 0.0088 && wall < 0.0091,
        "Transfer pivot leaves bearing"
      );
    }
  }
  console.log(
    "Transfer endshake toward upper and lower jewels",
    rise.toFixed(6),
    fall.toFixed(6)
  );
}
// The single groove changes direction with the wheel. Look outward at
// its lower end and compare the upper plane of the same tube.
const boreChecks = [];
for (const [z, range] of [
  [1.91, 0.2],
  [1.91, 0.33],
  [2.442, 0.2],
  [2.604, 0.2],
]) {
  const solid = [];
  for (let i = 0; i < 720; i++) {
    const a = (i * Math.PI) / 360;
    journalRay.set(
      new Vector3(arbor.position.x, arbor.position.y, z),
      new Vector3(Math.cos(a), Math.sin(a), 0)
    );
    const d =
      journalRay.intersectObject(wheelDrive, true)[0]?.distance ?? Infinity;
    solid.push(d < range);
  }
  const openings = solid.filter((s) => !s).length;
  const changes = solid.filter(
    (s, i) => s !== solid[(i + 1) % solid.length]
  ).length;
  assert.equal(changes, z === 1.91 ? 2 : 0);
  boreChecks.push(openings);
}
assert(boreChecks[0] > 86 && boreChecks[0] < 96, JSON.stringify(boreChecks));
assert(boreChecks[1] > 50 && boreChecks[1] < 60, JSON.stringify(boreChecks));
assert.equal(boreChecks[2] + boreChecks[3], 0);
console.log(
  "Split drive, 2880 bore rays. Open at foot then closed",
  boreChecks.join(" ")
);
// Read the bright wheel web itself through both exposed sides. Five
// parallel spokes join a continuous hub to the inner wall of the rim.
for (const [wheelInfo, web, width] of [
  [drive, wheelDrive, 0.146],
  [coupling, carrierWheel, 0.13],
]) {
  for (const [fraction, expected] of [
    [0.324, 0],
    [0.362, 5],
    [0.55, 5],
    [0.74, 5],
    [0.79, 5],
    [0.833, 0],
  ]) {
    const present = [];
    const radius = wheelInfo.outer * fraction;
    for (let i = 0; i < 720; i++) {
      const a = (i * Math.PI) / 360;
      journalRay.set(
        new Vector3(
          wheelInfo.center.x + radius * Math.cos(a),
          wheelInfo.center.y + radius * Math.sin(a),
          3.2
        ),
        new Vector3(0, 0, -1)
      );
      present.push(journalRay.intersectObject(web, true).length > 0);
    }
    const transitions = present.filter(
      (x, i) => x !== present[(i + 1) % present.length]
    ).length;
    assert.equal(transitions, expected * 2);
    const ratio = present.filter((x) => x).length / present.length;
    if (!expected) assert.equal(ratio, 1);
    else {
      const span = 2 * fraction * Math.sin((Math.PI * ratio) / expected);
      assert(
        Math.abs(span - width) < 0.008,
        wheelInfo.name + " spoke fraction " + span
      );
    }
  }
}
console.log(
  "Drive windows, 4320 projection rays, five spokes, two continuous lands"
);

// Each staff must actually enter its bearing. Sample the two bridge
// bores and the blind recorder bearing around their own axes.
const register = scene.getObjectByName("hourRecorder");
for (const [staff, seat, z, shaftRadius, seatRadius] of [
  [scene.getObjectByName("arbor"), "hourBridge", -3.14, 0.218, 0.243],
  [register, "hourBridge", -3.14, 0.129, 0.147],
  [register, "dialPlate", -2.24, 0.24, 0.258],
]) {
  const support = scene.getObjectByName(seat);
  const ray = new Raycaster();
  for (let i = 0; i < 120; i++) {
    const angle = (Math.PI * i) / 60;
    const dir = new Vector3(Math.cos(angle), Math.sin(angle), 0);
    // Cast radially at the actual staff and seat walls.
    const gap = (seatRadius - shaftRadius) / 2;
    const point = new Vector3(
      staff.position.x,
      staff.position.y,
      z
    ).addScaledVector(dir, shaftRadius + gap);
    ray.set(point, dir);
    const outer = ray.intersectObject(support, true)[0]?.distance;
    ray.set(point, dir.negate());
    const inner = ray.intersectObject(staff, true)[0]?.distance;
    assert(
      inner > 0.005 && outer > 0.005 && inner + outer < 0.03,
      staff.name + " in " + seat + " at " + i + " " + inner + " " + outer
    );
  }
}
console.log("Hour staff seats, 720 bearing rays");
// A ray pair at the track checks the real facing planes. The spring
// turns with the barrel and the annular track is axially symmetric.
const track = new Raycaster();
const angleHits = [];
let bevelHits = 0;
for (let i = 0; i < 720; i++) {
  const phi = (i * Math.PI) / 360;
  const at = new Vector3(
    drum.position.x + 1.3 * Math.cos(phi),
    drum.position.y + 1.3 * Math.sin(phi),
    -1.5975
  );
  const face = (group, z) => {
    track.set(at, new Vector3(0, 0, z));
    return track.intersectObject(group, true)[0]?.distance ?? Infinity;
  };
  const steel = face(pinion, 1);
  const spring = face(drum, -1);
  assert(steel < 0.0006);
  if (spring < 0.02) {
    // The rounded tips have a 0.012 bevel. Its slope is outside
    // the contact face. Neither surface may cut through the track.
    const offset = spring + steel - 0.001;
    assert(offset >= -1e-5 && offset <= 0.01201);
    if (Math.abs(offset) < 1e-5) angleHits.push(i);
    else bevelHits++;
  }
}
const tips = angleHits.filter((i) => !angleHits.includes((i + 719) % 720));
assert.equal(tips.length, 2);
assert(angleHits.length >= 72 && bevelHits > 0 && bevelHits <= 12);
assert.deepEqual(
  [0, 180, 360, 540].map((i) => angleHits.includes(i)),
  [true, false, true, false]
);
assert.equal(tips[1] - tips[0], 360);
console.log(
  "Spring track, 1440 rays, two opposing tips,",
  angleHits.length,
  "of 720 positions above the flange,",
  bevelHits,
  "bevel samples"
);
// Cast along each baton midway up its vertical walls, clear of the
// bevels. The luminous inserts and outer ends share one track.
function checkDialBatons() {
  const dial = scene.getObjectByName("dial");
  for (let hour = 1; hour <= 12; hour++) {
    const angle = (hour * Math.PI) / 6;
    const axis = new Vector3(-Math.sin(angle), Math.cos(angle), 0);
    const inner = [3, 6, 9].includes(hour) ? 11.516856 : 11.36497;
    for (const [finish, z, start, end] of [
      ["rhodium", -3.68, inner, 14.802784],
      ["lume", -3.744, 14.228169, 14.738624],
    ]) {
      const meshes = dial.children.filter((m) => m.material.name === finish);
      for (const [radius, sign, expected] of [
        [11, 1, start],
        [15, -1, end],
      ]) {
        const from = axis.clone().multiplyScalar(radius).setZ(z);
        const ray = new Raycaster(from, axis.clone().multiplyScalar(sign));
        const hit = ray.intersectObjects(meshes, false)[0];
        const label = `Hour ${hour} ${finish} from ${radius}`;
        assert(hit, "Missing " + label);
        nearSurface(hit.point.dot(axis), expected, label);
      }
    }
  }
}
checkDialBatons();

// Check the raised signatures on the finished solids. Isolate the dial
// mark between the lettering and the twin plots, clear of the hour hand.
const emblem = new Box3();
scene.getObjectByName("dial").traverse((mesh) => {
  if (mesh.material?.name !== "rhodium") return;
  const pos = mesh.geometry.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const point = new Vector3()
      .fromBufferAttribute(pos, i)
      .applyMatrix4(mesh.matrixWorld);
    if (
      Math.abs(point.x) < 1.2 &&
      point.y > 125 * scale &&
      point.y < 151 * scale
    )
      emblem.expandByPoint(point);
  }
});
const dialRise = -3.63 - emblem.min.z;
// Measure the actual polished end. A second face in front of the flutes
// used to hide 0.051 of the signature while the nominal datum still passed.
const crown = scene.getObjectByName("crown");
const crownFinish = (name) =>
  new Box3().setFromObject(
    crown.children.find((o) => o.material.name === name)
  );
const crownFace = crownFinish("polish").min.x;
const crownMark = crownFinish("brushed");
const crownRise = crownFace - crownMark.min.x;
assert(Math.abs(crownFace + 22.79) < 0.001, "Crown face reach");
assert(Math.abs(crownMark.max.x - crownFace - 0.005) < 0.001);
for (let i = 0; i < 48; i++) {
  const angle = (i * Math.PI) / 24;
  for (const r of [2.1, 2.75, 2.85]) {
    const ray = new Raycaster(
      new Vector3(
        -25,
        r * Math.cos(angle),
        crown.position.z + r * Math.sin(angle)
      ),
      new Vector3(1, 0, 0)
    );
    const hit = ray.intersectObject(crown, true)[0];
    assert.equal(hit.object.material.name, "polish");
    assert(Math.abs(hit.point.x - crownFace) < 0.001);
  }
}
console.log(
  "Applied dial and crown signatures",
  dialRise.toFixed(3),
  crownRise.toFixed(3)
);
assert(
  Math.abs(dialRise - 0.14) < 0.001 && Math.abs(emblem.max.z + 3.63) < 0.001
);
assert(bounds("hour").max.z < emblem.min.z);
assert(Math.abs(crownRise - 0.175) < 0.001);
// Slice the projected case at the two shoulder stations from the
// catalogue silhouette. Changes to a guard can conceal a cap even
// when the end is at the right radius from the movement centre.
function shoulderReach(axis, across, station) {
  let reach = -Infinity;
  const a = new Vector3();
  const b = new Vector3();
  scene.getObjectByName("caseBand").traverse((mesh) => {
    if (!mesh.isMesh) return;
    const {
      attributes: { position },
      index,
    } = mesh.geometry;
    const vertex = (point, i) =>
      point
        .fromBufferAttribute(position, index ? index.getX(i) : i)
        .applyMatrix4(mesh.matrixWorld);
    for (let i = 0; i < (index?.count ?? position.count); i += 3) {
      vertex(a, i + 2);
      for (let j = i; j < i + 3; ++j) {
        vertex(b, j);
        const u = a.dot(across) - station;
        const v = b.dot(across) - station;
        if (u * v <= 0 && Math.abs(u - v) > 1e-10)
          reach = Math.max(reach, a.lerp(b, u / (u - v)).dot(axis));
        a.copy(b);
      }
    }
  });
  return reach;
}

for (const [name, sign] of [
  ["upperPusher", 1],
  ["lowerPusher", -1],
]) {
  const cap = scene.getObjectByName(name);
  let reach = 0;
  const axis = new Vector3(-Math.cos(0.431), sign * Math.sin(0.431), 0);
  for (const part of cap.children) {
    const pos = part.geometry.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const point = new Vector3()
        .fromBufferAttribute(pos, i)
        .applyMatrix4(part.matrixWorld);
      reach = Math.max(reach, point.dot(axis));
    }
  }
  const diameter = bounds(name).getSize(new Vector3()).z;
  assert(Math.abs(reach - 23.67) < 0.01 && Math.abs(diameter - 4.916) < 0.002);
  const across = new Vector3(Math.sin(0.431), sign * Math.cos(0.431), 0);
  const left = shoulderReach(axis, across, -74 / 25);
  const right = shoulderReach(axis, across, 74 / 25);
  const exposed = reach - (left + right) / 2;
  assert(Math.abs(exposed * 25 - 52.214) < 0.01, name + " exposed length");
  console.log(
    name,
    "cap reach, diameter and projection past mean shoulders",
    reach.toFixed(2),
    diameter.toFixed(2),
    exposed.toFixed(4)
  );
}
const body = bounds("caseBand");
const thickness = bounds("rim").max.z - bounds("frontGlass").min.z;
const size = body.getSize(new Vector3());
assert(
  Math.abs(size.x - 42) < 0.01 &&
    Math.abs(size.y - 47.5) < 0.01 &&
    Math.abs(thickness - 13.54) < 0.01
);
console.log(
  "Case envelope without controls",
  size.x.toFixed(2),
  size.y.toFixed(2),
  thickness.toFixed(2)
);
for (const id of ["frontGlass", "rearGlass"]) {
  const lens = scene.getObjectByName(id);
  const mesh = lens.children.find((o) => o.material?.name === "sapphire");
  assert(mesh?.material.transparent && mesh.material.opacity < 0.2);
}
assert(bounds("rearGlass").min.z > bounds("works").max.z);
assert(bounds("frontGlass").max.z < bounds("dial").min.z);
assert(!scene.getObjectByName("camFollower"));
assert(scene.getObjectByName("switchTail").userData.part === "switchTail");

const middle = scene.getObjectByName("caseBand");
for (const material of ["brushed", "mirror"]) {
  const mesh = middle.children.find((o) => o.material?.name === material);
  assert(mesh);
  const extent = new Box3().setFromObject(mesh);
  assert(
    extent.min.x < -19 &&
      extent.max.x > 19 &&
      extent.min.y < -23 &&
      extent.max.y > 23
  );
}
for (const sign of [-1, 1])
  for (const side of [-1, 1]) {
    const width = (y) =>
      new Raycaster(
        new Vector3(0, sign * y, 1.6),
        new Vector3(side, 0, 0)
      ).intersectObject(middle, true)[0].distance;
    assert(Math.abs(width(20.6) - 10) < 0.01);
    assert(Math.abs(width(21.35) - 11.36) < 0.01);
  }
console.log(
  "Four lug inner faces, 20.00 span, 1.36 blind sockets. Both flank finishes present."
);

// Optional input for the camera sensitivity study. Use the height of
// the first surface hit on each axis, including screw heads and jewels.
// DTK 25, 28 and 31. The bosses remain with the mainplate, including
// after the train bridge lifts. Probe the exported shanks and counterbores.
const bridgeBase = scene.getObjectByName("plate"),
  pallet = scene.getObjectByName("escapeBridge");
// DTK 23. Test the floor, both walls and the polished flats at three
// points along each slot. The other screws retain their own profiles.
{
  const cuts = [
    ["bridge", 3.48, -11.44, 0.845, 0.596, 0.12],
    ["bridge", -8.45, 4.695, 0.865, 2.22, 0.12],
    ["bridge", 12.46, -0.47, 0.821, 1.765, 0.12],
    ["levers", -4.16, -2.17, 0.54, 0.383, 0.12],
    ["intermediateBridge", 10.17, 6.53, 0.789, 2.501, 0.12],
    ["escapeBridge", 1.9520026, 4.9978785, 0.726, 1.18, 0.135],
    ["escapeBridge", 4.3156634, 11.320919, 0.726, 1.283, 0.135],
  ];
  const probe = new Raycaster();
  for (const [name, x, y, r, angle, half] of cuts) {
    // The thirty chords per flat meet the wall at an obtuse turn.
    // The extruder clips the bevel mitre to sqrt(2) times its size.
    const bevel = 0.022,
      cut = Math.asin((half * r + bevel) / (0.933 * r));
    const turn = cut + (Math.PI - 2 * cut) / 60;
    const wallRadius = half * r + bevel * (1 - Math.sqrt(1 - Math.sin(turn)));
    const surfaces = scene.getObjectByName(name).children;
    const normal = new Vector3(-Math.sin(angle), Math.cos(angle), 0);
    for (const u of [-0.66, 0, 0.66]) {
      const axis = new Vector3(
        x + r * u * Math.cos(angle),
        y + r * u * Math.sin(angle),
        4
      );
      const sample = (offset) => {
        probe.set(
          axis.clone().addScaledVector(normal, offset * r),
          new Vector3(0, 0, -1)
        );
        return probe.intersectObjects(surfaces, false)[0];
      };
      const floor = sample(0);
      assert.equal(floor.object.material.name, "slot", name + " groove floor");
      for (const sign of [-1, 1]) {
        assert.equal(
          sample(sign * (half - 0.01)).object.material.name,
          "slot",
          name + " clear groove"
        );
        const flat = sample(sign * (half + 0.07));
        assert.equal(flat.object.material.name, "polish", name + " screw flat");
        assert(
          Math.abs(flat.point.z - floor.point.z - 0.087) < 0.00001,
          name + " cut depth"
        );
        probe.set(
          floor.point.clone().add(new Vector3(0, 0, 0.04)),
          normal.clone().multiplyScalar(sign)
        );
        const wall = probe.intersectObjects(surfaces, false)[0];
        assert(
          Math.abs(wall.distance - wallRadius) < 0.00001,
          name + " groove width"
        );
      }
    }
  }
  console.log("Seven exposed screw slots, 42 walls and polished flats");
}
// DTK 23, 28 and 29. Probe the three fasteners separately from their
// mounting surfaces. A cap modeled on an uncut bridge must fail here.
{
  const screws = trainBridge.children.filter(
    (m) => m.userData.contact === "trainScrew"
  );
  const carrier = trainBridge.children.filter(
    (m) => m.userData.contact !== "trainScrew"
  );
  const seatProbe = new Raycaster();
  const down = new Vector3(0, 0, -1);
  const up = new Vector3(0, 0, 1);
  const sample = (parts, start, direction) => {
    seatProbe.set(start, direction);
    return seatProbe.intersectObjects(parts, false)[0]?.point.z;
  };
  const plate = bridgeBase.children;
  const axes = [
    ["Train bridge rim screw", 3.48, -11.44, 0.845],
    ["Inner bridge screw", -8.45, 4.695, 0.865],
    ["Outer ledge fixing", 12.46, -0.47, 0.821],
  ];
  for (const [name, x, y, r] of axes) {
    const record = trainBridge.userData.fittings.find((f) => f.title === name);
    assert(
      record &&
        Math.abs(record.x - x) < 1e-6 &&
        Math.abs(record.y - y) < 1e-6 &&
        Math.abs(record.r - r) < 1e-6,
      name
    );
    let landed = 0;
    for (let i = 0; i < 120; i++) {
      const a = ((i + 0.25) * Math.PI) / 60;
      const d = new Vector3(Math.cos(a), Math.sin(a), 0);
      const pt = (radius, z) => new Vector3(x, y, z).addScaledVector(d, radius);
      const at = (value, z) => Math.abs(value - z) < 0.000003;
      const foot = pt(0.592, 1.02);
      assert(
        at(sample(carrier, foot, up), 1.046),
        "Undercut bridge at " + name
      );
      if (at(sample(plate, pt(0.592, 1.08), down), 1.046)) landed++;
      assert(
        at(sample(carrier, pt(0.601, 3), down), 1.37) &&
          at(sample(screws, pt(0.601, 1.29), up), 1.37),
        "Head not seated at " + name
      );
      assert(
        sample(carrier, pt(0.486, 3), down) === undefined,
        "Closed shank bore at " + name
      );
      assert(
        sample(carrier, pt(r + 0.013, 3), down) < 1.371,
        "Obstructed head at " + name
      );
      assert(
        at(sample(screws, pt(0.3, -0.9), up), -0.762),
        "Shank missing at " + name
      );
      assert(
        sample(plate, pt(0.466, 1.08), down) < -0.77,
        "Blocked receiver at " + name
      );
    }
    assert(landed >= 92, "Insufficient mainplate bearing at " + name);
    // On a helical thread the height at fixed radius advances by a
    // quarter of the pitch every quarter turn. Flat rings cannot pass.
    for (let j = 0; j < 4; j++) {
      const a = ((j + 0.12) * Math.PI) / 2;
      seatProbe.set(
        new Vector3(x + 0.42 * Math.cos(a), y + 0.42 * Math.sin(a), 1.1),
        down
      );
      const hits = seatProbe
        .intersectObjects(screws, false)
        .filter((h) => h.point.z > -0.75);
      assert.equal(hits.length, 7, name + " thread");
      for (let k = 0; k < hits.length; k++) {
        const h = hits[k].point.z;
        const expected = -0.635 + 0.24 * (6 - k + a / (2 * Math.PI)) + 0.056;
        assert(Math.abs(h - expected) < 0.005, "Thread lead at " + name);
      }
    }
    console.log(
      name,
      landed,
      "of 120 support directions, seated head and seven turns"
    );
  }
}
const seatProbe = new Raycaster();
// The service views have the runner removed. Check both tips, the eye,
// the stepped bearing and the running surface in the assembled export.
{
  const parts = (name) => scene.getObjectByName(name).children;
  const topAt = (body, x, y, up = false) => {
    seatProbe.set(
      new Vector3(x, y, up ? 2.24 : 3),
      new Vector3(0, 0, up ? 1 : -1)
    );
    return seatProbe.intersectObjects(body, false)[0];
  };
  // Project the original 17 DTK 30 samples from their own pivot. The
  // radii below are measured in the photograph, independent of the cuts.
  const deck = [...parts("bridge"), ...parts("centerBridge")];
  for (const [wheel, tolerance, readings] of [
    [
      "center",
      0.07,
      [
        [-2.90267, 4.38498],
        [-2.67211, 4.38763],
        [-2.37498, 4.3923],
        [-2.15627, 4.39211],
        [-1.84638, 4.35284],
        [-1.61184, 4.32601],
        [-1.32651, 4.28461],
        [-1.11541, 4.2507],
        [-0.91568, 4.30533],
      ],
    ],
    [
      "third",
      0.13,
      [
        [-2.14041, 1.77633],
        [-1.75435, 1.72851],
        [-1.33894, 1.62228],
        [-0.8599, 1.6014],
        [-0.46661, 1.49649],
        [0.00883, 1.5095],
        [0.47721, 1.46169],
        [1.14206, 1.50028],
      ],
    ],
  ]) {
    const { x, y } = scene.getObjectByName(wheel).position;
    for (const [i, [a, radius]] of readings.entries()) {
      const bottom = (r) => {
        seatProbe.set(
          new Vector3(x + r * Math.cos(a), y + r * Math.sin(a), 0),
          new Vector3(0, 0, 1)
        );
        return seatProbe.intersectObjects(deck, false)[0]?.point.z;
      };
      const stop = wheel === "center" && i === 1 ? 1.363 : 2.066;
      assert(
        Math.abs(bottom(radius - tolerance) - stop) < 1e-5,
        wheel + " pocket roof " + i
      );
      assert(
        Math.abs(bottom(radius + tolerance) - 1.046) < 1e-5,
        wheel + " pocket wall " + i
      );
    }
  }
  console.log(
    "Train bridge underside, 34 rays across two photographed pocket edges"
  );
  // The three holes share a curved relief on the winding side.
  // Check the actual counterbores, ledges and post against the export.
  for (const [x, y, z] of [
    [11.57, -5.83, 1.189],
    [11.759, -4.81, 1.189],
    [10.925, -3.36, 1.189],
    [9.61, -4.79, 1.189],
    [7.155, -3.87, 1.298],
    [-10.78, -6.26, 1.238],
    [0.1, -11.16, 1.238],
  ]) {
    seatProbe.set(new Vector3(x, y, 0), new Vector3(0, 0, 1));
    const reverse = seatProbe.intersectObjects(deck, false)[0];
    assert(
      reverse && Math.abs(reverse.point.z - z) < 1e-5,
      "Reverse bridge at " + [x, y, reverse?.point.z]
    );
  }
  // Test the shoulder outside the pilot bore, then the pin within
  // the bore. A ray along the centre cannot measure the seating plane.
  const click = parts("click");
  for (let i = 0; i < 48; i++) {
    const a = (Math.PI * i) / 24;
    for (const r of [0.232, 0.32]) {
      const x = 2.04 + r * Math.cos(a);
      const y = -9.25 + r * Math.sin(a);
      seatProbe.set(new Vector3(x, y, 0), new Vector3(0, 0, 1));
      const seat = seatProbe.intersectObjects(deck, false)[0];
      const stem = topAt(click, x, y);
      if (r < 0.25) {
        assert(!seat && Math.abs(stem.point.z - 1.702) < 1e-5, "Click pilot");
      } else {
        assert(Math.abs(seat.point.z - 1.189) < 1e-5, "Click seating face");
        assert(
          Math.abs(seat.point.z - stem.point.z - 0.004) < 1e-5,
          "Click post seat"
        );
      }
    }
  }
  const face = parts("centerBridge");
  for (const [x, y, expected] of [
    [0.65, 0, "bushing"],
    [0.487, 0, "bushing"],
    [4.22, -2, "ruby"],
    [-3.18, 1.882, "ruby"],
  ]) {
    assert.equal(topAt(face, x, y)?.object.material.name, expected);
  }
  assert.equal(topAt(parts("plate"), 0.52, 0)?.object.material.name, "bushing");
  const leaf = parts("levers").filter(
    (m) =>
      m.userData.contact === "runnerSpring" && m.material.name === "brushed"
  );
  assert.equal(leaf.length, 1);
  assert.equal(leaf[0].userData.solidFaces.length, 1);
  const angle = Math.atan2(2.17, 4.16);
  const local = (x, y) => [
    x * Math.cos(angle) - y * Math.sin(angle),
    x * Math.sin(angle) + y * Math.cos(angle),
  ];
  for (let i = 0; i < 72; i++) {
    const a = (i * Math.PI) / 36;
    assert(
      !topAt(leaf, 0.36 * Math.cos(a), 0.36 * Math.sin(a)),
      "Fork overlaps staff"
    );
  }
  for (const sign of [-1, 1]) {
    for (const t of [-0.05, 0, 0.05]) {
      const [x, y] = local(t, sign * 0.477);
      const tip = topAt(leaf, x, y);
      const underside = topAt(parts("finger"), x, y, true);
      assert(Math.abs(tip.point.z - 2.257) < 0.00001);
      assert(Math.abs(underside.point.z - tip.point.z - 0.003) < 0.00001);
    }
    assert(topAt(leaf, ...local(-2.5, 0.195 * sign)));
    assert(!topAt(leaf, ...local(-2.5, 0.235 * sign)));
  }
  // Sample the neck and the flat heel of the U from both sides. Merely
  // checking tip heights misses a diagonal cut through the bearing surface
  // if long cap triangles straddle the bend. The 16 intervals interpolate
  // the cubic within 0.000176 mm. The parallel faces retain the stock gauge.
  for (let i = 0; i <= 128; i++) {
    const u = i / 128;
    const x = -3.18 + 2.02 * u;
    const z = 2.197 + 0.06 * u * u * (3 - 2 * u);
    for (const y of [-0.1, 0, 0.1]) verifySpring(x, y, z, 0.00018);
  }
  for (let i = 0; i <= 64; i++) {
    const x = -1.16 + (0.71 * i) / 64;
    for (const y of [-0.1, 0, 0.1]) verifySpring(x, y, 2.257, 0.00001);
  }
  function verifySpring(x, y, z, tolerance) {
    const [u, v] = local(x, y);
    const top = topAt(leaf, u, v)?.point.z;
    seatProbe.set(new Vector3(u, v, 2.12), new Vector3(0, 0, 1));
    const bottom = seatProbe.intersectObjects(leaf, false)[0]?.point.z;
    assert(
      Math.abs(top - z) < tolerance,
      "Runner spring bend at " + [x, y, top]
    );
    assert(
      Math.abs(top - bottom - 0.056) < 0.00001,
      "Runner spring gauge at " + [x, y, top, bottom]
    );
  }
  assert(Math.abs(topAt(face, ...local(-2.52, 0)).point.z - 2.121) < 0.00001);
  assert(
    Math.abs(topAt(face, ...local(-2.52, 1.03)).point.z - 2.121) < 0.00001
  );
  console.log(
    "Runner spring: continuous fork, six tip gaps, 72 radial clearances, two bushings and two adjacent jewels"
  );
}
// DTK 24 exposes the threads and heads. The second service shows
// the yoke opening with the pivot out. Test the actual removable pieces.
{
  const body = trainBridge.children.filter((m) => m.userData.seat !== "arm");
  const pin = trainBridge.children.filter((m) => m.userData.seat === "arm");
  assert(pin.length && pin.every((m) => m.userData.fixed));
  seatProbe.set(new Vector3(shoulder.x, shoulder.y, 3), new Vector3(0, 0, -1));
  assert.equal(
    seatProbe.intersectObjects(pin, false)[0].object.material.name,
    "black"
  );
  assert(
    !seatProbe.intersectObjects(body, false).length,
    "Head left on bridge"
  );
  for (let j = 0; j < 120; j++) {
    const a = (Math.PI * j) / 60,
      d = new Vector3(Math.cos(a), Math.sin(a), 0);
    const axis = new Vector3(shoulder.x, shoulder.y, 1.96);
    seatProbe.set(axis, d);
    // The turned lip sets the bore below the mouth of the pivot seat.
    assert(
      Math.abs(seatProbe.intersectObjects(body, false)[0].distance - 0.382) <
        0.002,
      "Pivot bore"
    );
    seatProbe.set(axis.clone().addScaledVector(d, 0.36), d.clone().negate());
    assert(
      Math.abs(seatProbe.intersectObjects(pin, false)[0].distance - 0.022) <
        0.004,
      "Pivot stem"
    );
    seatProbe.set(
      axis.clone().addScaledVector(d, 0.37).setZ(3),
      new Vector3(0, 0, -1)
    );
    assert(
      !seatProbe.intersectObjects(body, false).length,
      "Closed pivot opening"
    );
  }
}
const receiver = [
  [pallet, 1.9520026, 4.9978785, 0.301, 1.125],
  [pallet, 4.3156634, 11.320919, 0.301, 1.125],
  [support, 10.17, 6.53, 0.321, 1.415],
];
for (const [carrier, x, y, radius, landing] of receiver) {
  const threaded = carrier === pallet;
  const label = threaded ? "palletScrew" : "intermediateScrew";
  const shaft = carrier.children.filter((m) => m.userData.contact === label);
  const deck = carrier.children.filter((m) => m.userData.contact !== label);
  const clearanceRadius = threaded ? 0.55 : 0.395;
  const bearingRadius = threaded ? 0.63 : 0.45;
  const levels = [
    0.51,
    0.91,
    landing - 0.022,
    ...(threaded ? [1.16, 1.22] : [1.45, 1.72, 2.04, 2.21, 2.29]),
  ];
  for (const z of levels) {
    for (let i = 0; i < 180; i++) {
      const a = (i * Math.PI) / 90,
        dir = new Vector3(Math.cos(a), Math.sin(a), 0);
      const start = 0.361;
      const o = new Vector3(x, y, z).addScaledVector(dir, start);
      seatProbe.set(o, dir);
      const wall = seatProbe.intersectObjects(
        z < landing ? bridgeBase.children : deck,
        false
      )[0];
      seatProbe.set(o, dir.negate());
      const hit = seatProbe.intersectObjects(shaft, false)[0];
      assert(
        wall &&
          Math.abs(
            wall.distance + start - (z < landing ? 0.366 : clearanceRadius)
          ) < 0.004,
        "Seat wall " + z
      );
      const r = start - hit?.distance;
      assert(
        r >= radius - 0.005 &&
          r <= (threaded && z < landing ? 0.358 : radius + 0.005),
        "Shaft radius " + r + " at " + z
      );
    }
  }
  const ledge = threaded ? 1.26 : 2.306;
  for (let i = 0; i < 120; i++) {
    const a = ((i + 0.15) * Math.PI) / 60;
    const at = (r, z) =>
      new Vector3(x + r * Math.cos(a), y + r * Math.sin(a), z);
    seatProbe.set(at(clearanceRadius - 0.015, 3), new Vector3(0, 0, -1));
    assert(
      !seatProbe.intersectObjects(deck, false).length,
      "Blocked bridge below screw"
    );
    seatProbe.set(at(threaded ? 0.65 : 0.56, 3), new Vector3(0, 0, -1));
    const floor = seatProbe.intersectObjects(deck, false)[0];
    seatProbe.set(
      at(threaded ? 0.65 : 0.56, ledge - 0.06),
      new Vector3(0, 0, 1)
    );
    const head = seatProbe.intersectObjects(shaft, false)[0];
    assert(
      Math.abs(floor?.point.z - ledge) < 1e-5 &&
        Math.abs(head?.point.z - ledge) < 1e-5,
      "Unsupported screw head"
    );
    if (threaded) {
      seatProbe.set(at(0.33, 1.17), new Vector3(0, 0, -1));
      const crests = seatProbe.intersectObjects(shaft, false);
      assert.equal(crests.length, 3, "Incomplete helical shank");
      for (const [k, hit] of crests.entries()) {
        const expected = 0.552 + 0.18 * (2 - k + a / (2 * Math.PI)) + 0.042;
        assert(Math.abs(hit.point.z - expected) < 0.006, "Pallet screw pitch");
      }
    }
  }
  // The upper and lower contact faces must coincide around the entire bore.
  for (let i = 0; i < 180; i++) {
    const angle = (i * Math.PI) / 90;
    const point = new Vector3(
      x + bearingRadius * Math.cos(angle),
      y + bearingRadius * Math.sin(angle),
      landing - 0.09
    );
    seatProbe.set(point, new Vector3(0, 0, 1));
    const underside = seatProbe.intersectObject(carrier, true)[0];
    const face = topAt(bridgeBase, point.x, point.y, landing + 0.05);
    assert(
      face &&
        underside &&
        Math.abs(underside.point.z - landing) < 2e-6 &&
        Math.abs(face.point.z - landing) < 2e-6,
      "Open screw landing"
    );
  }
}
// DTK 28 and 31 show light through the two windows and peripheral
// holes. Check both faces of the exported plate with the train removed.
for (const [x, y, r] of [
  [3.48, -11.44, 0.396],
  [12.46, -0.47, 0.396],
  [-8.45, 4.695, 0.396],
  ...receiver.map(([, x, y]) => [x, y, 0.366]),
  [6.14835, 7.22608, 0.155],
  [4.13006, 7.56327, 0.115],
  [11.55, 5.52, 0.435],
  [8.72, 9.29, 0.454],
  [7.08, 10.04, 0.35],
  [0.13, 12.02, 0.824],
  [-1.88, 10.65, 0.325],
  [-4.13, 10.11, 0.396],
  [-4.35, 11.58, 0.41],
  [-2.84, 12.59, 0.405],
  [-7.55, 10.24, 0.39],
]) {
  for (let i = 0; i < 24; i++) {
    const a = (i * Math.PI) / 12;
    for (const side of [-1, 1]) {
      seatProbe.set(
        new Vector3(
          x + 0.86 * r * Math.cos(a),
          y + 0.86 * r * Math.sin(a),
          4 * side
        ),
        new Vector3(0, 0, -side)
      );
      assert.equal(
        seatProbe.intersectObject(bridgeBase, true).length,
        0,
        "Blocked lower plate aperture " + x + "," + y
      );
    }
  }
}
console.log("Mainplate, 816 rays across seventeen openings");
// Check the actual exported assembly from both sides. The foot should
// meet the landing, with each projection seated in its own bore.
{
  const cock = scene.getObjectByName("balanceCock");
  const base = scene.getObjectByName("plate");
  const dial = scene.getObjectByName("dialPlate");
  function cast(node, x, y, z, dir) {
    seatProbe.set(new Vector3(x, y, z), new Vector3(0, 0, dir));
    return seatProbe.intersectObject(node, true)[0];
  }
  for (const [x, y, r, z] of [
    [-4.35, 11.58, 0.302, 0.402],
    [-2.84, 12.59, 0.365, 0.334],
    [-7.55, 10.24, 0.35, 0.334],
  ]) {
    for (let i = 0; i < 24; i++) {
      const a = (i * Math.PI) / 12;
      const u = x + 0.8 * r * Math.cos(a),
        v = y + 0.8 * r * Math.sin(a);
      const tip = cast(cock, u, v, -3, 1);
      assert(tip && Math.abs(tip.point.z - z) < 0.0001, "Cock projection");
      assert(
        !cast(base, u, v, -3, 1) && !cast(dial, u, v, -3, 1),
        "Blind cock bore"
      );
      if (z === 0.402) {
        const sx = x + 0.69 * Math.cos(a),
          sy = y + 0.69 * Math.sin(a);
        assert(
          Math.abs(cast(cock, sx, sy, 0.9, 1).point.z - 0.96) < 0.0001,
          "Cock heel"
        );
        assert(
          Math.abs(cast(base, sx, sy, 1.01, -1).point.z - 0.96) < 0.0001,
          "Cock landing"
        );
      }
    }
  }
  // Check both contact faces against the exported shaft, not just
  // the jewel radius. DTK 33 implies about 0.76 radii below the web.
  {
    const pivot = scene.getObjectByName("third");
    const { x, y } = pivot.position;
    const foot = cast(base, x, y, 0, -1);
    const end = cast(pivot, x, y, -2, 1);
    assert.equal(foot.object.material.name, "silver");
    assert(Math.abs(end.point.z - foot.point.z - 0.025) < 0.0001);
    assert(Math.abs((0.861 - end.point.z) / 3.0466 - 0.76) < 0.004);
    for (let i = 0; i < 24; ++i) {
      const a = (i * Math.PI) / 12;
      const u = x + 0.42 * Math.cos(a),
        v = y + 0.42 * Math.sin(a);
      const seat = cast(base, u, v, 0, -1);
      assert.equal(seat.object.material.name, "ruby");
      assert(Math.abs(seat.point.z + 1.27) < 0.0001);
      assert(Math.abs(cast(base, u, v, -3, 1).point.z + 1.866) < 0.0001);
    }
  }
  // DTK 45 shows the reverse settings on the same plate. Measure
  // both lips of each counterbore and the back of its insert.
  for (const [axis, r] of [
    [pivots.third, 0.62],
    [pivots.fourth, 0.633],
    [pivots.intermediate, 0.45],
    [pivots.escape, 0.45],
    [pivots.fork, 0.45],
  ]) {
    for (let i = 0; i < 12; ++i) {
      const a = (i * Math.PI) / 6;
      const probe = (node, d, start = -3, sign = 1) =>
        cast(
          node,
          axis[0] + d * Math.cos(a),
          axis[1] + d * Math.sin(a),
          start,
          sign
        );
      const face = probe(dial, r - 0.04);
      assert.equal(face.object.material.name, "ruby");
      assert.equal(probe(dial, r + 0.04).object.material.name, "steel");
      const insert = probe(dial, r - 0.04, -1.8, -1).point.z;
      const floor = probe(base, r - 0.04).point.z;
      assert(Math.abs(floor - insert - 0.006) < 1e-5);
      assert(Math.abs(insert - face.point.z - 0.267) < 1e-5);
      assert(Math.abs(probe(base, r + 0.05).point.z + 2.05) < 1e-5);
    }
  }
  // Check the caseback face against the measured boundaries. These
  // rays deliberately miss the bevel and the inner clearance bores.
  for (const [ax, ay, r, material] of [
    [0, 0, 0.92, "bushing"],
    [...pivots.third, 0.62, "ruby"],
    [6.777, 0, 0.633, "ruby"],
    [...pivots.intermediate, 0.485, "ruby"],
  ]) {
    for (let i = 0; i < 24; i++) {
      const a = (i * Math.PI) / 12;
      const face = (d) =>
        cast(base, ax + d * Math.cos(a), ay + d * Math.sin(a), 0, -1)?.object
          .material.name;
      assert.equal(face(r - 0.035), material);
      assert.notEqual(face(r + 0.035), material);
    }
  }
  for (const [u, v, z] of [
    [5, -2, -1.1],
    [7, 2, -1.1],
    [9, -1.4, -1.05],
    [8.6, -3.4, -1],
    [10.3, -2.46, -1.864],
    [5.07, -10.39, -1.864],
    [-5.81, 7.97, -1.864],
    [-8.05, 6.06, -1.864],
    [-9.65, 6.36, -1.864],
    [-9.33, -3.89, -1.864],
  ]) {
    const depth = cast(base, u, v, 0, -1)?.point.z;
    assert(
      Math.abs(depth - z) < 1e-5,
      `Mainplate floor at ${u}, ${v}: ${depth}`
    );
  }
  console.log(
    "Train bearings, 192 radial checks, two reliefs and six pocket floors"
  );
  const { x, y } = scene.getObjectByName("balance").position;
  for (let i = 0; i < 36; i++) {
    const a = (i * Math.PI) / 18;
    for (const [r, material] of [
      [0.18, "ruby"],
      [0.48, "gold"],
      [0.68, "dark"],
      [0.78, "brass"],
      [0.925, "dark"],
      [0.96, "silver"],
    ]) {
      const h = cast(base, x + r * Math.cos(a), y + r * Math.sin(a), 0, -1);
      assert.equal(
        h?.object.material.name,
        material,
        "Lower balance setting step"
      );
    }
    const u = x + 0.062 * Math.cos(a),
      v = y + 0.062 * Math.sin(a);
    const cap = cast(base, u, v, 0, -1);
    assert.equal(cap?.object.material.name, "ruby");
    const tip = cast(scene.getObjectByName("balance"), u, v, -3, 1);
    assert(
      Math.abs(tip.point.z - cap.point.z - 0.019) < 0.0001,
      "Endstone clearance"
    );
    // A radial fit alone accepted two solid steel floors between the
    // top of the staff and its cap. Start below the upper jewel so that
    // any blocked housing is the first hit instead of the endstone.
    const upperCap = cast(cock, u, v, 2.1, 1);
    const upperTip = cast(scene.getObjectByName("balance"), u, v, 4, -1);
    assert.equal(upperCap?.object.material.name, "ruby");
    assert.equal(upperTip?.object.material.name, "steel");
    nearSurface(upperCap.point.z, 2.888, "Upper cap underside");
    nearSurface(
      upperCap.point.z - upperTip.point.z,
      0.019,
      "Upper end clearance"
    );
    assert.equal(cast(base, u, v, -3, 1)?.object.material.name, "ruby");
    for (const piece of [base, dial]) {
      assert(
        !cast(
          piece,
          3.14 + 0.077 * Math.cos(a),
          6.95 + 0.077 * Math.sin(a),
          -3,
          1
        ),
        "Setting window blocked"
      );
    }
  }
  for (const side of [-1, 1]) {
    const u = x + side * 0.35 * Math.cos(-0.44),
      v = y + side * 0.35 * Math.sin(-0.44);
    assert.equal(
      cast(base, u, v, -3, 1)?.object.material.name,
      "polish",
      "Lower retaining spring"
    );
  }
  console.log(
    "Cock screw and two pins, 72 bore stations, 24 heel contacts, 36 lower setting sections"
  );
}
// DTK 45 and 46. A hole in the dial skin alone would look plausible
// from one direction. Reject any backing metal across these passages.
for (const [x, y, r] of [
  [-2.88, -10.86, 0.7],
  [-8.45, -5.97, 0.294],
  [-11.3, -3.09, 0.75],
  [8.9, 2.5, 0.35],
  [-6.38, 5.93, 0.49],
  [-10.44, 7.4, 0.29],
  [-7.77, 8.55, 0.34],
  [-9.79, -8.2, 0.419],
]) {
  for (let i = 0; i < 24; i++) {
    const a = (i * Math.PI) / 12;
    for (const side of [-1, 1]) {
      seatProbe.set(
        new Vector3(
          x + 0.9 * r * Math.cos(a),
          y + 0.9 * r * Math.sin(a),
          4 * side
        ),
        new Vector3(0, 0, -side)
      );
      assert.equal(
        seatProbe.intersectObjects(
          [bridgeBase, scene.getObjectByName("dialPlate")],
          true
        ).length,
        0,
        "Blocked drill " + [x, y, i]
      );
    }
    // Check for a rim on the underside. A single oversized cut
    // joining two openings must not count as two separate passages.
    seatProbe.set(
      new Vector3(
        x + (r + 0.06) * Math.cos(a),
        y + (r + 0.06) * Math.sin(a),
        -4
      ),
      new Vector3(0, 0, 1)
    );
    const land = seatProbe.intersectObject(bridgeBase, true)[0];
    assert(land && land.point.z < -2.04, "Missing drill land " + [x, y, i]);
  }
}
console.log(
  "Mainplate, eight paired bores, 384 through rays and 192 edge checks"
);
// Look from the recess through the fitted plate with and without the
// hammer. A second opening beside a blind pivot cannot pass this test.
{
  const hammer = scene.getObjectByName("hourHammer");
  const { x, y } = hammer.position;
  for (let i = 0; i < 48; i++) {
    const a = (i * Math.PI) / 24;
    seatProbe.set(
      new Vector3(x + 0.24 * Math.cos(a), y + 0.24 * Math.sin(a), -1),
      new Vector3(0, 0, -1)
    );
    const hit = seatProbe.intersectObjects(
      [bridgeBase, scene.getObjectByName("dialPlate"), hammer],
      true
    )[0];
    assert(
      hit && Math.abs(hit.point.z + 2.16) < 0.001,
      "Hammer end hidden by plate"
    );
  }
  console.log("Hour hammer, 48 post end rays through the fitted plate");
}
// DTK 4 shows the barrel through both openings. Check the exported
// underside across each opening and also the metal web between them.
{
  const drum = scene.getObjectByName("barrel");
  for (const [start, end, radii] of [
    // Taper the inner stations with the curved ends. The outer
    // samples now reach the newly exposed edge of the brass cover.
    [50, 81, [4.56]],
    [43, 88, [5.1]],
    [39, 92, [5.46]],
    [107, 143, [5.05, 5.14]],
  ]) {
    for (let i = 0; i < 32; i++) {
      const a = ((start + ((end - start) * i) / 31) * Math.PI) / 180;
      for (const r of radii) {
        const x = drum.position.x + r * Math.cos(a),
          y = drum.position.y + r * Math.sin(a);
        seatProbe.set(new Vector3(x, y, -4), new Vector3(0, 0, 1));
        assert.equal(
          seatProbe.intersectObject(bridgeBase, true).length,
          0,
          "Covered barrel " + [x, y]
        );
        const hit = seatProbe.intersectObject(drum, true)[0];
        assert(
          hit && hit.point.z < -1.22 && hit.object.material.name === "brass",
          "Missing barrel cover"
        );
      }
    }
  }
  for (const angle of [27, 98, 152]) {
    for (let j = 0; j < 14; j++) {
      const a = (angle * Math.PI) / 180,
        r = 4.1 + j * 0.09;
      seatProbe.set(
        new Vector3(
          drum.position.x + r * Math.cos(a),
          drum.position.y + r * Math.sin(a),
          -4
        ),
        new Vector3(0, 0, 1)
      );
      assert(
        seatProbe.intersectObject(bridgeBase, true)[0]?.point.z < -2.04,
        "Missing barrel window web"
      );
    }
  }
  console.log("Dial side, 160 exposed barrel samples and 42 web samples");
}
// The exposed loose part has three circular apertures and a slot.
// Sample both sides of the fitted edge and the entire slot centerline.
for (const [x, y, radius] of [
  [5.7833337, 7.7455224, 0.43],
  [4.7043063, 7.3572252, 0.312],
  [0.2601909, 3.9163479, 0.425],
]) {
  for (let i = 0; i < 120; i++) {
    const a = (Math.PI * i) / 60;
    for (const delta of [-0.03, 0.03]) {
      seatProbe.set(
        new Vector3(
          x + (radius + delta) * Math.cos(a),
          y + (radius + delta) * Math.sin(a),
          2
        ),
        new Vector3(0, 0, -1)
      );
      assert.equal(
        seatProbe.intersectObject(pallet, true).length > 0,
        delta > 0,
        "Pallet bridge opening"
      );
    }
  }
}
for (let i = 0; i <= 60; i++) {
  for (const side of [-0.345, -0.26, 0, 0.26, 0.345]) {
    seatProbe.set(
      new Vector3(
        5.1844863 + (0.4989481 * i) / 60 + 0.357965 * side,
        9.7780839 - (0.1912841 * i) / 60 + 0.933735 * side,
        2
      ),
      new Vector3(0, 0, -1)
    );
    assert.equal(
      seatProbe.intersectObject(pallet, true).length > 0,
      Math.abs(side) > 0.3,
      "Pallet bridge slot"
    );
  }
}
console.log(
  "Escapement and intermediate bridges, 4680 screw rays, 1080 seating rays, 720 port rays and 305 slot rays"
);

// Check the two sides of the step in part coordinates. The short yoke
// post and the contact underneath the cam sit on the same continuous web.
{
  const dog = scene.getObjectByName("pawl");
  const fromBelow = new Raycaster(new Vector3(), new Vector3(0, 0, 1));
  // Look down the two access holes. The wheel surrounds the post and
  // the post is carried by a plate, independent of the wheel's rotation.
  const bridge = scene.getObjectByName("settingBridge");
  function depthAt(group, x, y) {
    fromBelow.ray.origin.set(x, y, -4);
    return fromBelow.intersectObject(group, true)[0]?.point.z;
  }
  for (const [name, plate] of [
    ["settingGear", "plate"],
    ["settingIdler", "dialPlate"],
  ]) {
    const gear = scene.getObjectByName(name);
    const support = scene.getObjectByName(plate);
    const { x, y } = gear.position;
    for (let i = 0; i < 180; i++) {
      const angle = (i * Math.PI) / 90;
      const z = (group, r) =>
        depthAt(group, x + r * Math.cos(angle), y + r * Math.sin(angle));
      assert.equal(z(bridge, 0.448), undefined, "Obstructed access to " + name);
      assert.equal(z(gear, 0.512), undefined, "Solid center in " + name);
      assert(
        Math.abs(z(gear, 0.566) + 2.29) < 0.001,
        "Missing wheel web on " + name
      );
      assert(
        Math.abs(z(support, 0.44) + 3.102) < 0.001,
        "Missing stationary post at " + name
      );
    }
  }
  let feet = 0;
  for (const [group, floor, pilot, end] of [
    ["settingBridge", -2.941, 0.328, -1.368],
    ["hourBridge", -2.817, 0.389, -1.186],
    ["dialSupport", -2.816, 0.394, -1.186],
  ]) {
    const carrier = scene.getObjectByName(group);
    for (const { x, y, title } of carrier.userData.fittings) {
      const axis = carrier.localToWorld(new Vector3(x, y, 0));
      feet++;
      for (let i = 0; i < 180; i++) {
        const angle = (i * Math.PI) / 90;
        const at = (r) => [
          axis.x + r * Math.cos(angle),
          axis.y + r * Math.sin(angle),
        ];
        const receiver = scene.getObjectByName("dialPlate");
        const foot = depthAt(receiver, ...at(pilot + 0.06));
        assert(
          Math.abs(foot - floor - 0.075) < 0.001,
          "Missing foot under " + title
        );
        assert.equal(
          // The 0.008 plate bevel also narrows the polygonal bore.
          // Probe 0.010 beyond the 0.022 inset of the thread crest.
          depthAt(receiver, ...at(pilot - 0.012)),
          undefined,
          "Blocked socket under " + title
        );
        const [u, v] = at(pilot + 0.06);
        fromBelow.ray.origin.set(u, v, floor - 0.01);
        const land = fromBelow.intersectObject(carrier, true)[0];
        assert(
          land && Math.abs(land.point.z - floor) < 0.001,
          "Missing recessed seat " + title
        );
        sightLine.ray.origin.set(...at(0.16), -1);
        const tip = sightLine.intersectObject(carrier, true)[0];
        assert(
          tip && Math.abs(tip.point.z - end) < 0.001,
          "Short shank on " + title
        );
      }
    }
  }
  assert.equal(feet, 7);
  console.log(
    "Setting wheels and posts, 1440 rays. Seven dial screw seats, bores, feet and shanks, 1260 directions"
  );
  function profileAt(x, y) {
    fromBelow.ray.origin.copy(dog.localToWorld(new Vector3(x, y, 1.9)));
    return fromBelow.intersectObject(dog, true)[0]?.point.z;
  }
  for (const [x, y] of [
    [1.63, -2.55],
    [2.07, -2.55],
    [2.37, -2.54],
    [1.5, 0.18],
    [2.08, -0.14],
    [1.11, -2.55],
  ]) {
    assert(Math.abs(profileAt(x, y) - 2.191) < 0.001, "Missing pawl web");
  }
  for (const [x, y] of [
    [2.08, -0.032],
    [1.11, -2.64],
    [1.65, -2.79],
    [2.02, -2.78],
    [1.11, -2.81],
    [2.94, -0.19],
  ]) {
    assert.equal(profileAt(x, y), undefined, "Wrong side of the step");
  }
  // The wider post covers the previous centre. Probe the far side
  // of the old pin and the new circumference independently.
  const formerPost = dog.localToWorld(new Vector3(1.23, -0.68, 0));
  assert(
    topAt(dog, formerPost.x, formerPost.y).point.z < 2.7,
    "The old pawl post still projects through the web"
  );
  for (const [x, y, r, h] of [[0.91, -0.63, 0.208, 2.912]]) {
    for (let i = 0; i < 360; i++) {
      const u = x + r * Math.cos((i * Math.PI) / 180),
        v = y + r * Math.sin((i * Math.PI) / 180);
      const tip = dog.localToWorld(new Vector3(u, v, 0));
      const outside = dog.localToWorld(
        new Vector3(
          x + 0.234 * Math.cos((i * Math.PI) / 180),
          y + 0.234 * Math.sin((i * Math.PI) / 180),
          0
        )
      );
      assert(topAt(dog, outside.x, outside.y).point.z < 2.7, "Pin radius");
      assert(
        Math.abs(profileAt(u, v) - 2.191) < 0.001,
        "Unsupported pawl contact"
      );
      assert(
        Math.abs(topAt(dog, tip.x, tip.y).point.z - h) < 0.001,
        "Missing contact face"
      );
    }
  }
  // A flat working edge runs between the two corner fillets. Probe
  // its thickness, and the empty space formerly occupied by a round foot.
  const { angle, reach, near, far } = dogFace;
  for (let i = 0; i <= 180; i++) {
    const along = near + 0.1 + ((far - near - 0.2) * i) / 180;
    const at = (r) => [
      r * Math.cos(angle) - along * Math.sin(angle),
      r * Math.sin(angle) + along * Math.cos(angle),
    ];
    const [u, v] = at(reach - 0.01);
    const tip = dog.localToWorld(new Vector3(u, v, 0));
    assert(
      Math.abs(profileAt(u, v) - 2.191) < 0.001,
      "Missing lower edge of pawl"
    );
    assert(
      Math.abs(topAt(dog, tip.x, tip.y).point.z - 2.446) < 0.001,
      "Uneven pawl face"
    );
    assert.equal(
      profileAt(...at(reach + 0.01)),
      undefined,
      "Projection past the flat"
    );
  }
  assert.equal(profileAt(3.17, -3.19), undefined, "Unexpected cam-side post");
  console.log("Pawl step, pin circumference and 181 sections of the flat");
  // At both ends of the hammer, probe the running clearance between
  // the rotating journal and the fixed wall. A painted cap or displaced
  // post cannot pass the opposing rays around a full turn.
  const hourHammer = scene.getObjectByName("hourHammer");
  const { x: hx, y: hy } = hourHammer.position;
  for (const [support, radius, levels] of [
    ["hourBridge", 0.57, [-3.158, -3.064]],
    ["dialPlate", 0.287, [-2.72, -2.52, -2.2]],
  ]) {
    const fixed = scene.getObjectByName(support);
    for (const z of levels) {
      for (let i = 0; i < 180; i++) {
        const a = (i * Math.PI) / 90;
        const dir = new Vector3(Math.cos(a), Math.sin(a), 0);
        const origin = new Vector3(hx, hy, z).addScaledVector(dir, radius);
        seatProbe.set(origin, dir);
        const wall = seatProbe.intersectObject(fixed, true)[0]?.distance;
        seatProbe.set(origin, dir.negate());
        const shaft = seatProbe.intersectObject(hourHammer, true)[0]?.distance;
        assert(
          wall > 0.005 && wall < 0.009 && shaft > 0.005 && shaft < 0.012,
          "Hour hammer journal is off center at " + support
        );
      }
    }
  }
  console.log("Hour hammer, 1800 radial rays at both bearings");
  // The post travels with the removable cover. Inspect its solid
  // flush face and its projecting end through the open plate.
  const wing = scene.getObjectByName("hourBridge");
  for (let i = 0; i < 36; i++) {
    const a = (i * Math.PI) / 18;
    const x = -9.79 + 0.29 * Math.cos(a);
    const y = -8.2 + 0.29 * Math.sin(a);
    fromBelow.ray.origin.set(x, y, -4);
    const cap = fromBelow.intersectObject(wing, true)[0];
    assert(cap && Math.abs(cap.point.z + 3.163) < 1e-5, "Open wing post");
    seatProbe.set(new Vector3(x, y, -0.4), new Vector3(0, 0, -1));
    const end = seatProbe.intersectObjects(
      [wing, bridgeBase, scene.getObjectByName("dialPlate")],
      true
    )[0];
    assert(end && Math.abs(end.point.z + 1.851) < 1e-5, "Buried wing post");
  }
  console.log("Hour bridge wing post, 72 opposing rays");
  // Sample across the exposed edge of the turned end, away from the driving flat.
  // A stack of two flat plates cannot pass the progression or thickness checks.
  const strap = scene
    .getObjectByName("hourSlide")
    .children.find((node) => node.material.name === "steel");
  assert(strap, "Missing steel return on hour slide");
  const [dx, dy] = pusherDirection(-1);
  for (const t of [-1.13, -1.015, 0.32]) {
    let previous = -Infinity;
    for (let j = 0; j <= 48; j++) {
      const s = -2.4 + j * 0.042;
      const u = strap.parent.position.x + s * dx - t * dy,
        v = strap.parent.position.y + s * dy + t * dx;
      fromBelow.ray.origin.set(u, v, -4);
      const bottom = fromBelow.intersectObject(strap, true)[0]?.point.z;
      const top = topAt(strap, u, v).point.z;
      assert(top - bottom > 0.06 && top - bottom < 0.21, "Slide fold gauge");
      assert(bottom >= previous - 0.00001, "Reverse curvature in slide return");
      if (j === 0) assert(Math.abs(bottom + 3.097) < 0.001, "Missing flat");
      if (j === 48) assert(bottom > -2.92, "Rolled end too shallow");
      previous = bottom;
    }
  }
  console.log(
    "Hour reset slide, 294 depth rays at three positions across the bend"
  );
}

if (process.argv.includes("--landmarks")) {
  const controls = [
    ["Minute counter", pivot("counter"), [555.5, 415.5]],
    ["Drive", pivot("drive"), [557, 624]],
    ["Balance cock screw", cap("balanceCock", 339, 71, 34), [750, 437]],
    ["Cam screw", pivot("cam"), [403, 518]],
  ];
  const points = [...controls, ...reversePanda].map(([name, [x, y], pixel]) => {
    const hit = sight(
      365.5 + ((x - 500) * 343) / 502,
      371 + ((y - 500) * 343) / 502
    )[0];
    assert(hit, name + " has no visible surface");
    const q = hit.point;
    return {
      name,
      pixel,
      solid: hit.object.parent.name,
      xyz: [q.x, -q.y, 3 - q.z],
    };
  });
  console.log("CAMERA " + JSON.stringify(points));
}
