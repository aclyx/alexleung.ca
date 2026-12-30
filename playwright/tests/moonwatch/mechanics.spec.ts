import type { Page } from "@playwright/test";

import { expect, test } from "../../fixtures/stableRendering";

const watchTabs = ["Explore", "Escapement", "Hands", "Crown", "Chronograph"];

// Keep the mobile viewport and touch input. Rendering the 3D scene at
// phone pixel density on software WebGL can block the next input in CI.
test.use({ deviceScaleFactor: 1 });

// Loading the movement can take up to 45 seconds before the first interaction.
// On software WebGL, a new camera or hand position may take several frames.
test.describe.configure({ timeout: 90_000 });
const expectFrame = expect.configure({ timeout: 15_000 });

async function openWatch(page: Page, query = "") {
  page.setDefaultTimeout(20000);
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));
  page.on("console", (message) => {
    if (message.type() === "error" && message.text().includes("Shader Error"))
      errors.push(message.text());
  });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/experimental/moonwatch/" + query);
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  await expect(
    page.getByRole("heading", { name: "Omega Speedmaster Professional" })
  ).toBeVisible();
  const webgl = await page.evaluate(
    () => !!document.createElement("canvas").getContext("webgl2")
  );
  if (!webgl) {
    await expect(button("Try again")).toBeVisible();
    return null;
  }
  await expect(page.locator('[data-state="ready"] canvas')).toBeVisible({
    timeout: 45000,
  });
  await expect(
    button(
      query.includes("detail=start")
        ? "Lift"
        : query.includes("detail=hearts")
          ? "Replay reset"
          : "Play movement"
    )
  ).toBeVisible();
  const views = page.getByRole("navigation", { name: "Movement views" });
  return {
    button,
    errors,
    views,
    activeView: views.locator('[aria-pressed="true"]'),
    camera: page.getByRole("combobox", { name: "Camera" }),
    inspector: page.getByRole("combobox", { name: "Inspect", exact: true }),
    toggle: (name: string) => page.getByRole("switch", { name, exact: true }),
    settings: page.getByText("Display settings", { exact: true }),
  };
}

test("inspects the Moonwatch layers, hands and escapement", async ({
  page,
}) => {
  test.setTimeout(240000);
  const viewer = await openWatch(page);
  if (!viewer) return;
  const {
    button,
    errors,
    views,
    activeView,
    camera,
    inspector,
    toggle,
    settings,
  } = viewer;
  const speed = page.getByRole("combobox", { name: "Playback speed" });
  await expect(button("Start")).toHaveCount(0);
  await speed.selectOption("60");
  await expect(speed).toHaveValue("60");
  await speed.selectOption("1");
  await camera.selectOption("Macro");
  await expectFrame(page.getByText("144%", { exact: true })).toBeVisible();
  for (const angle of ["Left side", "Crown side"]) {
    await camera.selectOption(angle);
    await expect(camera).toHaveValue(angle);
  }
  await settings.click();
  const housing = toggle("Case");
  await expect(housing).toBeChecked();
  await housing.click();
  await expect(toggle("Front crystal")).toBeChecked();
  await toggle("Front crystal").click();
  await expect(toggle("Rear crystal")).toBeChecked();
  await button("Dial").click();
  await expect(housing).not.toBeChecked();
  await expect(toggle("Front crystal")).not.toBeChecked();
  await toggle("Rear crystal").click();
  await button("Movement").click();
  await expect(toggle("Rear crystal")).not.toBeChecked();
  await toggle("Front crystal").click();
  await toggle("Rear crystal").click();
  await expect(housing).not.toBeChecked();
  await inspector.selectOption("caseBand");
  await expect(housing).toBeChecked();
  await housing.click();
  await expect(inspector).toHaveValue("");
  await expect(views.getByRole("button")).toHaveText(watchTabs);
  await views.getByRole("button", { name: "Hands", exact: true }).click();
  const picker = page.getByRole("group", { name: "Choose a hand" });
  await expect(activeView).toHaveText("Hands");
  await expect(picker.getByRole("button")).toHaveCount(6);
  await expect(button("Rate from escape wheel")).toHaveAttribute(
    "aria-pressed",
    "true"
  );
  for (const name of [
    "Minute hand",
    "Hour hand",
    "Small seconds",
    "Chronograph seconds",
    "Elapsed minutes",
    "Elapsed hours",
  ]) {
    await picker.getByRole("button", { name, exact: true }).click();
    await expect(
      page.getByRole("heading", { name, exact: true })
    ).toBeVisible();
  }
  await page.getByText("Compare all six hand drives").click();
  await button("Trace Minute hand").click();
  await expect(
    picker.getByRole("button", { name: "Minute hand", exact: true })
  ).toHaveAttribute("aria-pressed", "true");
  await expect(activeView).toHaveText("Hands");
  await button("Explore").click();
  for (const [value, title] of [
    ["chronograph", "Minute counter"],
    ["index", "One step per minute"],
    ["motion", "Two ways to count hours"],
    ["train", "From spring to seconds"],
    ["regulator", "Between impulses"],
    ["plate", "Pivot locations"],
    ["full", "Calibre 3861"],
  ]) {
    await inspector.selectOption(value === "full" ? "" : "section:" + value);
    await expect(
      page.getByRole("heading", { name: title, exact: true })
    ).toBeVisible();
  }
  await inspector.selectOption("intermediate");
  await expect(inspector).toHaveValue("intermediate");
  await expect(
    page.getByText("Photo estimate · 16 pinion leaves and 78 wheel teeth", {
      exact: false,
    })
  ).toBeVisible();
  await button("Look closer").click();
  await expect(page.locator('[data-state="ready"] canvas')).toBeInViewport();
  await expectFrame(page.getByText("410%", { exact: true })).toBeVisible();
  await inspector.selectOption("hourRecorder");
  await expect(inspector).toHaveValue("hourRecorder");
  await expect(
    page.getByRole("heading", { name: "Hour recorder", exact: true })
  ).toBeVisible();
  await button("Movement").click();
  await button("Exploded").click();
  await expect(page.getByLabel("Layer separation")).toHaveValue("100");
  const layers = page.getByLabel("Space around");
  await expect(layers.getByRole("option", { name: "Caseback" })).toHaveCount(0);
  await expect(
    layers.getByRole("option", { name: "Crown and pushers" })
  ).toHaveCount(1);
  await page.getByLabel("Layer separation").press("ArrowLeft");
  await expect(page.getByLabel("Layer separation")).toHaveValue("99");
  await page.getByLabel("Layer separation").press("End");
  await expect(page.getByLabel("Layer separation")).toHaveValue("300");
  await page.getByLabel("Space around").selectOption("Mainspring");
  await page.getByLabel("Extra gap").press("End");
  await expect(page.getByLabel("Extra gap")).toHaveValue("24");
  await page.getByLabel("Space around").selectOption("Balance assembly");
  await expect(
    page.getByText("Toward the dial · Escapement bridge")
  ).toBeVisible();
  await expect(
    page.getByText("Toward the caseback · Center wheel")
  ).toBeVisible();
  await button("Toward the caseback · Center wheel").click();
  await expect(page.getByLabel("Space around")).toHaveValue("Center wheel");
  await button("Toward the caseback · Train bridge").click();
  await expect(page.getByLabel("Space around")).toHaveValue("Train bridge");
  await expect(button("Toward the dial · Center wheel")).toBeVisible();
  await button("Toward the caseback · Intermediate wheel bridge").click();
  await button("Toward the caseback · Balance cock").click();
  await expect(page.getByLabel("Space around")).toHaveValue("Balance cock");
  await page.getByLabel("Space around").selectOption("Center wheel");
  await button("Toward the dial · Balance assembly").click();
  await expect(page.getByLabel("Space around")).toHaveValue("Balance assembly");
  await expect(page).toHaveURL(/detail=layers&layer=balance$/);
  await page.getByLabel("Space around").selectOption("");
  await expect(page.getByLabel("Extra gap")).toHaveCount(0);
  await button("Movement").click();
  await inspector.selectOption("balance");
  await expect(
    page.getByRole("heading", { name: "Balance wheel" })
  ).toBeVisible();
  await button("Look closer").click();
  await expectFrame(page.getByText("365%", { exact: true })).toBeVisible();
  await button("Crown").click();
  await button("Mainspring").click();
  await expectFrame(page.getByText("225%", { exact: true })).toBeVisible();
  const reserve = page.getByLabel("Power reserve", { exact: true });
  await expect(activeView).toHaveText("Crown");
  await expect(picker).toHaveCount(0);
  await expect(button("Trace hands")).toHaveCount(0);
  await expect(
    page.getByRole("heading", { name: "Inside the barrel" })
  ).toBeVisible();
  await expect(
    page.getByRole("img", { name: "Live mainspring" })
  ).toBeVisible();
  const before = await reserve.textContent();
  await button("Wind crown").click();
  await expect(reserve).not.toHaveText(before!);
  await button("Follow the gears").click();
  await expect(button("Gear train")).toHaveAttribute("aria-pressed", "true");
  await expect(activeView).toHaveText("Escapement");
  await expect(
    page.getByRole("heading", { name: "From barrel to escapement" })
  ).toBeVisible();
  await expect(inspector).toHaveCount(0);
  await expect(button("Start")).toHaveCount(0);
  await expect(picker).toHaveCount(0);
  await expect(
    page.getByRole("group", { name: "Follow the drive" })
  ).toHaveCount(0);
  await expect(page.getByText("Compare all six hand drives")).toHaveCount(0);
  await button("Impulse").click();
  await expect(activeView).toHaveText("Escapement");
  await expect(
    page.getByRole("region", { name: "Inspect a beat" })
  ).toBeVisible();
  await views.getByRole("button", { name: "Chronograph" }).click();
  await expect(activeView).toHaveText("Chronograph");
  expect(errors).toEqual([]);
});

test("operates the Moonwatch chronograph and traces its reset", async ({
  page,
}) => {
  test.setTimeout(240000);
  const viewer = await openWatch(page, "?view=page&detail=chronograph");
  if (!viewer) return;
  const { button, errors, activeView, camera, inspector, toggle, settings } =
    viewer;
  const status = page.locator('[role="status"][data-clutch]');
  await expect(status).toHaveText("Clutch disengaged");
  await expect(button("Pushers")).toHaveAttribute("aria-pressed", "true");
  await expect(button("Lower pusher")).toBeEnabled();
  await expect(button("Reset")).toBeEnabled();
  await button("Follow upper pusher").click();
  await expect(
    page.getByRole("heading", { name: "Operating lever" })
  ).toBeVisible();
  await expect(button("Pawl")).toBeVisible();
  await button("Upper pusher").click();
  await expect(status).toHaveText("Clutch engaged");
  await expect(button("Reset")).toBeDisabled();
  await button("Upper pusher").click();
  await expect(status).toHaveText("Clutch disengaged");
  await expect(
    page.getByRole("heading", { name: "Operating lever" })
  ).toBeVisible();
  await button("Close component").click();
  await button("Lower pusher").click();
  await expect(button("Reset")).toBeEnabled();
  await expect(button("Lower pusher")).toBeEnabled();
  await expect(
    page.getByRole("heading", { name: "Hands at zero" })
  ).toBeVisible();
  await button("Lower pusher").click();
  await expect(
    page.getByText(/Press Reset again to move the bolt/)
  ).toBeVisible();
  await expect(page.getByLabel("Elapsed time")).toHaveText("00:00:00 + 0/6 s");
  // The elapsed hand is at zero, but the going train still runs. Pause
  // it while inspecting the stationary parts and the independent replay.
  await button("Pause movement").click();
  await button("Inspect switching cam").click();
  await expect(
    page.getByRole("heading", { name: "Switching cam" })
  ).toBeVisible();
  await button("Close component").click();
  await button("Inspect cam follower").click();
  await expect(
    page.getByRole("heading", { name: "Cam follower" })
  ).toBeVisible();
  await expect(button("Contact")).toBeVisible();
  await button("Close component").click();
  await button("Reset cams").click();
  await expect(
    page.getByRole("heading", { name: "Two heart cams" })
  ).toBeVisible();
  await button("Turn").click();
  await expect(
    page.getByRole("heading", { name: "Turn the hearts" })
  ).toBeVisible();
  await button("Zero").click();
  await expect(
    page.getByRole("heading", { name: "Seat the hammer" })
  ).toBeVisible();
  await page.getByRole("slider", { name: "Reset progress" }).press("End");
  await expect(
    page.getByRole("heading", { name: "Back at zero" })
  ).toBeVisible();
  await expect(button("Replay reset")).toBeVisible();
  await expect(page.getByText(/hammer stays on both hearts/)).toBeVisible();
  await button("Trace the hour recorder").click();
  await expect(activeView).toHaveText("Hands");
  await expect(button("Power from mainspring")).toHaveAttribute(
    "aria-pressed",
    "true"
  );
  await expect(button("Elapsed hours")).toHaveAttribute("aria-pressed", "true");
  await expect(
    page.getByRole("heading", { name: "Elapsed hours" })
  ).toBeVisible();
  const route = page
    .getByRole("group", { name: "Follow the drive" })
    .getByRole("button");
  await expect(route).toHaveCount(5);
  await route.nth(2).click();
  await expect(page.locator('[data-part="hourClutch"]')).toBeVisible();
  await button("Next drive step").click();
  await expect(route.nth(3)).toHaveAttribute("aria-pressed", "true");
  await button("Elapsed minutes").click();
  await expect(route).toHaveCount(12);
  await route.nth(8).click();
  await expect(page.locator('[data-part="finger"]')).toBeVisible();
  await button("Elapsed hours").click();
  await button("See the hour reset").click();
  await button("Trip").click();
  const contact = page.getByRole("region", { name: "Hour reset contact" });
  await expect(contact).toContainText("First contact");
  await expect(contact.getByRole("img")).toHaveAccessibleName(
    /Rod to slide clearance 0\.00/
  );
  await expect(
    page.getByRole("heading", { name: "Hours still held" })
  ).toBeVisible();
  await button("Seconds + minutes").click();
  await expect(
    page.getByRole("slider", { name: "Reset progress" })
  ).toHaveValue("610");
  await button("Elapsed hours").click();
  await button("Zero").click();
  await expect(
    page.getByRole("heading", { name: "Hour hand at zero" })
  ).toBeVisible();
  await expect(contact).toContainText("Heart seated");
  await page.getByRole("slider", { name: "Reset progress" }).press("End");
  await expect(page.getByText(/hour hammer withdraws/)).toBeVisible();
  await expect(contact).toContainText("Released");
  await expect(contact.getByRole("img")).toHaveAccessibleName(
    /Rod to slide clearance 0\.57/
  );
  await button("Chronograph").click();
  await expect(
    page.getByRole("group", { name: "Chronograph views" }).getByRole("button")
  ).toHaveText(["Pushers", "Clutch", "Brakes", "Reset cams"]);
  await button("Clutch").click();
  await button("Full movement").click();
  await expect(button("Full movement")).toHaveAttribute("aria-pressed", "true");
  await camera.selectOption("Macro");
  await expectFrame(page.getByText("144%", { exact: true })).toBeVisible();
  const tags = toggle("Show part labels");
  await expect(tags).toHaveAttribute("aria-checked", "false");
  await expect(page.locator('[data-part="runner"]')).toBeHidden();
  await tags.click();
  await expectFrame(page.locator('[data-part="runner"]')).toBeVisible();
  await tags.click();
  await settings.click();
  await toggle("Case").click();
  await toggle("Rear crystal").click();
  await expect(toggle("Rear crystal")).not.toBeChecked();
  await expect(toggle("Case")).not.toBeChecked();
  await toggle("Case").click();
  await toggle("Rear crystal").click();
  await button("Clutch").click();
  await button("Teeth").click();
  await expectFrame(page.getByText("1350%", { exact: true })).toBeVisible();
  await expect(
    page.getByText("Estimated travel", { exact: true })
  ).toBeVisible();
  await button("Start").click();
  await expect(status).toHaveText("Clutch engaged");
  await expect(button("Reset")).toBeDisabled();
  const readout = page.getByLabel("Elapsed time");
  await expect(readout).not.toHaveText("00:00:00 + 0/6 s");
  await button("Stop").click();
  await expect(status).toHaveText("Clutch disengaged");
  const elapsed = await readout.textContent();
  // The live lower pusher was exercised above. Check repeated resets with
  // the train paused so software WebGL can finish drawing the full dial.
  await button("Pause movement").click();
  await button("Show dial").click();
  await expect(button("Show movement")).toBeVisible();
  expect(await readout.textContent()).toBe(elapsed);
  await button("Reset").click();
  await expect(readout).toHaveText("00:00:00 + 0/6 s");
  await expect(button("Reset")).toBeEnabled();
  await button("Reset").click();
  await expect(button("Reset")).toBeEnabled();
  await expect(readout).toHaveText("00:00:00 + 0/6 s");
  await button("Explore").click();
  await button("Dial").click();
  await button("Separate dial").click();
  await expect(button("Join dial")).toHaveAttribute("aria-pressed", "true");
  await button("Join dial").click();
  await inspector.selectOption("section:keyless");
  await expect(button("Explore")).toHaveAttribute("aria-pressed", "true");
  await button("Exploded").click();
  await expect(page.getByLabel("Layer separation")).toHaveValue("100");
  await inspector.selectOption("section:hack");
  await expect(
    page.getByRole("heading", { name: "Stopping the balance" })
  ).toBeVisible();
  await expect(page.getByText(/watch the stop lever pivot/)).toBeVisible();
  await button("Crown").click();
  await expect(page).toHaveURL(/detail=crown$/);
  expect(errors).toEqual([]);
});

test("reports the moving stem before either crown detent", async ({ page }) => {
  await page.clock.install({ time: Date.now() });
  const viewer = await openWatch(page, "?view=page&detail=crown");
  if (!viewer) return;
  const { button, errors } = viewer;
  await button("Setting spring").click();
  const seated = page.getByText(/pin is in the setting notch/);
  const winding = page.getByText(/pin is in the winding notch/);
  await expect(winding).toBeVisible();
  const now = await page.evaluate(() => Date.now());
  await page.clock.pauseAt(now + 500);
  // Deliver the command synchronously so the only simulated frames
  // between clicks are the ones scheduled by this test.
  const press = (name: string) => button(name).dispatchEvent("click");
  await press("Pull crown to set time");
  await page.clock.fastForward(160);
  await expect(page.getByText(/stem is moving out/)).toBeVisible();
  await expect(seated).toHaveCount(0);
  await page.clock.fastForward(240);
  await expect(seated).toBeVisible();
  await press("Push crown in");
  await page.clock.fastForward(96);
  await expect(page.getByText(/inward stroke/)).toBeVisible();
  await expect(winding).toHaveCount(0);
  await press("Pull crown to set time");
  await page.clock.fastForward(70);
  await expect(page.getByText(/stem is moving out/)).toBeVisible();
  await expect(seated).toHaveCount(0);
  await page.clock.fastForward(200);
  await expect(seated).toBeVisible();
  expect(errors).toEqual([]);
});

// The estimated winding mesh adds 107.5 minutes to the *current* reserve. The chronograph test
// spends a variable amount of it while running, especially on software WebGL.
test("winds and sets the Moonwatch from a known initial reserve", async ({
  page,
}) => {
  test.setTimeout(120000);
  const viewer = await openWatch(page);
  if (!viewer) return;
  const { button, errors } = viewer;
  await button("Crown").click();
  const controls = page
    .locator("[data-state=ready]")
    .getByRole("group", { name: "Crown controls" });
  await expect(
    controls.getByRole("button", { name: "Wind crown" })
  ).toBeInViewport();
  await button("Enlarge view").click();
  await expect(
    controls.getByRole("button", { name: "Pull crown to set time" })
  ).toBeInViewport();
  await button("Exit enlarged view").click();
  await expect(page.getByLabel("Power reserve", { exact: true })).toContainText(
    "36.0"
  );
  await button("Wind crown").click();
  await expect(page.getByLabel("Power reserve", { exact: true })).toContainText(
    "37.8"
  );
  // Hold the going train between winds. Pushing the crown back in would
  // otherwise restart the entire dial before the next click on software WebGL.
  await button("Pause movement").click();
  await expect(button("Play movement")).toBeVisible();
  await button("Setting spring").click();
  const spring = page.getByRole("region", { name: "Setting spring detail" });
  await expect(spring).toContainText("gold pin");
  await button("Pull crown to set time").click();
  await expect(page.getByText(/pin is in the setting notch/)).toBeVisible();
  await button("Lift the spring").click();
  await expect(spring).toContainText("fixed posts");
  await button("Show dial").click();
  await expect(page).toHaveURL(/detail=detent&cover=lifted&side=dial$/);
  await button("Show movement").click();
  await expect(spring).toContainText("fixed posts");
  await button("Replace the spring").click();
  await expect(spring).toContainText("gold pin");
  await button("Crown and stem").click();
  await expect(spring).toHaveCount(0);
  await expect(page.getByText("Balance stopped")).toBeVisible();
  const watchTime = page.getByLabel("Watch time", { exact: true });
  await button("Hand setting").click();
  const drive = page.getByRole("region", { name: "Hand drive" });
  await expect(drive.getByText("Arbor held")).toBeVisible();
  const inner = drive.locator('[data-drive="arbor"]');
  const start = await inner.getAttribute("transform");
  const prev = await watchTime.textContent();
  await controls.getByRole("button", { name: "Forward 15 minutes" }).click();
  await expectFrame(watchTime).not.toHaveText(prev!);
  await expect(drive.getByText("Minute +90°")).toBeVisible();
  await expect(drive.getByText("Hour +7.5°")).toBeVisible();
  await expect(inner).toHaveAttribute("transform", start!);
  await button("Show dial").click();
  await button("Back 15 minutes").click();
  await expectFrame(watchTime).toHaveText(prev!);
  await button("Push crown in").click();
  await expect(
    controls.getByRole("button", { name: "Wind fully" })
  ).toBeInViewport();
  await button("Show movement").click();
  await button("Mainspring").click();
  await expect(button("Mainspring")).toHaveAttribute("aria-pressed", "true");
  await button("Wind fully").click();
  await expectFrame(button("Pause movement")).toBeVisible();
  await expectFrame(
    page.getByLabel("Power reserve", { exact: true })
  ).toContainText("49.9 / 50 h");
  await expectFrame(button("Wind fully")).toBeDisabled();
  expect(errors).toEqual([]);
});

test("shares the reserve across the crown and hand sections", async ({
  page,
}) => {
  test.setTimeout(120000);
  const viewer = await openWatch(page, "?view=page&hand=hours");
  if (!viewer) return;
  const { button, errors } = viewer;
  await expect(button("Hands")).toHaveAttribute("aria-pressed", "true");
  await expect(button("Power from mainspring")).toHaveAttribute(
    "aria-pressed",
    "true"
  );
  await expect(
    page.getByRole("region", { name: "Elapsed hours power flow" })
  ).toBeVisible();
  const route = page
    .getByRole("group", { name: "Follow the drive" })
    .getByRole("button");
  await expect(page.locator('[data-part="hourClutch"]')).toBeVisible();
  await route.first().click();
  await expect(page.locator('[data-part="coil"]')).toBeVisible();
  await route.last().click();
  await expect(page.locator('[data-part="hours"]')).toBeVisible();
  await button("Start").click();
  // Begin the 18,000× run only once the clutch has crossed the gap.
  await expect(
    page.getByText("Driving together", { exact: true })
  ).toBeVisible();
  await expect(button("Run down")).toHaveCount(0);
  await button("Crown").click();
  await button("Run down").click();
  await expect(button("Wind movement")).toBeVisible({ timeout: 20000 });
  const reserve = page.getByLabel("Power reserve", { exact: true });
  await expect(reserve).toContainText("0.0 / 50 h");
  await expect(page.getByLabel("Watch time", { exact: true })).toHaveText(
    "22:08:36"
  );
  await button("Hands").click();
  await button("Elapsed hours").click();
  await button("Power from mainspring").click();
  await expect(page.getByLabel("Elapsed time")).toContainText("36:00:00");
  await button("Wind the crown").click();
  await expect(reserve).toHaveText("0.0 / 50 h");
  await button("Wind crown").click();
  await expect(reserve).toContainText("1.8 / 50 h");
  await expect(page.getByLabel("Watch time", { exact: true })).not.toHaveText(
    "22:08:36"
  );
  await button("Hands").click();
  await button("Small seconds").click();
  await expect(
    page.getByRole("img", { name: "Live Small seconds" })
  ).toBeVisible();
  await button("Elapsed minutes").click();
  await expect(page.getByLabel("Elapsed time")).not.toContainText("36:00:00");
  await button("Pause on the next minute step").click();
  await expect(page.getByText(/The tooth has lifted the jumper/)).toBeVisible();
  await expect(page.locator('[data-part="counter"]')).toBeVisible();
  const elapsed = page.getByLabel("Elapsed time");
  const halfStep = await elapsed.innerText();
  await button("Look under the runner").click();
  await expect(button("Underneath")).toHaveAttribute("aria-pressed", "true");
  await button("Caseback").click();
  await expect(page.getByText(/hides the finger from the back/)).toBeVisible();
  await button("Runner lifted").click();
  await expect(
    page.getByText(/slides the finger inward on reset/)
  ).toBeVisible();
  await expect(elapsed).toHaveText(halfStep);
  await button("Underneath").click();
  await button("Finish the step").click();
  await expect(button("Underneath")).toHaveAttribute("aria-pressed", "true");
  await button("Back to the finger").click();
  await expect(page.locator('[data-part="finger"]')).toBeVisible();
  await button("Look under the runner").click();
  await button("Elapsed hours").click();
  await expect(button("Runner lifted")).toHaveCount(0);
  await button("Elapsed minutes").click();
  await expect(button("Pause on the next minute step")).toBeVisible();
  await expect(page.getByLabel("Elapsed time")).toContainText("36:01:00");
  expect(errors).toEqual([]);
});

test("plays hammer lift in place without operating the live chronograph", async ({
  page,
}) => {
  const viewer = await openWatch(page, "?view=page&detail=chronograph");
  if (!viewer) return;
  const { button, errors } = viewer;
  await button("Follow upper pusher").click();
  await expect(button("Watch at 0.1×")).toHaveCount(0);
  const speed = page.getByRole("combobox", { name: "Playback speed" });
  await speed.selectOption("60");
  await button("Start").click();
  const reading = page.getByLabel("Elapsed time");
  await expect(reading).not.toHaveText("00:00:00 + 0/6 s");
  await button("Stop").click();
  await expect(button("Reset")).toBeEnabled();
  // Reset can queue while the clutch is still driving the counter.
  await expectFrame(page.locator('[role="status"][data-clutch]')).toHaveText(
    "Clutch disengaged"
  );
  const saved = await reading.textContent();
  await button("Hammer lift").click();
  await expect(page).toHaveURL(/detail=start$/);
  await expect(button("Start")).toHaveCount(0);
  const progress = page.getByRole("slider", { name: "Hammer lift progress" });
  await expect(progress).toHaveValue("0");
  for (const part of ["cam", "hammer", "hammerBolt"]) {
    await expect(page.locator(`[data-part="${part}"]`)).toBeInViewport();
  }
  await button("Enlarge view").click();
  await button("Zoom in").click();
  const zoom = page.getByText(/^\d+%$/);
  const magnification = await zoom.textContent();
  await button("Play start").click();
  await expect(progress).toHaveValue("270", { timeout: 10000 });
  await expect(page.getByText("Cam support", { exact: true })).toBeVisible();
  await button("Play stop").click();
  await expect(progress).toHaveValue("680", { timeout: 10000 });
  await expect(page.getByText("Holding face", { exact: true })).toBeVisible();
  await button("Play reset").click();
  await expect(button("Replay start")).toBeVisible({ timeout: 10000 });
  await expect(zoom).toHaveText(magnification!);
  await expect(page).toHaveURL(/detail=start$/);
  await button("Exit enlarged view").click();
  await button("Linkage").click();
  await expect(reading).toHaveText(saved!);
  await expect(speed).toHaveValue("60");
  expect(errors).toEqual([]);
});

test("keeps beat captions steady during playback and identifies paused contacts", async ({
  page,
}) => {
  const viewer = await openWatch(page, "?view=page&detail=escapement");
  if (!viewer) return;
  const { button, errors } = viewer;
  const stage = page.locator('[data-state="ready"]');
  const study = page.getByRole("region", { name: "Inspect a beat" });
  await button("Play movement").click();
  await expect(stage.getByText("Escapement", { exact: true })).toBeVisible();
  await expect(study).toContainText("entry and exit jewels");
  await button("Lock").click();
  await expect(stage.getByText("Locked", { exact: true })).toBeVisible();
  const caption = study.locator(":scope > p");
  await expect(caption).toHaveText(/against the (entry|exit) jewel/);
  const first = await caption.textContent();
  await button("Lock").click();
  await expect(caption).toContainText(
    first?.includes("entry") ? "exit jewel" : "entry jewel"
  );
  await button("Play movement").click();
  await expect(study).toContainText("entry and exit jewels");
  await button("Balance spring").click();
  await expect(
    stage.getByText("Balance spring", { exact: true })
  ).toBeVisible();
  await button("Tight").click();
  await expect(stage.getByText("Tight", { exact: true })).toBeVisible();
  await button("Play movement").click();
  await expect(
    stage.getByText("Balance spring", { exact: true })
  ).toBeVisible();
  expect(errors).toEqual([]);
});

test("follows the cam, both brakes, the slipping spring and the escapement", async ({
  page,
}) => {
  test.setTimeout(140000);
  const viewer = await openWatch(page, "?view=page&detail=start");
  if (!viewer) return;
  const { button, errors } = viewer;
  const turn = (id: string) =>
    page.locator('[data-motion="' + id + '"]').getAttribute("transform");
  const pin = page.locator('[data-motion="pin"]');
  const bolt = async () => {
    const { center, pilot, land, gap } = await pin.evaluate((el) => {
      const scope = el.parentElement!;
      const bearing = scope.querySelector<SVGCircleElement>(
        '[data-motion="guide-land"]'
      )!;
      const wire = scope.querySelector<SVGPathElement>('[data-motion="wire"]')!;
      const x = bearing.cx.baseVal.value;
      const y = bearing.cy.baseVal.value;
      const local = wire.getCTM()!.inverse().multiply(bearing.getCTM()!);
      const normal = Math.abs(new DOMPoint(x, y).matrixTransform(local).y);
      const radius = bearing.r.baseVal.value;
      return {
        center: [Number(el.getAttribute("cx")), Number(el.getAttribute("cy"))],
        pilot: Number(el.getAttribute("r")),
        land: [
          Number(bearing.getAttribute("cx")),
          Number(bearing.getAttribute("cy")),
          Number(bearing.getAttribute("r")),
        ],
        gap: normal - radius - Number(wire.getAttribute("stroke-width")) / 2,
      };
    });
    expect(pilot).toBe(0.094);
    expect(land).toEqual([...center, 0.152]);
    expect(gap).toBeCloseTo(0.005, 4);
    return center;
  };
  const home = await bolt();
  await button("Lift").click();
  await expect(page.getByText("Entry ramp", { exact: true })).toBeVisible();
  const pushed = await bolt();
  expect(pushed[0]).toBeLessThan(home[0]);
  expect(pushed[1]).toBeGreaterThan(home[1]);
  const lift = await turn("hammer");
  await button("Primed").click();
  const raised = await turn("hammer");
  expect(await bolt()).toEqual(home);
  expect(lift).not.toEqual(raised);
  await expect(page.getByText("Cam support", { exact: true })).toBeVisible();
  await button("Stop phase").click();
  const settled = await turn("hammer");
  const rotation = (value: string | null) =>
    Number(value?.match(/rotate\(([-.0-9]+)/)?.[1]);
  expect(rotation(settled)).toBeGreaterThan(rotation(raised));
  expect(rotation(settled)).toBeLessThan(0);
  expect(await bolt()).toEqual(home);
  await expect(page.getByText("Holding face", { exact: true })).toBeVisible();
  await button("Reset phase").click();
  expect(await turn("hammer")).not.toEqual(raised);
  await expect(page.getByText("Reset stem", { exact: true })).toBeVisible();
  expect((await bolt())[1]).toBeGreaterThan(pushed[1]);
  await button("Brakes").click();
  await expect(page.locator('[data-part="brake"]')).toBeVisible();
  await button("Hours").click();
  await expect(page.locator('[data-part="hourLock"]')).toBeVisible();
  const hourLabels = page.locator("[data-part]:visible");
  await expect(hourLabels).toHaveCount(3);
  await expect
    .poll(() =>
      hourLabels.evaluateAll((tags) => {
        const bounds = tags[0].parentElement!.getBoundingClientRect();
        const boxes = tags.map((tag) => tag.getBoundingClientRect());
        return boxes.every(
          (box, i) =>
            box.left >= bounds.left &&
            box.right <= bounds.right &&
            box.top >= bounds.top &&
            box.bottom <= bounds.bottom &&
            boxes
              .slice(i + 1)
              .every(
                (b) =>
                  b.left >= box.right ||
                  b.right <= box.left ||
                  b.top >= box.bottom ||
                  b.bottom <= box.top
              )
        );
      })
    )
    .toBe(true);
  await page
    .getByRole("combobox", { name: "Playback speed" })
    .selectOption("900");
  const drive = page.locator('[data-motion="spring"]');
  await expect(drive.locator(":scope > path")).toHaveAttribute(
    "fill-rule",
    "evenodd"
  );
  const screws = drive.locator("g circle");
  await expect(screws).toHaveCount(2);
  const spacing = await screws.evaluateAll((heads) => {
    const [first, second] = heads.map((head) => {
      const group = head.parentNode;
      if (!(group instanceof SVGGElement))
        throw Error("Missing rotating screw seat");
      return group.transform.baseVal.getItem(0).matrix.f;
    });
    return second - first;
  });
  // The two service frames at 2:34–35 put the screw centers about
  // 0.366 cover diameters apart. Check the drawing independently.
  expect(spacing).toBeCloseTo(3.8, 4);
  expect(spacing / (2 * 5.18)).toBeCloseTo(0.366, 2);
  const held = await turn("pinion");
  const spring = await turn("spring");
  await expect.poll(() => turn("spring")).not.toEqual(spring);
  expect(await turn("pinion")).toEqual(held);
  await button("Start").click();
  await expect(page.getByText("Lock clear", { exact: true })).toBeVisible();
  await expect.poll(() => turn("pinion")).not.toEqual(held);
  await button("Stop").click();
  await expect(page.getByText("Lock on", { exact: true })).toBeVisible();
  await button("Reset").click();
  await button("Escapement").click();
  await expect(button("Play at 0.01×")).toHaveCount(0);
  await page
    .getByRole("combobox", { name: "Playback speed" })
    .selectOption("0.01");
  await expect(button("Pause movement")).toBeVisible();
  for (const name of ["Lock", "Unlock", "Direct", "Via lever", "Lock"]) {
    await button(name).click();
    await expect(button(name)).toHaveAttribute("aria-pressed", "true");
  }
  await button("Balance spring").click();
  for (const name of ["Tight", "Center", "Open"]) {
    await button(name).click();
    await expect(button(name)).toHaveAttribute("aria-pressed", "true");
  }
  expect(errors).toEqual([]);
});

test("reads gear rates from the escapement and switches to torque", async ({
  page,
}) => {
  const viewer = await openWatch(page, "?view=page&detail=rates&hand=hours");
  if (!viewer) return;
  const { button, errors } = viewer;
  const nav = page.getByRole("navigation", { name: "Movement views" });
  const rates = page.getByRole("table", { name: "Running gear rates" });
  const route = page.getByRole("group", { name: "Follow the drive" });
  await expect(nav.getByRole("button", { name: "Hands" })).toHaveAttribute(
    "aria-pressed",
    "true"
  );
  await expect(button("Open Desktop")).toHaveCount(0);
  await expect(rates).toContainText("0.375");
  await expect(route.getByRole("button")).toHaveCount(9);
  await expect(rates).toContainText("43 ÷ 72");
  await expect(page.locator('[data-part="escape"]')).toBeVisible();
  const clutchRow = rates
    .getByRole("row")
    .filter({ has: page.getByRole("button", { name: "Slipping drive" }) });
  await clutchRow.locator("td label").last().click();
  await expect(
    rates.getByRole("button", { name: "Slipping drive" })
  ).toHaveAttribute("aria-pressed", "true");
  if (await page.evaluate(() => innerWidth <= 860)) {
    const canvas = page.locator('[data-state="ready"] canvas').first();
    await expect(canvas).toBeInViewport({ ratio: 0.98 });
    const tap = await button("Elapsed hours").first().boundingBox();
    expect(tap?.height).toBeGreaterThanOrEqual(44);
  }
  await expect(page.locator('[data-part="hourClutch"]')).toBeVisible();
  await button("Power from mainspring").click();
  await expect(nav.locator('[aria-pressed="true"]')).toHaveText("Hands");
  await expect(button("Elapsed hours")).toHaveAttribute("aria-pressed", "true");
  await expect(route.getByRole("button").first()).toContainText("Mainspring");
  await button("Rate from escape wheel").click();
  await expect(nav.locator('[aria-pressed="true"]')).toHaveText("Hands");
  await expect(route.getByRole("button").first()).toContainText("Escape wheel");
  await nav.getByRole("button", { name: "Escapement" }).click();
  await page.getByText("How the watch keeps time", { exact: true }).click();
  await expect(
    page.getByRole("region", { name: "Inspect a beat" })
  ).toContainText("16 beats");
  await nav.getByRole("button", { name: "Hands" }).click();
  await expect(rates).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth
    )
  ).toBe(true);
  expect(errors).toEqual([]);
});

test("opens both rear hearts at zero and scrubs the hammer back to held", async ({
  page,
}) => {
  const viewer = await openWatch(page, "?view=page&detail=hearts");
  if (!viewer) return;
  const progress = page.getByRole("slider", { name: "Reset progress" });
  await expect(progress).toHaveValue("1000");
  await progress.press("Home");
  await expect(progress).toHaveValue("0");
  await progress.press("End");
  await expect(progress).toHaveValue("1000");
  expect(viewer.errors).toEqual([]);
});

test("shares a hand and its trace without leaving the full page", async ({
  page,
}) => {
  const viewer = await openWatch(page, "?view=page&detail=crown");
  if (!viewer) return;
  const { button, errors } = viewer;
  await button("Hands").click();
  await button("Power from mainspring").click();
  await button("Minute hand").click();
  await expect(page).toHaveURL(
    /\?view=page&detail=hands&hand=minute&from=mainspring$/
  );
  await button("Hour hand").click();
  await expect(button("Power from mainspring")).toHaveAttribute(
    "aria-pressed",
    "true"
  );
  await page.goBack();
  await expect(button("Minute hand")).toHaveAttribute("aria-pressed", "true");
  await page.goForward();
  await expect(button("Hour hand")).toHaveAttribute("aria-pressed", "true");
  await page.reload();
  await expect(page.locator('[data-state="ready"] canvas')).toBeVisible({
    timeout: 45000,
  });
  await expect(button("Hour hand")).toHaveAttribute("aria-pressed", "true");
  await expect(button("Power from mainspring")).toHaveAttribute(
    "aria-pressed",
    "true"
  );
  await page.getByRole("link", { name: "Model notes" }).click();
  await expect(page).toHaveURL(/\/moonwatch\/notes\/\?view=page$/);
  await expect(
    page.getByRole("heading", { name: "Model notes" })
  ).toBeInViewport();
  const back = page.getByRole("link", { name: "Back to watch" });
  const handUrl =
    /\/moonwatch\/\?view=page&detail=hands&hand=hour&from=mainspring$/;
  await expect(back).toHaveAttribute("href", handUrl);
  await back.click();
  await expect(page).toHaveURL(handUrl);
  await expect(button("Hour hand")).toHaveAttribute("aria-pressed", "true");
  expect(errors).toEqual([]);
});

test("shows the forked lever and split-eye fitting in their exploded layers", async ({
  page,
}) => {
  const viewer = await openWatch(
    page,
    "?view=page&detail=layers&layer=upperLever"
  );
  if (!viewer) return;
  const layer = page.getByLabel("Space around");
  await expect(layer).toHaveValue("Operating lever");
  await expect(
    page.getByText(/prongs flank the pawl\. The model adds a socket below them/)
  ).toBeVisible();
  await expect(
    page.getByText(
      /shoe moves with the lever during a press and stays under the train bridge/
    )
  ).toBeVisible();
  await layer.selectOption("Cam and clutch");
  await expect(
    page.getByText(/slotted fitting lifts with the split end of the yoke/)
  ).toBeVisible();
  await viewer.settings.click();
  const housing = viewer.toggle("Case");
  await layer.selectOption("Bezel");
  await housing.click();
  await expect(layer).toHaveValue("");
  await expect(page.getByLabel("Extra gap")).toHaveCount(0);
  await layer.selectOption("Crown and pushers");
  await housing.click();
  await expect(layer).toHaveValue("");
  expect(viewer.errors).toEqual([]);
});

test("leaving the exploded Moonwatch and setting the time does not block Start", async ({
  page,
}) => {
  const viewer = await openWatch(
    page,
    "?view=page&detail=layers&layer=balance"
  );
  if (!viewer) return;
  const { button, errors } = viewer;
  const inspector = page.getByRole("combobox", {
    name: "Inspect",
    exact: true,
  });
  const layer = page.getByLabel("Space around");
  await layer.selectOption("Barrel cover and hour clutch");
  await expect(page.getByText(/spring under the barrel presses/)).toBeVisible();
  await layer.selectOption("Ratchet and click");
  await expect(page.getByText(/spring pushes the click between/)).toBeVisible();
  await button("Movement").click();
  await expect(page).toHaveURL(/\?view=page$/);
  await button("Dial").click();
  await expect(page).toHaveURL(/\?view=page&detail=dial$/);
  await button("Movement").click();
  await inspector.selectOption("crown");
  await button("Pull crown to set time").click();
  await inspector.selectOption("upperLever");
  await button("Start").click();
  await expect(button("Stop")).toBeVisible();
  await expect(page.getByText("Balance stopped", { exact: true })).toHaveCount(
    0
  );
  expect(errors).toEqual([]);
});

test("returns from the hour reset to the same Moonwatch hand and wheel", async ({
  page,
}) => {
  const viewer = await openWatch(
    page,
    "?view=page&detail=hands&hand=second&from=mainspring"
  );
  if (!viewer) return;
  const { button, errors } = viewer;
  await button("Elapsed hours").click();
  await expect(page).toHaveURL(/hand=hours&from=mainspring&wheel=hourClutch$/);
  await button("See the hour reset").click();
  await expect(page).toHaveURL(/detail=hearts&side=hours$/);
  await page.goBack();
  await expect(page.locator('[data-part="hourClutch"]')).toBeVisible();
  await page.goForward();
  await expect(button("Elapsed hours")).toHaveAttribute("aria-pressed", "true");
  await button("Hands").click();
  await expect(button("Elapsed hours")).toHaveAttribute("aria-pressed", "true");
  await expect(button("Power from mainspring")).toHaveAttribute(
    "aria-pressed",
    "true"
  );
  expect(errors).toEqual([]);
});
