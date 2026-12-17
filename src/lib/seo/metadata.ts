import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { join } from "node:path";

import type { Metadata } from "next";

import { toAbsoluteUrl, toCanonical } from "@/lib/seo/url";

import type { SeoInput } from "./types";

const SITE_NAME = "Alex Leung";
const DEFAULT_LOCALE = "en_CA";

// The visual suite captures the first visit at each platform's aspect ratio.
// Derive the dimensions and cache key from the checked-in PNG at build time.
function desktopCard(name: string) {
  const path = `/assets/desktop/${name}.png`;
  const png = readFileSync(join(process.cwd(), "public", path));
  const version = createHash("sha256").update(png).digest("hex").slice(0, 12);
  return {
    url: toAbsoluteUrl(`${path}?v=${version}`),
    width: png.readUInt32BE(16),
    height: png.readUInt32BE(20),
    alt: "Alex Leung’s blue Macintosh-style desktop with Writing, About Alex and Preview windows open",
  };
}

const openGraphCard = desktopCard("open-graph");
const twitterCard = desktopCard("twitter");

export function buildPageMetadata(input: SeoInput): Metadata {
  const canonicalUrl = toCanonical(input.path);
  const socialTitle = input.socialTitle ?? input.title;
  const socialDescription = input.socialDescription ?? input.description;
  const images = input.images?.map((image) => ({
    ...image,
    url: toAbsoluteUrl(image.url),
  }));
  const rssFeedUrl = toAbsoluteUrl("/feed.xml");

  return {
    title: input.title,
    description: input.description,
    alternates: {
      canonical: canonicalUrl,
      types: {
        "application/rss+xml": [
          {
            url: rssFeedUrl,
            title: "Alex Leung's Writing RSS Feed",
          },
        ],
      },
    },
    openGraph: {
      title: socialTitle,
      description: socialDescription,
      type: input.type || "website",
      url: canonicalUrl,
      siteName: SITE_NAME,
      locale: DEFAULT_LOCALE,
      images: images?.length ? images : [openGraphCard],
    },
    twitter: {
      card: input.twitterCard || "summary_large_image",
      title: socialTitle,
      description: socialDescription,
      images: images?.length ? images : [twitterCard],
    },
  };
}
