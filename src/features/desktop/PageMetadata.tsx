import { useEffect, useRef, useState } from "react";

import { pageMetaSelector, readPageMetadata } from "@/lib/seo/readPageMetadata";

type Metadata = ReturnType<typeof readPageMetadata>;

async function load(path: string): Promise<Metadata> {
  // The small metadata files are emitted after the static build.
  const dev = process.env.NODE_ENV === "development";
  const response = await fetch(dev ? path : path + "desktop-meta.json", {
    priority: "low",
  });
  if (!response.ok) throw Error("Missing page metadata");
  if (!dev) return response.json();
  return readPageMetadata(
    new DOMParser().parseFromString(await response.text(), "text/html")
  );
}

export function PageMetadata({ path }: { path: string }) {
  // Capture route-specific JSON-LD before the desktop replaces the page.
  const [pages] = useState(() => new Map([[path, readPageMetadata(document)]]));
  const [current, setCurrent] = useState(pages.get(path));
  const displayed = useRef(path);

  useEffect(() => {
    if (path === displayed.current) return;
    displayed.current = path;
    let active = true;
    // Keep the canonical and og:url set by Desktop, even if loading fails.
    document.head
      .querySelectorAll<HTMLMetaElement>(pageMetaSelector)
      .forEach((tag) => {
        if (tag.getAttribute("property") !== "og:url") tag.remove();
      });
    setCurrent(undefined);
    function show(page: Metadata) {
      if (!active) return;
      pages.set(path, page);
      setCurrent(page);
      for (const { key, content } of page.meta) {
        if (key === "og:url") continue;
        const tag = document.createElement("meta");
        tag.setAttribute(/^(og|article):/.test(key) ? "property" : "name", key);
        tag.content = content;
        document.head.appendChild(tag);
      }
    }
    const cached = pages.get(path);
    if (cached) show(cached);
    else
      load(path)
        .then(show)
        .catch(() => {
          // Metadata should never prevent opening a window.
        });
    return () => {
      active = false;
    };
  }, [pages, path]);

  return current?.schemas.map((schema, index) => (
    <script key={index} type="application/ld+json">
      {schema}
    </script>
  ));
}
