import { readView, viewQuery, viewUrl } from "../navigation";
import { handPaths, initialView, tracePath } from "../parts";

function read(query: string) {
  return readView(new URLSearchParams(query));
}

test("switching tabs keeps the page preference and discards stale cutaway options", () => {
  const layers =
    "https://alexleung.ca/experimental/moonwatch/?view=page&detail=layers&layer=balance";
  const crown = viewUrl(layers, viewQuery({ ...initialView, mode: "Crown" }));
  expect(crown.search).toBe("?view=page&detail=crown");
  expect(viewUrl(crown.href, viewQuery(initialView)).search).toBe("?view=page");
});

test("every hand can be shared from either end of the train", () => {
  for (const hand of Object.keys(handPaths)) {
    for (const from of ["escape", "mainspring"]) {
      const query = `detail=hands&hand=${hand}&from=${from}`;
      const view = read(query);
      expect(viewQuery(view)).toBe(query);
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
