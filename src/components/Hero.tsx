"use client";

import { useEffect, useState } from "react";

import { currentWork } from "@/constants/profile";

import { PageLink } from "./PageLink";

export function Hero({ slugs }: { slugs: string[] }) {
  // The exported link still works with scripts disabled. Pick a new
  // destination on each visit, once the page has hydrated.
  const [index, setIndex] = useState(0);
  useEffect(() => setIndex(Math.floor(Math.random() * slugs.length)), [slugs]);
  return (
    <section
      id="about"
      aria-labelledby="home-title"
      className="grid grid-cols-[1fr_31%] items-center gap-x-2.5 gap-y-3 py-7 sm:gap-x-8 sm:gap-y-4 sm:py-12"
    >
      <h1
        id="home-title"
        className="text-page-title max-[380px]:text-[34px] sm:self-end md:text-[56px]"
      >
        Alex Leung
      </h1>
      <p className="col-span-full max-w-[420px] text-[17px] leading-normal text-pretty sm:col-span-1 sm:self-start md:text-[19px]">
        {currentWork} I write about software, technical books, and life outside
        work.
      </p>
      <PageLink
        className="col-start-2 row-start-1 mix-blend-multiply sm:row-span-2 sm:row-start-1"
        title="Ask the cats for a random post"
        aria-label="Ask the cats for a random post"
        href={slugs.length ? `/blog/${slugs[index]}/` : "/blog/"}
      >
        <img
          src="/assets/desktop/cats-small.webp"
          width="378"
          height="252"
          alt="Two cats sharing a desk with a compact computer"
        />
      </PageLink>
    </section>
  );
}
