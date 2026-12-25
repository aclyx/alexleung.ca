import { BROWSER_GAMES } from "@/constants/games";
import { MOONWATCH_NOTES_PATH } from "@/constants/moonwatch";
import { selectedPostSlugs } from "@/constants/profile";
import { RADIO } from "@/constants/radio";
import { seriesId } from "@/lib/seriesId";

import type { Catalog } from "./catalog";

type Post = Catalog["posts"][number];
export type Item = {
  id: string;
  name: string;
  icon: string;
  path?: string;
  detail?: string;
  kind:
    | "folder"
    | "post"
    | "tool"
    | "game"
    | "reference"
    | "page"
    | "photo"
    | "accessory";
  source?: string;
  post?: Post;
  photo?: Post["photos"][number];
  parent?: string;
  members?: string[];
};

export function isPostFolder(item: Item) {
  return (
    item.id === "writing" ||
    item.id === "selected" ||
    item.parent === "series" ||
    item.parent === "topics"
  );
}

export function folderView(item: Item, view?: string) {
  return (
    view ??
    (isPostFolder(item) || item.id === "saved" || item.id === "trash"
      ? "list"
      : "icons")
  );
}

export function itemCount(count: number) {
  return count + (count === 1 ? " item" : " items");
}

export const desktopIds = [
  "disk",
  "writing",
  "apps",
  "photos",
  "about",
  "now",
  "contact",
  "saved",
  "trash",
];
const accessories = ["notes", "sketch", "calc", "prefs", "help"];

// The article URL can reopen the window on reload. The HTML file also works alone.
export const articleReferences = [
  {
    id: "windows-rules",
    name: "Patch Bay rules",
    parent: "chips-challenge-engine-in-the-browser",
    source: "/assets/patch-bay/windows-rules.html#rules",
  },
].map((ref) => ({ ...ref, path: `/blog/${ref.parent}/#${ref.id}` }));

export function makeItems({ posts, tags, tools, extraPhotos }: Catalog) {
  const items = new Map<string, Item>();
  function add(item: Item) {
    items.set(item.id, item);
    return item.id;
  }
  function folder(
    id: string,
    name: string,
    members: string[],
    path?: string,
    icon = "folder",
    parent = "disk"
  ) {
    return add({ id, kind: "folder", icon, name, path, members, parent });
  }
  folder(
    "disk",
    "Alex HD",
    [...desktopIds.slice(1), "selected", "topics", "series"],
    undefined,
    "disk",
    ""
  );
  const files = posts.map((post) =>
    add({
      id: post.slug,
      name: post.title,
      path: "/blog/" + post.slug + "/",
      kind: "post",
      icon: "file",
      detail: post.excerpt,
      post,
      parent: "writing",
    })
  );
  folder("writing", "Writing", files, "/blog/");
  for (const ref of articleReferences) {
    if (items.has(ref.parent)) add({ ...ref, icon: "book", kind: "reference" });
  }
  folder(
    "selected",
    "Selected writing",
    selectedPostSlugs.filter((slug) => files.includes(slug)),
    "/blog/#selected"
  );
  folder(
    "topics",
    "Topics",
    tags.map(({ name, path }) =>
      folder(
        "tag-" + name,
        name,
        posts.filter((p) => p.tags.includes(name)).map((p) => p.slug),
        path,
        "folder",
        "topics"
      )
    ),
    "/blog/#topics"
  );
  const series = new Set(posts.flatMap((p) => (p.series ? [p.series] : [])));
  folder(
    "series",
    "Series",
    [...series].map((name) =>
      folder(
        "series-" + name,
        name,
        posts
          .filter((p) => p.series === name)
          .sort((a, b) => (a.seriesOrder ?? 0) - (b.seriesOrder ?? 0))
          .map((p) => p.slug),
        "/blog/#" + seriesId(name),
        "book",
        "series"
      )
    ),
    "/blog/#series",
    "book"
  );
  folder("saved", "Bookmarks", [], undefined, "bookmark");
  folder("trash", "Trash", [], undefined, "trash");
  add({
    id: "about",
    name: "About Alex",
    kind: "page",
    icon: "mac",
    path: "/#about",
  });
  add({ id: "now", name: "Now", kind: "page", icon: "now", path: "/now/" });
  add({
    id: "contact",
    name: "Contact",
    kind: "page",
    icon: "mail",
    path: "/contact/",
  });
  add({
    id: "photos",
    name: "Photos",
    kind: "page",
    icon: "photos",
    path: "/#photos",
  });
  function addPhoto(photo: Post["photos"][number], slug?: string) {
    add({
      id: "photo-" + (slug ? slug + "-" : "") + photo.key,
      name: photo.title,
      detail: photo.alt,
      photo,
      parent: slug,
      kind: "photo",
      icon: "photos",
      path: (slug ? "/blog/" + slug : "") + "/#photo-" + photo.key,
    });
  }
  for (const post of posts)
    for (const photo of post.photos) addPhoto(photo, post.slug);
  for (const photo of extraPhotos) addPhoto(photo);
  for (const [id, name, icon] of [
    ["preview", "Preview", "eye"],
    ["info", "Get Info", "info"],
    ["notes", "Stickies", "note"],
    ["sketch", "Sketchpad", "pencil"],
    ["calc", "Calculator", "calc"],
    ["prefs", "Control Panels", "controls"],
    ["help", "Desktop Help", "help"],
    ["system", "About This Desktop", "mac"],
  ]) {
    add({ id, name, icon, kind: "accessory" });
  }
  folder(
    "apps",
    "Applications",
    [
      ...tools.map(({ id, title, href, description }, i) =>
        add({
          id,
          name: title,
          path: href,
          detail: description,
          icon: ["grid", "graph", "fractal", "sphere", "resize", "watch"][i],
          kind: "tool",
        })
      ),
      ...BROWSER_GAMES.map((game) => add({ ...game, kind: "game" })),
      add({ ...RADIO, kind: "tool" }),
      ...accessories,
    ],
    "/#tools",
    "apps"
  );
  if (items.has("moonwatch"))
    add({
      id: "moonwatch-notes",
      name: "Speedmaster Professional model notes",
      kind: "reference",
      path: MOONWATCH_NOTES_PATH,
      parent: "moonwatch",
      icon: "book",
    });
  return items;
}

export function destination(items: Map<string, Item>, url: URL) {
  const path = url.pathname.replace(
    /^\/experimental\/(kickturn|clockwerx)\/$/,
    "/experimental/last-local/"
  );
  if (path === "/" && url.hash === "#writing") return "selected";
  const match =
    [...items.values()].find((i) => i.path === path + url.hash) ??
    [...items.values()].find((i) => i.path === path);
  return match?.id ?? (path === "/" ? "home" : undefined);
}
