import type { Page } from "@playwright/test";

import { BROWSER_TOOLS } from "../../../src/constants/browserTools";
import { BROWSER_GAMES } from "../../../src/constants/games";
import { RADIO } from "../../../src/constants/radio";
import {
  desktopTest,
  expect,
  gotoAndStabilize,
  test,
  waitForStablePage,
} from "../../fixtures/stableRendering";

async function openPhotos(page: Page) {
  const directory = page.getByRole("navigation", { name: "Directory" });
  await expect(page.locator("#photos")).toBeHidden();
  await directory.getByRole("link", { name: /^Photos/ }).click();
  await expect(page.getByRole("heading", { name: "Photos" })).toBeInViewport();
}

test("the directory links the published writing, tools, games, radio and photos", async ({
  page,
}) => {
  await gotoAndStabilize(page, "/");
  await expect(
    page.getByRole("heading", { level: 1, name: "Alex Leung" })
  ).toBeVisible();
  await expect(page.getByText(/I work on ChatGPT at OpenAI/)).toBeVisible();
  await expect(
    page.getByRole("link", { name: /Ask the cats/ })
  ).toHaveAttribute("href", /^\/blog\/[^/]+\/$/);
  await expect(page.getByRole("link", { name: "RSS feed" })).toHaveAttribute(
    "href",
    "/feed.xml"
  );
  const tools = page.locator("#tools");
  await expect(tools).toBeHidden();
  await page.locator("main summary").click();
  const paths = [
    ...BROWSER_TOOLS.map((tool) => tool.href),
    ...BROWSER_GAMES.map((game) => game.path),
    RADIO.path,
  ];
  expect(
    await tools
      .getByRole("link")
      .evaluateAll((links) => links.map((a) => a.getAttribute("href")))
  ).toEqual(paths);
  await page.locator("main summary").click();
  await expect(tools).toBeHidden();
  await openPhotos(page);
  await expect(page).toHaveURL("/#photos");
  await gotoAndStabilize(page, "/#tools");
  await expect(tools).toBeVisible();
});

desktopTest(
  "Photos and its albums keep a one-off Simple View visit",
  async ({ page }) => {
    await gotoAndStabilize(page, "/?view=page");
    await openPhotos(page);
    await expect(page).toHaveURL("/?view=page#photos");
    await expect(
      page.getByRole("link", { name: "Southern Utah" })
    ).toHaveAttribute("href", "/blog/trip-to-southern-utah/?view=page");
  }
);

test("directory pages return home through the wordmark", async ({ page }) => {
  await gotoAndStabilize(page, "/");
  for (const [title, href] of [
    ["Writing", "/blog/"],
    ["Now", "/now/"],
    ["Contact", "/contact/"],
  ]) {
    await page.locator(`nav[aria-label=Directory] a[href="${href}"]`).click();
    await expect(
      page.getByRole("heading", { level: 1, name: title, exact: true })
    ).toBeVisible();
    await page
      .getByRole("banner")
      .getByRole("link", { name: "alexleung.ca" })
      .click();
    await expect(page).toHaveURL("/");
  }
});

for (const width of [320, 390, 768, 1280]) {
  test(`directory links fit a ${width}px viewport`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await gotoAndStabilize(page, "/");
    await page.locator("main summary").click();
    const boxes = await page
      .locator("body > header a,body > header button,main nav a,main summary")
      .evaluateAll((links) =>
        links.map((link) => {
          const { left, right, height } = link.getBoundingClientRect();
          return { left, right, height };
        })
      );
    expect(boxes.length).toBeGreaterThan(9);
    for (const box of boxes) {
      expect(box.height).toBeGreaterThanOrEqual(44);
      expect(box.left).toBeGreaterThanOrEqual(0);
      expect(box.right).toBeLessThanOrEqual(width);
    }
  });
}

test.describe("without JavaScript", () => {
  test.use({ javaScriptEnabled: false });

  test("Photos opens the static album links", async ({ page }) => {
    await page.goto("/");
    await openPhotos(page);
    await expect(
      page.getByRole("link", { name: "Southern Utah" })
    ).toHaveAttribute("href", "/blog/trip-to-southern-utah/");
  });

  test("the static directory and disclosure work without a desktop switch", async ({
    page,
  }) => {
    await page.goto("/");
    await expect(
      page.getByRole("button", { name: "Open Desktop" })
    ).toHaveCount(0);
    await page.locator("main summary").click();
    await expect(
      page.getByRole("link", { name: "Mandelbrot explorer" })
    ).toBeVisible();
    await page.locator("#writing").click();
    await expect(
      page.getByRole("heading", { level: 1, name: "Writing" })
    ).toBeVisible();
    await page.locator("main summary").click();
    await page
      .locator("#topics")
      .getByRole("link", { name: "AI", exact: true })
      .click();
    await page.locator("main article a").first().click();
    await expect(page.locator("article .prose")).toBeVisible();
    await page.getByRole("link", { name: "All writing" }).click();
    await page.getByRole("link", { name: "Get new posts by email" }).click();
    await expect(page.locator("#subscribe form")).toHaveAttribute(
      "method",
      "post"
    );
  });
});

test("PID simulator is discoverable from the homepage", async ({ page }) => {
  await gotoAndStabilize(page, "/");
  await page.locator("main summary").click();
  await page.getByRole("link", { name: "PID controller simulator" }).click();
  await waitForStablePage(page);

  await expect(
    page.getByRole("heading", {
      level: 1,
      name: "PID Controller Simulator",
    })
  ).toBeVisible();
  await expect(page.getByText(/metal plate/)).toBeVisible();
  await expect(page.getByLabel("Plant", { exact: true })).toHaveValue("plate");
  await expect(
    page.locator('meta[name="robots"][content*="noindex"]')
  ).toHaveCount(0);
  await expect(page.locator('meta[http-equiv="refresh"]')).toHaveCount(0);
  const sitemap = await page.request.get("/sitemap.xml");
  expect(sitemap.ok()).toBe(true);
  expect(await sitemap.text()).toContain(
    "<loc>https://alexleung.ca/experimental/pid-controller/</loc>"
  );
  const llms = await page.request.get("/llms.txt");
  expect(llms.ok()).toBe(true);
  expect(await llms.text()).toContain(
    "[PID Controller Simulator](https://alexleung.ca/experimental/pid-controller/)"
  );
});

test("Mandelbrot explorer is discoverable from the homepage", async ({
  page,
}) => {
  await gotoAndStabilize(page, "/");
  await page.locator("main summary").click();
  const tools = page.locator("#tools");
  const link = tools.getByRole("link", { name: "Mandelbrot explorer" });
  await expect(link).toHaveAttribute("href", "/experimental/mandelbrot/");
  await link.click();
  await expect(page).toHaveURL("/experimental/mandelbrot/");
  await expect(
    page.getByRole("heading", { level: 1, name: "Mandelbrot Explorer" })
  ).toBeVisible();
  await expect(page.getByTestId("mandelbrot-render-canvas")).toBeVisible();
});

test("legacy page URLs resolve to their canonical destinations", async ({
  page,
}) => {
  const redirects = [
    { legacy: "/about/", destination: "/" },
    { legacy: "/experimental/", destination: "/blog/" },
  ];

  for (const redirect of redirects) {
    await page.goto(redirect.legacy, { waitUntil: "domcontentloaded" });
    await page.waitForURL((url) => url.pathname === redirect.destination);
    expect(new URL(page.url()).pathname).toBe(redirect.destination);
  }
});

test("Simple View opens shared collections and article sections", async ({
  page,
}) => {
  await gotoAndStabilize(page, "/blog/#selected");
  const selected = page.locator("#selected");
  await expect(selected).toBeInViewport();
  await expect(selected.locator("ol a")).toHaveCount(3);
  await page.locator("main summary").click();
  await page.locator('a[href^="#series-"]').first().click();
  const series = page.locator('section[id^="series-"]:target');
  await expect(selected).toBeHidden();
  await expect(series).toBeInViewport();
  await expect(series.locator("ol a").first()).toBeVisible();
  await series.getByRole("link", { name: "All writing ↑" }).click();
  await expect(series).toHaveCount(0);
  await expect(page.locator("#writing")).toBeInViewport();
  await gotoAndStabilize(page, "/blog/a-desktop-for-my-website/#section-2");
  await expect(page.locator("#section-2")).toBeInViewport();
});

test("standalone tool links keep the one-off view and return to the expanded directory", async ({
  page,
}) => {
  await gotoAndStabilize(page, "/experimental/load-flow/?view=page");
  await expect(
    page.getByRole("link", { name: "Read the article" })
  ).toHaveAttribute("href", "/blog/ac-load-flow-newton-raphson/?view=page");
  const tools = page.getByRole("link", { name: "Tools and games" });
  await expect(tools).toHaveAttribute("href", "/?view=page#tools");
  await tools.click();
  await expect(page.locator("#tools")).toBeInViewport();
  await expect(
    page.getByRole("link", { name: "Load flow analysis" })
  ).toHaveAttribute("href", "/experimental/load-flow/?view=page");
});

test("a saved Simple View preference follows a bookmarked post through the series and archive", async ({
  page,
}) => {
  await gotoAndStabilize(page, "/blog/deep-learning-part-1-review/");
  const next = page.locator("main article nav a").first();
  await expect(next).toHaveAttribute(
    "href",
    "/blog/structural-reasoning-about-deep-networks/"
  );
  await next.click();
  await expect(page.locator("main article [aria-current=page]")).toContainText(
    "Structure and Optimization"
  );
  await page.getByRole("link", { name: "All writing" }).click();
  await expect(page).toHaveURL("/blog/");
  await expect(
    page.getByRole("heading", { level: 1, name: "Writing" })
  ).toBeVisible();
  await expect(page.locator("#desk")).toHaveCount(0);
});
