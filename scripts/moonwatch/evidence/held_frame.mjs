// Exercise the actual 3D draw cache through the minute change and a
// paused crown reversal that returns to the same displayed lift.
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
  const { results, selector, resets } = await page.evaluate(async (urls) => {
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

    // Keep one cutaway and omit both intermediate draws. Although the
    // crown returns to half travel, the slider and stop retain play.
    const held = initialClock();
    held.paused = true;
    const cutaway = { ...initialView, section: "hack" };
    let stop,
      slider,
      shadows = 0;
    Scene.prototype.onAfterRender = function (renderer, scene) {
      if (renderer.getRenderTarget()) {
        shadows++;
        return;
      }
      const lever = scene.getObjectByName("balanceStop");
      if (!lever.visible) throw Error("The stop lever must be visible");
      stop = lever.rotation.z;
      slider = scene.getObjectByName("slidingPinion").position.x;
      count++;
    };
    function inspect(time) {
      advance(held, time);
      model.draw(cutaway, held, performance.now());
      const expected = pose(held);
      return {
        time,
        count,
        shadows,
        lift: held.lift,
        releases: held.releases,
        stop,
        slider,
        expectedStop: expected.rotation.balanceStop,
        expectedSlider: expected.translation.slidingPinion[0],
      };
    }
    selectCrown(held, true, 0);
    const first = inspect(160);
    selectCrown(held, false, 200);
    selectCrown(held, true, 241);
    const reversed = inspect(242);
    const repeated = inspect(242);
    // Stop partway through the minute change. Skip the entire 240 ms
    // reset between frames. The last stroke, carry and train release
    // are identical, but the recorder and hammer need to return to zero.
    function skipReset(depleted, restart) {
      const c = depleted ? initialClock(59 / 3600) : initialClock();
      push(c, "toggle", 0);
      advance(c, 59000);
      if (!depleted) c.paused = true;
      push(c, "toggle", 59000);
      const rear = { ...initialView, section: "chronograph" };
      let actual;
      Scene.prototype.onAfterRender = function (renderer, scene) {
        if (renderer.getRenderTarget()) {
          shadows++;
          return;
        }
        actual = Object.fromEntries(
          ["sweep", "minutes", "counter", "transfer", "hammer", "brake"].map(
            (name) => [name, scene.getObjectByName(name).rotation.z]
          )
        );
        count++;
      };
      function sampleReset(time) {
        advance(c, time);
        model.draw(rear, c, performance.now());
        const expected = pose(c).rotation;
        return {
          count,
          shadows,
          status: c.status,
          paused: c.paused,
          releases: c.releases,
          expected: (expected.counter * 30) / tau,
          counter: (actual.counter * 30) / tau,
          error: Math.max(
            ...Object.keys(actual).map((name) =>
              Math.abs(actual[name] - expected[name])
            )
          ),
        };
      }
      const stopped = sampleReset(60000);
      push(c, "reset", 60000);
      if (restart) {
        push(c, "toggle", 60300);
        push(c, "toggle", 61000);
      }
      const end = restart ? 62000 : 60300;
      return [stopped, sampleReset(end), sampleReset(end)];
    }
    const resets = [
      skipReset(false, false),
      skipReset(true, false),
      skipReset(true, true),
    ];
    model.destroy();
    return { results: frames, resets, selector: [first, reversed, repeated] };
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
  console.table(resets.flat());
  for (const [i, [before, after, stationary]] of resets.entries()) {
    assert(before.paused && after.paused);
    assert.equal(before.status, "Stopped");
    assert.equal(after.status, i === 2 ? "Stopped" : "Ready");
    assert.equal(after.releases, before.releases);
    assert(before.expected > 0.15 && before.expected < 0.16);
    assert.equal(after.expected, 0);
    assert(
      before.error < 1e-10 && after.error < 1e-10,
      "Stale recorder after reset"
    );
    assert.equal(after.count, before.count + 1);
    assert.equal(after.shadows, before.shadows + 1, "Stale recorder shadow");
    assert.deepEqual(stationary, after, "Redrew a stationary recorder");
  }
  console.table(selector);
  const [first, reversed, repeated] = selector;
  assert(Math.abs(first.expectedStop - reversed.expectedStop) > 0.01);
  assert(Math.abs(first.expectedSlider - reversed.expectedSlider) > 0.02);
  for (const frame of selector) {
    assert.equal(frame.lift, 0.5);
    assert.equal(frame.releases, 0);
    assert.equal(frame.stop, frame.expectedStop, "Stale seconds stop");
    assert.equal(frame.slider, frame.expectedSlider, "Stale sliding pinion");
  }
  assert.equal(reversed.count, first.count + 1);
  assert.equal(reversed.shadows, first.shadows + 1, "Stale selector shadow");
  assert.deepEqual(repeated, reversed, "Redrew a stationary selector");
} finally {
  await browser.close();
}
