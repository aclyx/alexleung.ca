// Exercise the actual 3D draw cache after a crown pull on the minute change.
// Run with a packed model and Chromium. Pass a previous viewer.ts as argv[2]
// to test the cache in isolation from the current geometry and clock.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { stripTypeScriptTypes } from "node:module";

import { chromium } from "@playwright/test";

const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH,
  args: ["--enable-unsafe-swiftshader"],
});
try {
  const page = await browser.newPage({ reducedMotion: "reduce" });
  const files = new Map();
  // These module URLs belong to the intercepted page. Pass the same routes
  // to the browser that serve the stripped TypeScript below.
  const modules = {
    mechanism: "/mechanism",
    finishes: "/finishes",
    parts: "/parts",
    viewer: "/viewer",
  };
  for (const [name, url] of Object.entries(modules)) {
    const file =
      (name === "viewer" && process.argv[2]) ||
      "src/features/moonwatch/" + name + ".ts";
    files.set(url, stripTypeScriptTypes(await readFile(file, "utf8")));
  }
  await page.route("**/*", async (route) => {
    const path = new URL(route.request().url()).pathname;
    if (path === "/")
      return route.fulfill({
        contentType: "text/html",
        body: `
      <script>window.process={env:{}}</script>
      <script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
      <main><canvas style="width:420px;height:420px"></canvas><div data-contact></div></main>`,
      });
    if (files.has(path))
      return route.fulfill({
        contentType: "text/javascript",
        body: files.get(path),
      });
    if (path.startsWith("/three/") && path.endsWith(".js"))
      return route.fulfill({ path: "node_modules" + path });
    if (path === "/assets/moonwatch/movement.viewer.glb")
      return route.fulfill({ path: "public" + path });
    return route.abort();
  });
  await page.goto("https://moonwatch.test/");
  page.on("pageerror", (e) => console.error(e));
  const results = await page.evaluate(async (urls) => {
    const { mount } = await import(urls.viewer);
    const { initialView } = await import(urls.parts);
    const { advance, initialClock, pose, push, selectCrown, tau } =
      await import(urls.mechanism);
    const { Scene } = await import("three");
    const clock = initialClock();
    push(clock, "toggle", 54);
    selectCrown(clock, true, 59680);
    advance(clock, 60000);
    const view = { ...initialView, dial: true };
    let last,
      count = 0,
      ready = false;
    Scene.prototype.onAfterRender = function (renderer, scene) {
      if (renderer.getRenderTarget()) return;
      const hand = scene.getObjectByName("minutes");
      if (!hand.visible) throw Error("The minute hand must be visible");
      last = {
        hand: hand.rotation.z,
        counter: scene.getObjectByName("counter").rotation.z,
      };
      count++;
    };
    const model = mount(document.querySelector("canvas"), {
      ready() {
        ready = true;
      },
      progress() {},
      zoom() {},
      failure() {
        throw Error("Viewer failed to load");
      },
    });
    const start = performance.now();
    while (!ready) {
      if (performance.now() - start > 45000)
        throw Error("Viewer load timed out");
      await new Promise((resolve) => requestAnimationFrame(resolve));
      model.draw(view, clock, performance.now());
    }
    function sample(time) {
      advance(clock, time);
      model.draw(view, clock, performance.now());
      return {
        time,
        count,
        releases: clock.releases,
        expected: (pose(clock).rotation.counter * 30) / tau,
        hand: (last.hand * 30) / tau,
        counter: (last.counter * 30) / tau,
      };
    }
    const frames = [60000, 60020, 60040, 60080, 60120].map(sample);
    model.destroy();
    return frames;
  }, modules);
  console.table(results);
  assert(results[0].expected > 0.8 && results[0].expected < 0.82);
  for (const r of results) {
    assert.equal(r.releases, results[0].releases);
    assert(
      Math.abs(r.hand - r.expected) < 1e-10,
      "Stale minute hand at " + r.time
    );
    assert(
      Math.abs(r.counter - r.expected) < 1e-10,
      "Stale minute counter at " + r.time
    );
  }
  assert(Math.abs(results[3].hand - 1) < 1e-10);
  assert.equal(results[3].count, results[4].count, "Redrew a stationary watch");
} finally {
  await browser.close();
}
