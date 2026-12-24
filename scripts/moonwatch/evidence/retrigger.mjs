// Compare both sides of an input at exactly the same model time. Invoke
// --measure to run against a previous checkout without enforcing the gate.
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const { initialClock, advance, push, pose, tau } = await import(
  pathToFileURL(resolve("src/features/moonwatch/mechanism.ts")).href
);
const sequences = [
  ["Start-Stop", ["toggle"], "toggle"],
  ["Stop-Reset", ["toggle", "toggle"], "reset"],
  ["Reset-Start", ["toggle", "toggle", "reset"], "toggle"],
  ["Stop-Resume", ["toggle", "toggle"], "toggle"],
  ["Resume-Stop", ["toggle", "toggle", "toggle"], "toggle"],
];
const maxima = new Map();
function add(test, role, ms, diff) {
  assert(Number.isFinite(diff));
  const id = test + "," + role;
  if (!maxima.has(id) || maxima.get(id).diff < diff)
    maxima.set(id, { ms, diff });
}
function compare(test, ms, a, b) {
  for (const group of ["rotation", "axial"]) {
    for (const [key, x] of Object.entries(a[group])) {
      const delta = x - b[group][key];
      add(
        test,
        group + "." + key,
        ms,
        (Math.abs(Math.atan2(Math.sin(delta), Math.cos(delta))) * 360) / tau
      );
    }
  }
  for (const [key, xy] of Object.entries({
    ...a.translation,
    coupling: a.coupling,
  })) {
    const other = key === "coupling" ? b.coupling : b.translation[key];
    add(
      test,
      "translation." + key,
      ms,
      Math.hypot(...xy.map((n, i) => n - other[i]))
    );
  }
  add(test, "spring.compaction", ms, Math.abs(a.compaction - b.compaction));
}

for (const [label, history, action] of sequences) {
  const base = initialClock();
  const last = (history.length - 1) * 18100;
  history.forEach((kind, j) => push(base, kind, j * 18100));
  for (let ms = 0; ms <= 580; ms++) {
    const c = { ...base };
    advance(c, last + ms);
    const prior = pose(c);
    push(c, action, last + ms);
    compare(label, ms, prior, pose(c));
  }
}
console.log("press,transform,at_ms,max_delta_deg_or_model_mm_or_fraction");
for (const [id, { ms, diff }] of maxima) console.log([id, ms, diff].join(","));
if (!process.argv.includes("--measure")) {
  for (const [id, { ms, diff }] of maxima)
    assert(diff < 1e-7, id + " at " + ms + " ms jumped " + diff);
}
