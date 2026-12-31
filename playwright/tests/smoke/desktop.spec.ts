import { expect, desktopTest as test } from "../../fixtures/stableRendering";

const essay = "/blog/ac-load-flow-newton-raphson/";
const tool = "/experimental/load-flow/";

test("landscape phones keep the launcher and one window across rotation", async ({
  page,
  isMobile,
}) => {
  test.skip(!isMobile, "Only short touch screens use the landscape launcher.");
  const landscape = { width: 844, height: 390 };
  await page.setViewportSize(landscape);
  await page.goto("/");
  await expect(page.locator(".welcome")).toBeInViewport();
  await expect(page.locator(".window")).toHaveCount(0);
  const icons = page.locator(".deskitem");
  await expect(icons).toHaveCount(9);
  for (const icon of await icons.all()) {
    await expect(icon).toBeInViewport({ ratio: 1 });
    await icon.tap({ trial: true });
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.locator('.deskitem[data-file="writing"]').tap();
  await page.locator(`.filelink[href="${essay}"]`).tap();
  await expect(page.locator(".front .bodytext")).toBeVisible();
  await page.setViewportSize(landscape);
  await expect(page.locator(".window:visible")).toHaveCount(1);
  // WebKit can report a fractional CSS pixel after rotation.
  await expect
    .poll(async () => (await page.locator(".front").boundingBox())?.width)
    .toBeCloseTo(landscape.width, 0);
  await expect(page.locator(".front .grip")).toBeHidden();
  const menu = page.getByRole("button", { name: "Window", exact: true });
  await menu.tap();
  await page.getByRole("menuitem", { name: "Use Floating Windows" }).tap();
  await expect(page.locator(".front .grip")).toBeVisible();
  await menu.tap();
  await page.getByRole("menuitem", { name: "Use One Window at a Time" }).tap();
  await expect(page.locator(".window:visible")).toHaveCount(1);
  await expect(page.locator(".front .bodytext")).toBeVisible();
});

test("keyboard focus skips the covered launcher and returns on close", async ({
  page,
  browserName,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  const writing = page.locator('.deskitem[data-file="writing"]');
  await writing.press("Enter");
  const title = page.locator(".front .titlebar");
  await expect(title).toBeFocused();
  await page.locator(`.filelink[href="${essay}"]`).press("Enter");
  await expect(page.locator(".front .bodytext")).toBeVisible();
  await page
    .getByRole("button", { name: "Switch", exact: true })
    .press(browserName === "webkit" ? "Alt+Tab" : "Tab");
  await expect(title).toBeFocused();
  await page
    .locator('.deskitem[data-file="contact"]')
    .evaluate((icon) => icon.focus());
  await expect(title).toBeFocused();
  await page.keyboard.press("Alt+w");
  await expect(
    page.locator('.front[data-id="writing"] .titlebar')
  ).toBeFocused();
  await page.keyboard.press("Alt+w");
  await expect(writing).toBeFocused();
});

test("scroll and resize controls respond beyond the painted squares", async ({
  page,
  isMobile,
}) => {
  test.skip(isMobile, "The touch layout uses native scrolling.");
  await page.goto(essay);
  const panel = page.locator(".front");
  await expect(panel.locator(".bodytext")).toBeVisible();
  const grip = panel.locator(".grip");
  const up = panel.getByRole("button", { name: "Scroll up" });
  const down = panel.getByRole("button", { name: "Scroll down" });
  for (const control of [up, down, grip]) {
    const box = (await control.boundingBox())!;
    expect(box.width).toBeGreaterThanOrEqual(24);
    expect(box.height).toBeGreaterThanOrEqual(24);
  }
  const scroll = panel.locator(".scroll");
  await down.click({ position: { x: 2, y: 2 } });
  await expect(scroll).toHaveJSProperty("scrollTop", 72);
  await up.click({ position: { x: 2, y: 22 } });
  await expect(scroll).toHaveJSProperty("scrollTop", 0);
  const before = (await panel.boundingBox())!;
  const handle = (await grip.boundingBox())!;
  await page.mouse.move(handle.x + 2, handle.y + 12);
  await page.mouse.down();
  await page.mouse.move(
    before.x + before.width - 50,
    before.y + before.height - 50
  );
  await page.mouse.up();
  await expect
    .poll(async () => (await panel.boundingBox())!.width)
    .toBeLessThan(before.width);

  // Short footers leave just enough space for the two adjacent targets.
  await page.goto("/contact/");
  await expect(grip).toBeVisible();
  const arrow = (await down.boundingBox())!;
  const corner = (await grip.boundingBox())!;
  expect(corner.height).toBeGreaterThanOrEqual(24);
  expect(corner.y).toBeGreaterThanOrEqual(arrow.y + arrow.height);
});

test("direct desktop visits retain the exported heading and structured data", async ({
  page,
}) => {
  for (const path of [
    "/",
    "/blog/",
    "/blog/tags/ai/",
    essay,
    tool,
    "/experimental/moonwatch/",
    "/experimental/moonwatch/notes/",
  ]) {
    await page.goto(path);
    await expect(page.locator("#desk")).toBeVisible();
    await expect(page.locator("h1")).toHaveCount(1);
    const { exported, rendered } = await page.evaluate(async () => {
      const html = await (await fetch(location.pathname)).text();
      const original = new DOMParser().parseFromString(html, "text/html");
      const read = (doc: Document) => ({
        title: doc.title,
        canonical: doc
          .querySelector('link[rel="canonical"]')
          ?.getAttribute("href"),
        schemas: Array.from(
          doc.querySelectorAll('script[type="application/ld+json"]'),
          (script) => JSON.parse(script.textContent!)
        ),
      });
      return { exported: read(original), rendered: read(document) };
    });
    expect(rendered).toEqual(exported);
  }
});

test("Switch links directly to applications and clears the previous page schema", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.locator("#desk")).toBeVisible();
  const pageData = page.locator('main script[type="application/ld+json"]');
  expect(await pageData.textContent()).toContain('"ProfilePage"');
  await expect(
    page.locator('#menus a[href="/experimental/last-local/"]')
  ).toHaveCount(1);
  await page.getByRole("button", { name: "Switch", exact: true }).click();
  await page.getByRole("menuitem", { name: "Load flow analysis" }).click();
  await expect(page).toHaveURL(tool);
  await expect(pageData).toHaveCount(0);
  await page.goBack();
  expect(await pageData.textContent()).toContain('"ProfilePage"');
});

test("a direct post reuses the exported article without fetching JSON", async ({
  page,
}) => {
  let requests = 0;
  await page.route("**" + essay + "document.json", (route) => {
    requests++;
    return route.abort();
  });
  await page.goto(essay + "#section-1");
  await expect(
    page.locator('.front .bodytext [id$="-section-1"]')
  ).toBeInViewport();
  await expect(page.locator(".front .paper picture img").first()).toBeVisible();
  const hero =
    "https://alexleung.ca/assets/blog/ac-load-flow-newton-raphson/cover-hero.webp";
  await expect(page.locator('meta[property="og:image"]')).toHaveAttribute(
    "content",
    hero
  );
  await expect(page.locator('meta[name="twitter:image"]')).toHaveAttribute(
    "content",
    hero
  );
  expect(requests).toBe(0);
});

test("Writing shares a pending request, loads the cover in parallel and reuses the post", async ({
  page,
  isMobile,
}) => {
  const response = Promise.withResolvers<void>();
  let requests = 0;
  await page.route("**" + essay + "document.json", async (route) => {
    requests++;
    await response.promise;
    await route.continue();
  });
  await page.goto("/blog/");
  const file = page.locator('.filelink[href="' + essay + '"]');
  const open = () => (isMobile ? file.click() : file.dblclick());
  try {
    if (isMobile) await file.focus();
    else await file.hover();
    await expect.poll(() => requests).toBe(1);
    await open();
    await expect(page.locator(".front .paper [role=status]")).toBeVisible();
    await expect
      .poll(() =>
        page
          .locator(".front .paper picture img")
          .first()
          .evaluate((img: HTMLImageElement) => img.naturalWidth)
      )
      .toBeGreaterThan(0);
  } finally {
    response.resolve();
  }
  await expect(page.locator(".front .bodytext")).toBeVisible();
  await page.locator(".front .closebox").click();
  await expect(page).toHaveURL(/\/blog\/$/);
  await open();
  await expect(page.locator(".front .bodytext")).toBeVisible();
  expect(requests).toBe(1);
});

test("Writing starts the responsive cover early and shows a stable preview while it loads", async ({
  page,
  isMobile,
}) => {
  await page.goto("/blog/");
  const file = page.locator('.filelink[href="' + essay + '"]');
  await file.waitFor();
  const response = Promise.withResolvers<void>();
  const requests: string[] = [];
  await page.route(
    "**/ac-load-flow-newton-raphson/cover-*.webp",
    async (route) => {
      requests.push(route.request().url());
      await response.promise;
      await route.continue();
    }
  );
  const image = page.locator(".front .paper picture img").first();
  let before;
  try {
    if (isMobile) await file.focus();
    else await file.hover();
    await expect.poll(() => requests.length).toBe(1);
    if (isMobile) await file.click();
    else await file.dblclick();
    await expect(page.locator(".front .bodytext")).toBeVisible();
    await expect(image).toHaveJSProperty("naturalWidth", 0);
    await expect(image).toHaveCSS(
      "background-image",
      /data:image\/webp;base64,/
    );
    // boundingBox includes the Reader's opening scale. Keep the cover
    // request blocked until the frame reaches its final size.
    await expect(page.locator(".window.front")).toHaveCSS("transform", "none");
    before = await image.boundingBox();
  } finally {
    response.resolve();
  }
  const src = await image.evaluate(async (img: HTMLImageElement) => {
    await img.decode();
    return img.currentSrc;
  });
  expect(requests).toEqual([src]);
  await expect(image).toHaveCSS("background-image", "none");
  expect(await image.boundingBox()).toEqual(before);
});

for (const { profile, prefs, property, value } of [
  {
    profile: "first visit",
    prefs: null,
    property: "background-color",
    value: "rgb(137, 159, 196)",
  },
  {
    profile: "legacy pattern",
    prefs: { pattern: 4 },
    property: "background-image",
    value: /radial-gradient/,
  },
  {
    profile: "saved theme",
    prefs: { theme: "platinum", pattern: 4 },
    property: "background-color",
    value: "rgb(117, 165, 158)",
  },
]) {
  test(`desktop wallpaper matches before and after startup (${profile})`, async ({
    page,
  }) => {
    if (prefs)
      await page.addInitScript(
        (saved) =>
          localStorage.setItem("alex.mac.1.prefs", JSON.stringify(saved)),
        prefs
      );
    const scripts = Promise.withResolvers<void>();
    await page.route("**/_next/static/**/*.js*", async (route) => {
      await scripts.promise;
      await route.continue();
    });
    try {
      await page.goto("/", { waitUntil: "commit" });
      await expect(page.locator("body > main")).toBeAttached();
      await expect(page.locator("body > header")).toBeHidden();
      await expect(page.locator("body > main")).toBeHidden();
      await expect(page.locator("body")).toHaveCSS(property, value);
    } finally {
      scripts.resolve();
    }
    await expect(page.locator("#desk")).toHaveCSS(property, value);
  });
}

test("Control Panels previews the welcome screen without changing startup", async ({
  page,
}) => {
  await page.clock.install({ time: new Date("2026-01-01T12:00:00Z") });
  await page.clock.pauseAt(new Date("2026-01-01T12:01:00Z"));
  await page.goto("/");
  const welcome = page.getByRole("button", {
    name: "Welcome to Alex’s Desktop",
  });
  await expect(page.locator("#desk")).toBeVisible();
  await expect(welcome).toBeHidden();
  await page.getByRole("button", { name: "System", exact: true }).click();
  await page.getByRole("menuitem", { name: "Control Panels" }).click();
  const startup = page.getByLabel("Welcome screen on startup");
  const preview = page.getByRole("button", { name: "Preview welcome screen" });
  await preview.press("Enter");
  await expect(welcome).toBeFocused();
  await expect(welcome).toHaveCSS("background-color", "rgb(137, 159, 196)");
  await expect(welcome.locator(":scope > span")).toHaveCSS(
    "background-color",
    "rgb(255, 255, 255)"
  );
  await expect(welcome.locator(".bootmeter")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(preview).toBeFocused();
  await expect(startup).not.toBeChecked();
});

test("the welcome screen plays on a fresh visit and skips a restored workspace", async ({
  page,
}) => {
  await page.goto("/");
  await page.getByRole("button", { name: "System", exact: true }).click();
  await page.getByRole("menuitem", { name: "Control Panels" }).click();
  const startup = page.getByLabel("Welcome screen on startup");
  const welcome = page.locator("#veil");
  await startup.check();
  await page.reload();
  await expect(startup).toBeChecked();
  await expect(welcome).toBeHidden();
  await page.goto("/blog/", { waitUntil: "domcontentloaded" });
  await expect(welcome).toBeVisible();
  await expect(welcome).toBeHidden();
});

test("the welcome screen respects reduced motion and dismisses on first click", async ({
  page,
}) => {
  await page.clock.install({ time: new Date("2026-01-01T12:00:00Z") });
  await page.clock.pauseAt(new Date("2026-01-01T12:01:00Z"));
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.addInitScript(() => {
    localStorage.setItem(
      "alex.mac.1.prefs",
      JSON.stringify({ theme: "platinum", boot: true })
    );
  });
  await page.goto("/");
  const welcome = page.locator("#veil");
  await expect(welcome).toHaveCSS("background-color", "rgb(117, 165, 158)");
  await expect(welcome.locator(".bootmeter")).toBeHidden();
  await welcome.click({ position: { x: 20, y: 20 } });
  await expect(welcome).toBeHidden();
  await expect(page.getByRole("menu")).toBeHidden();
});

test("Control Panels switches appearances and remembers the choice", async ({
  page,
  isMobile,
}) => {
  await page.goto("/");
  const desktop = page.locator(".classic");
  const desk = page.locator("#desk");
  const radio = (name: string) => page.getByRole("radio", { name });
  await page.getByRole("button", { name: "System", exact: true }).click();
  await page.getByRole("menuitem", { name: "Control Panels" }).click();
  await expect(radio("System 7 blue")).toBeChecked();
  if (isMobile) await radio("System 6").check();
  else await radio("System 7 blue").press("ArrowRight");
  await expect(radio("System 6")).toBeChecked();
  await expect(desk).toHaveCSS("background-image", /rgb\(188, 188, 188\)/);
  await radio("Classic").check();
  await expect(desk).toHaveCSS("background-image", /rgb\(242, 242, 242\)/);
  await expect(page.getByLabel("Color accents")).not.toBeChecked();
  await radio("Mac OS 8 Platinum").check();
  await expect(desk).toHaveCSS("background-color", "rgb(117, 165, 158)");
  await page.reload();
  await expect(desktop).toHaveAttribute("data-theme", "platinum");
  await expect(radio("Mac OS 8 Platinum")).toBeChecked();
  await radio("System 7 blue").check();
  await expect(desk).toHaveCSS("background-color", "rgb(137, 159, 196)");
});

for (const theme of ["system7", "platinum"]) {
  test(`${theme} darkens selected icons and matches Stickies to its paper`, async ({
    page,
    isMobile,
  }) => {
    await page.addInitScript(
      (theme) =>
        localStorage.setItem("alex.mac.1.prefs", JSON.stringify({ theme })),
      theme
    );
    await page.goto("/#tools");
    const note = page.locator('.front .filelink[data-file="notes"]');
    const paper = "rgb(255, 242, 171)";
    await expect(note.locator(".note path").first()).toHaveCSS("fill", paper);
    const darkened = /^brightness\(0\.\d+\)/;
    if (!isMobile) {
      const bookmarks = page.locator('.deskitem[data-file="saved"]');
      await bookmarks.click();
      await expect(bookmarks.locator(".glyph")).toHaveCSS("filter", darkened);
      await note.click();
      await expect(note.locator(".glyph")).toHaveCSS("filter", darkened);
      for (const name of ["list view", "columns view"]) {
        await page.getByRole("button", { name, exact: true }).click();
        await expect(note.locator(".glyph")).toHaveCSS("filter", darkened);
      }
      await note.dblclick();
    } else await note.click();
    await expect(page.getByLabel("Sticky note")).toHaveCSS(
      "background-color",
      paper
    );
    const switcher = page.getByRole("button", { name: "Switch", exact: true });
    await switcher.click();
    await expect(switcher.locator(".note")).toHaveCSS("filter", darkened);
  });
}

test("saved Classic patterns and preferences survive a theme change", async ({
  page,
}) => {
  const legacy = {
    pattern: 4,
    color: true,
    sound: false,
    snap: false,
    sleep: true,
    boot: false,
    floating: false,
  };
  await page.addInitScript((prefs) => {
    if (!localStorage.getItem("alex.mac.1.prefs"))
      localStorage.setItem("alex.mac.1.prefs", JSON.stringify(prefs));
  }, legacy);
  await page.goto("/?desktop=1");
  const desktop = page.locator(".classic");
  const desk = page.locator("#desk");
  await expect(desktop).toHaveAttribute("data-theme", "classic");
  await expect(desk).toHaveCSS("background-image", /radial-gradient/);
  await page.getByRole("button", { name: "System", exact: true }).click();
  await page.getByRole("menuitem", { name: "Control Panels" }).click();
  await expect(page.getByRole("radio", { name: "Classic" })).toBeChecked();
  await page.getByRole("radio", { name: "System 7 blue" }).check();
  await expect(desktop).not.toHaveClass(/\bcolor\b/);
  await page.reload();
  await expect(desktop).toHaveAttribute("data-theme", "system7");
  await page.getByRole("radio", { name: "Classic" }).check();
  await expect(page.getByLabel("Color accents")).toBeChecked();
  await expect(page.getByRole("button", { name: "Dots" })).toHaveAttribute(
    "aria-pressed",
    "true"
  );
  await expect(desk).toHaveCSS("background-image", /radial-gradient/);
  await expect(desktop).toHaveClass(/\bcolor\b/);
  expect(
    await page.evaluate(() =>
      JSON.parse(localStorage.getItem("alex.mac.1.prefs")!)
    )
  ).toEqual({ ...legacy, theme: "classic" });
});

test("a failed desktop download leaves the article readable", async ({
  page,
}) => {
  await page.clock.install();
  await page.route("**/_next/static/**/*.js*", (route) => route.abort());
  await page.goto(essay);
  const article = page.locator("main article .prose");
  await expect(article).toBeAttached();
  await expect(article).toBeHidden();
  await page.clock.fastForward(5000);
  await expect(article).toBeVisible();
  await expect(page.locator("body > header")).toBeVisible();
});

test("the desktop opens real links and restores the article and tool on history navigation", async ({
  page,
  isMobile,
}) => {
  await page.goto("/");
  await expect(page.locator("#desk")).toBeVisible();
  if (isMobile) await page.locator('.deskitem[data-file="writing"]').click();
  const file = page.locator('.filelink[href="' + essay + '"]');
  await expect(file).toBeVisible();
  if (isMobile) await file.click();
  else {
    await file.click();
    await expect(page.locator(".app-preview h2")).toContainText(
      "Solving AC Load Flow"
    );
    await page.locator(".app-preview .primary").click();
  }
  await expect(page).toHaveURL(new RegExp(essay + "$"));
  const reader = page.locator(".app-document .scroll");
  const link = reader.locator('a[href="' + tool + '"]').first();
  await expect(link).toBeVisible();
  await link.scrollIntoViewIfNeeded();
  const position = await reader.evaluate((el) => el.scrollTop);
  await link.click();
  await expect(page).toHaveURL(new RegExp(tool + "$"));
  const slider = page
    .frameLocator('iframe[title="Load flow analysis"]')
    .getByRole("slider");
  await expect(slider).toHaveValue("100");
  const frame = page.frameLocator('iframe[title="Load flow analysis"]');
  await expect(frame.getByRole("banner")).toHaveCount(0);
  await expect(
    frame.getByRole("link", { name: "Tools and games" })
  ).toBeHidden();
  await expect(
    frame.getByRole("link", { name: "Read the article" })
  ).toBeHidden();
  await slider.press("ArrowRight");
  await expect(slider).toHaveValue("105");
  await page.goBack();
  await expect(page.locator(".app-document.front")).toBeVisible();
  await expect(page).toHaveURL(new RegExp(essay + "$"));
  await expect
    .poll(() => reader.evaluate((el) => el.scrollTop))
    .toBeCloseTo(position, 0);
  await page.goForward();
  await expect(slider).toHaveValue("105");
  await page.reload();
  await expect(page.locator(".app-load-flow.front")).toBeVisible();
  await expect(page.locator(".app-document")).toHaveCount(1);
  await page.locator(".front .closebox").click();
  await expect(page.locator(".app-document.front")).toBeVisible();
  await expect(page).toHaveURL(new RegExp(essay + "$"));
});
for (const action of ["close", "switch"]) {
  test(`Back skips duplicate article entries after using ${action}`, async ({
    page,
    isMobile,
  }) => {
    await page.goto("/blog/");
    const file = page.locator('.filelink[href="' + essay + '"]');
    if (isMobile) await file.click();
    else await file.dblclick();
    await page
      .locator('.bodytext a[href="' + tool + '"]')
      .first()
      .click();
    await expect(page.locator(".app-load-flow.front iframe")).toBeVisible();
    if (action === "close") await page.locator(".front .closebox").click();
    else {
      await page.getByRole("button", { name: "Switch", exact: true }).click();
      await page
        .getByRole("menuitem", { name: /Solving AC Load Flow/ })
        .click();
    }
    await expect(page).toHaveURL(new RegExp(essay + "$"));
    await page.goBack();
    await expect(page).toHaveURL(/\/blog\/$/);
    await expect(page.locator(".front")).toHaveAttribute("data-id", "writing");
  });
}

test("closing the last window leaves a clear desktop through history and reload", async ({
  page,
  isMobile,
}) => {
  await page.goto("/");
  await expect(page.locator("#desk")).toBeVisible();
  const title = await page.title();
  if (!isMobile) {
    await page.getByRole("button", { name: "File", exact: true }).click();
    await page.getByRole("menuitem", { name: "Close All" }).click();
  }
  const now = page.locator('.deskitem[data-file="now"]');
  if (isMobile) await now.click();
  else await now.dblclick();
  await expect(page).toHaveURL("/now/");
  await page.locator(".app-now.front .closebox").click();
  await expect(page).toHaveURL("/");
  await expect(page).toHaveTitle(title);
  await expect(page.locator("#desk .window")).toHaveCount(0);

  await page.goForward();
  await expect(page.locator(".app-now.front")).toBeVisible();
  await page.keyboard.press("Alt+w");
  await expect(page).toHaveURL("/");
  await page.reload();
  await expect(page.locator("#desk")).toBeVisible();
  await expect(page.locator("#desk .window")).toHaveCount(0);
  if (!isMobile) {
    await page.getByRole("button", { name: "Window", exact: true }).click();
    await page.getByRole("menuitem", { name: "Restore Layout" }).click();
    await expect(page.locator(".app-about")).toBeVisible();
  }
});

test("closing About after Show Desktop keeps hidden windows hidden and Calculator open", async ({
  page,
  isMobile,
}) => {
  await page.goto("/");
  if (isMobile) {
    await page.getByRole("button", { name: "Switch", exact: true }).click();
    await expect(
      page.getByRole("menuitem", { name: "Show Desktop" })
    ).toBeDisabled();
    await page.keyboard.press("Escape");
    await page.locator('.deskitem[data-file="writing"]').tap();
  }
  await page.getByRole("button", { name: "Switch", exact: true }).click();
  await page.getByRole("menuitem", { name: "Show Desktop" }).click();
  const system = page.getByRole("button", { name: "System", exact: true });
  await system.click();
  await page.getByRole("menuitem", { name: "Calculator" }).click();
  await system.click();
  await page.getByRole("menuitem", { name: /About Alex/ }).click();
  await expect(page).toHaveURL("/#about");
  await page.locator(".app-about.front .closebox").click();
  await expect(page).toHaveURL("/");
  await expect(page.locator(".app-calc.front")).toBeVisible();
  await expect(page.locator("#desk .window:not(.shelved)")).toHaveCount(1);
});

test("closing an accessory preserves the home address and shared article link", async ({
  page,
}) => {
  async function useCalculator() {
    await page.getByRole("button", { name: "System", exact: true }).click();
    await page.getByRole("menuitem", { name: "Calculator" }).click();
    await page.locator(".app-calc.front .closebox").click();
  }
  await page.goto("/");
  await useCalculator();
  await expect(page).toHaveURL("/");

  const shared = essay + "?with=load-flow#section-1";
  await page.goto(shared);
  await expect(page.locator(".front .bodytext")).toBeVisible();
  await useCalculator();
  await expect(page).toHaveURL(shared);
  await expect(page.locator(".app-load-flow iframe")).toHaveCount(1);
});

test("switching windows restores the complete article address after reload", async ({
  page,
}) => {
  const shared = essay + "?with=load-flow#section-1";
  await page.goto(shared);
  await expect(page.locator(".front .bodytext")).toBeVisible();
  await page.reload();
  await page
    .locator('.bodytext a[href="' + tool + '"]')
    .first()
    .click();
  await expect(page).toHaveURL(tool);
  await page.getByRole("button", { name: "Switch", exact: true }).click();
  await page.getByRole("menuitem", { name: /Solving AC Load Flow/ }).click();
  await expect(page).toHaveURL(shared);
  await page
    .locator('.bodytext a[href="' + tool + '"]')
    .first()
    .click();
  await page.locator(".app-load-flow.front .closebox").click();
  await expect(page).toHaveURL(shared);
  await expect(page.locator(".app-load-flow")).toHaveCount(0);
});

test("application input postpones the screen saver until three idle minutes", async ({
  page,
}) => {
  await page.clock.install();
  await page.addInitScript(() => {
    localStorage.setItem("alex.mac.1.prefs", JSON.stringify({ sleep: true }));
  });
  await page.goto(tool);
  const slider = page.frameLocator(".app-load-flow iframe").getByRole("slider");
  const saver = page.locator("#veil");
  await expect(slider).toHaveValue("100");
  await page.clock.fastForward(120_000);
  await slider.press("ArrowRight");
  await expect(slider).toHaveValue("105");
  await page.clock.fastForward(120_000);
  await expect(saver).toBeHidden();
  await slider.dispatchEvent("pointermove");
  await page.clock.fastForward(120_000);
  await expect(saver).toBeHidden();
  await page.clock.fastForward(61_000);
  await expect(saver).toBeVisible();
});

test("ordinary iframes keep working article links without a desktop parent", async ({
  page,
}) => {
  await page.route("**/embed-test/", (route) =>
    route.fulfill({
      contentType: "text/html",
      body: `<iframe src="${essay}"></iframe>`,
    })
  );
  await page.goto("/embed-test/");
  const frame = page.frameLocator("iframe");
  await frame
    .locator('main article a[href="' + tool + '"]')
    .first()
    .click();
  await expect(frame.getByRole("slider")).toBeVisible();
  await expect(frame.locator("body > header")).toBeVisible();
  await expect(page).toHaveURL("/embed-test/");
});

test("Restore Layout keeps live apps and Undo restores their positions", async ({
  page,
}) => {
  await page.goto(essay);
  await page
    .locator('.bodytext a[href="' + tool + '"]')
    .first()
    .click();
  const frame = page.locator(".app-load-flow");
  const slider = frame.frameLocator("iframe").getByRole("slider");
  await slider.press("ArrowRight");
  await expect(slider).toHaveValue("105");
  await frame.locator(".titlebar").press("ArrowLeft");
  const rect = await frame.boundingBox();
  await page.getByRole("button", { name: "Window", exact: true }).click();
  await page.getByRole("menuitem", { name: "Restore Layout" }).click();
  await expect(page).toHaveURL("/");
  await expect(frame).toHaveClass(/shelved/);
  await page.getByRole("button", { name: "Undo", exact: true }).click();
  await expect(page).toHaveURL(new RegExp(tool + "$"));
  await expect(frame).toHaveClass(/front/);
  expect(await frame.boundingBox()).toEqual(rect);
  await expect(slider).toHaveValue("105");
});

test("Simple View remembers an explicit choice and returns to the current document", async ({
  page,
}) => {
  await page.goto("/blog/a-desktop-for-my-website/#section-2");
  await page.getByRole("button", { name: "System", exact: true }).click();
  await page.getByRole("menuitem", { name: "Use simple view" }).click();
  await expect(page.locator("#section-2")).toBeInViewport();
  await page.goto("/blog/a-desktop-for-my-website/?source=bookmark#section-2");
  await page.getByRole("button", { name: "Open Desktop" }).click();
  await expect(
    page.locator('.front .bodytext [id$="-section-2"]')
  ).toBeInViewport();
  await expect(page).toHaveURL(/source=bookmark#section-2$/);
  await page.goto("/blog/");
  await expect(page.locator("#desk")).toBeVisible();
});

test("switching to the desktop preserves code backgrounds and a monospace fallback", async ({
  page,
}) => {
  await page.goto("/blog/boring-blog-architecture/?view=page");
  const background = await page
    .locator("main article .prose pre")
    .first()
    .evaluate((block) => getComputedStyle(block).backgroundColor);
  await page.getByRole("button", { name: "Open Desktop" }).click();
  await expect(page.locator(".bodytext pre").first()).toHaveCSS(
    "background-color",
    background
  );
  await expect(page.locator(".bodytext p code").first()).toHaveCSS(
    "font-family",
    /\bmonospace$/
  );
});

test("Patch Bay rules open in a window and preserve the reading position", async ({
  page,
}) => {
  const post = "/blog/chips-challenge-engine-in-the-browser/";
  const source = "/assets/patch-bay/windows-rules.html#rules";
  await page.goto(post + "#windows-rules");
  const frame = page.frameLocator(".front iframe");
  await expect(frame.locator("summary").first()).toBeInViewport();
  await expect(frame.locator(".loop")).not.toBeInViewport();
  await page.locator(".front .closebox").click();
  await expect(page).toHaveURL(post);
  const reader = page.locator(".app-document .scroll");
  const rules = reader.getByRole("link", {
    name: "Explore the individual Windows rules",
  });
  await expect(rules).toBeVisible();
  await expect(reader.locator('a img[src*="/tick"]')).toHaveCount(0);
  await rules.scrollIntoViewIfNeeded();
  const position = await reader.evaluate((el) => el.scrollTop);
  await rules.click();
  await expect(page).toHaveURL(post + "#windows-rules");
  await frame.locator("summary").first().click();
  await expect(frame.locator("details[open] a").first()).toHaveAttribute(
    "target",
    "_blank"
  );
  await page.goBack();
  await expect(page).toHaveURL(post);
  await expect
    .poll(() => reader.evaluate((el) => el.scrollTop))
    .toBeCloseTo(position, 0);
  await page.goForward();
  await expect(frame.locator("details[open]")).toBeVisible();
  await page.reload();
  await expect(page.locator(".front iframe")).toHaveAttribute("src", source);
  await page.locator(".front .closebox").click();
  await expect(page).toHaveURL(post);
  await expect(page.locator(".front .bodytext")).toBeVisible();
  await page.goto(post + "?view=page");
  await expect(
    page.locator('main article a[href="' + source + '"]')
  ).toHaveAttribute("target", "_blank");
});

test("reading references and RSS leave the desktop open", async ({
  page,
  context,
}) => {
  const post = "/blog/boring-blog-architecture/";
  await context.route("https://nextjs.org/**", (route) =>
    route.fulfill({ contentType: "text/html", body: "Reference" })
  );
  await page.goto(post);
  const citation = page
    .locator('.bodytext a[href^="https://nextjs.org/"]')
    .first();
  await expect(citation).toHaveAttribute("rel", /noopener/);
  const popup = page.waitForEvent("popup");
  await citation.click();
  const reference = await popup;
  await expect(reference).toHaveURL(/^https:\/\/nextjs\.org\//);
  await reference.close();
  await expect(page).toHaveURL(post);
  await page.goto("/contact/");
  await expect(page.locator('.front a[href="/feed.xml"]')).toHaveAttribute(
    "target",
    "_blank"
  );
});

for (const [path, label] of [
  ["ray-tracing", "Rendering model"],
  ["seam-carving", "Inspect the seams"],
]) {
  test(`external references stay outside the ${path} window`, async ({
    page,
  }) => {
    await page.goto(`/experimental/${path}/`);
    const frame = page.frameLocator(".front iframe");
    await frame.locator("summary").filter({ hasText: label }).click();
    const citation = frame.locator('details a[href^="https:"]').first();
    await expect(citation).toHaveAttribute("target", "_blank");
    await expect(citation).toHaveAttribute("rel", /noopener/);
  });
}

test("View response scrolls inside the PID window", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/experimental/pid-controller/");
  const frame = page.frameLocator(".front iframe");
  const jump = frame.locator('a[href="#pid-response"]');
  const chart = frame.locator("#pid-response");
  await expect(jump).toBeVisible();
  await expect(frame.locator("body > header")).toBeHidden();
  await jump.evaluate((link) =>
    link.scrollIntoView({ behavior: "instant", block: "center" })
  );
  await expect(chart).not.toBeInViewport();
  await jump.click();
  await expect(chart).toBeInViewport();
  await expect(page).toHaveURL("/experimental/pid-controller/");
});

test("Copy Link stays centered as the reading percentage changes", async ({
  page,
}) => {
  await page.goto(essay);
  const reader = page.locator(".app-document .scroll");
  await expect(reader.locator(".bodytext")).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  const footer = page.locator(".app-document .foot");
  const copy = footer.getByRole("button", { name: "Copy Link" });
  const initial = await copy.boundingBox();
  await expect(footer.locator("span")).toHaveText("0%");
  for (const fraction of [0.25, 1]) {
    await reader.evaluate((el, value) => {
      el.scrollTop = (el.scrollHeight - el.clientHeight) * value;
    }, fraction);
    await expect(footer.locator("span")).toHaveText(
      fraction === 1 ? "100%" : /^\d\d%$/
    );
    expect(await copy.boundingBox()).toEqual(initial);
  }
});

test("direct articles start at the title, with optional resume and explicit section links", async ({
  page,
  isMobile,
}) => {
  await page.goto(essay);
  const reader = page.locator(".app-document .scroll");
  const ready = reader.locator(".bodytext");
  await expect(ready).toBeVisible();
  if (!isMobile) {
    const gaps = await page.locator(".app-document").evaluate((el) => {
      const rect = el.getBoundingClientRect();
      const desk = el.parentElement!.getBoundingClientRect();
      return [rect.top - desk.top, desk.bottom - rect.bottom];
    });
    expect(Math.abs(gaps[0] - gaps[1])).toBeLessThanOrEqual(1);
  }
  await reader.evaluate((el) => {
    el.scrollTop = 520;
  });
  await page.goto("/now/");
  await page.goto(essay);
  await expect(ready).toBeVisible();
  expect(await reader.evaluate((el) => el.scrollTop)).toBe(0);
  const copy = page.getByRole("button", { name: "Copy Link", exact: true });
  const beforeResume = await copy.boundingBox();
  await page.getByRole("button", { name: "Resume reading" }).click();
  await expect
    .poll(() => reader.evaluate((el) => el.scrollTop))
    .toBeCloseTo(520, 0);
  expect(await copy.boundingBox()).toEqual(beforeResume);
  await page.goto("/now/");
  await page.goto(essay + "#section-1");
  await expect(ready).toBeVisible();
  await expect(reader.locator('[id$="-section-1"]')).toBeInViewport();
  await expect(
    page.getByRole("button", { name: "Resume reading" })
  ).toHaveCount(0);
});

test("About Alex fits the current role and links without scrolling", async ({
  page,
  isMobile,
}) => {
  if (!isMobile) await page.setViewportSize({ width: 1000, height: 800 });
  await page.goto("/#about");
  const about = page.locator(".app-about");
  await expect(about.locator(".aboutinside p")).toHaveText([
    "I work on ChatGPT at OpenAI.",
  ]);
  await expect(about.locator(".inline a")).toHaveText([
    "Writing",
    "Now",
    "Contact",
  ]);
  await page.evaluate(() => document.fonts.ready);
  await expect(about.locator(".etching img")).toBeVisible();
  const overflow = () =>
    about
      .locator(".scroll")
      .evaluate((el) => el.scrollHeight - el.clientHeight);
  await expect.poll(overflow).toBe(0);
  await expect(about.locator(".thumb")).toBeHidden();
  if (isMobile) {
    await page.setViewportSize({ width: 640, height: 280 });
    await expect(about.locator(".inline")).toBeInViewport();
    await expect.poll(overflow).toBe(0);
  }
});

test("desktop windows move and resize, and the cats open an article with motion disabled", async ({
  page,
  isMobile,
}) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.locator("#desk")).toBeVisible();
  if (isMobile) await page.locator(".welcome a").click();
  else {
    const frame = page.locator('[data-id="writing"]');
    const old = await frame.boundingBox();
    await frame.locator(".titlebar").press("ArrowRight");
    await frame.locator(".grip").press("ArrowLeft");
    const next = await frame.boundingBox();
    expect(next?.x).toBe((old?.x ?? 0) + 8);
    expect(next?.width).toBe((old?.width ?? 0) - 8);
    await frame.locator(".shadebox").click();
    await expect(frame.locator(".well")).toBeHidden();
    await frame.locator(".shadebox").click();
    await frame.locator(".zoombox").click();
    await expect(frame).toHaveClass(/zoomed/);
    await frame.locator(".zoombox").click();
  }
  await expect(page.locator(".etching .cat-ink")).toBeHidden();
  await page.locator(".etching").click();
  await expect(page.locator(".front .bodytext")).toBeVisible();
  await expect(page).toHaveURL(/\/blog\/[a-z0-9-]+\/$/);
  await page.locator(".front .save").click();
  await page.reload();
  await expect(page.locator(".front .save")).toHaveText("Bookmarked");
});
test("companion links, secondary windows and subscriptions survive direct entry", async ({
  page,
  isMobile,
}) => {
  await page.goto(essay + "?with=load-flow");
  await expect(page.locator(".front .bodytext")).toBeVisible();
  await expect(page.locator(".app-load-flow iframe")).toHaveCount(1);
  await page.getByRole("button", { name: "Switch", exact: true }).click();
  await page.getByRole("menuitem", { name: "Applications" }).click();
  await expect(page.locator('.front [data-file="last-local"]')).toBeVisible();
  await expect(page.locator('.front [data-file="patch-bay"]')).toBeVisible();
  const app = page.locator('.front [data-file="notes"]');
  if (isMobile) await app.click();
  else await app.dblclick();
  await page.getByRole("textbox", { name: "Sticky note" }).fill("Saved note");
  await page.reload();
  await expect(page.getByRole("textbox", { name: "Sticky note" })).toHaveValue(
    "Saved note"
  );
  await page.goto("/contact/#follow-it-subscribe-title");
  await expect(page.locator(".app-contact #follow-it-email")).toBeVisible();
});
test("static documents are readable without JavaScript", async ({
  browser,
  baseURL,
}) => {
  const page = await browser.newPage({ javaScriptEnabled: false, baseURL });
  await page.goto(essay);
  await expect(page.locator("main article .prose")).toBeVisible();
  await expect(
    page.locator('main article a[href="' + tool + '"]').first()
  ).toBeVisible();
  await page.close();
});

test("two readers retain independent positions even when storage is blocked", async ({
  page,
  isMobile,
}) => {
  await page.addInitScript(() => {
    for (const key of ["localStorage", "sessionStorage"])
      Object.defineProperty(window, key, {
        get() {
          throw new Error("Storage disabled");
        },
      });
  });
  await page.goto(essay);
  const first = page.locator(".app-document.front .scroll");
  await expect(first.locator(".bodytext")).toBeVisible();
  await first.evaluate((el) => {
    el.scrollTop = 520;
  });
  await page.getByRole("button", { name: "File", exact: true }).click();
  await page
    .getByRole("menuitem", { name: "Open Writing", exact: true })
    .click();
  const second = page.locator(
    '.front .filelink[href="/blog/two-nights-in-desolation-wilderness/"]'
  );
  if (isMobile) await second.click();
  else await second.dblclick();
  await expect(page.locator(".app-document")).toHaveCount(2);
  await expect(first.locator(".bodytext")).toBeVisible();
  await expect(page.locator('[id$="follow-it-email"]')).toHaveCount(2);
  await first.evaluate(
    (el) =>
      new Promise<void>((resolve) => {
        el.addEventListener("scroll", () => resolve(), { once: true });
        el.scrollTop = 220;
      })
  );
  await expect
    .poll(() => first.evaluate((el) => el.scrollTop))
    .toBeCloseTo(220, 0);
  await page.goBack();
  await page.goBack();
  await expect(page).toHaveURL(new RegExp(essay + "$"));
  await expect
    .poll(() => first.evaluate((el) => el.scrollTop))
    .toBeCloseTo(520, 0);
  await page.goForward();
  await expect(page.locator(".front")).toHaveAttribute("data-id", "writing");
  await page.goForward();
  await expect(page.locator(".front")).toHaveAttribute(
    "data-id",
    "two-nights-in-desolation-wilderness"
  );
  await expect
    .poll(() => first.evaluate((el) => el.scrollTop))
    .toBeCloseTo(220, 0);
});
test("Photos includes both portraits with permanent links", async ({
  page,
}) => {
  await page.goto("/#photos");
  await page
    .getByLabel("Photo collection")
    .selectOption({ label: "Portraits" });
  const portraits = page.locator(".contactsheet a");
  await expect(portraits).toHaveCount(2);
  await portraits.first().click();
  const image = page.locator(".front .photograph img");
  await expect(page).toHaveURL("/#photo-art-studio");
  await page.reload();
  await expect(image).toHaveAttribute("src", "/assets/alex_vibing.webp");
  await expect(image).toHaveAttribute("alt", /art studio/);
  await page.getByRole("button", { name: "Next photo" }).click();
  await expect(page).toHaveURL("/#photo-mountain-portrait");
  await page.reload();
  await expect(image).toHaveAttribute("src", "/assets/alex_mountain.webp");
  await expect(image).toHaveAttribute("alt", /mountain lake/);
});

test("the Photos viewer wraps within the selected album", async ({ page }) => {
  await page.goto("/#photos");
  await page
    .getByLabel("Photo collection")
    .selectOption({ label: "Southern Utah" });
  const links = page.locator(".contactsheet a");
  const first = await links.first().getAttribute("href");
  const last = await links.last().getAttribute("href");
  expect(first).not.toBe(last);
  await links.first().click();
  await page.getByRole("button", { name: "Previous photo" }).click();
  await expect(page).toHaveURL(last!);
  await page.getByRole("button", { name: "Next photo" }).click();
  await expect(page).toHaveURL(first!);
});

test("a photo and its post have independent bookmarks that survive reload and Trash", async ({
  page,
  isMobile,
}) => {
  const post = "/blog/two-nights-in-desolation-wilderness/";
  await page.goto(post);
  const save = page.locator(".front .save");
  await save.click();
  const photo = page.locator('.bodytext a[href*="#photo-"]').first();
  const href = await photo.getAttribute("href");
  await photo.click();
  await expect(save).toHaveAttribute("aria-pressed", "false");
  await save.click();
  await expect(save).toHaveAttribute("aria-pressed", "true");
  await page.getByRole("button", { name: "Next photo" }).click();
  await expect(save).toHaveAttribute("aria-pressed", "false");
  await page.reload();

  const openBookmarks = async () => {
    await page.getByRole("button", { name: "File", exact: true }).click();
    await page.getByRole("menuitem", { name: "Open Bookmarks" }).click();
  };
  await openBookmarks();
  const files = page.locator(".front .filelink");
  await expect(files.locator(".kind")).toHaveText(["photo", "post"]);
  await expect(files.first()).toHaveAttribute("href", href!);
  await expect(files.last()).toHaveAttribute("href", post);
  if (isMobile) await files.first().click();
  else await files.first().dblclick();
  await expect(page).toHaveURL(href!);
  await expect(save).toHaveText("Bookmarked");
  await save.click();
  await openBookmarks();
  await expect(files.locator(".kind")).toHaveText(["post"]);
  await page.locator('.front .headrow [data-file="trash"]').click();
  await expect(files).toHaveAttribute("href", href!);
  if (!isMobile) await files.click();
  await page.getByRole("button", { name: "Restore", exact: true }).click();
  await expect(files).toHaveCount(0);
  await openBookmarks();
  await expect(files.locator(".kind")).toHaveText(["photo", "post"]);
});

test("Applications finds games by kind and description without the post index", async ({
  page,
}) => {
  let requestedIndex = false;
  page.on("request", (request) => {
    if (request.url().endsWith("/desktop-search.json")) requestedIndex = true;
  });
  await page.goto("/#tools");
  const search = page.getByRole("searchbox", { name: "Search Applications" });
  const files = page.locator(".front .filelink");
  await search.fill("game");
  // An exact kind takes priority over the radio's mention of game music.
  await expect(files.first()).toHaveText("Last Local");
  await search.fill("games");
  await expect(files).toHaveText(["Last Local", "Patch Bay"]);
  await search.fill("game puzzle");
  await expect(files).toHaveText("Patch Bay");

  await page.getByRole("button", { name: "Preview", exact: true }).click();
  await expect(page.locator(".front .snippet")).toContainText("Collect chips");
  await expect(page.locator(".front .foot")).toHaveText("Applications");
  await page.locator(".front .closebox").click();
  await page.getByRole("button", { name: "Info", exact: true }).click();
  await expect(
    page.locator(".infoinside").getByRole("link", { name: "Applications" })
  ).toHaveAttribute("href", "/#tools");
  expect(requestedIndex).toBe(false);
});

test("Writing searches link labels, code, and image descriptions without hidden URLs", async ({
  page,
}) => {
  await page.goto("/blog/");
  const search = page.getByRole("searchbox", { name: "Search Writing" });
  const result = (slug: string) =>
    page.locator('.front .filelink[href="/blog/' + slug + '/"]');
  for (const [term, slug] of [
    ["instrumental convergence", "humanitys-cosmic-endowment"],
    ["cover-hero.webp", "making-responsive-images-just-work"],
    ["hoodoo wall", "trip-to-southern-utah"],
  ]) {
    await search.fill(term);
    await expect(result(slug)).toBeVisible();
  }
  // This note links to textbook chapters under /contents/.
  await search.fill("Chapter 5");
  const note = result("deep-learning-part-1-review");
  await expect(note).toBeVisible();
  await search.fill("tents");
  await expect(note).toHaveCount(0);
});

test("File bookmarks the filtered selection and skips local accessories", async ({
  page,
}) => {
  await page.goto("/#tools");
  const file = page.getByRole("button", { name: "File", exact: true });
  const search = page.getByRole("searchbox", { name: "Search Applications" });
  const save = page.getByRole("menuitem", { name: "Save Bookmark" });
  await search.fill("Load flow");
  await file.click();
  await save.click();
  await search.fill("Stickies");
  await file.click();
  await expect(save).toHaveCount(0);
  await page.getByRole("menuitem", { name: "Open Bookmarks" }).click();
  await expect(page.locator(".front .filelink")).toHaveAttribute("href", tool);
});

test("File and the context menu act on the selected desktop icon", async ({
  page,
  isMobile,
}) => {
  test.skip(isMobile, "A tap opens the item directly.");
  await page.goto("/");
  const icon = page.locator('.deskitem[data-file="now"]');
  await icon.click();
  await expect(page.locator(".app-preview .primary")).toHaveAttribute(
    "href",
    "/now/"
  );
  await page.getByRole("button", { name: "File", exact: true }).click();
  await page.getByRole("menuitem", { name: "Save Bookmark" }).click();
  await icon.click({ button: "right" });
  await page.getByRole("menuitem", { name: "Remove Bookmark" }).click();
  await page.locator('.deskitem[data-file="trash"]').dblclick();
  await expect(page.locator(".front .filelink")).toHaveAttribute(
    "href",
    "/now/"
  );
});

test("linked photos advance to shareable addresses and reopen on reload", async ({
  page,
}) => {
  await page.goto("/blog/two-nights-in-desolation-wilderness/");
  const photo = page.locator('.bodytext a[href*="#photo-"]').first();
  await expect(photo).toBeVisible();
  await photo.click();
  await expect(page.locator(".front .photograph")).toBeVisible();
  const old = page.url();
  await page.getByRole("button", { name: "Next photo" }).click();
  await expect.poll(() => page.url()).not.toBe(old);
  const next = page.url();
  // WebKit can return focus to the desktop when the photo window changes.
  await page.locator("#main-content").focus();
  await page.keyboard.press("ArrowLeft");
  await expect(page).toHaveURL(old);
  await page.keyboard.press("ArrowRight");
  await expect(page).toHaveURL(next);
  const image = page.locator(".front .photograph img");
  const src = await image.getAttribute("src");
  await page.reload();
  await expect(image).toHaveAttribute("src", src!);
});
test("Applications starts the real games and keeps their windows on reload", async ({
  page,
  isMobile,
}) => {
  await page.route("**/CHIPS.DAT", (route) => route.abort());
  await page.goto("/#tools");
  for (const [id, heading] of [
    ["last-local", "Signal School"],
    ["patch-bay", "Bench test"],
  ]) {
    const icon = page.locator('.front [data-file="' + id + '"]');
    if (isMobile) await icon.click();
    else await icon.dblclick();
    const game = page
      .frameLocator(".front iframe")
      .getByRole("heading", { name: heading });
    await expect(game).toBeVisible({ timeout: 15000 });
    if (id === "last-local") {
      await page.reload();
      await expect(game).toBeVisible({ timeout: 15000 });
    }
    await page.locator(".front .closebox").click();
    await expect(page.locator(".front")).toHaveAttribute("data-id", "apps");
  }
});

test("Finder follows icon rows after resizing and uses Left and Right for list navigation", async ({
  page,
  isMobile,
}) => {
  test.skip(isMobile, "Touch opens an item immediately.");
  await page.goto("/#tools");
  const icons = page.locator(".front .filelink");
  const first = icons.first();
  await first.click();
  for (const shrink of [false, true]) {
    if (shrink) {
      const grip = page.locator(".front .grip");
      for (let i = 0; i < 6; i++) await grip.press("Shift+ArrowLeft");
      await first.click();
    }
    const columns = await icons.evaluateAll(
      (nodes) =>
        nodes.filter(
          (n) =>
            n.getBoundingClientRect().top ===
            nodes[0].getBoundingClientRect().top
        ).length
    );
    expect(columns).toBeGreaterThan(1);
    await page.keyboard.press("ArrowRight");
    await expect(icons.nth(1)).toBeFocused();
    await page.keyboard.press("ArrowDown");
    await expect(icons.nth(columns + 1)).toBeFocused();
    await page.keyboard.press("ArrowLeft");
    await expect(icons.nth(columns)).toBeFocused();
    await page.keyboard.press("ArrowUp");
    await expect(first).toBeFocused();
  }
  await page.goto("/blog/");
  const writing = page.locator(".front .filelink").first();
  await writing.click();
  await page.keyboard.press("ArrowDown");
  await expect(icons.nth(1)).toBeFocused();
  const href = await icons.nth(1).getAttribute("href");
  await page.keyboard.press("ArrowRight");
  await expect(page).toHaveURL(href!);
  await page.goBack();
  await expect(writing).toBeVisible();
  await writing.click();
  await page.keyboard.press("ArrowLeft");
  await expect(page.locator(".front")).toHaveAttribute("data-id", "disk");
});

test("Trash tracks removed bookmarks across reloads and empties without a prompt", async ({
  page,
  isMobile,
}) => {
  await page.goto(essay);
  const trash = page.locator('.deskitem[data-file="trash"]');
  const bookmark = page.locator(".app-document .save");
  await expect(trash.locator(".trash")).toHaveCount(1);
  await bookmark.click();
  await expect(trash).toHaveAccessibleDescription("0 items");
  await bookmark.click();
  await expect(trash.locator(".trash-full")).toHaveCount(1);
  await bookmark.click();
  await expect(trash.locator(".trash")).toHaveCount(1);
  await bookmark.click();
  await page.reload();
  await page.locator(".app-document .closebox").click();
  await expect(trash).toHaveAccessibleDescription("1 item");
  await expect(trash.locator(".trash-full")).toBeVisible();
  if (isMobile) await trash.tap();
  else await trash.dblclick();

  const empty = page.getByRole("button", { name: "Empty Trash" });
  await expect(page.locator(".switcher .trash-full")).toBeVisible();
  const dialogs: string[] = [];
  page.on("dialog", async (dialog) => {
    dialogs.push(dialog.type());
    await dialog.dismiss();
  });
  if (isMobile) {
    const box = (await empty.boundingBox())!;
    expect(box.height).toBeGreaterThanOrEqual(44);
    // Tap above the label where the old text-sized button missed presses.
    await empty.tap({ position: { x: box.width / 2, y: box.height / 2 - 14 } });
  } else await empty.click();
  expect(dialogs).toEqual([]);
  await expect(empty).toBeDisabled();
  await expect(page.locator(".switcher .trash")).toBeVisible();
  await expect(trash.locator(".trash")).toHaveCount(1);
  await page.reload();
  await expect(page.getByText("Trash is empty.")).toBeVisible();
});

test("restoring a bookmark keeps Trash full until Special empties the rest", async ({
  page,
  isMobile,
}) => {
  test.skip(isMobile, "The Special menu is only available on wide screens.");
  const restored = "ac-load-flow-newton-raphson";
  await page.addInitScript((slug) => {
    localStorage.setItem(
      "alex.mac.1.bookmarks",
      JSON.stringify({
        bookmarks: [],
        trash: [slug, "a-desktop-for-my-website"],
      })
    );
  }, restored);
  await page.goto("/");
  await page.locator('.deskitem[data-file="disk"]').dblclick();
  const folder = page.locator('.filelink[data-file="trash"]');
  await expect(folder.locator(".trash-full")).toBeVisible();
  await folder.dblclick();
  await page.locator('.front .filelink[href="' + essay + '"]').click();
  await page.getByRole("button", { name: "Restore", exact: true }).click();
  const trash = page.locator('.deskitem[data-file="trash"]');
  await expect(trash).toHaveAccessibleDescription("1 item");
  await expect(trash.locator(".trash-full")).toBeVisible();

  const special = page.getByRole("button", { name: "Special" });
  const empty = page.getByRole("menuitem", {
    name: "Empty Trash",
    exact: true,
  });
  await special.click();
  await empty.click();
  await expect(trash.locator(".trash")).toBeVisible();
  await expect(folder.locator(".trash")).toHaveCount(1);
  await special.click();
  await expect(empty).toBeDisabled();
  await expect(
    page.getByRole("menuitem", { name: "Clean Up Icons" })
  ).toBeDisabled();
  await page.keyboard.press("Escape");
  // Keyboard entry skips both unavailable commands.
  await special.press("ArrowDown");
  await expect(
    page.getByRole("menuitem", { name: "Welcome Screen" })
  ).toBeFocused();
  expect(
    await page.evaluate(() =>
      JSON.parse(localStorage.getItem("alex.mac.1.bookmarks")!)
    )
  ).toEqual({ bookmarks: [restored], trash: [] });
});

test("speaker toggles desktop sounds, confirms its state and remembers it", async ({
  page,
}) => {
  await page.goto("/");
  const speaker = page.getByRole("button", { name: "Desktop sounds" });
  await expect(speaker).toHaveAttribute("aria-pressed", "false");
  await speaker.click();
  await expect(speaker).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator("#toast")).toHaveText("Desktop sounds on");
  await page.reload();
  await expect(speaker).toHaveAttribute("aria-pressed", "true");
  await speaker.click();
  await expect(page.locator("#toast")).toHaveText("Desktop sounds off");
  await expect(speaker).toHaveAttribute("aria-pressed", "false");
});

test("the welcome chime requires both settings and expires if autoplay is blocked", async ({
  page,
}) => {
  await page.clock.install({ time: new Date("2026-01-01T12:00:00Z") });
  await page.clock.pauseAt(new Date("2026-01-01T12:01:00Z"));
  await page.addInitScript(() => {
    if (!localStorage.getItem("alex.mac.1.prefs"))
      localStorage.setItem("alex.mac.1.prefs", JSON.stringify({ boot: true }));
    // Control when the browser grants playback without using a real speaker.
    Object.defineProperty(window, "AudioContext", {
      value: class extends OfflineAudioContext {
        constructor() {
          super(1, 44100, 44100);
        }
        resume() {
          Object.assign(window, { audioRequested: true });
          return new Promise<void>((resolve) =>
            window.addEventListener("allowAudio", () => resolve(), {
              once: true,
            })
          );
        }
        createOscillator() {
          Object.assign(window, { audioPlayed: true });
          return super.createOscillator();
        }
      },
    });
  });
  const requested = () => page.evaluate(() => "audioRequested" in window);
  const played = () => page.evaluate(() => "audioPlayed" in window);
  const allow = () =>
    page.evaluate(() => window.dispatchEvent(new Event("allowAudio")));
  const welcome = page.locator("#veil");
  await page.goto("/");
  await expect(welcome).toBeFocused();
  expect(await requested()).toBe(false);

  await page.evaluate(() =>
    localStorage.setItem(
      "alex.mac.1.prefs",
      JSON.stringify({ boot: true, sound: true })
    )
  );
  await page.goto("/now/");
  await expect.poll(requested).toBe(true);
  await allow();
  expect(await played()).toBe(true);

  await page.goto("/blog/");
  await expect.poll(requested).toBe(true);
  await page.keyboard.press("Escape");
  await expect(welcome).toBeHidden();
  await allow();
  expect(await played()).toBe(false);
  await expect(page.locator(".speaker")).toHaveAttribute(
    "aria-pressed",
    "true"
  );
});

test("shares Moonwatch tabs and opens notes above the running watch", async ({
  page,
}) => {
  const path = "/experimental/moonwatch/";
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto(path);
  const watch = page.frameLocator(
    'iframe[title="Omega Speedmaster Professional"]'
  );
  const nav = watch.getByRole("navigation", { name: "Movement views" });
  const canvas = watch.locator("[data-state=ready] canvas");
  if (
    !(await page.evaluate(
      () => !!document.createElement("canvas").getContext("webgl2")
    ))
  ) {
    await expect(watch.getByText("Try again")).toBeVisible();
    return;
  }
  await expect(canvas).toBeVisible({ timeout: 45000 });
  await canvas.evaluate((el) => (el.dataset.original = "true"));
  // In the default caseback view the crown is on the left at nine o’clock.
  const position = await canvas.evaluate(
    ({ clientWidth: w, clientHeight: h }) => ({
      x: w / 2 - Math.min(w, h) * 0.405,
      y: h / 2,
    })
  );
  await canvas.click({ position });
  await expect(page).toHaveURL(path + "?detail=crown");
  await expect(nav.locator("[aria-pressed=true]")).toHaveText("Crown");
  await expect(
    watch.getByRole("group", { name: "Crown controls" })
  ).toBeVisible();
  await nav.getByText("Hands").click();
  await expect(page).toHaveURL(path + "?detail=hands&hand=second&from=escape");
  await page.goBack();
  await expect(page).toHaveURL(path + "?detail=crown");
  await expect(nav.locator("[aria-pressed=true]")).toHaveText("Crown");
  await page.goForward();
  await expect(nav.locator("[aria-pressed=true]")).toHaveText("Hands");
  await watch.getByRole("link", { name: "Model notes" }).click();
  await expect(page).toHaveURL(path + "notes/");
  const notes = page.frameLocator(
    'iframe[title="Speedmaster Professional model notes"]'
  );
  await expect(
    notes.getByRole("heading", { name: "Model notes" })
  ).toBeInViewport();
  await page.getByRole("link", { name: "Back to watch" }).click();
  await expect(page).toHaveURL(path + "?detail=hands&hand=second&from=escape");
  await expect(canvas).toHaveAttribute("data-original", "true");
  await expect(nav.locator("[aria-pressed=true]")).toHaveText("Hands");
  await nav.getByText("Escapement").click();
  await expect(
    watch.getByRole("region", { name: "Inspect a beat" })
  ).toBeVisible();
  await nav.getByText("Chronograph").click();
  await expect(watch.locator('[role="status"][data-clutch]')).toHaveText(
    "Clutch disengaged"
  );
  await expect(
    watch.getByRole("button", { name: "Start", exact: true })
  ).toBeEnabled();
});

test("File opens the direct article and its section in a separate tab", async ({
  page,
  context,
}) => {
  const path = essay + "#section-2";
  await page.goto(path);
  await page.getByRole("button", { name: "File", exact: true }).click();
  const opened = context.waitForEvent("page");
  await page.getByRole("menuitem", { name: "Open in New Tab" }).click();
  const tab = await opened;
  await expect(tab).toHaveURL(path);
  await expect(tab.locator('[id$="-section-2"]')).toBeInViewport();
  await expect(page).toHaveURL(path);
  await tab.close();
});

test("Writing preview follows search and empty commands are disabled", async ({
  page,
  isMobile,
}) => {
  test.skip(isMobile, "The wide desktop keeps Preview beside Writing.");
  await page.goto("/");
  const search = page.getByRole("searchbox", { name: "Search Writing" });
  await search.fill("utah");
  const preview = page.locator(".app-preview .snippet h2");
  await expect(preview).toHaveText("Trip to Southern Utah");
  await page.getByRole("button", { name: "Finder", exact: true }).click();
  await expect(
    page.getByRole("menuitem", { name: "All writing" })
  ).toHaveAttribute("aria-current", "true");
  await page.getByRole("menuitem", { name: "All writing" }).click();
  await expect(search).toHaveValue("utah");
  await search.fill("no-post-matches-this-query");
  await expect(preview).toHaveCount(0);
  await page.getByRole("button", { name: "View", exact: true }).click();
  await expect(
    page.getByRole("menuitem", { name: "Show Preview" })
  ).toBeDisabled();
  await page.keyboard.press("Escape");
  await page.getByRole("button", { name: "Clear search" }).click();
  await expect(search).toHaveValue("");
  await page.getByRole("button", { name: "Edit", exact: true }).click();
  await expect(
    page.getByRole("menuitem", { name: "Copy Selection" })
  ).toBeDisabled();
  await expect(
    page.getByRole("menuitem", { name: "Select All" })
  ).toBeDisabled();
});

test("a narrow touch window returns to the original bookmark folder", async ({
  page,
  isMobile,
}) => {
  test.skip(!isMobile, "Touch opens rows on a single tap.");
  await page.setViewportSize({ width: 314, height: 780 });
  await page.addInitScript(() =>
    localStorage.setItem(
      "alex.mac.1.bookmarks",
      JSON.stringify({
        bookmarks: ["a-desktop-for-my-website", "trip-to-southern-utah"],
        trash: [],
      })
    )
  );
  await page.goto("/blog/");
  await expect(page.locator(".front .views button")).toHaveCount(2);
  await page.getByRole("button", { name: "File", exact: true }).tap();
  await page.getByRole("menuitem", { name: "Open Bookmarks" }).tap();
  const row = page
    .locator(".front .bookmark-row")
    .filter({ hasText: "Trip to Southern Utah" });
  await row.locator(".filelink").tap();
  await page.locator(".app-document.front .closebox").tap();
  await row.getByRole("button", { name: "Remove" }).tap();
  await expect(page.locator(".front .filelink")).toHaveCount(1);
  await expect(page.locator(".front .filelink")).toHaveAttribute(
    "href",
    "/blog/a-desktop-for-my-website/"
  );
});
