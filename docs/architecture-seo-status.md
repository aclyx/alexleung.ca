# Architecture & SEO Status

This is the canonical status document for technical architecture and SEO.

## Executive Summary

The site is in a healthy state for a static, content-first portfolio:

- Next.js static export architecture is stable and well-suited to GitHub Pages.
- Markdown rendering and front matter validation enforce stronger content safety and consistency.
- SEO fundamentals (canonical handling, metadata helpers, JSON-LD, sitemap, robots) are implemented.
- The consolidated profile, writing archive, tag routes, Now page, and standalone Mandelbrot Explorer remain crawlable, while retired routes resolve through static bridges.
- Ongoing work is primarily publishing, internal linking, and periodic search-performance review.

## Architecture Status

### Desktop and direct links

Each public route exports its complete HTML and metadata. The
[layout](../src/app/layout.tsx) supplies a catalog of listed posts, topics,
photos and tools. After hydration, [SiteView](../src/features/desktop/SiteView.tsx)
opens the requested destination on a persistent desktop. Unknown routes and
unlisted posts keep their standalone pages. Without JavaScript the exported
documents and their links work directly.

On direct visits the reader reuses the article rendered with the page.
For other posts it requests the generated `document.json` on focus, sustained
hover, or open. These actions share a request, and the tab keeps up to eight
recent articles. Cover metadata in the catalog lets the image load alongside
the text.

The search index at `/desktop-search.json` loads on the first query. Applications opens
the site's own tools and games in separate same-origin frames. A direct game
link opens the standalone game. The desktop validates the source and origin
of frame messages before handling them.

Opening a link adds a browser history entry. Focusing an existing document
or revealing it after closing another reuses the previous entry if its URL
matches. Otherwise the desktop updates the current entry. Try
`/blog/ac-load-flow-newton-raphson/?with=load-flow` to open an essay and
its simulator together. A same-tab reload restores window positions and
reading progress. A fresh article link starts at the title or the linked
section. **Resume reading** returns to the last saved position. **Restore
Layout** hides extra windows and offers Undo. Bookmarks, notes, sketches and
settings stay in the browser.

The [game list](../src/constants/games.ts) supplies both Applications and
the sitemap. Only canonical game URLs appear in the sitemap. Aliases still
resolve to the same game.

### Photo albums

In [photos.ts](../src/constants/photos.ts), `postAlbums` maps post slugs to
album names. The build includes standalone Markdown images from those posts.
To add a photo independently, put a WebP in `public/assets/photos/` and
append an entry to `extraPhotos`. Reuse an album name to add to an existing
collection or give it a new one. An optional `thumb` supplies a smaller image.

```ts
{
  key: "sunset-at-baker-beach",
  album: "San Francisco",
  title: "Baker Beach",
  alt: "The Golden Gate Bridge at sunset from Baker Beach",
  src: "/assets/photos/baker-beach.webp",
}
```

The example opens at `/#photo-sunset-at-baker-beach`. Keep each key unique
and URL-safe. Rebuild the site after adding photos.

Choose **Use standard site** in the system menu to remember that preference.
Use `?view=page` for a single visit. The standard page offers a way back to
the desktop below the footer. To switch off the desktop for a release, build
with `NEXT_PUBLIC_CLASSIC_MAC=false yarn build` and deploy the static output
through the usual workflow.

### Current Baseline

- **Framework**: Next.js 16 + React 19 + TypeScript
- **Deployment model**: static export (`output: 'export'`) with GitHub Pages-compatible routing
- **Content model**: Markdown posts parsed at build time with zod front matter validation
- **Quality gates**: lint, tests, typecheck, build, and explicit image variant generation in CI and local build scripts

### Completed Improvements

- Markdown pipeline applies sanitization.
- Front matter is validated through a strict schema.
- TypeScript checking is first-class (`yarn typecheck`).
- Shared SEO/URL and JSON-LD builders are centralized and reused by routes.
- Lighthouse CI assertions run against static export routes.

### Next Opportunity

1. **Operational consistency**
   - Keep architecture snapshots short and update only when meaningful framework or pipeline changes land.

## SEO Status

### Implemented Baseline

- Consistent metadata defaults and canonical URL generation.
- Route-level metadata generation.
- Structured data coverage for person/site/pages/blog surfaces.
- `sitemap` and `robots` routes for crawler discoverability.
- The exported 404 page emits one `noindex` directive and no homepage canonical.
- A consolidated profile at `/`, with static redirect bridges for the retired
  About page, experiment hub, load-flow solver, and PID simulator.
- A standalone Mandelbrot Explorer at its established
  `/experimental/mandelbrot/` URL, linked from its accompanying essay.
- Crawlable blog tag archives, with tag links that now contribute to internal linking.

### Next Opportunities

1. **Editorial freshness process**
   - Add or refresh high-intent posts and periodically update evergreen pages.
2. **Internal link depth**
   - Add contextual links between semantically related posts/pages.
3. **Lightweight SEO operations**
   - Periodically review indexing, CTR/impression trends, and broken links.
4. **Page-specific social preview images**
   - Create dedicated OG/Twitter images for high-value landing pages that still fall back to text-only share cards.

## Maintenance Rules

- Keep this file concise and status-driven.
- Update after major architecture, metadata/schema, or information-architecture changes.
- Avoid speculative long-range planning here; capture only active, decision-relevant items.
