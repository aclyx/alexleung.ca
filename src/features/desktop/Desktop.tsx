"use client";

import {
  useEffect,
  useEffectEvent,
  useLayoutEffect,
  useMemo,
  useRef,
  useState,
  type MouseEvent,
} from "react";

import { BASE_URL } from "@/constants";

import { Accessory } from "./Accessories";
import { Application } from "./Application";
import {
  DesktopContext,
  desktopPreferences,
  type Preferences,
} from "./context";
import { Finder, Preview } from "./Finder";
import { Icon } from "./Icon";
import { desktopIds, destination, itemCount, type Item } from "./items";
import { MenuBar } from "./MenuBar";
import { moveInGrid, selectedText } from "./navigation";
import { Cats, Personal, Photos } from "./Personal";
import { Reader } from "./Reader";
import { useDesktopSounds } from "./sounds";
import { read, write } from "./storage";
import { drag, signalWindow, type WindowCue } from "./Window";
import {
  arrange,
  clamp,
  maxTextSize,
  minTextSize,
  openWindow,
  raise,
  startWindows,
  type Rect,
  type Win,
} from "./windows";

import "./desktop.css";

const welcomeDuration = 1250;
type Session = { url: string; windows: Win[]; pick: string };
type Point = { left: number; top: number };
function viewport() {
  const coarse = matchMedia("(pointer: coarse)").matches;
  return {
    width: window.innerWidth,
    height: Math.max(1, window.innerHeight - 38),
    coarse,
    compact: window.innerWidth <= 680 || (coarse && window.innerHeight <= 500),
  };
}
export function restore(items: Map<string, Item>): Session | null {
  const navigation = performance.getEntriesByType?.("navigation")[0];
  if (!navigation || !("type" in navigation) || navigation.type !== "reload")
    return null;
  const saved = read<Session | null>("workspace", null, true);
  if (!saved || saved.url !== location.href || !Array.isArray(saved.windows))
    return null;
  const windows = saved.windows.filter(
    (w) =>
      w &&
      items.has(w.id) &&
      w.rect &&
      [w.rect.left, w.rect.top, w.rect.width, w.rect.height].every(
        Number.isFinite
      )
  );
  return { ...saved, windows };
}
function snapshot(windows: Win[], pick: string) {
  const panels = new Map(
    Array.from(
      document.querySelectorAll<HTMLElement>("#desk .window"),
      (el) => [el.dataset.id, el]
    )
  );
  const list = windows.map((w) => {
    const panel = panels.get(w.id);
    const node = panel?.querySelector<HTMLElement>(".scroll");
    if (panel?.hasAttribute("aria-busy")) return w;
    const scroll = node?.clientHeight ? node.scrollTop : w.scroll;
    if (scroll && scroll > 0 && panel?.classList.contains("app-document"))
      write("progress." + w.id, scroll);
    return { ...w, scroll, anchor: undefined };
  });
  write("workspace", { windows: list, pick, url: location.href }, true);
}

function surface(item: Item) {
  if (item.kind === "folder") return Finder;
  if (item.post) return Reader;
  if (item.kind === "tool" || item.kind === "game" || item.kind === "reference")
    return Application;
  if (item.id === "photos" || item.photo) return Photos;
  if (item.id === "preview" || item.id === "info") return Preview;
  if (item.kind === "page") return Personal;
  return Accessory;
}

export default function Desktop({
  items: catalog,
}: {
  items: Map<string, Item>;
}) {
  const [area, setArea] = useState(viewport);
  const [settings, setSettings] = useState(() =>
    desktopPreferences(read("prefs", {}))
  );
  // A desktop link temporarily overrides the layout. Changing the theme
  // should not save that override as the user's mobile preference.
  const [forceFloating, setForceFloating] = useState(
    () => new URLSearchParams(location.search).get("desktop") === "1"
  );
  const prefs = forceFloating ? { ...settings, floating: true } : settings;
  const wallpaper =
    prefs.theme === "classic" ? "pat" + prefs.pattern : prefs.theme;
  const phone = area.compact && !prefs.floating;
  const clickSelects = !phone && !area.coarse;
  const [marks, setMarks] = useState(() =>
    read<{ bookmarks: string[]; trash: string[] }>("bookmarks", {
      bookmarks: [],
      trash: [],
    })
  );
  // Finder, the desktop, and Switch all read the same folder icons and counts.
  const items = useMemo(() => {
    const live = new Map(catalog);
    const saved = catalog.get("saved");
    const trash = catalog.get("trash");
    if (saved) live.set("saved", { ...saved, members: marks.bookmarks });
    if (trash)
      live.set("trash", {
        ...trash,
        members: marks.trash,
        icon: marks.trash.length ? "trash-full" : trash.icon,
      });
    return live;
  }, [catalog, marks]);
  const [initial] = useState(() => restore(items));
  const [windows, setWindows] = useState<Win[]>(
    () =>
      initial?.windows ??
      startWindows(items, new URL(location.href), area, phone)
  );
  const [pick, select] = useState(
    () => initial?.pick ?? items.get("writing")?.members?.[0] ?? ""
  );
  const [selected, setSelected] = useState("");
  const [recent, setRecent] = useState(() => read<string[]>("recent", []));
  const [icons, setIcons] = useState(() =>
    read<Record<string, Point>>("icons", {})
  );
  const [veil, setVeil] = useState(prefs.boot && !initial ? "boot" : "");
  const veilButton = useRef<HTMLButtonElement>(null);
  const [message, setMessage] = useState<{ text: string; undo?: () => void }>();
  function notify(text: string) {
    setMessage({ text });
  }
  const geometry = useRef(read<Record<string, Rect>>("geometry", {}));
  const active = windows
    .slice()
    .reverse()
    .find((w) => !w.hidden)?.id;
  const current = windows.find((w) => w.id === active);
  const moved = useRef(false);
  const sounds = useDesktopSounds(() => {
    const next = { ...settings, sound: false };
    setSettings(next);
    write("prefs", next);
    notify("Can’t play desktop sounds in this browser.");
  });
  const playWelcome = useEffectEvent((signal: AbortSignal) => {
    if (prefs.boot && prefs.sound) void sounds.play("welcome", signal);
  });
  function configure(options: Partial<Preferences>) {
    const next = { ...settings, ...options };
    if (options.floating !== undefined) setForceFloating(false);
    setSettings(next);
    write("prefs", next);
    if (options.sound !== undefined) {
      notify(options.sound ? "Desktop sounds on" : "Desktop sounds off");
      if (options.sound) void sounds.play("enable");
      else sounds.mute();
    }
  }
  function remember(id: string, rect: Rect) {
    geometry.current[id] = rect;
  }
  function patch(id: string, patch: Partial<Win>) {
    setWindows((list) =>
      list.map((w) => (w.id === id ? { ...w, ...patch } : w))
    );
  }
  function address(path: string, replace = false) {
    const url = new URL(path, location.href);
    if (url.href === location.href) return;
    if (replace) {
      const desktopPrevious = history.state?.desktopPrevious;
      history.replaceState({ desktopPrevious }, "", url);
    } else history.pushState({ desktopPrevious: location.href }, "", url);
  }
  function showAddress(path: string) {
    // Reuse the entry we came from when raising the window under a link.
    // Replacing the current entry with it would make Back appear to do nothing.
    if (new URL(path, location.href).href === history.state?.desktopPrevious)
      history.back();
    else address(path, true);
  }
  function windowPath(win: Win) {
    return win.href ?? items.get(win.id)?.path;
  }
  function visiblePath(list: Win[]) {
    const w = list.findLast((w) => !w.hidden && windowPath(w));
    return w && windowPath(w);
  }
  function reveal(list: Win[]) {
    showAddress(visiblePath(list) ?? "/");
  }
  const [cue, setCue] = useState<WindowCue>();
  useLayoutEffect(() => {
    if (cue) return signalWindow(cue);
  }, [cue]);
  function activate(id: string) {
    const win = windows.find((w) => w.id === id);
    const kind = !win
      ? "open"
      : win.shade || win.hidden || id !== active
        ? "raise"
        : "repeat";
    setCue({ id, kind });
  }
  function focus(id: string) {
    if (active === id) return;
    const target = windows.find((w) => w.id === id);
    if (!target) return;
    setWindows((list) => raise(list, id));
    const path = windowPath(target);
    if (path) showAddress(path);
  }
  function home(restoreLayout = false) {
    const defaults = startWindows(
      items,
      new URL("/", location.href),
      area,
      phone
    );
    setWindows((list) => [
      ...list
        .filter((w) => !defaults.some((d) => d.id === w.id))
        .map((w) => ({ ...w, hidden: true })),
      ...defaults.map((d) => ({
        ...(restoreLayout ? d : (list.find((w) => w.id === d.id) ?? d)),
        hidden: false,
        shade: false,
        zoom: false,
        reader: false,
      })),
    ]);
  }
  function navigate(url: URL, fromHistory = false) {
    const id = destination(items, url);
    if (id === "home") {
      // Closing the last window with a URL can land on an existing "/" entry.
      // Refresh the address and metadata without restoring hidden or closed windows.
      if (visiblePath(windows)) home();
      else setWindows((list) => [...list]);
      return;
    }
    const item = id && items.get(id);
    if (!item) {
      location.assign(url.href);
      return;
    }
    setWindows((list) => {
      // A quick Back can arrive before the previous navigation has rendered.
      // Check the queued windows to preserve a reader already at this address.
      if (fromHistory) {
        const front = list.findLast((w) => !w.hidden);
        if (front?.href === url.pathname + url.search + url.hash)
          return raise(list, front.id);
      }
      let next = list;
      const companion = items.get(url.searchParams.get("with") ?? "");
      if (item.post && companion?.kind === "tool") {
        next = openWindow(next, item, area, geometry.current[item.id], url);
        next = openWindow(next, companion, area);
        return raise(phone ? next : arrange(next, area, "pair"), item.id);
      }
      return openWindow(list, item, area, geometry.current[item.id], url);
    });
  }
  function selectIcon(id: string) {
    setSelected(id);
    // Preview must keep the same target when a click transfers focus to it.
    select(id);
  }
  function open(id: string, url?: URL, replace = false) {
    if (
      document.activeElement instanceof HTMLElement &&
      document.activeElement.matches(".deskitem,.filelink,.contactsheet a")
    )
      document.activeElement.blur();
    setSelected("");
    if (id === "home") {
      address("/");
      home();
      return;
    }
    const item = items.get(id);
    if (!item) return;
    activate(id);
    if (item.path) {
      const target = url ?? new URL(item.path, location.href);
      address(target.href, replace);
      navigate(target);
      const latest = [id, ...recent.filter((k) => k !== id)].slice(0, 10);
      setRecent(latest);
      write("recent", latest);
    } else
      setWindows((list) => openWindow(list, item, area, geometry.current[id]));
    if (prefs.sound && !windows.some((w) => w.id === id && !w.hidden))
      void sounds.play("open");
  }
  function stepPhoto(id: string, nextId: string, playing: boolean) {
    const photo = items.get(nextId);
    if (!photo?.photo || !photo.path || id !== active || id === nextId) return;
    address(photo.path, true);
    setWindows((list) =>
      list
        .filter((w) => w.id !== nextId)
        .map((w) =>
          w.id === id
            ? { ...w, id: nextId, playing, href: photo.path, anchor: undefined }
            : w
        )
    );
  }
  function close(id: string) {
    const list = windows.filter((w) => w.id !== id);
    setWindows(list);
    if (active === id && items.get(id)?.path) {
      // Back would raise the last addressable window over Bookmarks or
      // Trash. These local folders have no URL of their own.
      const front = list.findLast((w) => !w.hidden);
      if (front && !windowPath(front)) address(visiblePath(list) ?? "/", true);
      else reveal(list);
    }
    if (prefs.sound) void sounds.play("close");
    if (phone) return;
    requestAnimationFrame(() => {
      const el =
        document.querySelector<HTMLElement>(".window.front .titlebar") ??
        document.querySelector<HTMLElement>(".deskitem.chosen") ??
        document.querySelector<HTMLElement>(".deskitem");
      el?.focus({ preventScroll: true });
    });
  }
  function command(action: string, id = active) {
    const windowEl = document.querySelector<HTMLElement>(".window.front");
    const target = id && items.get(id);
    const copy = (value: string, message = "Copied.") =>
      navigator.clipboard?.writeText(value).then(
        () => notify(message),
        () => prompt("Copy this text", value)
      ) ?? prompt("Copy this text", value);
    switch (action) {
      case "open":
        if (id) open(id);
        break;
      case "focus":
        if (id) {
          setSelected("");
          activate(id);
          focus(id);
          patch(id, { shade: false, hidden: false });
        }
        break;
      case "close":
        if (id) close(id);
        break;
      case "closeall":
        if (prefs.sound && active) void sounds.play("close");
        setWindows([]);
        address("/", true);
        break;
      case "tile":
      case "pair":
      case "cascade":
        setWindows((list) => arrange(list, area, action));
        break;
      case "reader":
      case "zoom":
      case "shade": {
        const w = windows.find((w) => w.id === id);
        if (w)
          patch(w.id, {
            zoom: false,
            reader: false,
            shade: false,
            [action]: !w[action],
          });
        break;
      }
      case "cycle": {
        const next = windows.find((w) => !w.hidden && w.id !== active);
        if (next) command("focus", next.id);
        break;
      }
      case "desktop":
        setWindows((list) => list.map((w) => ({ ...w, hidden: true })));
        address("/");
        break;
      case "reveal": {
        const list = windows.map((w) => ({ ...w, hidden: false }));
        setWindows(list);
        reveal(list);
        break;
      }
      case "info":
        open("info");
        patch("info", { selected: id });
        break;
      case "sort":
        if (current)
          patch(current.id, {
            sort: id,
            reverse:
              (current.sort ??
                (current.id === "writing" ? "date" : undefined)) === id &&
              !current.reverse,
          });
        break;
      case "view":
        if (active) patch(active, { view: id });
        break;
      case "bigger":
      case "smaller":
        if (current)
          patch(current.id, {
            fontSize: clamp(
              (current.fontSize ?? 17) + (action === "bigger" ? 1 : -1),
              minTextSize,
              maxTextSize
            ),
          });
        break;
      case "find": {
        const field = windowEl?.querySelector<HTMLInputElement>(
          'input[type="search"]'
        );
        if (current?.shade) patch(current.id, { shade: false });
        if (field) requestAnimationFrame(() => field.focus());
        else if (windowEl?.querySelector("[data-find]"))
          windowEl.querySelector<HTMLButtonElement>("[data-find]")?.click();
        else {
          open("writing");
          requestAnimationFrame(() =>
            document
              .querySelector<HTMLInputElement>(".front input[type=search]")
              ?.focus()
          );
        }
        break;
      }
      case "copy":
        if (target && target.path) {
          const url = new URL(location.href);
          const link =
            destination(items, url) === target.id
              ? url
              : new URL(target.path, url);
          void copy(link.href, "Copied link to " + target.name);
        }
        break;
      case "copytext": {
        const text = selectedText(windowEl);
        if (text) void copy(text);
        break;
      }
      case "selectall": {
        const note = windowEl?.querySelector("textarea");
        if (note) {
          note.focus();
          note.select();
        } else {
          const body = windowEl?.querySelector(".paper");
          if (body) getSelection()?.selectAllChildren(body);
        }
        break;
      }
      case "print":
        window.print();
        break;
      case "bookmark":
        if (target && target.path) {
          const key = target.id,
            marked = marks.bookmarks.includes(key);
          const next = {
            bookmarks: marked
              ? marks.bookmarks.filter((k) => k !== key)
              : [key, ...marks.bookmarks],
            trash: marked
              ? [key, ...marks.trash]
              : marks.trash.filter((k) => k !== key),
          };
          setMarks(next);
          write("bookmarks", next);
          notify(
            (marked ? "Moved to Trash · " : "Bookmark saved · ") + target.name
          );
        }
        break;
      case "empty":
        if (marks.trash.length) {
          const next = { ...marks, trash: [] };
          setMarks(next);
          write("bookmarks", next);
          if (prefs.sound) void sounds.play("empty");
        }
        break;
      case "floating":
        configure({ floating: !prefs.floating });
        break;
      case "reset": {
        const previous = geometry.current;
        const url = location.href;
        geometry.current = {};
        address("/");
        home(true);
        setIcons({});
        select(items.get("writing")?.members?.[0] ?? "");
        setMessage({
          text: "Layout restored.",
          undo() {
            geometry.current = previous;
            setWindows(windows);
            setIcons(icons);
            select(pick);
            if (url !== location.href) history.back();
            setMessage(undefined);
          },
        });
        break;
      }
      case "cleanup":
        setIcons({});
        break;
      case "plain": {
        write("standard", true);
        const url = new URL(location.href);
        url.searchParams.set("view", "page");
        location.assign(url.href);
        break;
      }
      case "sleep":
      case "boot":
        setVeil(action);
        break;
    }
  }
  function link(e: MouseEvent) {
    if (
      !(e.target instanceof Element) ||
      e.defaultPrevented ||
      e.button !== 0 ||
      e.ctrlKey ||
      e.shiftKey ||
      e.metaKey ||
      e.altKey
    )
      return;
    const a = e.target.closest("a");
    if (!a || (a.target && a.target !== "_self") || a.hasAttribute("download"))
      return;
    const url = new URL(a.href);
    if (url.origin !== location.origin && url.origin !== BASE_URL) return;
    if (url.searchParams.get("view") === "page") return;
    const local = new URL(
      url.pathname + url.search + url.hash,
      location.origin
    );
    const id = destination(items, local);
    if (!id) return;
    e.preventDefault();
    if (id === "home") {
      address(local.href);
      home();
    } else open(id, local);
  }
  useEffect(() => {
    const resize = () => setArea(viewport());
    const pointer = matchMedia("(pointer: coarse)");
    pointer.addEventListener("change", resize);
    window.addEventListener("resize", resize);
    return () => {
      pointer.removeEventListener("change", resize);
      window.removeEventListener("resize", resize);
    };
  }, []);
  const previousActive = useRef(active);
  useLayoutEffect(() => {
    const previous = previousActive.current;
    previousActive.current = active;
    if (!phone || previous === active) return;
    if (active) {
      const panel = document.querySelector(".window.front");
      if (!panel?.contains(document.activeElement))
        panel
          ?.querySelector<HTMLElement>(".titlebar")
          ?.focus({ preventScroll: true });
    } else {
      const icon =
        document.querySelector<HTMLElement>(
          `.deskitem[data-file="${previous}"]`
        ) ?? document.querySelector<HTMLElement>(".deskitem");
      icon?.focus();
    }
  }, [active, phone]);
  // A route update can render the desktop while the browser is dispatching
  // popstate. Keep the listener attached across renders.
  const historyChanged = useEffectEvent(() => {
    setMessage(undefined);
    navigate(new URL(location.href), true);
  });
  useEffect(() => {
    window.addEventListener("popstate", historyChanged);
    window.addEventListener("hashchange", historyChanged);
    return () => {
      window.removeEventListener("popstate", historyChanged);
      window.removeEventListener("hashchange", historyChanged);
    };
  }, []);
  useEffect(() => {
    const save = () => {
      snapshot(windows, pick);
      write("geometry", geometry.current);
    };
    const timeout = setTimeout(save, 250);
    const keyboard = (e: KeyboardEvent) => {
      if (
        e.target instanceof Element &&
        e.target.closest("input,textarea,select,[contenteditable=true]")
      )
        return;
      if (e.altKey && !e.ctrlKey && !e.metaKey) {
        const actions: Record<string, string> = {
          KeyW: "close",
          KeyF: "find",
          KeyT: "tile",
          Backslash: "cycle",
        };
        if (actions[e.code]) {
          e.preventDefault();
          setMessage(undefined);
          command(actions[e.code]);
        }
      } else if (e.key === "?" && !e.metaKey && !e.ctrlKey) {
        setMessage(undefined);
        open("help");
      }
    };
    window.addEventListener("pagehide", save);
    window.addEventListener("keydown", keyboard);
    return () => {
      clearTimeout(timeout);
      window.removeEventListener("pagehide", save);
      window.removeEventListener("keydown", keyboard);
    };
  });
  // SiteView replaces the exported main element when it mounts the desktop.
  // Retain its structured data only while showing the original document.
  const [entry] = useState(() => ({
    path: location.pathname,
    title: document.title,
    schemas: Array.from(
      document.querySelectorAll('main script[type="application/ld+json"]'),
      (script) => script.textContent
    ),
  }));
  const href = location.href;
  useLayoutEffect(() => {
    const url = new URL(href);
    const title = items.get(destination(items, url) ?? "")?.name;
    const canonical = new URL(url.pathname, BASE_URL);
    document
      .querySelector('link[rel="canonical"]')
      ?.setAttribute("href", canonical.href);
    document
      .querySelector('meta[property="og:url"]')
      ?.setAttribute("content", canonical.href);
    document.title =
      url.pathname === entry.path && !url.hash
        ? entry.title
        : url.pathname === "/" && !url.hash
          ? "Alex Leung | Software Engineer and Writer"
          : title
            ? title + " · Alex Leung"
            : "Alex Leung";
  }, [entry, href, items]);
  useEffect(() => {
    write("icons", icons);
  }, [icons]);
  useEffect(() => {
    if (!message) return;
    const timer = setTimeout(
      () => setMessage(undefined),
      message.undo ? 9000 : 1600
    );
    return () => clearTimeout(timer);
  }, [message]);
  useLayoutEffect(() => {
    if (!veil) return;
    const previous = document.activeElement;
    veilButton.current?.focus({ preventScroll: true });
    // Consume the dismissal key before a window or its shortcuts handle it.
    function dismiss(event: KeyboardEvent) {
      event.stopPropagation();
      if (!event.metaKey && !event.ctrlKey && !event.altKey)
        event.preventDefault();
      setVeil("");
    }
    window.addEventListener("keydown", dismiss, true);
    return () => {
      window.removeEventListener("keydown", dismiss, true);
      if (previous instanceof HTMLElement && previous.isConnected)
        previous.focus({ preventScroll: true });
    };
  }, [veil]);
  useEffect(() => {
    if (veil === "boot") {
      const controller = new AbortController();
      playWelcome(controller.signal);
      const timer = setTimeout(() => setVeil(""), welcomeDuration);
      return () => {
        controller.abort();
        clearTimeout(timer);
      };
    }
    if (!prefs.sleep || veil) return;
    let timer: number;
    function resetSleep() {
      clearTimeout(timer);
      timer = window.setTimeout(() => setVeil("sleep"), 180000);
    }
    const controller = new AbortController();
    const options = { signal: controller.signal, capture: true, passive: true };
    function watch(target: Document) {
      for (const event of ["pointermove", "pointerdown", "keydown", "wheel"])
        target.addEventListener(event, resetSleep, options);
    }
    // Input stays in the frame. Cover both running apps and new documents
    // loaded after the screen saver was enabled.
    const selector = "iframe[data-desktop-application]";
    function watchFrame(frame: HTMLIFrameElement) {
      if (frame.contentDocument) watch(frame.contentDocument);
    }
    resetSleep();
    watch(document);
    document.querySelectorAll<HTMLIFrameElement>(selector).forEach(watchFrame);
    document.addEventListener(
      "load",
      (e) => {
        if (e.target instanceof HTMLIFrameElement && e.target.matches(selector))
          watchFrame(e.target);
      },
      options
    );
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [prefs.sleep, veil]);
  const step = clamp((area.height - 13) / 9, 46, 94),
    rows = Math.max(2, Math.floor((area.height - 11) / step));
  return (
    <DesktopContext.Provider
      value={{
        items,
        windows,
        active,
        area,
        phone,
        clickSelects,
        iconsMoved: !phone && Object.keys(icons).length > 0,
        selectedIcon: selected,
        pick,
        select,
        open,
        close,
        stepPhoto,
        focus,
        patch,
        remember,
        command,
        ...marks,
        recent,
        prefs,
        configure,
        notify,
      }}
    >
      <main
        id="main-content"
        data-theme={prefs.theme}
        tabIndex={-1}
        className={
          "classic" +
          (active ? " has-front" : "") +
          (area.compact ? " compact" : "") +
          (prefs.floating ? " floating" : "") +
          (prefs.theme === "classic" && prefs.color ? " color" : "")
        }
        onClick={link}
        onClickCapture={(e) => {
          if (
            message &&
            e.target instanceof Element &&
            !e.target.closest("#toast")
          )
            setMessage(undefined);
        }}
      >
        {location.pathname === entry.path &&
          entry.schemas.map((schema, index) => (
            <script key={index} type="application/ld+json">
              {schema}
            </script>
          ))}
        <MenuBar />
        <div
          id="desk"
          onKeyDown={(e) => {
            const file = moveInGrid(e, ".deskitem");
            if (file) selectIcon(file);
          }}
          className={wallpaper + (!phone && step < 64 ? " tight" : "")}
          onPointerDown={(e) => {
            if (!(e.target instanceof Element && e.target.closest(".deskitem")))
              setSelected("");
          }}
          onFocusCapture={(e) => {
            if (e.target.closest(".window")) setSelected("");
          }}
        >
          {phone && !active && (
            <h1 className="welcome">
              <a href="/#about">
                <span className="welcome-cats">
                  <Cats small />
                </span>
                <span>
                  Alex Leung<small>alexleung.ca</small>
                </span>
              </a>
            </h1>
          )}
          {desktopIds.map((id, i) => {
            const item = items.get(id);
            if (!item) return null;
            const pos = icons[id] ?? {
              left:
                area.width -
                102 -
                (id === "trash" ? 0 : Math.floor(i / rows) * 93),
              top:
                id === "trash" ? area.height - step - 2 : 7 + (i % rows) * step,
            };
            const limit = (x: number, y: number) => ({
              left: clamp(x, 0, area.width - 97),
              top: clamp(y, 0, area.height - (step < 64 ? 46 : 62)),
            });
            const start = limit(pos.left, pos.top);
            const attrs = {
              inert: phone && !!active,
              "data-file": id,
              "aria-description":
                id === "trash" ? itemCount(marks.trash.length) : undefined,
              "data-click-selects": clickSelects ? "" : undefined,
              className: "deskitem" + (id === selected ? " chosen" : ""),
              style: phone ? undefined : start,
              onPointerDown: (e: React.PointerEvent<HTMLElement>) => {
                moved.current = false;
                if (
                  phone ||
                  e.button !== 0 ||
                  e.ctrlKey ||
                  e.metaKey ||
                  e.shiftKey ||
                  e.altKey
                )
                  return;
                let point = start;
                drag(
                  e,
                  (x, y) => {
                    if (Math.hypot(x, y) < 4 && !moved.current) return;
                    moved.current = true;
                    point = limit(start.left + x, start.top + y);
                    setIcons((old) => ({ ...old, [id]: point }));
                  },
                  () => {
                    if (moved.current && prefs.snap)
                      setIcons((old) => ({
                        ...old,
                        [id]: limit(
                          area.width -
                            102 -
                            Math.round((area.width - 102 - point.left) / 93) *
                              93,
                          7 + Math.round((point.top - 7) / step) * step
                        ),
                      }));
                  }
                );
              },
              onClick: (e: MouseEvent) => {
                if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
                e.preventDefault();
                if (moved.current && e.detail) {
                  moved.current = false;
                  return;
                }
                if (clickSelects && e.detail === 1) {
                  if (e.currentTarget instanceof HTMLElement)
                    e.currentTarget.focus({ preventScroll: true });
                  selectIcon(id);
                  notify("Double-click to open " + item.name);
                } else open(id);
              },
            };
            const label = (
              <>
                <Icon name={item.icon} size={step < 64 ? 27 : 40} />
                <span>{item.name}</span>
              </>
            );
            return item.path ? (
              <a key={id} {...attrs} href={item.path} draggable={false}>
                {label}
              </a>
            ) : (
              <button key={id} {...attrs}>
                {label}
              </button>
            );
          })}
          {/* Change stacking via z-index only. Moving a live iframe reloads its document. */}
          {[...windows]
            .sort((a, b) => a.id.localeCompare(b.id))
            .map((win) => {
              const item = items.get(win.id);
              if (!item) return null;
              const Panel = surface(item);
              return <Panel key={item.id} item={item} win={win} />;
            })}
        </div>
        <div id="toast" role="status" className={message ? "show" : ""}>
          {message?.text}
          {message?.undo && (
            <button className="push" onClick={message.undo}>
              Undo
            </button>
          )}
        </div>
        {veil && (
          <button
            id="veil"
            ref={veilButton}
            className={veil === "sleep" ? "asleep" : "startup " + wallpaper}
            onClick={() => setVeil("")}
          >
            <span>
              <Icon name="mac" size={72} />
              {veil === "sleep" ? (
                "Alex’s Desktop"
              ) : (
                <>
                  <strong>Welcome to Alex’s Desktop</strong>
                  {(prefs.theme === "system7" ||
                    prefs.theme === "platinum") && (
                    <span className="bootmeter" aria-hidden="true">
                      <span
                        style={{ animationDuration: welcomeDuration + "ms" }}
                      />
                    </span>
                  )}
                </>
              )}
            </span>
          </button>
        )}
      </main>
    </DesktopContext.Provider>
  );
}
