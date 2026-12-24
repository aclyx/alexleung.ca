"use client";

import { useEffect, useState } from "react";

import Link from "next/link";

const watch = "/experimental/moonwatch/";

export function BackToWatch() {
  const [href, setHref] = useState(watch);
  useEffect(() => {
    // The desktop window already links back to the running watch.
    if (window.frameElement?.hasAttribute("data-desktop-application")) {
      setHref("");
      return;
    }
    const from = new URL(document.referrer || location.origin);
    if (from.origin === location.origin && from.pathname === watch)
      setHref(from.href);
    else if (new URLSearchParams(location.search).get("view") === "page")
      setHref(watch + "?view=page");
  }, []);
  return href ? (
    <Link className="underline" href={href} prefetch={false}>
      Back to watch
    </Link>
  ) : null;
}
