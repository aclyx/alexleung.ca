import { expect, desktopTest as test } from "../../fixtures/stableRendering";

const post = "/blog/exploring-the-omega-speedmaster/";
const preview = /data:image\/webp;base64,/;

for (const reader of [true, false]) {
  test(`${reader ? "Reader" : "Standard view"} paints previews before article media arrives`, async ({
    page,
  }) => {
    const media = Promise.withResolvers<void>();
    await page.route(
      /\/(winding|assembly|moonwatch-winding)[^/]*\.(webp|mp4)$/,
      async (route) => {
        await media.promise;
        await route.continue();
      }
    );

    const body = page.locator(
      reader ? ".window.front .bodytext" : "main .prose"
    );
    const clip = body.locator("[data-clip]").first();
    const video = clip.locator("video");
    const image = body.locator('img[src*="/assembly-"]');
    try {
      await page.goto(reader ? post : post + "?view=page", {
        waitUntil: "domcontentloaded",
      });
      await expect(clip.locator("button")).toBeAttached();
      await video.scrollIntoViewIfNeeded();
      await expect(video).toHaveJSProperty("readyState", 0);
      await expect(video).toHaveCSS("background-image", preview);
      expect(
        await clip.evaluate(
          (el) => getComputedStyle(el, "::before").backgroundImage
        )
      ).toMatch(preview);
      await image.scrollIntoViewIfNeeded();
      await expect(image).toHaveJSProperty("naturalWidth", 0);
      await expect(image).toHaveCSS("background-image", preview);
      for (const [name, element] of Object.entries({ image, video })) {
        const box = await element.boundingBox();
        expect(box!.width / box!.height, name).toBeCloseTo(16 / 9);
      }
    } finally {
      media.resolve();
    }

    await image.evaluate((img: HTMLImageElement) => img.decode());
    await expect(image).toHaveCSS("background-image", "none");
  });
}

for (const javaScriptEnabled of [false, true]) {
  test.describe(
    javaScriptEnabled ? "Blocked app bundle" : "JavaScript disabled",
    () => {
      test.use({ javaScriptEnabled });

      test("transparent diagrams have no preview behind the artwork", async ({
        page,
      }) => {
        if (javaScriptEnabled) {
          await page.route("**/_next/static/**/*.js*", (route) =>
            route.abort()
          );
        }
        await page.goto(
          "/blog/chips-challenge-engine-in-the-browser/?view=page"
        );
        const diagram = page.locator('main img[src*="/engine-content"]');
        await diagram.scrollIntoViewIfNeeded();
        await expect
          .poll(() =>
            diagram.evaluate((img: HTMLImageElement) => img.naturalWidth)
          )
          .toBeGreaterThan(0);
        await expect(diagram).toHaveCSS("background-image", "none");
        await expect(diagram).toHaveCSS("background-color", "rgba(0, 0, 0, 0)");
      });
    }
  );
}
