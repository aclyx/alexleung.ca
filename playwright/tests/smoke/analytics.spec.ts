import type { Page } from "@playwright/test";

import { expect, test } from "../../fixtures/stableRendering";

async function expectBlocked(page: Page, url: string) {
  const response = await page.goto(url);
  expect(response?.status()).toBe(403);
  expect(await response?.text()).toBe("Analytics blocked by Playwright");
}

// A closed local proxy keeps probes off the network even if the blocker breaks.
// WebKit's offline mode fails requests before Playwright can intercept them.
const proxy = { server: "http://127.0.0.1:1" };
test.use({ proxy });

test("blocks analytics in the default page and its popups", async ({
  page,
}) => {
  const opened = page.waitForEvent("popup");
  await page.evaluate(() => {
    window.open("about:blank");
  });
  const popup = await opened;
  await expectBlocked(page, "https://www.googletagmanager.com/gtag/js");
  await expectBlocked(popup, "https://www.google-analytics.com/g/collect");
});

test("blocks analytics in independent pages and contexts", async ({
  browser,
}) => {
  const page = await browser.newPage({ proxy });
  try {
    await expectBlocked(page, "https://region1.google-analytics.com/g/collect");
  } finally {
    await page.close();
  }

  const context = await browser.newContext({ proxy });
  try {
    await expectBlocked(
      await context.newPage(),
      "https://analytics.google.com/g/collect"
    );
  } finally {
    await context.close();
  }
});
