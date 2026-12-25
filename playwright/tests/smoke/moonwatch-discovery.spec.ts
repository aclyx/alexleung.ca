import { expect, test } from "../../fixtures/stableRendering";

const watchTabs = ["Explore", "Escapement", "Hands", "Crown", "Chronograph"];

test.use({ deviceScaleFactor: 1 });
test.describe.configure({ timeout: 90_000 });

test("keeps the watch heading and all five tabs on single lines at 314 pixels", async ({
  page,
}) => {
  await page.setViewportSize({ width: 314, height: 760 });
  await page.goto(
    "/experimental/moonwatch/?view=page&detail=hands&hand=second&from=escape"
  );
  const nav = page.getByRole("navigation", { name: "Movement views" });
  await expect(nav).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  const heading = page.getByRole("heading", {
    name: "Omega Speedmaster Professional",
  });
  expect(
    await heading.evaluate(
      (el) =>
        el.getBoundingClientRect().height /
        parseFloat(getComputedStyle(el).fontSize)
    )
  ).toBeLessThan(1.5);
  const tabs = nav.getByRole("button");
  await expect(tabs).toHaveText(watchTabs);
  const positions = await tabs.evaluateAll((els) =>
    els.map((el) => el.getBoundingClientRect().top)
  );
  expect(new Set(positions).size).toBe(1);
  const [left, right] = await tabs.evaluateAll((buttons) => {
    const viewer = document
      .querySelector("[data-state]")!
      .getBoundingClientRect();
    return [
      buttons[0].getBoundingClientRect().left - viewer.left,
      viewer.right - buttons[buttons.length - 1].getBoundingClientRect().right,
    ];
  });
  expect(left).toBeGreaterThan(0);
  expect(right).toBeCloseTo(left, 0);
  for (const tab of await tabs.all()) {
    await expect(tab).toBeInViewport({ ratio: 1 });
    await expect(tab.locator("span")).toBeVisible();
  }
  await expect(page.getByRole("link", { name: "Model notes" })).toBeInViewport({
    ratio: 1,
  });
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth)
  ).toBeLessThanOrEqual(314);
});

test.describe("Moonwatch discovery", () => {
  test.use({ javaScriptEnabled: false });

  test("exports both watch pages, their preview and breadcrumbs without JavaScript", async ({
    page,
  }) => {
    const watch = "/experimental/moonwatch/";
    await page.goto(watch + "?detail=layers&layer=balance");
    const preview = page.getByRole("img", { name: /reverse panda dial/ });
    await expect(preview).toBeVisible();
    const hint = page.locator('[role="status"] noscript');
    await expect(hint).toBeVisible();
    expect(await hint.textContent()).toContain("Enable JavaScript to explore");
    await expect(
      page.getByRole("navigation", { name: "Movement views" })
    ).toBeHidden();
    await expect(
      page.getByRole("heading", { name: "Calibre 3861" })
    ).toBeVisible();
    const image = "https://alexleung.ca" + (await preview.getAttribute("src"));
    for (const path of [watch, watch + "notes/"]) {
      const url = "https://alexleung.ca" + path;
      await expect(page.locator('link[rel="canonical"]')).toHaveAttribute(
        "href",
        url
      );
      await expect(page.locator('meta[property="og:image"]')).toHaveAttribute(
        "content",
        image
      );
      await expect(page.locator('meta[name="twitter:image"]')).toHaveAttribute(
        "content",
        image
      );
      const data = await page
        .locator('main script[type="application/ld+json"]')
        .allTextContents();
      const schema = data.map((text) => JSON.parse(text));
      expect(schema).toContainEqual(
        expect.objectContaining({ "@type": "WebPage", url, image })
      );
      const trail = schema.find((item) => item["@type"] === "BreadcrumbList");
      expect(trail.itemListElement.at(-1).item).toBe(url);
      if (path === watch)
        await page.getByRole("link", { name: "Model notes" }).click();
    }
    await expect(
      page.getByRole("link", { name: "Back to watch" })
    ).toHaveAttribute("href", watch);
  });
});
