"use client";

import { useEffect } from "react";

import {
  trackExternalLinkClick,
  trackInternalLinkClick,
} from "@/lib/analytics";

const MAX_LINK_TEXT_LENGTH = 120;

function navigationPath(url: URL | Location) {
  const path = url.pathname + url.search;
  // These fragments open desktop windows. Article headings stay on one path.
  return (url.pathname === "/" || url.pathname === "/blog/") &&
    /^#(writing|tools|about|photos|topics|selected|series(-[a-z0-9-]+)?)$/.test(
      url.hash
    )
    ? path + url.hash
    : path;
}

function getLinkText(link: HTMLAnchorElement) {
  return (
    link.innerText ||
    link.textContent ||
    link.getAttribute("aria-label") ||
    link.getAttribute("title") ||
    link.href
  )
    .trim()
    .replace(/\s+/g, " ")
    .slice(0, MAX_LINK_TEXT_LENGTH);
}

export function SiteLinkAnalytics() {
  useEffect(() => {
    function handleClick(event: MouseEvent) {
      const target = event.target;

      if (!(target instanceof Element)) {
        return;
      }

      const link = target.closest<HTMLAnchorElement>("a[href]");

      if (!link) {
        return;
      }

      if (
        event.detail === 1 &&
        link.hasAttribute("data-click-selects") &&
        !event.metaKey &&
        !event.ctrlKey &&
        !event.shiftKey &&
        !event.altKey
      )
        return;
      const rawHref = link.getAttribute("href");

      if (!rawHref || rawHref.startsWith("#")) {
        return;
      }

      const destination = new URL(link.href, window.location.href);
      const currentPath = navigationPath(window.location);
      const params = {
        current_path: currentPath,
        link_text: getLinkText(link),
        link_url: destination.href,
      };

      if (
        destination.protocol === "http:" ||
        destination.protocol === "https:"
      ) {
        if (destination.origin === window.location.origin) {
          trackInternalLinkClick({
            ...params,
            destination_path: navigationPath(destination),
          });
          return;
        }

        trackExternalLinkClick({
          ...params,
          link_host: destination.host,
        });
        return;
      }

      trackExternalLinkClick({
        ...params,
        link_host: destination.protocol.replace(":", ""),
      });
    }

    // Read the source URL before desktop handlers update browser history.
    document.addEventListener("click", handleClick, true);

    return () => {
      document.removeEventListener("click", handleClick, true);
    };
  }, []);

  return null;
}
