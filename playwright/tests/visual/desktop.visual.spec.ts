import {
  expect,
  desktopTest as test,
  waitForStablePage,
} from "../../fixtures/stableRendering";

for (const theme of ["system7", "classic"]) {
  test.describe(theme, () => {
    test.beforeEach(async ({ page }) => {
      if (theme === "classic") {
        // A profile saved before the theme picker should match the original screenshots.
        await page.addInitScript(() => {
          localStorage.setItem(
            "alex.mac.1.prefs",
            JSON.stringify({ pattern: 0, color: false })
          );
        });
      }
      await page.emulateMedia({ reducedMotion: "reduce" });
      await page.clock.setFixedTime(new Date("2026-12-15T12:30:00Z"));
    });

    test("Alex’s Desktop and touch launcher", async ({ page }) => {
      await page.goto("/");
      await expect(page.locator("#desk")).toBeVisible();
      await waitForStablePage(page);
      await expect(page).toHaveScreenshot(theme + "-mac.png");
    });

    test("Desktop article", async ({ page }) => {
      await page.goto("/blog/ac-load-flow-newton-raphson/");
      await expect(page.locator(".bodytext")).toBeVisible();
      await waitForStablePage(page);
      await expect(page).toHaveScreenshot(theme + "-reader.png");
    });

    test("Reader and a companion simulator tile on a wide desktop", async ({
      page,
      isMobile,
    }) => {
      test.skip(
        isMobile,
        "The phone shows the article and keeps the tool in Switch."
      );
      await page.goto("/blog/ac-load-flow-newton-raphson/?with=load-flow");
      await expect(page.locator(".bodytext")).toBeVisible();
      await expect(
        page.frameLocator(".app-load-flow iframe").getByRole("slider")
      ).toHaveValue("100");
      await waitForStablePage(page);
      await expect(page).toHaveScreenshot(theme + "-pair.png");
    });
  });
}
