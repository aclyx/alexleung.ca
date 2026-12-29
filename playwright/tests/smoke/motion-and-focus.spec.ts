import type { Locator, Page } from "@playwright/test";

import {
  expect,
  gotoAndStabilize,
  test,
  waitForStablePage,
} from "../../fixtures/stableRendering";

async function focusWithKeyboard(
  page: Page,
  target: Locator,
  tabKey: "Alt+Tab" | "Tab"
) {
  await page.evaluate(() => {
    if (document.activeElement instanceof HTMLElement) {
      document.activeElement.blur();
    }
  });

  for (let attempt = 0; attempt < 50; attempt += 1) {
    await page.keyboard.press(tabKey);

    if (
      await target.evaluate((element) => document.activeElement === element)
    ) {
      return;
    }
  }

  throw new Error("Could not reach the requested link with keyboard focus.");
}

test("reduced motion leaves the hero visible without timing delays", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/", { waitUntil: "domcontentloaded" });

  const heroCopy = page.locator("#about h1");
  await expect(heroCopy).toBeVisible();
  await expect(heroCopy).toHaveCSS("animation-duration", "0s");
  await expect(heroCopy).toHaveCSS("animation-delay", "0s");

  const delayedElements = await page.locator("#about, #about *").evaluateAll(
    (elements) =>
      elements.filter((element) => {
        const styles = getComputedStyle(element);
        return (
          styles.animationDelay !== "0s" || styles.transitionDelay !== "0s"
        );
      }).length
  );

  expect(delayedElements).toBe(0);
});

for (const width of [390, 1280]) {
  test(`inline navigation and writing links work with a keyboard at ${width}px`, async ({
    page,
  }, testInfo) => {
    test.skip(
      testInfo.project.name.startsWith("mobile-"),
      "Keyboard navigation is exercised in desktop browser projects at both layout widths."
    );
    await page.setViewportSize({ width, height: 900 });
    await gotoAndStabilize(page, "/");
    const tabKey = testInfo.project.name.startsWith("webkit-")
      ? "Alt+Tab"
      : "Tab";
    const writingNav = page
      .getByRole("navigation", { name: "Directory" })
      .getByRole("link", { name: /^Writing/ });

    await focusWithKeyboard(page, writingNav, tabKey);
    await expect(writingNav).toBeFocused();
    await expect(writingNav).not.toHaveCSS("box-shadow", "none");
    await page.keyboard.press("Enter");
    await expect(page).toHaveURL(/\/blog\/$/);
    await waitForStablePage(page);

    for (const path of ["/blog/", "/blog/tags/ai/"]) {
      await gotoAndStabilize(page, path);
      const firstPostLink = page.locator("main article a[aria-label]").first();
      const postTitle = await firstPostLink.getAttribute("aria-label");
      if (!postTitle) {
        throw new Error("Expected the writing link to expose its post title.");
      }

      await focusWithKeyboard(page, firstPostLink, tabKey);
      await expect(firstPostLink).toBeFocused();
      await expect(firstPostLink).not.toHaveCSS("box-shadow", "none");
      await page.keyboard.press("Enter");
      await expect(
        page.getByRole("heading", { level: 1, name: postTitle })
      ).toBeVisible();
    }
  });
}

for (const width of [390, 1280]) {
  test(`topics and series open by keyboard and by fragment at ${width}px`, async ({
    page,
  }, testInfo) => {
    await page.setViewportSize({ width, height: 900 });
    await gotoAndStabilize(page, "/blog/");
    const summary = page.locator("main summary");
    const topics = page.locator("#topics");
    await expect(topics).toBeHidden();
    await summary.press("Enter");
    await expect(topics).toBeVisible();
    if (!testInfo.project.name.startsWith("mobile-")) {
      await page.keyboard.press(
        testInfo.project.name.startsWith("webkit-") ? "Alt+Tab" : "Tab"
      );
      await expect(topics.getByRole("link").first()).toBeFocused();
    }
    await summary.press("Space");
    await expect(topics).toBeHidden();
    await page.goto("/blog/#series");
    await expect(page.locator("#series")).toBeInViewport();
  });
}
