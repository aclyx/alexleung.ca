import {
  expect,
  gotoAndStabilize,
  test,
  waitForStablePage,
} from "../../fixtures/stableRendering";

test("blog index top fold stays visually stable", async ({ page }) => {
  await gotoAndStabilize(page, "/blog/");

  await expect(page).toHaveScreenshot("blog-index-top-fold.png");
});

test("blog post top fold stays visually stable", async ({ page }) => {
  await gotoAndStabilize(page, "/blog/boring-blog-architecture/");

  await expect(page).toHaveScreenshot("blog-post-top-fold.png");
});

test("tag archive top fold stays visually stable", async ({ page }) => {
  await gotoAndStabilize(page, "/blog/tags/ai/");

  await expect(page).toHaveScreenshot("blog-tag-archive-top-fold.png");
});

test("the article ends with the series and archive link", async ({ page }) => {
  await gotoAndStabilize(
    page,
    "/blog/structural-reasoning-about-deep-networks/"
  );
  const series = page.locator("main article nav");
  await page.locator("main footer").scrollIntoViewIfNeeded();
  await waitForStablePage(page);
  await expect(page.locator("main footer")).toBeInViewport();
  await expect(series).toHaveScreenshot("blog-series.png");
});

test("expanded blog topics stay visually stable", async ({ page }) => {
  await gotoAndStabilize(page, "/blog/");
  await page.locator("main summary").click();
  await expect(page.locator("#topics")).toBeVisible();
  await waitForStablePage(page);
  await expect(page).toHaveScreenshot("blog-topics-expanded.png");
});
