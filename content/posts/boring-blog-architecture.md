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

The file for this post starts with a few lines of frontmatter, including the title and date. When I build the site, `blogApi.ts` reads the Markdown files and parses that frontmatter with `gray-matter`.

`markdownToHtml.ts` converts the body to HTML with `remark` and `rehype`. I use `@tailwindcss/typography` for the prose, with the default backticks removed from inline code. The build also highlights code blocks like the one below with `rehype-pretty-code`.

Next.js needs a list of slugs to know which URLs to build. I include unlisted posts in `generateStaticParams` because anyone with a link still needs a page to read.

```typescript
export async function generateStaticParams() {
  const posts = getAllPosts(["slug"], { includeUnlisted: true });
  return posts.map((post) => ({
    slug: post.slug,
  }));
}
```

`output: "export"` in `next.config.mjs` tells Next.js to write a [static export](https://nextjs.org/docs/app/guides/static-exports), and `trailingSlash: true` gives each post an `index.html` inside its route directory. The build writes this post to `out/blog/boring-blog-architecture/index.html`. GitHub Pages serves it without a Next.js server.

## Publishing from the same files

The title and dates at the top of the file also show up elsewhere on the site.

- **Metadata**: Each post generates its own SEO tags and JSON-LD structured data.
- **Sitemap**: A force-static Next.js metadata route uses the post loader to include listed posts and their publication or update dates in `sitemap.xml`.

I publish a post the same way I’d ship a code change. I edit the files in the repository, rebuild the site, and deploy it.
