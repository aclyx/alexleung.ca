import { MetadataRoute } from "next";

import { BROWSER_GAMES } from "@/constants/games";
import {
  LOAD_FLOW_LAST_MODIFIED_ISO,
  LOAD_FLOW_PATH,
} from "@/constants/loadFlow";
import {
  MANDELBROT_LAST_MODIFIED_ISO,
  MANDELBROT_PATH,
} from "@/constants/mandelbrot";
import { MOONWATCH_NOTES_PATH, MOONWATCH_PATH } from "@/constants/moonwatch";
import { NOW_PAGE_LAST_UPDATED_ISO } from "@/constants/now";
import {
  PID_CONTROLLER_LAST_MODIFIED_ISO,
  PID_CONTROLLER_PATH,
} from "@/constants/pidController";
import { RADIO } from "@/constants/radio";
import { getAllPosts } from "@/lib/blogApi";
import { toCanonical } from "@/lib/seo/url";
import { getAllTags, getTagPath, isIndexableTag } from "@/lib/tags";

export const dynamic = "force-static";

type SitemapEntry = MetadataRoute.Sitemap[number];
const MONTHLY: SitemapEntry["changeFrequency"] = "monthly";
const WEEKLY: SitemapEntry["changeFrequency"] = "weekly";
const YEARLY: SitemapEntry["changeFrequency"] = "yearly";

const PAGE_LAST_MODIFIED: Record<string, string> = {
  home: "2026-10-18",
  now: NOW_PAGE_LAST_UPDATED_ISO,
  blog: "2026-08-29",
  contact: "2026-08-29",
};

export default function sitemap(): MetadataRoute.Sitemap {
  const posts = getAllPosts(["slug", "date", "updated"]);
  const tags = getAllTags().filter(isIndexableTag);

  const blogPosts = posts.map((post) => ({
    url: toCanonical(`/blog/${post.slug}`),
    lastModified: new Date(
      post.updated || post.date || PAGE_LAST_MODIFIED.blog
    ),
    changeFrequency: MONTHLY,
    priority: 0.7,
  }));

  const tagPages = tags.map((tag) => ({
    url: toCanonical(getTagPath(tag.name)),
    lastModified: new Date(tag.latestModified),
    changeFrequency: MONTHLY,
    priority: 0.6,
  }));

  const latestPostUpdateIso =
    posts.length > 0
      ? posts
          .map((post) => post.updated || post.date)
          .filter((date): date is string => Boolean(date))
          .sort()
          .at(-1) || PAGE_LAST_MODIFIED.blog
      : PAGE_LAST_MODIFIED.blog;
  const homeLastModified = new Date(
    [PAGE_LAST_MODIFIED.home, NOW_PAGE_LAST_UPDATED_ISO, latestPostUpdateIso]
      .sort()
      .at(-1)!
  );
  const blogLastModified = new Date(
    [PAGE_LAST_MODIFIED.blog, latestPostUpdateIso].sort().at(-1)!
  );

  return [
    {
      url: toCanonical("/"),
      lastModified: homeLastModified,
      changeFrequency: MONTHLY,
      priority: 1,
    },
    {
      url: toCanonical("/now"),
      lastModified: new Date(PAGE_LAST_MODIFIED.now),
      changeFrequency: MONTHLY,
      priority: 0.8,
    },
    {
      url: toCanonical("/blog"),
      lastModified: blogLastModified,
      changeFrequency: WEEKLY,
      priority: 0.8,
    },
    {
      url: toCanonical(MANDELBROT_PATH),
      lastModified: new Date(MANDELBROT_LAST_MODIFIED_ISO),
      changeFrequency: MONTHLY,
      priority: 0.6,
    },
    {
      url: toCanonical(PID_CONTROLLER_PATH),
      lastModified: new Date(PID_CONTROLLER_LAST_MODIFIED_ISO),
      changeFrequency: YEARLY,
      priority: 0.5,
    },
    {
      url: toCanonical(LOAD_FLOW_PATH),
      lastModified: new Date(LOAD_FLOW_LAST_MODIFIED_ISO),
      changeFrequency: YEARLY,
      priority: 0.5,
    },
    {
      url: toCanonical("/contact"),
      lastModified: new Date(PAGE_LAST_MODIFIED.contact),
      changeFrequency: YEARLY,
      priority: 0.5,
    },
    {
      url: toCanonical("/experimental/ray-tracing/"),
      lastModified: new Date("2026-10-18"),
      changeFrequency: YEARLY,
      priority: 0.5,
    },
    {
      url: toCanonical("/experimental/seam-carving/"),
      lastModified: new Date("2026-10-18"),
      changeFrequency: YEARLY,
      priority: 0.5,
    },
    ...[MOONWATCH_PATH, MOONWATCH_NOTES_PATH].map((path) => ({
      url: toCanonical(path),
      lastModified: new Date("2026-12-25"),
      changeFrequency: YEARLY,
      priority: 0.5,
    })),
    ...[...BROWSER_GAMES, RADIO].map(({ path }) => ({
      url: toCanonical(path),
      changeFrequency: YEARLY,
      priority: 0.5,
    })),
    ...tagPages,
    ...blogPosts,
  ];
}
