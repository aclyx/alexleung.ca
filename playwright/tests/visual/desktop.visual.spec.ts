import {
  expect,
  desktopTest as test,
  waitForStablePage,
} from "../../fixtures/stableRendering";

test("Alex’s Desktop and touch launcher", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.clock.setFixedTime(new Date("2026-12-15T12:30:00Z"));
  await page.goto("/");
  await expect(page.locator("#desk")).toBeVisible();
  await waitForStablePage(page);
  await expect(page).toHaveScreenshot("classic-mac.png");
});
test("Desktop article", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.clock.setFixedTime(new Date("2026-12-15T12:30:00Z"));
  await page.goto("/blog/ac-load-flow-newton-raphson/");
  await expect(page.locator(".bodytext")).toBeVisible();
  await waitForStablePage(page);
  await expect(page).toHaveScreenshot("classic-reader.png");
});

test("Reader and a companion simulator tile on a wide desktop", async ({
  page,
  isMobile,
}) => {
  test.skip(
    isMobile,
    "The phone shows the article and keeps the tool in Switch."
  );
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.clock.setFixedTime(new Date("2026-12-15T12:30:00Z"));
  await page.goto("/blog/ac-load-flow-newton-raphson/?with=load-flow");
  await expect(page.locator(".bodytext")).toBeVisible();
  await expect(
    page.frameLocator(".app-load-flow iframe").getByRole("slider")
  ).toHaveValue("100");
  await waitForStablePage(page);
  await expect(page).toHaveScreenshot("classic-pair.png");
});
