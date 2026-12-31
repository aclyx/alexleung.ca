import type { BrowserContext } from "@playwright/test";

const analyticsHost =
  /(^|\.)(googletagmanager\.com|google-analytics\.com|analytics\.google\.com)$/;

export async function blockAnalytics(context: BrowserContext) {
  await context.route(
    (url) => analyticsHost.test(url.hostname),
    (route) =>
      route.fulfill({ status: 403, body: "Analytics blocked by Playwright" })
  );
}
