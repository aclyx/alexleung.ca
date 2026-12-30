import type { Locator } from "@playwright/test";

import {
  desktopTest,
  expect,
  gotoAndStabilize,
  test,
  waitForStablePage,
} from "../../fixtures/stableRendering";

async function expectLinksFitViewport(links: Locator, width: number) {
  expect(await links.count()).toBeGreaterThan(0);

  for (const link of await links.all()) {
    await expect(link).toBeVisible();
    const bounds = await link.boundingBox();
    if (!bounds) {
      throw new Error("Expected the link to have visible bounds.");
    }
    expect(bounds.width).toBeGreaterThanOrEqual(44);
    expect(bounds.height).toBeGreaterThanOrEqual(44);
    expect(bounds.x).toBeGreaterThanOrEqual(0);
    expect(bounds.x + bounds.width).toBeLessThanOrEqual(width);
  }
}

test("blog index navigates into a post and renders article metadata", async ({
  page,
}) => {
  await gotoAndStabilize(page, "/blog/");

  const firstPostLink = page.locator("main article a[aria-label]").first();
  const postTitle = await firstPostLink.getAttribute("aria-label");

  if (!postTitle) {
    throw new Error(
      "Expected the first writing link to expose its post title."
    );
  }

  await expect(firstPostLink.locator("time")).toHaveAttribute(
    "datetime",
    /\d{4}-\d{2}-\d{2}/
  );
  await firstPostLink.click();
  await waitForStablePage(page);

  await expect(
    page.getByRole("heading", { level: 1, name: postTitle })
  ).toBeVisible();
  await expect(page.locator("main header time")).toHaveAttribute(
    "datetime",
    /\d{4}-\d{2}-\d{2}/
  );
  await expect(page.locator("main form")).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Related posts" })
  ).toHaveCount(0);
  await page.getByRole("link", { name: "All writing" }).click();
  await page.getByRole("link", { name: "Get new posts by email" }).click();
  await expect(page).toHaveURL(/\/contact\/#subscribe$/);
  await expect(page.getByLabel("Email address")).toBeInViewport();
});

desktopTest(
  "a one-off Simple View visit follows series, topics and archive links without saving a preference",
  async ({ page }) => {
    await gotoAndStabilize(
      page,
      "/blog/deep-learning-part-1-review/?view=page"
    );
    const part = page.locator(
      'main article nav a[href*="/structural-reasoning-about-deep-networks/"]'
    );
    await expect(part).toHaveAttribute(
      "href",
      "/blog/structural-reasoning-about-deep-networks/?view=page"
    );
    await part.click();
    await expect(page.locator('main article [aria-current="page"]')).toHaveText(
      await page.locator("#post-title").innerText()
    );
    const topic = page.locator(
      'main header a[href*="/blog/tags/deep-learning/"]'
    );
    await expect(topic).toHaveAttribute(
      "href",
      "/blog/tags/deep-learning/?view=page"
    );
    await topic.click();
    await expect(page.locator('link[rel="canonical"]')).toHaveAttribute(
      "href",
      "https://alexleung.ca/blog/tags/deep-learning/"
    );
    const archive = page
      .locator("main header")
      .getByRole("link", { name: "All writing" });
    await expect(archive).toHaveAttribute("href", "/blog/?view=page");
    await archive.click();
    const post = page.locator(
      'main article a[href*="boring-blog-architecture"]'
    );
    await expect(post).toHaveAttribute(
      "href",
      "/blog/boring-blog-architecture/?view=page"
    );
    await expect(page.getByRole("link", { name: "RSS feed" })).toHaveAttribute(
      "href",
      "/feed.xml"
    );
    await post.click();
    await expect(
      page.getByRole("button", { name: "Open Desktop" })
    ).toBeVisible();
    expect(
      await page.evaluate(() => localStorage.getItem("alex.mac.1.standard"))
    ).toBeNull();
    await page.getByRole("button", { name: "Open Desktop" }).click();
    await expect(page.locator("#desk")).toBeVisible();
    await expect(page).toHaveURL(/\/blog\/boring-blog-architecture\/$/);
  }
);

desktopTest(
  "the desktop reader links to each adjacent series post once",
  async ({ page }) => {
    await page.goto("/blog/structural-reasoning-about-deep-networks/");
    const article = page.locator(".front .paper");
    await expect(
      article.locator('a[href="/blog/deep-learning-part-1-review/"]')
    ).toHaveText(/^Previous · /);
    await expect(
      article.locator('a[href="/blog/dropout-as-implicit-bagging/"]')
    ).toHaveText(/^Next · /);
    await expect(
      article.getByRole("button", { name: "Subscribe" })
    ).toBeVisible();
    await expect(
      article.getByRole("heading", { name: "Related posts" })
    ).toHaveCount(0);
  }
);

test("reader documents contain only the article body and adjacent series slugs", async ({
  request,
}) => {
  const response = await request.get(
    "/blog/structural-reasoning-about-deep-networks/document.json"
  );
  expect(await response.json()).toEqual({
    html: expect.stringContaining("<p>"),
    previous: "deep-learning-part-1-review",
    next: "dropout-as-implicit-bagging",
  });
});

test("contact page shows email, profile links, and subscription", async ({
  page,
}) => {
  await gotoAndStabilize(page, "/contact/");

  const main = page.locator("main");

  await expect(page.getByText("alex@alexleung.ca")).toBeVisible();
  await expect(
    main.getByRole("link", { name: "alex@alexleung.ca", exact: true })
  ).toHaveAttribute("href", "mailto:alex@alexleung.ca");
  await expect(main.getByRole("button", { name: "Copy email" })).toBeVisible();
  await expect(
    main.getByRole("heading", { level: 2, name: "Get new posts by email" })
  ).toBeVisible();
  await expect(main.getByLabel("Email address")).toHaveAttribute(
    "required",
    ""
  );
  const profiles = main.getByRole("navigation", { name: "Profiles" });
  await expect(profiles.getByRole("link")).toHaveText([
    "LinkedIn",
    "GitHub",
    "Work GitHub",
    "X",
    "Bluesky",
    "Instagram",
  ]);
  await expect(
    profiles.getByRole("link", { name: "LinkedIn Profile", exact: true })
  ).toHaveAttribute("href", "https://www.linkedin.com/in/aclyx");
  await expect(
    profiles.getByRole("link", { name: "GitHub Profile", exact: true })
  ).toHaveAttribute("href", "https://www.github.com/aclyx");
  await expect(
    profiles.getByRole("link", { name: "X (Twitter) Profile", exact: true })
  ).toHaveAttribute("href", "https://www.x.com/aclyxpse");
  await expect(
    profiles.getByRole("link", {
      name: "Work GitHub Profile",
      exact: true,
    })
  ).toHaveAttribute("href", "https://github.com/aclyx-oai");
});

test("standalone pages have one directory link and no global menu or footer", async ({
  page,
}) => {
  for (const path of ["/", "/contact/", "/now/", "/blog/", "/blog/tags/ai/"]) {
    await gotoAndStabilize(page, path);
    const header = page.getByRole("banner");
    await expectLinksFitViewport(
      header.getByRole("link"),
      page.viewportSize()!.width
    );
    await expect(
      header.getByRole("button", { name: "Open Desktop" })
    ).toBeVisible();
    await expect(header.getByRole("navigation")).toHaveCount(0);
    await expect(page.locator("body > footer")).toHaveCount(0);
  }
});

test("long inline paths wrap on narrow phones", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 740 });
  await gotoAndStabilize(page, "/blog/making-responsive-images-just-work/");
  await expect(page.locator("main article .prose")).toContainText(
    "src/generated/imageVariantManifest.json"
  );
  expect(
    await page.evaluate(() => document.documentElement.scrollWidth)
  ).toBeLessThanOrEqual(320);
});

test("unknown routes render the exported not found page", async ({ page }) => {
  for (const width of [320, 1280]) {
    await page.setViewportSize({ width, height: 900 });
    await gotoAndStabilize(page, "/this-route-should-not-exist/");

    await expect(
      page.getByRole("heading", { level: 1, name: "Page not found" })
    ).toBeVisible();
    await expect(
      page.locator("main").getByText("404", { exact: true })
    ).toBeVisible();
    const recovery = page.getByRole("navigation", { name: "Page recovery" });
    await expectLinksFitViewport(recovery.getByRole("link"), width);
    await expect(
      recovery.getByRole("link", { name: "Home", exact: true })
    ).toHaveAttribute("href", "/");
    const writingLink = recovery.getByRole("link", {
      name: "Writing",
      exact: true,
    });
    await expect(writingLink).toHaveAttribute("href", "/blog/");
    await expect(page.locator('meta[name="robots"]')).toHaveCount(1);
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute(
      "content",
      /noindex/
    );
    await expect(page.locator('link[rel="canonical"]')).toHaveCount(0);
    await expect(
      page.getByRole("button", { name: "Open Desktop" })
    ).toHaveCount(0);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth
      )
    ).toBe(true);

    await writingLink.click();
    await expect(page).toHaveURL(/\/blog\/$/);
    await expect(
      page.getByRole("heading", { level: 1, name: "Writing" })
    ).toBeVisible();
  }
});

for (const width of [320, 1280]) {
  test(`topic rows and article return links remain usable at ${width}px`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 900 });
    await gotoAndStabilize(page, "/blog/tags/ai/");

    const allWriting = page.getByRole("link", {
      name: "All writing",
      exact: true,
    });
    await expect(allWriting).toHaveCount(2);
    await expect(allWriting.first()).toHaveAttribute("href", "/blog/");
    await expectLinksFitViewport(allWriting, width);
    const topicPosts = page.locator("main article a[aria-label]");
    await expectLinksFitViewport(topicPosts, width);
    for (const post of await topicPosts.all()) {
      await expect(post).toHaveAttribute("href", /^\/blog\/[^/]+\/$/);
      await expect(post.locator("time")).toHaveAttribute(
        "datetime",
        /\d{4}-\d{2}-\d{2}/
      );
    }
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth
      )
    ).toBe(true);

    const firstPost = topicPosts.first();
    const postTitle = await firstPost.getAttribute("aria-label");
    if (!postTitle) {
      throw new Error("Expected the topic row to expose its post title.");
    }
    await firstPost.click({ position: { x: 8, y: 8 } });
    await waitForStablePage(page);
    await expect(
      page.getByRole("heading", { level: 1, name: postTitle, exact: true })
    ).toBeVisible();

    const back = page.getByRole("link", { name: "All writing", exact: true });
    await expectLinksFitViewport(back, width);
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth
      )
    ).toBe(true);
    await back.click();
    await expect(
      page.getByRole("heading", { level: 1, name: "Writing" })
    ).toBeVisible();
  });

  test(`RSS exposes a selectable feed address at ${width}px`, async ({
    page,
  }) => {
    await page.setViewportSize({ width, height: 900 });
    await gotoAndStabilize(page, "/feed.xml");

    await expect(
      page.getByRole("heading", { level: 1, name: "Alex Leung's Writing" })
    ).toBeVisible();
    const feedAddress = page.getByLabel("Feed address", { exact: true });
    await expect(feedAddress).toHaveValue("https://alexleung.ca/feed.xml");
    await expect(feedAddress).not.toBeEditable();
    const fieldBounds = await feedAddress.boundingBox();
    expect(fieldBounds?.height).toBeGreaterThanOrEqual(44);
    // WebKit ignores keyboard selection commands on readonly inputs.
    await feedAddress.click({ clickCount: 3 });
    await expect(feedAddress).toBeFocused();
    expect(
      await feedAddress.evaluate((element: HTMLInputElement) =>
        element.value.slice(
          element.selectionStart ?? 0,
          element.selectionEnd ?? 0
        )
      )
    ).toBe("https://alexleung.ca/feed.xml");

    const navigation = page.getByRole("navigation", {
      name: "Feed navigation",
    });
    await expectLinksFitViewport(navigation.getByRole("link"), width);
    await expect(
      navigation.getByRole("link", { name: "← Back to Writing", exact: true })
    ).toHaveAttribute("href", "https://alexleung.ca/blog/");
    const postLinks = page.locator("main h2 a");
    await expectLinksFitViewport(postLinks, width);
    for (const post of await postLinks.all()) {
      await expect(post).toHaveAttribute(
        "href",
        /^https:\/\/alexleung\.ca\/blog\/[^/]+\/$/
      );
    }
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth
      )
    ).toBe(true);
  });
}

test("static export metadata artifacts are served", async ({ request }) => {
  const [feedResponse, robotsResponse, sitemapResponse] = await Promise.all([
    request.get("/feed.xml"),
    request.get("/robots.txt"),
    request.get("/sitemap.xml"),
  ]);

  await expect(feedResponse).toBeOK();
  await expect(robotsResponse).toBeOK();
  await expect(sitemapResponse).toBeOK();

  const feedText = await feedResponse.text();
  const robotsText = await robotsResponse.text();
  const sitemapText = await sitemapResponse.text();

  expect(feedResponse.headers()["content-type"]).toContain("xml");
  expect(feedText).toContain("<rss");
  expect(feedText).toContain('href="/feed.xsl"');

  expect(robotsText).toContain("Sitemap: https://alexleung.ca/sitemap.xml");
  expect(sitemapText).toContain("<urlset");
  expect(sitemapText).toContain("https://alexleung.ca/now/");
});

test("each sitemap link serves its canonical, indexable page without redirects", async ({
  request,
}, testInfo) => {
  test.skip(
    testInfo.project.name !== "chromium-smoke",
    "The exported HTML is shared by all browsers."
  );
  const sitemap = await request.get("/sitemap.xml");
  await expect(sitemap).toBeOK();
  const urls = Array.from(
    (await sitemap.text()).matchAll(/<loc>([^<]+)<\/loc>/g),
    ([, url]) => url
  );
  expect(urls).toContain("https://alexleung.ca/");
  expect(new Set(urls).size).toBe(urls.length);
  for (const url of urls) {
    const { pathname } = new URL(url);
    expect(url).toBe("https://alexleung.ca" + pathname);
    const page = await request.get(pathname, { maxRedirects: 0 });
    expect(page.status(), url).toBe(200);
    const html = await page.text();
    expect(html, url).toContain(`<link rel="canonical" href="${url}"`);
    expect(html, url).not.toMatch(/<meta name="robots"[^>]*\bnoindex\b/);
  }
});

test("topic archives retain URLs and follow the indexing policy", async ({
  request,
}) => {
  const sitemapResponse = await request.get("/sitemap.xml");
  await expect(sitemapResponse).toBeOK();
  const sitemapText = await sitemapResponse.text();

  for (const tag of ["deep-learning", "book-notes", "ai"]) {
    const response = await request.get(`/blog/tags/${tag}/`);
    await expect(response).toBeOK();
    const html = await response.text();
    const url = `https://alexleung.ca/blog/tags/${tag}/`;

    expect(html).toContain(`<link rel="canonical" href="${url}"`);
    expect(/<meta name="robots"[^>]*\bnoindex\b/.test(html)).toBe(false);
    expect(sitemapText.includes(`<loc>${url}</loc>`)).toBe(true);
  }

  // Merged topics keep their old URLs as no-index bridges to the topic that absorbed them.
  for (const { tag, destination } of [
    { tag: "learning", destination: "/blog/tags/reflection/" },
    { tag: "architecture", destination: "/blog/tags/next-js/" },
  ]) {
    const response = await request.get(`/blog/tags/${tag}/`);
    await expect(response).toBeOK();
    const html = await response.text();

    expect(html).toContain(`url=${destination}`);
    expect(/<meta name="robots"[^>]*\bnoindex\b/.test(html)).toBe(true);
    expect(sitemapText.includes(`/blog/tags/${tag}/`)).toBe(false);
  }
});

test("relisted posts are indexable and appear in public discovery", async ({
  request,
}) => {
  const relistedSlugs = [
    "deep-learning-part-1-review",
    "everyone-is-a-builder",
    "medium-and-meaning",
    "structural-reasoning-about-deep-networks",
  ];

  for (const slug of relistedSlugs) {
    const response = await request.get(`/blog/${slug}/`);
    await expect(response).toBeOK();
    const html = await response.text();
    expect(html).toContain('id="post-title"');
    expect(html).not.toMatch(/<meta name="robots"[^>]*\bnoindex\b/);
    expect(html).toContain(
      `<link rel="canonical" href="https://alexleung.ca/blog/${slug}/"`
    );
  }

  for (const path of ["/blog/", "/feed.xml", "/sitemap.xml"]) {
    const response = await request.get(path);
    await expect(response).toBeOK();
    const text = await response.text();
    for (const slug of relistedSlugs) {
      expect(text, `${path} should include ${slug}`).toContain(
        `/blog/${slug}/`
      );
    }
  }

  for (const { path, slugs } of [
    {
      path: "/blog/tags/ai/",
      slugs: ["everyone-is-a-builder", "medium-and-meaning"],
    },
    {
      path: "/blog/tags/deep-learning/",
      slugs: [
        "deep-learning-part-1-review",
        "structural-reasoning-about-deep-networks",
      ],
    },
    {
      path: "/blog/tags/book-notes/",
      slugs: [
        "deep-learning-part-1-review",
        "structural-reasoning-about-deep-networks",
      ],
    },
  ]) {
    const response = await request.get(path);
    await expect(response).toBeOK();
    const text = await response.text();
    for (const slug of slugs) {
      expect(text, `${path} should include ${slug}`).toContain(
        `/blog/${slug}/`
      );
    }
  }
});
