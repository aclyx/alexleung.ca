import { readView, viewQuery, viewUrl } from "../navigation";
import { explosion, handPaths, initialView, tracePath } from "../parts";

function read(query: string) {
  return readView(new URLSearchParams(query));
}

test("switching tabs keeps the page preference and discards stale cutaway options", () => {
  const layers =
    "https://alexleung.ca/experimental/moonwatch/?view=page&detail=layers&layer=balance";
  const crown = viewUrl(layers, viewQuery({ ...initialView, mode: "Crown" }));
  expect(crown.search).toBe("?view=page&detail=crown");
  const study = viewUrl(crown.href, "detail=detent&cover=lifted&side=dial");
  const hands = viewUrl(study.href, "detail=hands&hand=minutes&runner=under");
  expect(hands.search).toBe(
    "?view=page&detail=hands&hand=minutes&runner=under"
  );
  expect(viewUrl(hands.href, viewQuery(initialView)).search).toBe("?view=page");
});

test("history resolves exploded layers with the current case and crystal settings", () => {
  const current = { ...initialView, showCase: false, rearGlass: false };
  const restore = (layer: string) =>
    readView(new URLSearchParams("detail=layers&layer=" + layer), current);
  for (const id of ["caseBand", "bezel", "rim", "rearGlass"]) {
    expect(restore(id).spaceAround).toBe("");
  }
  expect(restore("frontGlass").spaceAround).toBe("Front crystal");
  const controls = restore("upperPusher");
  expect(controls.spaceAround).toBe("Crown and pushers");
  expect(readView(new URLSearchParams(viewQuery(controls)), current)).toEqual(
    controls
  );
});

test("every hand can be shared from either end of the train", () => {
  for (const hand of Object.keys(handPaths)) {
    for (const from of ["escape", "mainspring"]) {
      const query = `detail=hands&hand=${hand}&from=${from}`;
      const view = read(query);
      expect(viewQuery(view)).toBe(query);
      tracePath(view).wheels.forEach((_, traceStep) => {
        const link = viewQuery({ ...view, traceStep });
        expect(read(link).traceStep).toBe(traceStep);
      });
      expect(tracePath(view).wheels[0]).toBe(
        from === "escape" ? "escape" : "coil"
      );
    }
  }
});

test("existing links still open the intended studies", () => {
  expect(read("detail=rates&hand=minute")).toMatchObject({
    mode: "Hands",
    hand: "minute",
    timing: true,
  });
  expect(read("hand=hours").traceStep).toBe(
    handPaths.hours.wheels.indexOf("hourClutch")
  );
  expect(read("detail=runner").study?.runner).toBe("under");
  expect(read("detail=layers&layer=balance").spread).toBe(1);
  expect(read("detail=hearts")).toMatchObject({
    mode: "Chronograph",
    clutchView: "Hearts",
    resetPhase: 1,
  });
  expect(read("detail=unknown&hand=unknown")).toEqual(initialView);
});

test("exploded links preserve each layer in the movement, crown and dial stacks", () => {
  for (const side of ["", "&side=crown", "&side=dial"]) {
    const query = "detail=layers&layer=all" + side;
    const view = read(query);
    expect(viewQuery(view)).toBe(query);
    for (const { name } of explosion(view).layers) {
      const link = viewQuery({ ...view, spaceAround: name });
      expect(read(link)).toMatchObject({
        spaceAround: name,
        dial: view.dial,
        section: view.section,
        spread: 1,
      });
    }
  }
});

test.each([
  "detail=dial",
  "detail=hands&hand=minutes&from=escape&runner=lifted",
  "detail=hands&hand=minutes&from=mainspring&runner=back",
  "detail=detent&cover=lifted&side=dial",
  "detail=hearts&side=hours",
  "detail=clutch&side=dial",
])("restores the selected detail for %s", (query) => {
  expect(viewQuery(read(query))).toBe(query);
});

test("ignores a runner or wheel that isn't on the chosen hand's path", () => {
  const base = "detail=hands&hand=second&from=escape";
  expect(read(base + "&wheel=hourClutch&runner=lifted")).toEqual(read(base));
});
