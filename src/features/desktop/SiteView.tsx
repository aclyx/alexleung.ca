"use client";

import { useEffect, useMemo, useState, type PropsWithChildren } from "react";

import { usePathname } from "next/navigation";

import { GoogleAnalytics } from "@next/third-parties/google";

import { BASE_URL } from "@/constants";

import type { Catalog } from "./catalog";
import { patterns } from "./context";
import Desktop, { restore } from "./Desktop";
import { destination, makeItems } from "./items";
import { read, storagePrefix, write } from "./storage";

// A tool embedded in a desktop window shares the outer page's analytics.
export function TopLevelAnalytics({ gaId }: { gaId: string }) {
  const [enabled, setEnabled] = useState(false);
  useEffect(() => setEnabled(window.self === window.top), []);
  return enabled ? <GoogleAnalytics gaId={gaId} /> : null;
}

type View = "standard" | "desktop" | "embedded" | "document";

// This runs as the browser parses the exported page, before the header can
// paint. React removes the script and its marker when it mounts the desktop.
const startDesktop = `(() => {
  if (self !== top || !window.ResizeObserver || !window.matchMedia ||
      new URLSearchParams(location.search).get("view") === "page") return;
  try {
    if (localStorage.getItem("${storagePrefix}standard") === "true") return;
  } catch {}
  const marker = document.currentScript;
  // Match desktopPreferences before hydration, including pre-theme profiles.
  try {
    const prefs = JSON.parse(localStorage.getItem("${storagePrefix}prefs"));
    const pattern = prefs?.pattern;
    const valid = Number.isInteger(pattern) && pattern >= 0 && pattern < ${patterns.length};
    const classic = prefs?.theme === "classic" ||
      (prefs?.theme == null && (valid || typeof prefs?.color === "boolean"));
    if (classic) marker.dataset.wallpaper = "pat" + (valid ? pattern : 0);
    else if (prefs?.theme === "system6" || prefs?.theme === "platinum")
      marker.dataset.wallpaper = prefs.theme;
  } catch {}
  marker.dataset.desktopStart = "pending";
  // Keep the HTML usable if the application bundle never arrives.
  setTimeout(() => {
    if (marker.isConnected) marker.dataset.desktopStart = "fallback";
  }, 4000);
  // Start both faces while the desktop bundle loads, before any menu is drawn.
  for (const family of ["jersey", "plex"]) {
    document.fonts?.load("16px " + family).catch(() => {});
  }
})();`;

function DesktopStartup({ items }: { items: ReturnType<typeof makeItems> }) {
  const pathname = usePathname();
  const url = new URL(pathname.replace(/\/?$/, "/"), BASE_URL);
  const id = destination(items, url);
  if (!id || items.get(id)?.kind === "game") return null;
  return (
    <script
      suppressHydrationWarning
      dangerouslySetInnerHTML={{ __html: startDesktop }}
    />
  );
}

export function SiteView({
  catalog,
  children,
}: PropsWithChildren<{ catalog: Catalog }>) {
  const items = useMemo(() => makeItems(catalog), [catalog]);
  const [view, setView] = useState<View>("document");

  useEffect(() => {
    if (typeof HTMLImageElement.prototype.decode !== "function") return;

    // Keep the preview until the image can paint, then clear it so it
    // doesn't show through diagrams with transparent backgrounds.
    async function reveal(image: HTMLImageElement) {
      try {
        await image.decode();
        image.dataset.loaded = "";
      } catch {
        // A new source or a failed decode should keep its preview.
      }
    }
    function loaded(event: Event) {
      if (event.target instanceof HTMLImageElement) void reveal(event.target);
    }
    document.addEventListener("load", loaded, true);
    // Only enable image backgrounds while their cleanup handler is installed.
    document.documentElement.dataset.imagePreviews = "";
    // Cached images may have finished before hydration.
    for (const image of document.images) {
      if (image.complete && image.naturalWidth) void reveal(image);
    }
    return () => {
      delete document.documentElement.dataset.imagePreviews;
      document.removeEventListener("load", loaded, true);
    };
  }, []);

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
        // Let the embedded document scroll to its own fragment.
        if (
          url.hash &&
          url.pathname === location.pathname &&
          url.search === location.search
        )
          return;
        e.preventDefault();
        e.stopPropagation();
        parent.postMessage(
          { type: "desktop:open", path: url.href },
          location.origin
        );
      }
      document.addEventListener("click", intercept, true);
      return () => {
        document.removeEventListener("click", intercept, true);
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
    const standard =
      url.searchParams.get("view") === "page" ||
      read("standard", false) ||
      document.querySelector('script[data-desktop-start="fallback"]');
    setView(standard ? "standard" : "desktop");
  }, [items]);
  useEffect(() => {
    if (view !== "standard") return;
    function followReference() {
      const id = destination(items, new URL(location.href));
      const source = id && items.get(id)?.source;
      if (source) location.replace(source);
    }
    followReference();
    window.addEventListener("hashchange", followReference);
    return () => window.removeEventListener("hashchange", followReference);
  }, [items, view]);
  if (view === "desktop") return <Desktop items={items} />;
  return (
    <>
      {view === "document" &&
        process.env.NEXT_PUBLIC_CLASSIC_MAC !== "false" && (
          <DesktopStartup items={items} />
        )}
      {children}
      {view === "embedded" && (
        <style>
          {
            "body > header, body > footer, body > a[href='#main-content']{display:none!important}body{background:white}.page-shell{padding-block:1rem}"
          }
        </style>
      )}
      {view === "standard" &&
        !/^\/experimental\/moonwatch(?:\/|$)/.test(location.pathname) && (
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
