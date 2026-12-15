import { useEffect, useRef } from "react";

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
  const url =
    item.path + (win.href ? new URL(win.href, location.href).search : "");
  useEffect(() => {
    const child = frame.current?.contentWindow;
    if (!foreground) child?.postMessage("desktop:pause", location.origin);
  }, [foreground]);
  useEffect(() => {
    function message(event: MessageEvent) {
      if (
        event.origin !== location.origin ||
        event.source !== frame.current?.contentWindow
      )
        return;
      if (event.data === "desktop:focus") focus(item.id);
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
  }, [item.id, focus, items, open]);
  return (
    <Window
      {...props}
      className="application"
      footer={
        <>
          <a href="/#tools">Applications</a>
          <a
            target="_blank"
            rel="noopener"
            href={url + (url.includes("?") ? "&" : "?") + "view=page"}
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
