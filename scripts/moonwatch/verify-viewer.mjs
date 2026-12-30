import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

import { Vector3 } from "three";

import {
  flexCamJumper,
  flexHammerSpring,
  flexLockSpring,
  flexMinuteLeaf,
  flexSelectorSpring,
  flexSettingFinger,
  initialClock,
  jumperAngle,
  pose,
  primerClock,
  settingAngle,
  tau,
} from "../../src/features/moonwatch/mechanism.ts";
import { original, pack, viewer } from "./pack.mjs";

// A fresh pack also catches stale files when the source or encoder changes.
if (import.meta.main) {
  const source = await readFile(original);
  const packed = await pack(source);
  for (const [file, expected] of [
    [original.replace("public/", "out/"), source],
    [viewer, packed],
    [viewer.replace("public/", "out/"), packed],
  ])
    assert(
      (await readFile(file)).equals(expected),
      "Stale Moonwatch asset: " + file
    );
}

function identical(a, b) {
  assert(a.isBufferAttribute && b.isBufferAttribute);
  assert.equal(a.itemSize, b.itemSize);
  assert.equal(a.count, b.count);
  assert.equal(a.normalized, b.normalized);
  assert.equal(a.array.constructor, b.array.constructor);
  const bytes = ({ array }) =>
    Buffer.from(array.buffer, array.byteOffset, array.byteLength);
  assert(bytes(a).equals(bytes(b)), "Changed attribute or index bytes");
}

function normals(a, b, packed) {
  assert.equal(b.itemSize, 3);
  assert.equal(b.count, a.count);
  if (packed) {
    assert(b.normalized && b.array instanceof Int16Array);
    assert.equal(b.data.stride, 4);
  } else {
    identical(a, b);
    assert(b.array instanceof Float32Array);
  }
  const u = new Vector3(),
    v = new Vector3();
  let max = 0;
  for (let i = 0; i < a.count; i++) {
    u.fromBufferAttribute(a, i);
    v.fromBufferAttribute(b, i);
    if (packed) assert.equal(b.array[i * 4 + 3], 0);
    if (u.lengthSq() === 0) assert.equal(v.lengthSq(), 0);
    else {
      assert(v.lengthSq() > 0, "Lost a normal");
      max = Math.max(max, (u.angleTo(v) * 180) / Math.PI);
    }
  }
  assert(
    Number.isFinite(max) && max <= 0.002,
    "Normal error in degrees: " + max
  );
  return max;
}

// Static parity cannot detect loss of precision or overflow while
// Three accumulates face normals into the existing vertex buffer.
function checkFlexingSprings(before, after) {
  const springs = [
    ["settingBridge", flexSettingFinger, settingAngle],
    [
      "yokeSpring",
      flexSelectorSpring,
      (lift) => pose({ ...initialClock(), lift }).rotation.yokeSpring,
    ],
    [
      "lockSpring",
      flexLockSpring,
      (u) => pose(primerClock(u)).rotation.lockSpring,
    ],
    ...[0, 1].flatMap((index) => [
      [
        "hammerSpring",
        flexHammerSpring,
        (u) => pose(primerClock(u)).rotation.hammerSpring,
        index,
      ],
      [
        "camJumper",
        flexCamJumper,
        (u) => pose(primerClock(u)).rotation.camJumper,
        index,
      ],
    ]),
    ["minuteLeaf", flexMinuteLeaf, (u) => jumperAngle((u * tau) / 30)],
  ];
  for (const [name, flex, drive, index = 0] of springs) {
    const pair = [before, after].map((scene) => {
      const group = scene.getObjectByName(name);
      const moving = group.children.filter((m) => !m.userData.fixed)[index];
      const geometry = moving.geometry.clone();
      return { geometry, rest: geometry.attributes.position.array.slice() };
    });
    for (const u of [0, 0.125, 0.25, 0.5, 0.85, 1, 0.5, 0]) {
      const angle = drive(u);
      for (const { geometry, rest } of pair) {
        flex(rest, angle, geometry.attributes.position.array);
        geometry.computeVertexNormals();
        geometry.computeBoundingSphere();
        assert(Number.isFinite(geometry.boundingSphere.radius), name);
      }
      const [a, b] = pair.map((p) => p.geometry.attributes);
      identical(a.position, b.position);
      normals(a.normal, b.normal, false);
    }
  }
}

export function compareScenes(source, candidate, exact) {
  const a = source.parser.json,
    b = candidate.parser.json;
  for (const key of ["scenes", "scene", "nodes", "meshes", "materials"])
    assert.deepEqual(b[key], a[key], key);
  assert.equal(b.accessors.length, a.accessors.length);
  assert.equal(b.bufferViews.length, a.bufferViews.length);
  const compression = "EXT_meshopt_compression";
  const required = exact
    ? [compression]
    : [compression, "KHR_mesh_quantization"];
  assert.deepEqual(b.extensionsUsed, required);
  assert.deepEqual(b.extensionsRequired, required);
  let encoded = 0,
    decoded = 0;
  const align = (n) => Math.ceil(n / 4) * 4;
  for (const [i, view] of b.bufferViews.entries()) {
    const stream = view.extensions[compression];
    const accessor = b.accessors[i];
    assert.equal(view.buffer, 1);
    assert.equal(view.target, a.bufferViews[i].target);
    assert.equal(view.byteOffset, decoded);
    assert.equal(stream.buffer, 0);
    assert.equal(stream.byteOffset, encoded);
    assert.equal(stream.count, accessor.count);
    assert.equal(
      stream.mode,
      accessor.type === "SCALAR" ? "INDICES" : "ATTRIBUTES"
    );
    assert.equal(stream.byteStride * stream.count, view.byteLength);
    encoded += align(stream.byteLength);
    decoded += align(view.byteLength);
  }
  assert.deepEqual(b.buffers, [
    { byteLength: encoded },
    { byteLength: decoded, extensions: { [compression]: { fallback: true } } },
  ]);

  // Three has independently decoded each view. Compare attributes as used
  // by the renderer and raycaster, including the normalized short stride.
  let max = 0,
    meshes = 0,
    vertices = 0,
    triangles = 0;
  const mutable = new Set([
    "coil",
    "spring",
    "boltSpring",
    "tripSpring",
    "lockSpring",
    "yokeSpring",
    "minuteLeaf",
  ]);
  const geometries = new Set();
  function visit(left, right) {
    assert.equal(right.name, left.name);
    assert.equal(right.type, left.type);
    assert.deepEqual(right.userData, left.userData);
    assert.deepEqual(right.matrix, left.matrix);
    assert.deepEqual(right.matrixWorld, left.matrixWorld);
    assert.equal(right.children.length, left.children.length);
    if (right.name === "tripSpring") {
      assert.equal(right.children.length, 1);
      assert(right.children[0].isMesh);
    }
    if (right.name === "hammerSpring" || right.name === "camJumper") {
      assert.deepEqual(
        right.children
          .filter((m) => !m.userData.fixed)
          .map((m) => m.material.name),
        ["polish", "steel"]
      );
    }
    if (right.name === "lockSpring") {
      // The flexing strip precedes the rigid circular contact.
      const free = right.children.filter((m) => !m.userData.fixed);
      assert.deepEqual(
        free.map((m) => m.material.name),
        ["steel", "silver"]
      );
    }
    if (right.name === "yokeSpring") {
      const wires = right.children.filter((m) => !m.userData.fixed);
      assert.equal(wires.length, 1);
      assert.equal(wires[0].userData.solidFaces.length, 2);
      assert.equal(right.children.length, 3);
    }
    for (const [i, child] of right.children.entries()) {
      assert.equal(child.parent, right);
      visit(left.children[i], child);
    }
    if (!left.isMesh) return;
    const x = left.geometry,
      y = right.geometry;
    assert(!geometries.has(y), "Shared geometry");
    geometries.add(y);
    assert.equal(left.material.name, right.material.name);
    assert.deepEqual(Object.keys(y.attributes), Object.keys(x.attributes));
    identical(x.index, y.index);
    const faces = right.userData.solidFaces;
    assert(
      faces.every((n) => n > 0) &&
        faces.reduce((sum, n) => sum + n, 0) * 3 === y.index.count,
      "Invalid solid spans"
    );
    identical(x.attributes.position, y.attributes.position);
    if (x.attributes.uv) identical(x.attributes.uv, y.attributes.uv);
    const blade =
      !right.userData.fixed &&
      ["hammerSpring", "camJumper", "settingBridge"].includes(
        right.parent.name
      );
    const packed = !exact && !mutable.has(right.parent.name) && !blade;
    max = Math.max(
      max,
      normals(x.attributes.normal, y.attributes.normal, packed)
    );
    meshes++;
    vertices += y.attributes.position.count;
    triangles += y.index.count / 3;
  }
  visit(source.scene, candidate.scene);
  checkFlexingSprings(source.scene, candidate.scene);
  assert.equal(meshes, a.meshes.length);
  console.log("Viewer parity", {
    meshes,
    vertices,
    triangles,
    maxNormalDegrees: max,
  });
}
