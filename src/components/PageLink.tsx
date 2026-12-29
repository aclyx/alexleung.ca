"use client";

import { createContext, useContext, type ComponentProps } from "react";

import { BASE_URL } from "@/constants";

// A one-off Simple View visit can follow the directory and reading links
// without changing the visitor's saved preference or the exported HTML.
export const PageVisit = createContext(false);

export function PageLink({
  href,
  ...props
}: ComponentProps<"a"> & { href: string }) {
  const visit = useContext(PageVisit);
  if (visit && href.startsWith("/")) {
    const url = new URL(href, BASE_URL);
    url.searchParams.set("view", "page");
    href = url.pathname + url.search + url.hash;
  }
  return <a {...props} href={href} />;
}
