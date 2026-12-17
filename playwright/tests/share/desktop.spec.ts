import {
  expect,
  desktopTest as test,
  waitForStablePage,
} from "../../fixtures/stableRendering";

// These snapshots are the public cards. Capture both ratios so a center crop
// never cuts through the menu bar or the icons along the right edge.
for (const { name, width } of [
  { name: "open-graph", width: 1376 },
  { name: "twitter", width: 1440 },
]) {
  test(`default desktop for ${name}`, async ({ page }) => {
    await page.emulateMedia({ reducedMotion: "reduce" });
    await page.clock.setFixedTime(new Date("2026-12-15T12:30:00Z"));
    await page.setViewportSize({ width, height: 720 });
    await page.goto("/");
    await expect(page.locator("#desk")).toBeVisible();
    await waitForStablePage(page);
    await expect(page).toHaveScreenshot(name + ".png");
  });
}
