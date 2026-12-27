import { expect, test } from "../../fixtures/stableRendering";

test.use({ deviceScaleFactor: 1 });
test.beforeEach(async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
});
test.describe.configure({ timeout: 90_000 });

const asset = "/assets/moonwatch/movement.viewer.glb";

test("retries a corrupt meshopt stream only on request", async ({ page }) => {
  const requests: string[] = [];
  await page.route("**/*.glb", async (route) => {
    requests.push(new URL(route.request().url()).pathname);
    if (requests.length !== 1) return route.continue();

    // Keep the glTF graph valid and break the first encoded stream header.
    const response = await route.fetch();
    const body = await response.body();
    const bin = 28 + body.readUInt32LE(12);
    body[bin] = 0;
    await route.fulfill({ contentType: "model/gltf-binary", body });
  });
  await page.goto("/experimental/moonwatch/?view=page");
  test.skip(
    !(await page.evaluate(
      () => !!document.createElement("canvas").getContext("webgl2")
    )),
    "WebGL 2 unavailable"
  );
  const retry = page.getByRole("button", { name: "Try again" });
  await expect(retry).toBeVisible({ timeout: 30000 });
  expect(requests).toEqual([asset]);
  const preview = page.getByRole("img", { name: /reverse panda dial/ });
  await expect(preview).toBeVisible();
  await retry.click();
  await expect(page.locator('[data-state="ready"] canvas')).toBeVisible({
    timeout: 45000,
  });
  await expect(preview).toHaveCount(0);
  expect(requests).toEqual([asset, asset]);
});

test("chooses the public model before requesting bytes without WebAssembly", async ({
  page,
}) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, "WebAssembly", { value: undefined });
  });
  const requests: string[] = [];
  await page.route("**/*.glb", async (route) => {
    requests.push(new URL(route.request().url()).pathname);
    await route.abort();
  });
  await page.goto("/experimental/moonwatch/?view=page");
  test.skip(
    !(await page.evaluate(
      () => !!document.createElement("canvas").getContext("webgl2")
    )),
    "WebGL 2 unavailable"
  );
  await expect(page.getByRole("button", { name: "Try again" })).toBeVisible({
    timeout: 30000,
  });
  expect(requests).toEqual(["/assets/moonwatch/movement.glb"]);
});
