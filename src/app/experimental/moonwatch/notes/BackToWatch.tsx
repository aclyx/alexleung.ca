"use client";

import { useEffect, useState } from "react";

import Link from "next/link";

import { MOONWATCH_PATH } from "@/constants/moonwatch";

export function BackToWatch() {
  const [href, setHref] = useState(MOONWATCH_PATH);
  useEffect(() => {
    // The desktop window already links back to the running watch.
    if (window.frameElement?.hasAttribute("data-desktop-application")) {
      setHref("");
      return;
    }
    const from = new URL(document.referrer || location.origin);
    if (from.origin === location.origin && from.pathname === MOONWATCH_PATH)
      setHref(from.href);
    else if (new URLSearchParams(location.search).get("view") === "page")
      setHref(MOONWATCH_PATH + "?view=page");
  }, []);
  return href ? (
    <Link className="underline" href={href} prefetch={false}>
      Back to watch
    </Link>
  ) : null;
}
