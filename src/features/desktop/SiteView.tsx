"use client";

import { useEffect, useMemo, useState, type PropsWithChildren } from "react";

import { GoogleAnalytics } from "@next/third-parties/google";

import type { Catalog } from "./catalog";
import Desktop, { restore } from "./Desktop";
import { destination, makeItems } from "./items";
import { read, write } from "./storage";

// A tool embedded in a desktop window shares the outer page's analytics.
export function TopLevelAnalytics({ gaId }: { gaId: string }) {
  const [enabled, setEnabled] = useState(false);
  useEffect(() => setEnabled(window.self === window.top), []);
  return enabled ? <GoogleAnalytics gaId={gaId} /> : null;
}

type View = "standard" | "desktop" | "embedded" | "document";

export function SiteView({
  catalog,
  children,
}: PropsWithChildren<{ catalog: Catalog }>) {
  const items = useMemo(() => makeItems(catalog), [catalog]);
  const [view, setView] = useState<View>("document");
  useEffect(() => {
    if (window.self !== window.top) {
      if (!window.frameElement?.hasAttribute("data-desktop-application"))
        return;
      setView("embedded");
      const pause = (event: MessageEvent) => {
        if (
          event.origin === location.origin &&
          event.source === parent &&
          event.data === "desktop:pause"
        )
          window.dispatchEvent(new Event("blur"));
      };
      window.addEventListener("message", pause);
      const focus = () => parent.postMessage("desktop:focus", location.origin);
      function intercept(e: MouseEvent) {
        if (
          e.metaKey ||
          e.ctrlKey ||
          e.altKey ||
          e.shiftKey ||
          e.button !== 0 ||
          !(e.target instanceof Element)
        )
          return;
        const anchor = e.target.closest("a");
        if (!anchor || anchor.target || anchor.hasAttribute("download")) return;
        const url = new URL(anchor.href);
        if (url.origin !== location.origin || !destination(items, url)) return;
        e.preventDefault();
        e.stopPropagation();
        parent.postMessage(
          { type: "desktop:open", path: url.href },
          location.origin
        );
      }
      document.addEventListener("click", intercept, true);
      document.addEventListener("pointerdown", focus, true);
      window.addEventListener("focus", focus);
      return () => {
        document.removeEventListener("click", intercept, true);
        document.removeEventListener("pointerdown", focus, true);
        window.removeEventListener("focus", focus);
        window.removeEventListener("message", pause);
      };
    }
    const url = new URL(location.href),
      id = destination(items, url);
    if (
      !id ||
      typeof ResizeObserver === "undefined" ||
      !window.matchMedia ||
      (items.get(id)?.kind === "game" && !restore(items)) ||
      process.env.NEXT_PUBLIC_CLASSIC_MAC === "false"
    )
      return;
    setView(
      url.searchParams.get("view") === "page" || read("standard", false)
        ? "standard"
        : "desktop"
    );
  }, [items]);
  if (view === "desktop") return <Desktop items={items} />;
  return (
    <>
      {children}
      {view === "embedded" && (
        <style>
          {
            "body > header, body > footer, body > a[href='#main-content']{display:none!important}body{background:white}.page-shell{padding-block:1rem}"
          }
        </style>
      )}
      {view === "standard" && (
        <div className="section-center pb-4">
          <button
            className="text-body-sm min-h-11 underline"
            onClick={() => {
              write("standard", false);
              const url = new URL(location.href);
              url.searchParams.delete("view");
              history.replaceState(null, "", url);
              setView("desktop");
            }}
          >
            Use desktop view
          </button>
        </div>
      )}
    </>
  );
}
