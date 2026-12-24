import {
  crownStudy,
  explosion,
  handPaths,
  initialView,
  isHand,
  runnerStudy,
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
  switch (view.mode) {
    case "Explore":
      return "";
    case "Hands":
      return `detail=hands&hand=${view.hand}&from=${view.timing ? "escape" : "mainspring"}`;
    case "Escapement":
      if (view.section === "goingTrain") return "detail=train";
      if (view.section === "hairspring") return "detail=spring";
      return "detail=escapement";
    case "Crown":
      if (view.section === "mainspring") return "detail=mainspring";
      if (view.section === "motion") return "detail=setting";
      if (view.section === "hack") return "detail=hack";
      if (view.study?.cover) return "detail=detent";
      return "detail=crown";
    case "Chronograph":
      return (
        "detail=" +
        (chronograph.find(([, name]) => name === view.clutchView)?.[0] ??
          "chronograph")
      );
  }
}

export function readView(query: URLSearchParams): View {
  const detail = query.get("detail");
  const name = query.get("hand");
  const hand = name && isHand(name) ? name : initialView.hand;
  const v = initialView;
  const clutchView = chronograph.find(([key]) => key === detail)?.[1];
  if (clutchView) {
    return {
      ...v,
      mode: "Chronograph",
      clutchView,
      resetPhase: detail === "hearts" ? 1 : 0,
    };
  }
  switch (detail) {
    case "crown":
    case "setting":
    case "mainspring":
    case "hack":
    case "detent":
      return {
        ...v,
        mode: "Crown",
        section:
          detail === "setting"
            ? "motion"
            : detail === "detent"
              ? "keyless"
              : detail === "crown"
                ? "full"
                : detail,
        study: detail === "detent" ? crownStudy("seated") : undefined,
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
    case "runner":
      return {
        ...v,
        mode: "Hands",
        section: "hands",
        hand: "minutes",
        timing: false,
        traceStep: handPaths.minutes.wheels.indexOf("finger"),
        study: runnerStudy("under"),
      };
    case "layers": {
      const id = query.get("layer") ?? "balance";
      const layer = explosion(v).layers.find((a) => a.members.includes(id));
      return {
        ...v,
        spread: 1,
        spaceAround: layer?.name ?? "",
        extraSpace: 10,
      };
    }
  }
  // Older links use detail=rates or just hand, including the hour clutch close-up.
  if (detail === "hands" || detail === "rates" || (name && isHand(name))) {
    return {
      ...v,
      mode: "Hands",
      section: "hands",
      hand,
      timing:
        detail === "rates" ||
        (detail === "hands" && query.get("from") !== "mainspring"),
      traceStep:
        !detail && hand === "hours"
          ? handPaths.hours.wheels.indexOf("hourClutch")
          : 0,
    };
  }
  return v;
}

export function viewUrl(href: string, query: string) {
  const url = new URL(href);
  for (const name of ["detail", "layer", "hand", "from"])
    url.searchParams.delete(name);
  new URLSearchParams(query).forEach((value, name) =>
    url.searchParams.set(name, value)
  );
  return url;
}
