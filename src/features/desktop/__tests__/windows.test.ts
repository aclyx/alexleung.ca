import { destination, makeItems, type Item } from "../items";
import { arrange, bound, openWindow, raise, startWindows } from "../windows";

const area = { width: 1350, height: 826 };
const items = makeItems({
  extraPhotos: [
    {
      key: "morning",
      album: "Walks",
      title: "Morning",
      alt: "An empty trail",
      src: "/assets/photos/morning.webp",
      width: 1200,
      height: 800,
      thumb: "/assets/photos/morning-small.webp",
    },
  ],
  posts: [
    {
      slug: "fixture",
      title: "An essay",
      date: "2026-11-01",
      tags: ["Books"],
      minutes: 4,
      excerpt: "Reading",
      cover: null,
      photos: [],
      series: undefined,
      seriesOrder: undefined,
    },
  ],
  tools: [
    {
      id: "load-flow",
      href: "/experimental/load-flow/",
      title: "Load flow",
      icon: "grid",
      description: "Test",
    },
  ],
  tags: [{ name: "Books", path: "/blog/tags/books/" }],
});
const url = (path: string) => new URL(path, "https://alexleung.ca");
it("opens standalone album photos directly and keeps the collection when browsing", () => {
  const [photo] = startWindows(items, url("/#photo-morning"), area, false);
  expect(photo.id).toBe("photo-morning");
  expect(items.get(photo.id)?.parent).toBeUndefined();
  const [album] = startWindows(items, url("/#photos"), area, false);
  const list = openWindow(
    [{ ...album, album: "Walks" }],
    items.get(photo.id)!,
    area
  );
  expect(list.at(-1)?.album).toBe("Walks");
});
it("starts with three windows or a touch launcher", () => {
  expect(startWindows(items, url("/"), area, false).map((w) => w.id)).toEqual([
    "about",
    "preview",
    "writing",
  ]);
  expect(startWindows(items, url("/"), area, true)).toEqual([]);
});
it.each([area, { width: 856, height: 713 }])(
  "centers a direct article vertically and leaves room for the desktop icons at $width",
  (size) => {
    const [{ rect }] = startWindows(items, url("/blog/fixture/"), size, false);
    expect(
      Math.abs(size.height - rect.height - 2 * rect.top)
    ).toBeLessThanOrEqual(1);
    expect(rect.left + rect.width).toBeLessThanOrEqual(size.width - 110);
  }
);
it("resolves public addresses and aliases without inventing content", () => {
  for (const [path, id] of [
    ["/#tools", "apps"],
    ["/experimental/aclyx-fm/", "aclyx-fm"],
    ["/#about", "about"],
    ["/blog/#topics", "topics"],
    ["/blog/fixture/#part", "fixture"],
    ["/blog/tags/books/", "tag-Books"],
    ["/experimental/clockwerx/", "last-local"],
    ["/experimental/kickturn/", "last-local"],
  ]) {
    expect(destination(items, url(path))).toBe(id);
  }
  expect(destination(items, url("/about/"))).toBeUndefined();
  expect(destination(items, url("/blog/not-listed/"))).toBeUndefined();
  expect(
    startWindows(items, url("/blog/fixture/?with=anything"), area, false)
  ).toHaveLength(1);
});
it("opens one instance, tiles a companion, and keeps window state on focus", () => {
  const list = startWindows(
    items,
    url("/blog/fixture/?with=load-flow"),
    area,
    false
  );
  expect(list.map((w) => w.id)).toEqual(["load-flow", "fixture"]);
  expect(list[0].rect.left).toBeGreaterThan(list[1].rect.left);
  const tool: Item = {
    id: "load-flow",
    name: "Flow",
    kind: "tool",
    icon: "grid",
  };
  const next = openWindow(list, tool, area);
  expect(next).toHaveLength(2);
  expect(next[1].rect).toEqual(list[0].rect);
  expect(raise(next, "fixture").at(-1)?.id).toEqual("fixture");
  expect(arrange(list, area, "tile")[0].rect.width).toBeLessThan(
    area.width / 2
  );
});
it("keeps the full title bar and resize grip on small screens", () => {
  expect(
    bound(
      { left: -220, top: 300, width: 1180, height: 400 },
      { width: 320, height: 410 }
    )
  ).toEqual({ left: 0, top: 10, width: 320, height: 400 });
});

it("keeps Preview clear of newly opened folders and respects saved geometry", () => {
  const home = startWindows(items, url("/"), area, false);
  const preview = home.find((w) => w.id === "preview")!.rect;
  const selected = items.get("selected")!;
  const next = openWindow(home, selected, area);
  const folder = next.at(-1)!.rect;
  expect(folder.left + folder.width).toBeLessThan(preview.left);
  const custom = { left: 42, top: 85, width: 395, height: 330 };
  const moved = openWindow(home, selected, area, custom);
  expect(openWindow(moved, selected, area).at(-1)!.rect).toEqual(custom);
  expect(destination(items, url("/#writing"))).toBe("selected");
});

it("keeps hidden windows out of window arrangements", () => {
  const list = startWindows(items, url("/"), area, false);
  list[1].hidden = true;
  const tiled = arrange(list, area, "pair");
  expect(tiled[1]).toEqual(list[1]);
  expect(tiled[0].rect.width).toEqual(tiled[2].rect.width);
  expect(arrange(tiled.slice(1), area, "tile")).toEqual(tiled.slice(1));
});
