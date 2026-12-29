import {
  crownStudy,
  displayPreferences,
  explosion,
  initialView,
  isHand,
  runnerStudy,
  tracePath,
  type View,
} from "./parts";

const chronograph: [string, View["clutchView"]][] = [
  ["start", "Hammer lift"],
  ["brakes", "Brakes"],
  ["hearts", "Hearts"],
  ["hours", "Hours"],
  ["movement", "Movement"],
  ["clutch", "Clutch"],
  ["teeth", "Teeth"],
  ["chronograph", "Pushers"],
];

// The address identifies a view, independent of the running clock and camera.
export function viewQuery(view: View) {
  const side = view.dial ? "&side=dial" : "";
  switch (view.mode) {
    case "Explore": {
      if (!view.spread) return view.dial ? "detail=dial" : "";
      const layer =
        view.spaceAround &&
        explosion(view).layers.find((a) => a.name === view.spaceAround);
      const member = layer ? layer.members[0] : "all";
      const face = view.section === "keyless" ? "&side=crown" : side;
      return `detail=layers&layer=${member}${face}`;
    }
    case "Hands": {
      const base = `detail=hands&hand=${view.hand}&from=${view.timing ? "escape" : "mainspring"}`;
      if (view.study?.runner) return base + "&runner=" + view.study.runner;
      const wheel = tracePath(view).wheels[view.traceStep];
      return view.traceStep && wheel ? base + "&wheel=" + wheel : base;
    }
    case "Escapement":
      if (view.section === "goingTrain") return "detail=train";
      if (view.section === "hairspring") return "detail=spring";
      return "detail=escapement";
    case "Crown":
      if (view.study?.cover)
        return (
          "detail=detent" +
          (view.study.cover === "lifted" ? "&cover=lifted" : "") +
          side
        );
      if (view.section === "mainspring") return "detail=mainspring" + side;
      if (view.section === "motion") return "detail=setting" + side;
      if (view.section === "hack") return "detail=hack" + side;
      return "detail=crown" + side;
    case "Chronograph": {
      const detail =
        chronograph.find(([, name]) => name === view.clutchView)?.[0] ??
        "chronograph";
      if (detail === "hearts" && view.hourSide)
        return "detail=hearts&side=hours";
      return "detail=" + detail + side;
    }
  }
}

export function readView(query: URLSearchParams, current = initialView): View {
  const detail = query.get("detail");
  const name = query.get("hand");
  const hand = name && isHand(name) ? name : initialView.hand;
  const v = { ...initialView, ...displayPreferences(current) };
  const side = query.get("side");
  const dial = side === "dial";
  const clutchView = chronograph.find(([key]) => key === detail)?.[1];
  if (clutchView) {
    return {
      ...v,
      mode: "Chronograph",
      clutchView,
      dial: dial && detail !== "hearts" && detail !== "start",
      hourSide: detail === "hearts" && side === "hours",
      resetPhase: detail === "hearts" && side !== "hours" ? 1 : 0,
    };
  }
  switch (detail) {
    case "dial":
      return { ...v, dial: true };
    case "crown":
    case "setting":
    case "mainspring":
    case "hack":
    case "detent":
      return {
        ...v,
        mode: "Crown",
        dial,
        section:
          detail === "setting"
            ? "motion"
            : detail === "detent"
              ? "keyless"
              : detail === "crown"
                ? "full"
                : detail,
        study:
          detail === "detent"
            ? crownStudy(query.get("cover") === "lifted" ? "lifted" : "seated")
            : undefined,
      };
    case "escapement":
    case "train":
    case "spring":
      return {
        ...v,
        mode: "Escapement",
        section:
          detail === "train"
            ? "goingTrain"
            : detail === "spring"
              ? "hairspring"
              : "regulator",
      };
    case "layers": {
      const expanded: View = {
        ...v,
        spread: 1,
        dial,
        section: side === "crown" ? "keyless" : "full",
      };
      const id = query.get("layer") ?? "balance";
      const layer = explosion(expanded).layers.find((a) =>
        a.members.includes(id)
      );
      return {
        ...expanded,
        spaceAround: layer?.name ?? "",
        extraSpace: layer ? 10 : v.extraSpace,
      };
    }
  }
  // Older links use detail=runner, detail=rates or just hand.
  if (
    detail === "runner" ||
    detail === "hands" ||
    detail === "rates" ||
    (name && isHand(name))
  ) {
    const view: View = {
      ...v,
      mode: "Hands",
      section: "hands",
      hand: detail === "runner" ? "minutes" : hand,
      timing:
        detail === "rates" ||
        (detail === "hands" && query.get("from") !== "mainspring"),
    };
    const { wheels } = tracePath(view);
    const runner = detail === "runner" ? "under" : query.get("runner");
    if (
      view.hand === "minutes" &&
      (runner === "under" || runner === "lifted" || runner === "back")
    )
      return {
        ...view,
        traceStep: wheels.indexOf("finger"),
        study: runnerStudy(runner),
      };
    const wheel =
      !detail && hand === "hours" ? "hourClutch" : query.get("wheel");
    return {
      ...view,
      traceStep: Math.max(
        0,
        wheels.findIndex((id) => id === wheel)
      ),
    };
  }
  return v;
}

export function viewUrl(href: string, query: string) {
  const url = new URL(href);
  for (const name of [
    "detail",
    "layer",
    "hand",
    "from",
    "wheel",
    "runner",
    "side",
    "cover",
  ])
    url.searchParams.delete(name);
  new URLSearchParams(query).forEach((value, name) =>
    url.searchParams.set(name, value)
  );
  return url;
}
