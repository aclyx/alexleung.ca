import {
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  type MouseEvent,
  type ReactNode,
} from "react";
import { preload } from "react-dom";

import { trackHomeSectionView } from "@/lib/analytics";
import { formatIsoDateForDisplay } from "@/lib/date";

import { useDesktop, type ContentProps } from "./context";
import { loadArticle } from "./documents";
import { Icon } from "./Icon";
import { folderView, isPostFolder, itemCount, type Item } from "./items";
import { isArrowKey, moveInGrid } from "./navigation";
import { Window } from "./Window";
import { supportsColumns } from "./windows";

let searchIndex: Promise<Record<string, string>> | undefined;
function matchesKind(file: Item, term: string) {
  const plural = file.kind === "accessory" ? "accessories" : file.kind + "s";
  return term === file.kind || term === plural;
}

export function FileLink({
  item,
  children,
  className = "",
  onSelect,
  selected,
}: {
  item: Item;
  children?: ReactNode;
  className?: string;
  onSelect?: () => void;
  selected?: boolean;
}) {
  const { open, clickSelects } = useDesktop();
  const timer = useRef<number | undefined>(undefined);
  function cancelPrefetch() {
    window.clearTimeout(timer.current);
  }
  useEffect(() => cancelPrefetch, []);
  function schedulePrefetch() {
    cancelPrefetch();
    if (item.post) timer.current = window.setTimeout(prefetch, 150);
  }
  function prefetch() {
    cancelPrefetch();
    if (!item.post || !item.path) return;
    // The reader retries on open if a speculative request failed.
    void loadArticle(item.path).catch(() => {});
    const { cover } = item.post;
    const { connection }: Navigator & { connection?: { saveData?: boolean } } =
      navigator;
    if (cover && !connection?.saveData)
      preload(cover.src, {
        as: "image",
        imageSrcSet: cover.srcSet,
        imageSizes: cover.sizes,
        fetchPriority: "low",
      });
  }
  function click(e: MouseEvent<HTMLElement>) {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button !== 0)
      return;
    e.preventDefault();
    if (onSelect && e.detail === 1) {
      onSelect();
      if (clickSelects) {
        e.currentTarget.focus({ preventScroll: true });
        return;
      }
    }
    open(item.id);
  }
  const attrs = {
    className,
    onClick: click,
    "data-file": item.id,
    "aria-description":
      item.id === "trash" ? itemCount(item.members?.length ?? 0) : undefined,
    "data-click-selects": onSelect && clickSelects ? "" : undefined,
    "aria-selected": onSelect ? selected : undefined,
    role: onSelect ? "option" : undefined,
  };
  return item.path ? (
    <a
      href={item.path}
      {...attrs}
      draggable={false}
      onFocus={schedulePrefetch}
      onBlur={cancelPrefetch}
      onMouseDown={(event) => {
        if (event.button === 0) prefetch();
      }}
      onPointerEnter={(event) => {
        if (event.pointerType === "mouse") schedulePrefetch();
      }}
      onPointerLeave={cancelPrefetch}
    >
      {children ?? item.name}
    </a>
  ) : (
    <button {...attrs}>{children ?? item.name}</button>
  );
}
function Snippet({ item }: { item?: Item }) {
  return item ? (
    <div className="snippet">
      <h2>{item.name}</h2>
      <p>
        {item.detail ?? (item.members ? itemCount(item.members.length) : "")}
      </p>
    </div>
  ) : (
    <p>Select an item to preview it.</p>
  );
}
export function Preview(props: ContentProps) {
  const { pick, items, windows, command } = useDesktop();
  const file = items.get(
    props.item.id === "info" ? (props.win.selected ?? pick) : pick
  );
  const apps = items.get("apps");
  const parent =
    file && apps?.members?.includes(file.id)
      ? apps
      : items.get(file?.parent || "disk");
  if (props.item.id === "info" && file) {
    return (
      <Window
        {...props}
        footer={
          <>
            {file.path && (
              <button onClick={() => command("copy", file.id)}>
                Copy Link
              </button>
            )}
            <FileLink item={file} className="push primary">
              Open
            </FileLink>
          </>
        }
      >
        <div className="infoinside">
          <div>
            <Icon name={file.icon} size={40} />
            <h2>{file.name}</h2>
          </div>
          <dl className="mt-4">
            <dt>Kind</dt>
            <dd>{file.kind}</dd>
            {parent && parent.id !== file.id && (
              <>
                <dt>Where</dt>
                <dd>
                  <FileLink item={parent} />
                </dd>
              </>
            )}
            {file.post && (
              <>
                <dt>Published</dt>
                <dd>{formatIsoDateForDisplay(file.post.date)}</dd>
                <dt>Reading time</dt>
                <dd>{file.post.minutes} min</dd>
                <dt>Topics</dt>
                <dd>
                  {file.post.tags.map((tag) => {
                    const topic = items.get("tag-" + tag);
                    return (
                      topic && (
                        <div key={tag}>
                          <FileLink item={topic} />
                        </div>
                      )
                    );
                  })}
                </dd>
              </>
            )}
            {file.photo && (
              <>
                <dt>Collection</dt>
                <dd>{file.photo.album}</dd>
              </>
            )}
            {file.path && (
              <>
                <dt>Address</dt>
                <dd>
                  <FileLink item={file}>{file.path}</FileLink>
                </dd>
              </>
            )}
          </dl>
        </div>
      </Window>
    );
  }
  return (
    <Window {...props} footer={<span>{parent?.name}</span>}>
      <div className="inside-preview">
        <Snippet item={file} />
        {file && (
          <div className="snippetfoot">
            <small>
              {file.post
                ? formatIsoDateForDisplay(file.post.date) +
                  " · " +
                  file.post.minutes +
                  " min"
                : file.kind}
            </small>
            <FileLink item={file} className="primary push">
              {windows.some((w) => w.id === file.id) ? "Show" : "Open"}
            </FileLink>
          </div>
        )}
      </div>
    </Window>
  );
}
export function Finder(props: ContentProps) {
  const { item, win } = props;
  const {
    items,
    patch,
    select,
    open,
    command,
    trash,
    active,
    selectedIcon,
    clickSelects,
    phone,
    area,
  } = useDesktop();
  const bookmarkFolder = item.id === "saved" || item.id === "trash";
  const posts = isPostFolder(item);
  const columns = supportsColumns(win, area, phone);
  const view =
    !columns && win.view === "columns" ? "list" : folderView(item, win.view);
  const rowActions = bookmarkFolder && !clickSelects && view === "list";
  const markAction = item.id === "trash" ? "Restore" : "Remove";
  const [query, setQuery] = useState(""),
    [index, setIndex] = useState<Record<string, string>>({});
  const field = useRef<HTMLInputElement>(null);
  const viewed = useRef(false);
  useEffect(() => {
    if (active !== item.id || win.shade || viewed.current) return;
    if (item.id !== "writing" && item.id !== "apps") return;
    function visible() {
      if (document.hidden || viewed.current) return;
      viewed.current = true;
      trackHomeSectionView(item.id === "writing" ? "writing" : "tools");
    }
    // The standard page and Google tag finish mounting before the first frame.
    const frame = requestAnimationFrame(visible);
    document.addEventListener("visibilitychange", visible);
    return () => {
      cancelAnimationFrame(frame);
      document.removeEventListener("visibilitychange", visible);
    };
  }, [active, item.id, win.shade]);
  const term = query.toLowerCase().trim();
  const keys =
    item.id === "disk" && term
      ? [...items.keys()].filter(
          (k) => !["disk", "preview", "info"].includes(k)
        )
      : (item.members ?? []);
  const hasPosts = keys.some((key) => items.get(key)?.post);
  useEffect(() => {
    if (!term || !hasPosts) return;
    searchIndex ??= fetch("/desktop-search.json").then((r) => {
      if (!r.ok) throw Error();
      return r.json();
    });
    searchIndex.then(setIndex).catch(() => {
      searchIndex = undefined;
    });
  }, [term, hasPosts]);
  const parts = term.split(/\s+/);
  const files = keys.flatMap((k) => {
    const file = items.get(k);
    if (!file) return [];
    if (!term) return [file];
    const text = [
      file.name,
      file.detail,
      file.post?.series,
      file.post?.tags?.join(" "),
      index[k],
    ]
      .join(" ")
      .toLowerCase();
    return parts.every((word) => matchesKind(file, word) || text.includes(word))
      ? [file]
      : [];
  });
  if (win.sort)
    files.sort((a, b) => {
      const diff =
        win.sort === "date"
          ? (b.post?.date ?? "").localeCompare(a.post?.date ?? "")
          : win.sort === "length"
            ? (a.post?.minutes ?? 0) - (b.post?.minutes ?? 0)
            : win.sort === "kind"
              ? a.kind.localeCompare(b.kind)
              : a.name.localeCompare(b.name);
      return win.reverse ? -diff : diff;
    });
  else if (term)
    files.sort(
      (a, b) => Number(matchesKind(b, term)) - Number(matchesKind(a, term))
    );
  const chosen =
    files.find((f) => f.id === win.selected) ??
    (item.id === "writing" ||
    (query && !rowActions) ||
    view === "columns" ||
    (bookmarkFolder && !clickSelects && !rowActions)
      ? files[0]
      : undefined);
  // Search, sorting and removing a bookmark can all change the visible
  // selection without a click. Keep the separate Preview window in sync.
  const choice = chosen?.id ?? "";
  useLayoutEffect(() => {
    if (active === item.id && !selectedIcon) select(choice);
  }, [active, item.id, choice, select, selectedIcon]);

  function choose(file: Item) {
    patch(item.id, { selected: file.id });
    select(file.id);
  }
  function sort(by: string, label: string) {
    return (
      <button className={by} onClick={() => command("sort", by)}>
        {label}
        {win.sort === by ? (win.reverse ? " ▴" : " ▾") : ""}
      </button>
    );
  }
  const parent = items.get(item.parent ?? "");
  const grid = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (active !== item.id || win.shade || rowActions) return;
    function navigate(e: KeyboardEvent) {
      if (
        e.defaultPrevented ||
        !isArrowKey(e) ||
        !grid.current ||
        !(e.target instanceof HTMLElement)
      )
        return;
      if (e.target !== document.body && !grid.current.contains(e.target))
        return;
      const option =
        e.target.closest<HTMLElement>('[role="option"]') ??
        grid.current.querySelector<HTMLElement>('[aria-selected="true"]');
      e.preventDefault();
      if (view !== "icons" && e.key === "ArrowLeft") {
        if (parent) open(parent.id);
        return;
      }
      if (!option) {
        grid.current.querySelector<HTMLElement>('[role="option"]')?.focus();
        choose(files[0]);
        return;
      }
      if (view !== "icons" && e.key === "ArrowRight") {
        option.click();
        return;
      }
      const key = moveInGrid(e, '[role="option"]', option);
      const next = key && items.get(key);
      if (next) choose(next);
    }
    window.addEventListener("keydown", navigate);
    return () => window.removeEventListener("keydown", navigate);
  });
  const shortcuts = posts
    ? ["series", "topics", "saved"]
    : item.id === "saved"
      ? ["trash"]
      : item.id === "disk"
        ? []
        : ["disk"];
  const toolbar = (
    <>
      <div className="findbar">
        {parent && (
          <FileLink item={parent} className="parent">
            <span aria-label={"Go to " + parent.name}>↑</span>
          </FileLink>
        )}
        <label className="searchbox">
          <Icon name="search" size={18} />
          <input
            type="search"
            ref={field}
            placeholder={"Search " + item.name}
            aria-label={"Search " + item.name}
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              patch(item.id, { selected: undefined });
            }}
            onKeyDown={(e) => {
              if (e.key === "Enter" && chosen) open(chosen.id);
              if (e.key === "Escape") setQuery("");
            }}
          />
        </label>
        <div className="views">
          {(columns ? ["list", "icons", "columns"] : ["list", "icons"]).map(
            (v) => (
              <button
                key={v}
                aria-label={v + " view"}
                aria-pressed={v === view}
                onClick={() => patch(item.id, { view: v })}
              >
                <i className={"v-" + v} />
              </button>
            )
          )}
        </div>
      </div>
      <div className="headrow">
        <span>{itemCount(files.length)}</span>
        <div>
          {item.id === "trash" ? (
            <button disabled={!trash.length} onClick={() => command("empty")}>
              Empty Trash
            </button>
          ) : (
            shortcuts.map((key) => {
              const child = items.get(key);
              return child && <FileLink key={key} item={child} />;
            })
          )}
        </div>
      </div>
      {view !== "icons" && (
        <div className="filelabels">
          <div className="columnhead">
            {sort("name", "Name")}
            {view === "list" &&
              (posts ? (
                <>
                  {sort("length", "Read")}
                  {sort("date", "Date")}
                </>
              ) : (
                sort("kind", "Kind")
              ))}
          </div>
        </div>
      )}
    </>
  );
  const footer = rowActions ? (
    <span>Tap a title to open</span>
  ) : (
    <div className="finderstatus">
      <div>
        <button
          className="push"
          disabled={!chosen}
          onClick={() => command("info", chosen?.id)}
        >
          Info
        </button>
        {bookmarkFolder ? (
          <button
            className="push"
            disabled={!chosen}
            onClick={() => command("bookmark", chosen?.id)}
          >
            {markAction}
          </button>
        ) : (
          <button
            className="push"
            disabled={!chosen}
            onClick={() => {
              if (chosen) select(chosen.id);
              open("preview");
            }}
          >
            Preview
          </button>
        )}
      </div>
      {clickSelects && chosen && (
        <span className="openhint">Double-click to open</span>
      )}
      {chosen ? (
        <FileLink className="push primary" item={chosen}>
          Open
        </FileLink>
      ) : (
        <button className="push primary" disabled>
          Open
        </button>
      )}
    </div>
  );
  return (
    <Window
      {...props}
      toolbar={toolbar}
      footer={footer}
      className={"files " + view}
    >
      {files.length ? (
        <div
          role={rowActions ? "group" : "listbox"}
          className="filegrid"
          aria-label={item.name}
          ref={grid}
        >
          {files.map((file) => {
            const link = (
              <FileLink
                onSelect={rowActions ? undefined : () => choose(file)}
                key={file.id}
                item={file}
                selected={chosen === file}
                className="filelink"
              >
                <Icon name={file.icon} size={view === "icons" ? 40 : 20} />
                <span>{file.name}</span>
                {view === "list" &&
                  (posts && file.post ? (
                    <>
                      <small className="mins">{file.post.minutes} min</small>
                      <small className="date">
                        {new Date(file.post.date).toLocaleDateString("en-US", {
                          month: "short",
                          day: "numeric",
                          timeZone: "UTC",
                          year:
                            new Date().getUTCFullYear() ===
                            Number(file.post.date.slice(0, 4))
                              ? undefined
                              : "numeric",
                        })}
                      </small>
                    </>
                  ) : (
                    <small className="kind">{file.kind}</small>
                  ))}
              </FileLink>
            );
            return rowActions ? (
              <div className="bookmark-row" key={file.id}>
                {link}
                <button
                  className="push"
                  aria-description={file.name}
                  onClick={() => command("bookmark", file.id)}
                >
                  {markAction}
                </button>
              </div>
            ) : (
              link
            );
          })}
        </div>
      ) : (
        <div className="emptyfolder">
          {query ? (
            <>
              <p>No results.</p>
              <button
                className="push"
                onClick={() => {
                  setQuery("");
                  field.current?.focus();
                }}
              >
                Clear search
              </button>
            </>
          ) : item.id === "trash" ? (
            "Trash is empty."
          ) : item.id !== "saved" ? (
            "This folder is empty."
          ) : (
            "Choose Save Bookmark from the File menu to add an item here."
          )}
        </div>
      )}
      {view === "columns" && (
        <div className="colprev">
          <Snippet item={chosen} />
        </div>
      )}
    </Window>
  );
}
