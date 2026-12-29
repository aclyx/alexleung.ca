import { desktopTest, expect, test } from "../../fixtures/stableRendering";

const path = "/experimental/aclyx-fm/";

desktopTest(
  "Applications opens a silent radio that keeps playing behind other windows",
  async ({ page, isMobile }) => {
    await page.clock.setFixedTime(new Date(10000));
    await page.goto("/#tools");
    const icon = page.locator('.front .filelink[data-file="aclyx-fm"]');
    await expect(icon).toHaveAttribute("href", path);
    if (isMobile) await icon.tap();
    else await icon.dblclick();
    const win = page.locator('.window[data-id="aclyx-fm"]');
    const radio = win.frameLocator("iframe");
    const player = radio.locator("audio").first();
    await expect(radio.getByText("Rain on the Roof")).toBeVisible();
    await expect(player).toHaveJSProperty("paused", true);
    await expect(player).not.toHaveAttribute("src");
    await radio.getByRole("button", { name: "Play", exact: true }).click();
    await expect(player).toHaveJSProperty("paused", false);
    await expect
      .poll(() => player.evaluate((a: HTMLAudioElement) => a.currentTime))
      .toBeGreaterThan(0);
    if (!isMobile) {
      await win.getByRole("button", { name: "Collapse window" }).click();
      await expect(player).toHaveJSProperty("paused", false);
      await win.getByRole("button", { name: "Expand window" }).click();
    } else {
      const portrait = page.viewportSize()!;
      await page.setViewportSize({ width: 667, height: 375 });
      await expect(
        radio.getByRole("slider", { name: "Volume" })
      ).toBeInViewport({ ratio: 1 });
      await page.setViewportSize(portrait);
    }
    await win.getByRole("link", { name: "Applications", exact: true }).click();
    await expect(page.locator(".front")).toHaveAttribute("data-id", "apps");
    await expect(player).toHaveJSProperty("paused", false);
    if (isMobile) await icon.tap();
    else await icon.dblclick();
    await expect(radio.getByRole("button", { name: "Pause" })).toBeVisible();
    await win.getByRole("button", { name: "Close aclyx FM" }).click();
    await expect(win).toHaveCount(0);
    await expect(page.locator(".front")).toHaveAttribute("data-id", "apps");
  }
);

test("Simple View links to aclyx FM and all four presets", async ({ page }) => {
  await page.clock.setFixedTime(new Date(10000));
  await page.goto("/");
  await page.locator("main summary").click();
  await page.getByRole("link", { name: "aclyx FM" }).click();
  await expect(page).toHaveURL(path);
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  const tuner = page.getByRole("slider", { name: "Tune frequency" });
  await expect(button("Play")).toBeVisible();
  await button("Nature 94.5 FM").click();
  await expect(page.getByText("By the Water")).toBeVisible();
  await button("Station notes").click();
  await expect(page.getByRole("article")).toContainText("camped by a lake");
  await page.keyboard.press("Escape");
  await expect(button("Station notes")).toBeFocused();
  await tuner.press("ArrowRight");
  await expect(button("Beats 99.7 FM")).toHaveAttribute("aria-pressed", "true");
  await button("Play").click();
  const audio = page.locator("audio").first();
  await expect(audio).toHaveAttribute("src", "/assets/aclyx-fm/clockwork.mp3");
  await button("Mute").click();
  await expect(audio).toHaveJSProperty("muted", true);
  await button("Unmute").click();
  await expect(audio).toHaveJSProperty("muted", false);
  await button("Next station").click();
  await expect(button("Arcade 105.3 FM")).toHaveAttribute(
    "aria-pressed",
    "true"
  );
  await button("Station notes").click();
  const first = await audio.getAttribute("src");
  await page.getByRole("button", { name: /Switch to/ }).click();
  await expect(audio).not.toHaveAttribute("src", first!);
  await button("Done").click();
  await button("Pause").click();
  await expect(audio).toHaveJSProperty("paused", true);
  await button("Next station").click();
  await expect(tuner).toHaveValue("891");
  await expect(button("Play")).toBeVisible();
});

test("Arcade rotates through four tracks and wraps", async ({ page }) => {
  // Join Relay Logic partway through, as a visitor tuning in would.
  await page.clock.setFixedTime(new Date(100000));
  await page.goto(path);
  await page.getByRole("button", { name: "Arcade 105.3 FM" }).click();
  await page.getByRole("button", { name: "Play", exact: true }).click();
  const audio = page.locator("audio").first();
  await expect(page.getByText("Relay Logic", { exact: true })).toBeVisible();
  for (const next of [
    "Extra Life",
    "Save Point",
    "Night Service",
    "Relay Logic",
  ]) {
    await expect
      .poll(() => audio.evaluate((a: HTMLAudioElement) => a.readyState))
      .toBeGreaterThanOrEqual(2);
    await audio.evaluate((a: HTMLAudioElement) => {
      a.currentTime = a.duration - 0.2;
    });
    await expect(page.getByText(next, { exact: true })).toBeVisible();
    await expect(audio).toHaveJSProperty("paused", false);
  }
});

test("standby follows the station without loading sound and notes can skip a track", async ({
  page,
}) => {
  await page.clock.install({ time: new Date(20000) });
  await page.goto(path);
  const audio = page.locator("audio").first();
  await expect(page.getByText("Rain on the Roof")).toBeVisible();
  await page.clock.fastForward(100000);
  await expect(page.getByText("Passing Storm")).toBeVisible();
  await expect(audio).not.toHaveAttribute("src");
  await page.getByRole("button", { name: "Station notes" }).click();
  await page.getByRole("button", { name: "Play Window Seat" }).click();
  await expect(audio).toHaveAttribute("src", "/assets/aclyx-fm/window.mp3");
  await expect(audio).toHaveJSProperty("paused", false);
  await page
    .getByRole("button", { name: "Switch to Rain on the Roof" })
    .click();
  await expect(audio).toHaveAttribute("src", "/assets/aclyx-fm/rooftops.mp3");
});
