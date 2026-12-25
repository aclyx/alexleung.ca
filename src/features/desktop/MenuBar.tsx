import {
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";

import { RADIO } from "@/constants/radio";

import { useDesktop } from "./context";
import { Icon } from "./Icon";
import { desktopIds, isPostFolder } from "./items";

type Menu = { name: string; x: number; y: number; target?: string };
type Entry = { label: string; action: string; id?: string; checked?: boolean };

function Clock() {
  const [date, setDate] = useState(() => new Date());
  useEffect(() => {
    const timer = setInterval(() => setDate(new Date()), 10000);
    return () => clearInterval(timer);
  }, []);
  return (
    <time>
      {date.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" })}
    </time>
  );
}
export function MenuBar() {
  const {
    items,
    windows,
    active,
    area,
    phone,
    prefs,
    pick,
    configure,
    command,
    bookmarks,
    trash,
    recent,
  } = useDesktop();
  const [menu, setMenu] = useState<Menu>();
  const popover = useRef<HTMLDivElement>(null),
    origin = useRef<HTMLElement | null>(null);
  const item = items.get(active ?? ""),
    current = windows.find((w) => w.id === active);
  const app =
    item?.kind === "tool" || item?.kind === "game"
      ? item.id === RADIO.id
        ? item.name
        : "Applications"
      : item?.kind === "photo" || active === "photos"
        ? "Photos"
        : item?.kind === "accessory"
          ? item.name
          : item?.kind === "post" ||
              item?.kind === "page" ||
              item?.kind === "reference"
            ? "Reader"
            : "Finder";
  useEffect(() => {
    function click(e: Event) {
      if (e.target instanceof Element && !e.target.closest("#menus,#top"))
        setMenu(undefined);
    }
    function context(e: MouseEvent) {
      if (
        !(e.target instanceof Element) ||
        !e.target.closest("#desk") ||
        (e.target.closest("a,button,input,textarea,.paper,iframe") &&
          !e.target.closest("[data-file]"))
      )
        return;
      e.preventDefault();
      setMenu({
        name: "Context",
        x: e.clientX,
        y: e.clientY,
        target: e.target.closest<HTMLElement>("[data-file]")?.dataset.file,
      });
    }
    function close() {
      setMenu(undefined);
    }
    document.addEventListener("pointerdown", click);
    document.addEventListener("contextmenu", context);
    window.addEventListener("blur", close);
    return () => {
      document.removeEventListener("pointerdown", click);
      document.removeEventListener("contextmenu", context);
      window.removeEventListener("blur", close);
    };
  }, []);
  useLayoutEffect(() => {
    const node = popover.current;
    if (!menu || !node) return;
    node.style.left =
      Math.max(0, Math.min(menu.x, innerWidth - node.offsetWidth - 5)) + "px";
    node.style.top =
      Math.max(0, Math.min(menu.y, innerHeight - node.offsetHeight - 5)) + "px";
    if (document.activeElement?.matches(":focus-visible"))
      node.querySelector<HTMLElement>(".menuaction")?.focus();
  }, [menu]);
  function entries(name: string): (Entry | null)[] {
    const row = (
      action: string,
      label: string,
      id?: string,
      checked = false
    ) => ({ action, label, id, checked });
    const launch = (id: string, label?: string) =>
      row("open", label ?? items.get(id)?.name ?? id, id);
    const entries = (keys: string[]) => keys.map((k) => launch(k));
    const target =
      menu?.target ??
      (active === "preview"
        ? pick
        : active === "info"
          ? current?.selected
          : active);
    const switcher = [
      row("desktop", "Show Desktop"),
      row("reveal", "Show All Windows"),
      null,
      ...windows
        .slice()
        .reverse()
        .map((w) =>
          row("focus", items.get(w.id)?.name ?? "", w.id, w.id === active)
        ),
    ];
    const file = items.get(target ?? "");
    const info = file
      ? [
          row("info", "Get Info", file.id),
          ...(file.path
            ? [
                row("newtab", "Open in New Tab", file.id),
                row("copy", "Copy Link", file.id),
                row(
                  "bookmark",
                  bookmarks.includes(file.id)
                    ? "Remove Bookmark"
                    : "Save Bookmark",
                  file.id
                ),
              ]
            : []),
        ]
      : [];
    switch (name) {
      case "System":
        return [
          launch("system", "About This Desktop…"),
          launch("about", "About Alex…"),
          null,
          ...entries(["prefs", "calc", "notes", "sketch"]),
          null,
          ...entries(["now", "contact", "help"]),
          row("plain", "Use standard site"),
        ];
      case "Finder":
        return [
          ...entries(desktopIds.slice(0, -1)),
          null,
          ...entries(["selected", "topics", "series", "help"]),
        ];
      case "File":
        return [
          launch("disk", "Open Alex HD"),
          launch("writing", "Open Writing"),
          launch("apps", "Open Applications"),
          launch("saved", "Open Bookmarks"),
          ...(file && file !== item ? [launch(file.id, "Open Selection")] : []),
          null,
          ...info,
          ...(item?.post ? [row("print", "Print…")] : []),
          ...(active ? [row("close", "Close Window")] : []),
          ...(windows.length ? [row("closeall", "Close All")] : []),
          null,
          ...recent
            .slice(0, 5)
            .filter((id) => items.has(id))
            .map((id) => launch(id, "Recent · " + items.get(id)?.name)),
        ];
      case "Edit":
        return [
          row("copytext", "Copy Selection"),
          row("selectall", "Select All"),
          row("find", "Find…"),
          null,
          ...entries(["saved", "trash"]),
        ];
      case "View":
        return [
          ...(item?.kind === "folder"
            ? [
                ...["list", "icons", "columns"].map((v) =>
                  row("view", "As " + v, v, current?.view === v)
                ),
                launch("preview", "Show Preview"),
                ...(isPostFolder(item)
                  ? ["name", "date", "length"]
                  : ["name", "kind"]
                ).map((key) => row("sort", "Sort by " + key, key)),
                null,
              ]
            : []),
          ...(item?.post
            ? [
                row("reader", "Reader View", item.id, current?.reader),
                row("bigger", "Larger Text"),
                row("smaller", "Smaller Text"),
                null,
              ]
            : []),
          row("desktop", "Show Desktop"),
          row("cleanup", "Clean Up Icons"),
          launch("prefs", "Desktop Settings…"),
        ];
      case "Window":
        return [
          ...(area.compact
            ? [
                row(
                  "floating",
                  phone ? "Use Floating Windows" : "Use One Window at a Time"
                ),
                null,
              ]
            : []),
          ...(!phone && current
            ? [
                row("zoom", current.zoom ? "Restore Size" : "Zoom Window"),
                row(
                  "shade",
                  current.shade ? "Expand Window" : "Collapse Window"
                ),
                row("cycle", "Next Window"),
                row("pair", "Tile Front Two"),
                row("tile", "Tile Windows"),
                row("cascade", "Cascade Windows"),
                null,
              ]
            : []),
          ...switcher,
          null,
          row("reset", "Restore Layout"),
        ];
      case "Special":
        return [
          row("cleanup", "Clean Up Icons"),
          row("empty", "Empty Trash"),
          null,
          row("boot", "Welcome Screen"),
          row("sleep", "Sleep"),
          row("reset", "Restore Layout"),
        ];
      case "Help":
        return [
          launch("help", "Using the Desktop"),
          launch("system"),
          launch("contact"),
        ];
      case "Context":
        return menu?.target
          ? [launch(menu.target, "Open"), ...info]
          : [
              launch("disk"),
              launch("apps"),
              row("cleanup", "Clean Up Icons"),
              launch("prefs"),
            ];
      default:
        return [
          ...switcher,
          null,
          ...entries(
            ["disk", "apps", "help"].filter(
              (id) => !windows.some((w) => w.id === id)
            )
          ),
          null,
          ...entries(
            (items.get("apps")?.members ?? []).filter(
              (id) => items.get(id)?.path && !windows.some((w) => w.id === id)
            )
          ),
        ];
    }
  }
  function toggle(name: string, el: HTMLElement) {
    if (menu?.name === name) {
      setMenu(undefined);
      return;
    }
    const r = el.getBoundingClientRect();
    origin.current = el;
    // Use the visible selection, including the first result after a search.
    const target =
      name === "File"
        ? document.querySelector<HTMLElement>(
            '.deskitem.chosen, .front .filelink[aria-selected="true"]'
          )?.dataset.file
        : undefined;
    setMenu({ name, x: r.left, y: r.bottom, target });
  }
  function button(
    name: string,
    content: ReactNode = name,
    className = "mn" + name
  ) {
    return (
      <button
        key={name}
        className={className}
        aria-label={name}
        aria-haspopup="menu"
        aria-expanded={menu?.name === name}
        data-menu={name}
        onClick={(e) => toggle(name, e.currentTarget)}
        onPointerEnter={(e) => {
          if (e.pointerType === "mouse" && menu && menu.name !== name)
            toggle(name, e.currentTarget);
        }}
        onKeyDown={(e) => {
          if (e.key === "ArrowDown") {
            e.preventDefault();
            toggle(name, e.currentTarget);
          }
        }}
      >
        {content}
      </button>
    );
  }
  return (
    <div
      onKeyDown={(e) => {
        if (!menu) return;
        const choices = Array.from(
          popover.current?.querySelectorAll<HTMLElement>(
            ".menuaction:not(:disabled)"
          ) ?? []
        );
        const i = choices.findIndex((el) => el === document.activeElement);
        if (e.key === "Escape" || e.key === "Tab") {
          setMenu(undefined);
          origin.current?.focus();
          return;
        }
        if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
          const tabs = Array.from(
            document.querySelectorAll<HTMLElement>("[data-menu]")
          ).filter((n) => n.offsetWidth);
          const next =
            tabs[
              (tabs.findIndex((n) => n === origin.current) +
                (e.key === "ArrowLeft" ? -1 : 1) +
                tabs.length) %
                tabs.length
            ];
          if (next?.dataset.menu) toggle(next.dataset.menu, next);
        }
        if (e.key === "ArrowDown" || e.key === "ArrowUp") {
          e.preventDefault();
          choices[
            (i + (e.key === "ArrowUp" ? -1 : 1) + choices.length) %
              choices.length
          ]?.focus();
        }
      }}
    >
      <header id="top">
        {button("System", <Icon name="cat" size={24} />, "sys")}
        {button("Finder", app, "appmenu")}
        {["File", "Edit", "View", "Window", "Special", "Help"].map((k) =>
          button(k)
        )}
        <div className="spacer" />
        <button
          className="speaker"
          aria-label="Desktop sounds"
          aria-pressed={prefs.sound}
          title={prefs.sound ? "Mute desktop sounds" : "Turn on desktop sounds"}
          onClick={() => {
            configure({ sound: !prefs.sound });
            setMenu(undefined);
          }}
        >
          <Icon name={prefs.sound ? "sound" : "silent"} size={23} />
        </button>
        <Clock />
        {button(
          "Switch",
          <>
            <Icon name={item?.icon ?? "mac"} size={24} />
            <span>▾</span>
          </>,
          "switcher"
        )}
      </header>
      <div id="menus">
        {/* Keep the application links available before the first interaction. */}
        <div
          hidden={!menu}
          role="menu"
          aria-label={menu?.name ?? "Switch"}
          className="dropdown"
          ref={popover}
        >
          {entries(menu?.name ?? "Switch").map((entry, i) => {
            if (!entry) return <hr key={i} />;
            const link =
              (entry.action === "open" || entry.action === "newtab") && entry.id
                ? items.get(entry.id)?.path
                : undefined;
            const label = (
              <>
                <i>{entry.checked ? "✓" : ""}</i>
                <span>{entry.label}</span>
              </>
            );
            const trigger = () => {
              setMenu(undefined);
              command(entry.action, entry.id);
            };
            return link ? (
              <a
                key={i}
                role="menuitem"
                className="menuaction"
                href={link}
                target={entry.action === "newtab" ? "_blank" : undefined}
                rel={entry.action === "newtab" ? "noopener" : undefined}
                onClick={(e) => {
                  if (entry.action === "newtab") {
                    setMenu(undefined);
                    return;
                  }
                  if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
                  e.preventDefault();
                  trigger();
                }}
              >
                {label}
              </a>
            ) : (
              <button
                key={i}
                role="menuitem"
                className="menuaction"
                disabled={entry.action === "empty" && !trash.length}
                onClick={trigger}
              >
                {label}
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
