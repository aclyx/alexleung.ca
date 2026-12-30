// Repack only the separate, indexed views written by geometry.mjs + GLTFExporter.
import assert from "node:assert/strict";
import { randomUUID } from "node:crypto";
import { mkdir, readFile, rename, rm, writeFile } from "node:fs/promises";

import { MeshoptEncoder } from "meshoptimizer";

export const original = "public/assets/moonwatch/movement.glb";
export const viewer = "public/assets/moonwatch/movement.viewer.glb";
export const control = ".cache/movement.exact.glb";

const compression = "EXT_meshopt_compression";
const quantization = "KHR_mesh_quantization";
const dynamic = new Set([
  "coil",
  "spring",
  "boltSpring",
  "tripSpring",
  "lockSpring",
  "yokeSpring",
  "minuteLeaf",
]);
const align = (n) => Math.ceil(n / 4) * 4;

function unpack(file) {
  assert(
    file.length >= 28 && file.toString("latin1", 0, 4) === "glTF",
    "Expected GLB"
  );
  assert.equal(file.readUInt32LE(4), 2, "Expected GLB 2");
  assert.equal(file.readUInt32LE(8), file.length, "Bad GLB length");
  const end = 20 + file.readUInt32LE(12);
  assert(
    end % 4 === 0 &&
      end + 8 <= file.length &&
      file.toString("latin1", 16, 20) === "JSON",
    "Bad JSON chunk"
  );
  const json = new TextDecoder("utf-8", { fatal: true }).decode(
    file.subarray(20, end)
  );
  const doc = JSON.parse(json);
  const bin = file.subarray(end + 8);
  assert(
    file.toString("latin1", end + 4, end + 8) === "BIN\0" &&
      bin.length % 4 === 0 &&
      bin.length === file.readUInt32LE(end),
    "Bad BIN chunk"
  );
  assert.equal(doc.asset.version, "2.0");
  assert.deepEqual(
    doc.buffers,
    [{ byteLength: bin.length }],
    "Expected one embedded buffer"
  );
  assert(
    !doc.extensionsUsed && !doc.extensionsRequired && !doc.extensions,
    "Expected uncompressed exporter output"
  );
  return { doc, bin };
}

function glb(doc, streams) {
  const json = Buffer.from(JSON.stringify(doc));
  const header = Buffer.alloc(20 + align(json.length) + 8, 0x20);
  header.write("glTF");
  header.writeUInt32LE(2, 4);
  header.writeUInt32LE(header.length + doc.buffers[0].byteLength, 8);
  header.writeUInt32LE(align(json.length), 12);
  header.write("JSON", 16);
  json.copy(header, 20);
  header.writeUInt32LE(doc.buffers[0].byteLength, header.length - 8);
  header.write("BIN\0", header.length - 4);
  return Buffer.concat([header, ...streams]);
}

// extras.part is a selection alias. Only the immediate parent's name
// identifies the groups whose attributes must stay writable floats.
function layout({ scenes, scene, nodes, meshes, accessors, bufferViews }) {
  const streams = new Map();
  const seen = new Set();
  assert(
    scenes.length === 1 && scenes[scene].nodes.length === 1,
    "Expected one movement"
  );
  const root = nodes[scenes[scene].nodes[0]];
  for (const id of root.children) {
    const group = nodes[id];
    assert(
      group.name && group.extras?.part && group.children,
      "Expected a part group"
    );
    for (const child of group.children) {
      const { mesh, children } = nodes[child];
      assert(
        !children && !seen.has(mesh) && meshes[mesh]?.primitives.length === 1,
        "Expected one unique mesh per child"
      );
      seen.add(mesh);
      const [p] = meshes[mesh].primitives;
      assert(
        p.mode === 4 && !p.targets && !p.extensions,
        "Expected indexed triangles"
      );
      const { POSITION, NORMAL } = p.attributes;
      assert(
        accessors[POSITION] && accessors[NORMAL],
        "Missing position or normal"
      );
      for (const [semantic, index] of Object.entries(p.attributes)) {
        assert(
          ["POSITION", "NORMAL", "TEXCOORD_0"].includes(semantic),
          "Unexpected attribute " + semantic
        );
        const uv = semantic === "TEXCOORD_0";
        const a = accessors[index];
        assert(
          a?.type === (uv ? "VEC2" : "VEC3") &&
            a.componentType === 5126 &&
            a.count === accessors[POSITION].count,
          "Unsupported " + semantic
        );
        // Each bending strip shares a group with its stationary
        // attachment and may have a separate rigid contact.
        const blade =
          !nodes[child].extras?.fixed &&
          ["hammerSpring", "camJumper", "settingBridge"].includes(group.name);
        const normal =
          semantic === "NORMAL" && !dynamic.has(group.name) && !blade;
        add(index, uv ? 8 : 12, "ATTRIBUTES", normal);
      }
      const a = accessors[p.indices];
      assert(
        a?.type === "SCALAR" &&
          [5123, 5125].includes(a.componentType) &&
          a.count % 3 === 0,
        "Unsupported index layout"
      );
      // TRIANGLES can rotate the corners of a face. Keep scalar index order.
      add(p.indices, a.componentType === 5123 ? 2 : 4, "INDICES");
    }
  }
  assert.equal(seen.size, meshes.length);
  assert.equal(nodes.length, 1 + root.children.length + seen.size);
  assert.equal(streams.size, accessors.length);
  assert.equal(streams.size, bufferViews.length);
  return streams;

  function add(i, stride, mode, normal = false) {
    const a = accessors[i];
    assert(!streams.has(i), "Shared accessor " + i);
    assert(
      a.bufferView === i &&
        !a.sparse &&
        (a.byteOffset ?? 0) === 0 &&
        !a.normalized &&
        !a.extensions,
      "Expected separate dense accessor " + i
    );
    assert(
      Number.isSafeInteger(a.count) && a.count > 0,
      "Invalid accessor count"
    );
    streams.set(i, { mode, stride, normal });
  }
}

function packNormals(source, count) {
  // SHORT VEC3 needs a fourth (zero) short for 4-byte vertex alignment.
  const data = Buffer.alloc(count * 8);
  for (let i = 0; i < count; i++) {
    for (let j = 0; j < 3; j++) {
      const n = source.readFloatLE(i * 12 + j * 4);
      assert(Number.isFinite(n), "Nonfinite normal");
      data.writeInt16LE(
        Math.round(Math.min(1, Math.max(-1, n)) * 32767),
        i * 8 + j * 2
      );
    }
  }
  return data;
}

export async function pack(file, exact = false) {
  const { doc, bin } = unpack(file);
  const layouts = layout(doc);
  await MeshoptEncoder.ready;
  const streams = [];
  let input = 0,
    encoded = 0,
    decoded = 0;
  for (const [i, view] of doc.bufferViews.entries()) {
    const a = doc.accessors[i];
    const { count } = a;
    const { mode, stride, normal } = layouts.get(i);
    const index = mode === "INDICES";
    const length = stride * count;
    assert(
      view.buffer === 0 &&
        view.byteOffset === input &&
        !view.extensions &&
        view.target === (index ? 34963 : 34962) &&
        view.byteStride === (index ? undefined : stride) &&
        view.byteLength === align(length) &&
        input + length <= bin.length,
      "Unexpected offset, stride or size for view " + i
    );
    let data = bin.subarray(input, input + length);
    input += view.byteLength;
    if (!exact && normal) {
      data = packNormals(data, count);
      a.componentType = 5122;
      a.normalized = true;
      delete a.min;
      delete a.max;
      view.byteStride = 8;
    }
    const byteStride = data.length / count;
    const stream = MeshoptEncoder.encodeGltfBuffer(
      data,
      count,
      byteStride,
      mode
    );
    view.buffer = 1;
    view.byteOffset = decoded;
    view.byteLength = data.length;
    view.extensions = {
      [compression]: {
        buffer: 0,
        byteOffset: encoded,
        byteLength: stream.length,
        byteStride,
        count,
        mode,
      },
    };
    streams.push(stream, Buffer.alloc(align(stream.length) - stream.length));
    encoded += align(stream.length);
    decoded += align(data.length);
  }
  assert.equal(input, bin.length, "Unaccounted BIN data");
  doc.buffers = [
    { byteLength: encoded },
    { byteLength: decoded, extensions: { [compression]: { fallback: true } } },
  ];
  doc.extensionsUsed = doc.extensionsRequired = exact
    ? [compression]
    : [compression, quantization];
  return glb(doc, streams);
}

export async function writeViewer(exact = false) {
  const source = await readFile(original);
  const packed = await pack(source, exact);
  const output = exact ? control : viewer;
  if (exact) await mkdir(".cache", { recursive: true });
  const temp = output + "." + randomUUID() + ".tmp";
  try {
    await writeFile(temp, packed);
    await rename(temp, output);
  } catch (error) {
    await rm(temp, { force: true });
    throw error;
  }
  return {
    MOONWATCH_SOURCE_BYTES: String(source.length),
    MOONWATCH_VIEWER_BYTES: String(packed.length),
  };
}

if (import.meta.main) await writeViewer(process.argv.includes("--exact"));
