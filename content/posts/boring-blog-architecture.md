---
title: "Static Markdown Inside This Next.js Site"
date: "2026-01-31"
updated: "2026-10-12"
excerpt: "I publish these notes the same way I ship code. Next.js builds the HTML from Markdown, and GitHub Pages serves it without a database or CMS."
coverImage: "/assets/blog/boring-blog-architecture/cover.webp"
coverAlt: "Illustration of Alex wearing headphones while working at a laptop under a desk lamp"
tags:
  - "Next.js"
---

I wanted a place for my technical notes without another system to maintain. I already had a Next.js site, so I added the blog here. I write each post in Markdown, and Next.js builds it into a static HTML page. There’s no CMS or admin panel to run.

## How this post gets its own URL

The Markdown file for this post is `boring-blog-architecture.md`. Take off the `.md` and you have the slug, the part of the URL that comes after `/blog/`.

Next.js asks `generateStaticParams` which slugs to build pages for. I include unlisted posts here, too. Even if a post doesn’t appear in the blog index, anyone with the link should still be able to read it.

```typescript
export async function generateStaticParams() {
  const posts = getAllPosts(["slug"], { includeUnlisted: true });
  return posts.map((post) => ({
    slug: post.slug,
  }));
}
```

To build the page, `blogApi.ts` reads the file and uses `gray-matter` to parse the frontmatter, the few lines at the top that include the title and date. `markdownToHtml.ts` converts the rest to HTML with `remark` and `rehype`.

In `next.config.mjs`, `output: "export"` tells Next.js to write a [static export](https://nextjs.org/docs/app/guides/static-exports). With `trailingSlash: true`, each post gets an `index.html` in its own directory. The build writes this post to `out/blog/boring-blog-architecture/index.html`. GitHub Pages serves it at `/blog/boring-blog-architecture/` without a Next.js server.

The build highlights code like the example above with `rehype-pretty-code`. I use `@tailwindcss/typography` for the prose, with the default backticks removed from inline code.

## Publishing from the same files

The title and dates in the frontmatter also go into the page’s SEO tags and JSON-LD structured data.

I call `getAllPosts` again for `sitemap.xml`, this time leaving out unlisted posts. I set the Next.js route to `force-static` so it builds the sitemap along with the pages. Each listed post gets its last update date or, if there isn’t one, its publication date.

I publish a post the same way I’d ship a code change. I edit the files in the repository, rebuild the site, and deploy it.
