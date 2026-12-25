import {
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";

import { useDesktop } from "./context";
import { Icon } from "./Icon";
import { desktopIds, folderView, isPostFolder } from "./items";
import { selectedText } from "./navigation";
import { maxTextSize, minTextSize, supportsColumns } from "./windows";

type Menu = {
  name: string;
  x: number;
  y: number;
  target?: string;
  canCopy?: boolean;
};
type Entry = {
  label: string;
  action: string;
  id?: string;
  checked?: boolean;
  disabled?: boolean;
};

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
    selectedIcon,
    iconsMoved,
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
  const visible = windows.filter((w) => !w.hidden);
  const canArrange = visible.length > 1;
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
      node.querySelector<HTMLElement>(".menuaction:not(:disabled)")?.focus();
  }, [menu]);
  function entries(name: string): (Entry | null)[] {
    const row = (
      action: string,
      label: string,
      id?: string,
      checked = false,
      disabled = false
    ) => ({ action, label, id, checked, disabled });
    const option = (action: string, label: string, disabled: boolean) => ({
      action,
      label,
      disabled,
    });
    const launch = (id: string, label?: string) =>
      row("open", label ?? items.get(id)?.name ?? id, id, id === active);
    const entries = (keys: string[]) => keys.map((k) => launch(k));
    const target =
      menu?.target ??
      (active === "preview"
        ? pick
        : active === "info"
          ? current?.selected
          : active);
    const switcher = [
      option("desktop", "Show Desktop", !active),
      option(
        "reveal",
        phone ? "Restore Hidden Windows" : "Show All Windows",
        visible.length === windows.length
      ),
      null,
      ...windows
        .slice()
        .reverse()
        .map((w) =>
          row("focus", items.get(w.id)?.name ?? "", w.id, w.id === active)
        ),
    ];
    const file = items.get(target ?? "");
    const canSearch = item?.kind === "folder" || !!item?.post;
    const columns = current && supportsColumns(current, area, phone);
    const view = item && folderView(item, current?.view);
    const activeView = !columns && view === "columns" ? "list" : view;
    const size = current?.fontSize ?? 17;
    const cleanup = option("cleanup", "Clean Up Icons", !iconsMoved);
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
          ...desktopIds
            .slice(0, -1)
            .map((id) =>
              launch(id, id === "writing" ? "All writing" : undefined)
            ),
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
          ...(file !== item && item?.kind === "folder" && item.path
            ? [row("copy", "Copy Folder Link", item.id)]
            : []),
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
          option("copytext", "Copy Selection", !menu?.canCopy),
          option(
            "selectall",
            "Select All",
            !!current?.shade ||
              !(
                item?.post || ["contact", "now", "notes"].includes(active ?? "")
              )
          ),
          row("find", canSearch ? "Find…" : "Search Writing…"),
          null,
          ...entries(["saved", "trash"]),
        ];
      case "View":
        return [
          ...(item?.kind === "folder"
            ? [
                ...(columns
                  ? ["list", "icons", "columns"]
                  : ["list", "icons"]
                ).map((v) => row("view", "As " + v, v, activeView === v)),
                row("open", "Show Preview", "preview", false, !pick),
                ...(isPostFolder(item)
                  ? ["name", "date", "length"]
                  : ["name", "kind"]
                ).map((key) => {
                  const sorted =
                    current?.sort === key ||
                    (!current?.sort && item.id === "writing" && key === "date");
                  return row(
                    "sort",
                    "Sort by " +
                      key +
                      (sorted ? (current?.reverse ? " ▴" : " ▾") : ""),
                    key,
                    sorted
                  );
                }),
                null,
              ]
            : []),
          ...(item?.post
            ? [
                row("reader", "Reader View", item.id, current?.reader),
                option("bigger", "Larger Text", size >= maxTextSize),
                option("smaller", "Smaller Text", size <= minTextSize),
                null,
              ]
            : []),
          option("desktop", "Show Desktop", !active),
          cleanup,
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
                option("cycle", "Next Window", !canArrange),
                option("pair", "Tile Front Two", !canArrange),
                option("tile", "Tile Windows", !canArrange),
                option("cascade", "Cascade Windows", !canArrange),
                null,
              ]
            : []),
          ...switcher,
          null,
          row("reset", "Restore Layout"),
        ];
      case "Special":
        return [
          cleanup,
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
          : [launch("disk"), launch("apps"), cleanup, launch("prefs")];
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
    const target =
      name === "File"
        ? selectedIcon || (item?.kind === "folder" && pick) || undefined
        : undefined;
    const canCopy =
      name === "Edit" &&
      !!selectedText(document.querySelector(".window.front"));
    setMenu({ name, x: r.left, y: r.bottom, target, canCopy });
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
        {button("Finder", "Finder", "appmenu")}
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
        {/* Keep Switch links available on first render. Key each menu so
            closing it cannot repurpose an anchor before native navigation. */}
        <div
          key={menu?.name ?? "Switch"}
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
                ? entry.action === "newtab" && entry.id === active
                  ? (current?.href ?? items.get(entry.id)?.path)
                  : items.get(entry.id)?.path
                : undefined;
            const label = (
              <>
                <i aria-hidden="true">{entry.checked ? "✓" : ""}</i>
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
                aria-current={entry.checked || undefined}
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
                aria-current={entry.checked || undefined}
                className="menuaction"
                disabled={
                  entry.disabled || (entry.action === "empty" && !trash.length)
                }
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
