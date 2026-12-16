# Architecture and search

Next.js exports static HTML for GitHub Pages. The build validates Markdown
front matter, sanitizes rendered content and generates article pages from
[the post loader](../src/lib/blogApi.ts).

## Desktop and direct links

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

Choose **Use standard site** in the system menu to remember that preference.
Use `?view=page` for a single visit. The standard page offers a way back to
the desktop below the footer. To switch off the desktop for a release, build
with `NEXT_PUBLIC_CLASSIC_MAC=false yarn build` and deploy the static output
through the usual workflow.

## Photo albums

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

## Routes and search

Use trailing slashes for page URLs and keep filenames such as `/feed.xml`
unchanged. Reuse the [metadata, canonical URL and JSON-LD helpers](../src/lib/seo/)
and check [sitemap](../src/app/sitemap.ts) and [robots](../src/app/robots.ts)
when route visibility changes. The 404 page has a single `noindex` directive
and no homepage canonical.

GitHub Pages uses static HTML for the retired About page, the former experiment
index and merged topic URLs. These files use `noindex`, a canonical link and
a meta refresh. Keep them separate from active tools such as Load Flow,
PID, Mandelbrot, ray tracing and seam carving. A redirect in `public/` at an
active route can hide the application. The [discovery tests](../src/app/__tests__/publicDiscovery.test.ts)
record the expected destinations.
