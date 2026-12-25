import {
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
  type KeyboardEvent,
  type PointerEvent,
  type ReactNode,
} from "react";

import { useDesktop, type ContentProps } from "./context";
import { write } from "./storage";
import { bound, clamp } from "./windows";

export type WindowCue = { id: string; kind: "open" | "raise" | "repeat" };

// Run only on explicit opens. Ordinary clicks, dragging, history navigation
// and the initial workspace should not animate the windows.
export function signalWindow({ id, kind }: WindowCue) {
  const panel = document.querySelector<HTMLElement>("#desk .window.front");
  const bar = panel?.querySelector<HTMLElement>(".titlebar");
  if (!panel || !bar || panel.dataset.id !== id || !panel.animate) return;
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (kind === "open" && !reduced && !panel.classList.contains("zoomed")) {
    const expand = panel.animate(
      [{ transform: "scale(.965)" }, { transform: "none" }],
      { duration: 160, easing: "ease-out" }
    );
    return () => expand.cancel();
  }
  const accent = getComputedStyle(panel).getPropertyValue("--a");
  const highlight = { backgroundColor: accent, color: "white" };
  const options = {
    duration: 320,
    easing: reduced ? "steps(1, end)" : "linear",
  };
  const title = bar.animate(
    [highlight, { ...highlight, offset: 0.55 }, {}],
    options
  );
  const border =
    kind === "repeat"
      ? panel.animate(
          [
            { outline: "3px solid " + accent, outlineOffset: "-1px" },
            {
              outline: "3px solid " + accent,
              outlineOffset: "-1px",
              offset: 0.55,
            },
            { outline: "3px solid transparent", outlineOffset: "-1px" },
          ],
          options
        )
      : undefined;
  return () => {
    title.cancel();
    border?.cancel();
  };
}

export function drag(
  event: PointerEvent,
  move: (x: number, y: number) => void,
  done?: () => void
) {
  if (event.button !== 0) return;
  const node = event.currentTarget,
    id = event.pointerId,
    x = event.clientX,
    y = event.clientY;
  node.setPointerCapture(id);
  function update(e: globalThis.PointerEvent) {
    if (e.pointerId === id) move(e.clientX - x, e.clientY - y);
  }
  function end(e: globalThis.PointerEvent) {
    if (e.pointerId !== id) return;
    window.removeEventListener("pointermove", update);
    window.removeEventListener("pointerup", end);
    window.removeEventListener("pointercancel", end);
    done?.();
  }
  window.addEventListener("pointermove", update);
  window.addEventListener("pointerup", end);
  window.addEventListener("pointercancel", end);
}
export function Window({
  win,
  item,
  children,
  toolbar,
  footer,
  className = "",
  ready = true,
  onScroll,
}: ContentProps & {
  children: ReactNode;
  toolbar?: ReactNode;
  footer?: ReactNode;
  className?: string;
  ready?: boolean;
  onScroll?: (el: HTMLDivElement) => void;
}) {
  const {
    area,
    active,
    phone,
    windows,
    patch,
    remember,
    focus,
    close,
    command,
  } = useDesktop();
  const { id, name } = item,
    front = id === active;
  const rect = bound(win.rect, area),
    full = win.zoom || win.reader || phone;
  const scroll = useRef<HTMLDivElement>(null),
    track = useRef<HTMLDivElement>(null),
    thumb = useRef<HTMLDivElement>(null);
  const [fits, setFits] = useState(true);
  const saved = useRef(win.scroll ?? 0);
  const restored = useRef(false);
  const lastVisit = useRef<number | undefined>(undefined);
  function measure() {
    const el = scroll.current,
      bar = track.current,
      handle = thumb.current;
    if (!el || !el.clientHeight) return;
    if (bar && handle) {
      const h = bar.clientHeight,
        range = el.scrollHeight - el.clientHeight,
        size = Math.min(
          h,
          Math.max(18, (h * el.clientHeight) / el.scrollHeight)
        );
      handle.style.height = size + "px";
      handle.style.top =
        (range ? ((h - size) * el.scrollTop) / range : 0) + "px";
      setFits(range < 2);
    }
    onScroll?.(el);
  }
  useLayoutEffect(() => {
    const el = scroll.current;
    if (!el || !ready || !el.clientHeight) return;
    if (!restored.current || front) {
      el.scrollTop = saved.current;
      restored.current = true;
    }
    if (
      front &&
      win.anchor &&
      (!lastVisit.current || lastVisit.current !== win.visit)
    ) {
      lastVisit.current = win.visit ?? -1;
      const target = Array.from(el.querySelectorAll("[id]")).find(
        (node) =>
          node.id === win.anchor?.slice(1) ||
          node.id === id + "-" + win.anchor?.slice(1)
      );
      if (target)
        el.scrollTop +=
          target.getBoundingClientRect().top -
          el.getBoundingClientRect().top -
          12;
    }
  }, [id, ready, win.visit, win.anchor, front, win.shade, win.hidden]);
  useLayoutEffect(() => {
    const el = scroll.current;
    if (!el) return;
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(el);
    for (const child of el.children) observer.observe(child);
    return () => observer.disconnect();
  });
  useEffect(
    () => () => {
      if (item.post && restored.current && saved.current > 0)
        write("progress." + id, saved.current);
    },
    [id, item.post]
  );
  function adjust(type: "move" | "grow", dx: number, dy: number) {
    if (full) return;
    const next = bound(
      type === "move"
        ? { ...rect, left: rect.left + dx, top: rect.top + dy }
        : {
            ...rect,
            width: clamp(rect.width + dx, 0, area.width - rect.left),
            height: clamp(rect.height + dy, 0, area.height - rect.top),
          },
      area
    );
    patch(id, { rect: next });
    remember(id, next);
  }
  function keys(e: KeyboardEvent, type: "move" | "grow") {
    // A full-screen title bar can't move. Leave arrows to the photo viewer.
    if (full) return;
    const amount = e.shiftKey ? 32 : 8;
    if (!e.key.startsWith("Arrow") || e.target !== e.currentTarget) return;
    e.preventDefault();
    adjust(
      type,
      e.key === "ArrowLeft" ? -amount : e.key === "ArrowRight" ? amount : 0,
      e.key === "ArrowUp" ? -amount : e.key === "ArrowDown" ? amount : 0
    );
  }
  // A direct link uses the window title when the content lives in a frame or folder.
  const Title =
    (item.kind === "folder" ||
      item.kind === "tool" ||
      item.kind === "reference") &&
    item.path === location.pathname
      ? "h1"
      : "div";
  const label =
    item.kind === "folder"
      ? "finder"
      : item.post
        ? "document"
        : item.kind === "photo"
          ? "photo"
          : id;
  return (
    <section
      data-id={id}
      role="region"
      aria-busy={!ready || undefined}
      aria-label={name}
      inert={!!(win.hidden || (phone && !front))}
      className={[
        "window",
        "app-" + label,
        front ? "front" : "",
        win.shade && !phone ? "shade" : "",
        full ? "zoomed" : "",
        win.reader ? "reader" : "",
        win.hidden ? "shelved" : "",
        fits ? "fits" : "",
      ].join(" ")}
      style={{
        ...(full ? { left: 0, top: 0, width: "100%", height: "100%" } : rect),
        zIndex: windows.indexOf(win) + 1,
      }}
      onFocusCapture={() => {
        if (!front) focus(id);
      }}
      onPointerDownCapture={(e) => {
        if (
          !front &&
          !(e.target instanceof Element && e.target.closest(".closebox"))
        )
          focus(id);
      }}
    >
      <div
        className="titlebar"
        tabIndex={0}
        aria-label={name + " title bar"}
        onKeyDown={(e) => keys(e, "move")}
        onDoubleClick={(e) => {
          if (e.target instanceof Element && !e.target.closest("button"))
            command("shade", id);
        }}
        onPointerDown={(e) => {
          if (
            !full &&
            e.target instanceof Element &&
            !e.target.closest("button")
          )
            drag(e, (x, y) => adjust("move", x, y));
        }}
      >
        <button
          aria-label={"Close " + name}
          className="closebox"
          onClick={() => close(id)}
        >
          <i />
        </button>
        <Title className="titlelines">
          <span>{name}</span>
        </Title>
        <button
          className="shadebox"
          aria-label={win.shade ? "Expand window" : "Collapse window"}
          onClick={() => command("shade", id)}
        >
          <i />
        </button>
        <button
          className="zoombox"
          aria-pressed={!!win.zoom}
          aria-label={win.zoom ? "Restore size" : "Zoom window"}
          onClick={() => command("zoom", id)}
        >
          <i />
        </button>
      </div>
      <div className="toolstrip">{toolbar}</div>
      <div className="well">
        <div
          className={"scroll " + className}
          tabIndex={0}
          ref={scroll}
          onLoadCapture={measure}
          onScroll={(e) => {
            const el = e.currentTarget;
            if (!el.clientHeight || win.hidden || (phone && !front)) return;
            if (item.post && saved.current > 0 && el.scrollTop === 0)
              write("progress." + id, 0);
            saved.current = el.scrollTop;
            measure();
          }}
        >
          {children}
        </div>
        <div className="rail">
          <button
            aria-label="Scroll up"
            onClick={() => scroll.current?.scrollBy(0, -72)}
          >
            <i />
          </button>
          <div
            className="track"
            ref={track}
            onPointerDown={(e) => {
              const el = scroll.current,
                handle = thumb.current;
              if (!el || !handle) return;
              if (e.target !== handle) {
                el.scrollBy(
                  0,
                  (e.clientY < handle.getBoundingClientRect().top ? -1 : 1) *
                    el.clientHeight *
                    0.9
                );
                return;
              }
              const start = el.scrollTop,
                factor =
                  (el.scrollHeight - el.clientHeight) /
                  Math.max(
                    1,
                    e.currentTarget.clientHeight - handle.offsetHeight
                  );
              drag(e, (_, dy) => {
                el.scrollTop = start + dy * factor;
              });
            }}
          >
            <div ref={thumb} className="thumb" />
          </div>
          <button
            aria-label="Scroll down"
            onClick={() => scroll.current?.scrollBy(0, 72)}
          >
            <i />
          </button>
        </div>
      </div>
      <div className="footbar">
        <div className="foot">{footer ?? <span>alexleung.ca</span>}</div>
        <button
          aria-label="Resize window"
          aria-description="Use arrow keys to resize"
          className="grip"
          onPointerDown={(e) => drag(e, (x, y) => adjust("grow", x, y))}
          onKeyDown={(e) => keys(e, "grow")}
        >
          <i />
        </button>
      </div>
    </section>
  );
}
