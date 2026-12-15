import { useEffect, useEffectEvent, useRef } from "react";

import { useDesktop, type ContentProps } from "./context";
import { destination } from "./items";
import { Window } from "./Window";

// An isolated viewport keeps the real tools' responsive layouts, keyboard
// handlers, WebAssembly and audio independent of other open windows.
export function Application(props: ContentProps) {
  const { item, win } = props;
  const { active, focus, items, open } = useDesktop();
  const frame = useRef<HTMLIFrameElement>(null);
  const foreground = active === item.id && !win.shade && !win.hidden;
  const article = item.parent && items.get(item.parent);
  const url =
    item.source ??
    item.path + (win.href ? new URL(win.href, location.href).search : "");
  const activate = useEffectEvent(() => focus(item.id));
  useEffect(() => {
    if (foreground) return;
    const child = frame.current;
    child?.contentWindow?.postMessage("desktop:pause", location.origin);
    // Static references and interactive tools both live in same-origin frames.
    // Listen inside them because their pointer events don't bubble to Window.
    const controller = new AbortController();
    const options = { signal: controller.signal, capture: true };
    function watch() {
      const doc = child?.contentDocument;
      doc?.addEventListener("pointerdown", activate, options);
      doc?.defaultView?.addEventListener("focus", activate, options);
    }
    watch();
    child?.addEventListener("load", watch, options);
    return () => controller.abort();
  }, [foreground]);
  useEffect(() => {
    function message(event: MessageEvent) {
      if (
        event.origin !== location.origin ||
        event.source !== frame.current?.contentWindow
      )
        return;
      if (
        typeof event.data?.path === "string" &&
        event.data.type === "desktop:open"
      ) {
        const url = new URL(event.data.path, location.href);
        if (url.origin !== location.origin) return;
        const id = destination(items, url);
        if (id) open(id, url);
        else location.assign(url.href);
      }
    }
    window.addEventListener("message", message);
    return () => window.removeEventListener("message", message);
  }, [items, open]);
  return (
    <Window
      {...props}
      className="application"
      footer={
        <>
          {article ? (
            <a href={article.path}>Article</a>
          ) : (
            <a href="/#tools">Applications</a>
          )}
          <a
            target="_blank"
            rel="noopener"
            href={
              item.source ?? url + (url.includes("?") ? "&" : "?") + "view=page"
            }
          >
            Open full page ↗
          </a>
        </>
      }
    >
      <iframe
        data-desktop-application=""
        ref={frame}
        src={url}
        title={item.name}
        allow="fullscreen"
        tabIndex={foreground ? 0 : -1}
      />
    </Window>
  );
}
