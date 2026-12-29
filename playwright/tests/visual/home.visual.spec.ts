import { expect, gotoAndStabilize, test } from "../../fixtures/stableRendering";

test("home directory stays visually stable", async ({ page }) => {
  await gotoAndStabilize(page, "/");
  await expect(page).toHaveScreenshot("home-top-fold.png");
});

test("expanded tools and games stay visually stable", async ({ page }) => {
  await gotoAndStabilize(page, "/");
  await page.locator("main summary").click();
  await expect(page.locator("main details")).toHaveScreenshot(
    "home-browser-tools.png"
  );
});
