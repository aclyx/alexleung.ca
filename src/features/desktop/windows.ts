import { destination, type Item } from "./items";

export type Rect = { left: number; top: number; width: number; height: number };
export type Size = { width: number; height: number };
export type Win = {
  id: string;
  rect: Rect;
  zoom?: boolean;
  shade?: boolean;
  hidden?: boolean;
  reader?: boolean;
  playing?: boolean;
  album?: string;
  href?: string;
  anchor?: string;
  visit?: number;
  scroll?: number;
  view?: string;
  selected?: string;
  sort?: string;
  reverse?: boolean;
  fontSize?: number;
};
export const clamp = (n: number, min: number, max: number) =>
  Math.max(min, Math.min(n, max));
export function bound(rect: Rect, area: Size) {
  const width = clamp(
    Math.round(rect.width),
    Math.min(258, area.width),
    area.width
  );
  const height = clamp(
    Math.round(rect.height),
    Math.min(184, area.height),
    area.height
  );
  return {
    width,
    height,
    left: clamp(Math.round(rect.left), 0, area.width - width),
    top: clamp(Math.round(rect.top), 0, area.height - height),
  };
}
const sizes: Record<string, [number, number]> = {
  calc: [280, 355],
  notes: [360, 285],
  system: [440, 366],
  prefs: [472, 535],
  help: [554, 540],
  info: [424, 365],
  contact: [515, 580],
  now: [574, 535],
  sketch: [626, 486],
  photos: [713, 565],
  disk: [625, 458],
  apps: [645, 465],
  "aclyx-fm": [814, 688],
  post: [745, 820],
  tool: [960, 760],
  game: [1000, 775],
  photo: [770, 630],
};
function position(item: Item, area: Size, index: number): Rect {
  const { width: w, height: h } = area;
  const left = Math.round(w * 0.039),
    top = clamp(Math.round(h * 0.075), 20, 64),
    gap = clamp(Math.round(w * 0.029), 18, 45);
  const usable = w - left - 115 - gap,
    first = Math.min(Math.floor(usable * 0.633), usable - 258),
    right = usable - first,
    split = clamp(Math.floor(h * 0.46), 212, 404);
  const x = left + first + gap;
  if (w <= 680 && ["writing", "about", "preview"].includes(item.id))
    return bound(
      {
        left: 12,
        top:
          item.id === "writing"
            ? 15
            : item.id === "about"
              ? h * 0.59
              : h * 0.31,
        width: Math.max(260, w - 124),
        height: item.id === "writing" ? h * 0.54 : h * 0.39,
      },
      area
    );
  if (item.id === "writing")
    return bound(
      { left, top, width: first, height: Math.min(695, h - 2 * top) },
      area
    );
  if (item.id === "about")
    return bound(
      {
        left: x,
        top: top + 5,
        width: right,
        height: Math.min(split, h - 2 * top),
      },
      area
    );
  if (item.id === "preview")
    return bound(
      {
        left: x,
        top: top + split + gap,
        width: right,
        height: Math.min(300, Math.max(192, h - 2 * top - split - gap)),
      },
      area
    );
  const [b, a] = sizes[item.id] ?? sizes[item.kind] ?? [661, 500],
    width = Math.min(b, w - 126),
    height = Math.min(a, h - 68),
    shift = ((index + 2) % 6) * 24;
  if (item.post && index === 0)
    return bound(
      {
        left: Math.min((w - width) / 2, w - width - 110),
        top: (h - height) / 2,
        width,
        height,
      },
      area
    );
  return bound(
    {
      left: Math.max(14, (w - width) * 0.25 + shift),
      top: 32 + shift,
      width,
      height,
    },
    area
  );
}
export function raise(list: Win[], id: string, patch: Partial<Win> = {}) {
  const found = list.find((w) => w.id === id);
  if (!found) return list;
  return [
    ...list.filter((w) => w !== found),
    { ...found, hidden: false, ...patch },
  ];
}
export function arrange(
  list: Win[],
  area: Size,
  mode: "tile" | "pair" | "cascade"
) {
  const start = mode === "pair" ? Math.max(0, list.length - 2) : 0;
  const n = list.length - start;
  if (!n) return list;
  const cols =
    n === 2
      ? area.width < 620
        ? 1
        : 2
      : Math.min(
          n,
          Math.max(
            1,
            Math.min(
              Math.ceil(Math.sqrt(((n * area.width) / area.height) * 0.85)),
              Math.floor(area.width / 264)
            )
          )
        );
  const rows = Math.ceil(n / cols),
    height = area.height / rows;
  return list.map((w, index) => {
    if (index < start) return w;
    const i = index - start,
      width = area.width / Math.min(cols, n - Math.floor(i / cols) * cols);
    const rect =
      mode === "cascade"
        ? {
            left: 18 + (i % 8) * 31,
            top: 12 + (i % 8) * 30,
            width: Math.min(700, area.width - 244),
            height: Math.min(645, area.height - 165),
          }
        : {
            left: width * (i % cols) + 3,
            top: height * Math.floor(i / cols) + 3,
            width: Math.floor(width) - 7,
            height: Math.floor(height) - 7,
          };
    return {
      ...w,
      rect: bound(rect, area),
      shade: false,
      zoom: false,
      reader: false,
      hidden: false,
    };
  });
}
export function openWindow(
  list: Win[],
  item: Item,
  area: Size,
  rect?: Rect,
  url?: URL
) {
  const patch: Partial<Win> = { shade: false };
  const source = list.at(-1);
  if (item.photo)
    patch.album =
      source?.id === "photos" && source.album === item.photo.album
        ? source.album
        : undefined;
  if (url) {
    // The address survives reload even after the initial scroll to an anchor.
    patch.href = url.pathname + url.search + url.hash;
    patch.anchor = url.hash;
    patch.visit = Date.now();
  }
  if (list.some((w) => w.id === item.id)) return raise(list, item.id, patch);
  return [
    ...list,
    { id: item.id, rect: rect ?? position(item, area, list.length), ...patch },
  ];
}
export function startWindows(
  items: Map<string, Item>,
  url: URL,
  area: Size,
  phone: boolean
) {
  const id = destination(items, url);
  let list: Win[] = [];
  if (id === "home") {
    if (!phone)
      for (const key of area.width <= 680
        ? ["about", "writing"]
        : ["about", "preview", "writing"]) {
        const item = items.get(key);
        if (item) list = openWindow(list, item, area);
      }
    return list;
  }
  const item = id && items.get(id);
  if (!item) return list;
  const tool = items.get(url.searchParams.get("with") ?? "");
  if (item.post && tool?.kind === "tool") list = openWindow(list, tool, area);
  // A shared reference should close back to the article it came from.
  if (item.kind === "reference" && item.parent) {
    const article = items.get(item.parent);
    if (article) list = openWindow(list, article, area);
  }
  list = openWindow(list, item, area, undefined, url);
  if (item.post && list.length > 1 && !phone)
    return raise(arrange([...list].reverse(), area, "pair"), item.id);
  return list;
}
