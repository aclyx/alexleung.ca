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

Finder searches names, descriptions, item kinds, and post metadata locally.
The first search that includes posts loads `/desktop-search.json` for the
article text, including code, link labels, and image descriptions. Hidden
link destinations stay out of the index.

Applications opens the site's own tools and games in separate same-origin
frames. A direct game link opens the standalone game. The desktop validates
the source and origin of frame messages before handling them.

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

Choose **Use simple view** in the system menu to remember that preference.
Use `?view=page` for a single visit. After hydration,
[`PageLink`](../src/components/PageLink.tsx) carries that parameter between
directory, archive, topic, series and other Simple View links. Authored article
links, RSS and canonical URLs stay unchanged. **Open Desktop** clears the saved
choice and removes the view parameter while keeping the path, other parameters
and fragment. The desktop reader links to the previous and next parts of a
series. Simple View lists every part below the article.

To switch off the desktop for a release, build
with `NEXT_PUBLIC_CLASSIC_MAC=false yarn build` and deploy the static output
through the usual workflow.

## Photo albums

In [photos.ts](../src/constants/photos.ts), `postAlbums` maps post slugs to
album names. The build includes standalone Markdown images from those posts.
Use the image filename without its extension as the key in `photoTitles` to
label a photo. Photos without a title use the album name and a number.

To add a photo independently, put a WebP in `public/assets/photos/` and
append an entry to `extraPhotos`. Reuse an album name to add to an existing
collection or give it a new one.

```ts
{
  key: "sunset-at-baker-beach",
  album: "San Francisco",
  title: "Baker Beach",
  alt: "The Golden Gate Bridge at sunset from Baker Beach",
  src: "/assets/photos/baker-beach.webp",
  width: 1600,
  height: 1200,
}
```

The example opens at `/#photo-sunset-at-baker-beach`. Keep each key unique
and URL-safe. Run `yarn image:variants` to make 360 × 270 WebP thumbnails
for the contact sheet. Commit them with the updated manifest. An optional
`thumb` on an independent photo supplies a custom thumbnail instead.
The viewer still opens the full photo.

## Social previews

Pass the page’s hero to [buildPageMetadata](../src/lib/seo/metadata.ts).
Both cards use it. Articles use the same cover as the reader. Writing and
topic archives use their first listed cover. Tools and games keep their own
artwork. Include descriptive alt text and the image dimensions when known.

Home, Now and Contact have no dedicated share image. Their cards show a
first visit to the desktop. The portraits in **Photos → Portraits** still
identify Alex in the Person schema.

While the fallback is a screenshot, refresh it whenever a change appears on
the default desktop. This includes the selected post, its excerpt, the writing
list, the About window, icons and theme. The [Playwright test](../playwright/tests/share/desktop.spec.ts)
uses a fresh profile and a fixed clock. Its baselines are the public images.
The visual checks in CI compare both with the built site.

1. With `PLAYWRIGHT_BASE_URL` unset, run `yarn test:e2e:visual:update` to
   refresh all affected baselines. To update only the cards with local
   Chromium installed, run `yarn playwright test --project=social-preview --update-snapshots`.
2. Review [Open Graph](../public/assets/desktop/open-graph.png) at 1376 × 720
   and [Twitter](../public/assets/desktop/twitter.png) at 1440 × 720. Check
   the menu, window text and rightmost icons at card size. Update the image
   alt text if the scene changed. Include both PNGs with the site change.
3. Rebuild with `yarn build` and check the image tags in `out/index.html`
   and a post with a cover. The build reads the dimensions and adds a hash
   of each PNG to its URL so a new capture gets a new image URL. Platforms
   may retain an earlier card until they fetch the page again.

If the fallback changes to artwork, retire the screenshot project and its
visual check with that change.

## Routes and search

Use trailing slashes for page URLs and keep filenames such as `/feed.xml`
unchanged. Reuse the [metadata, canonical URL and JSON-LD helpers](../src/lib/seo/)
and check [sitemap](../src/app/sitemap.ts) and [robots](../src/app/robots.ts)
when route visibility changes. The 404 page has a single `noindex` directive
and no homepage canonical.

Check direct links in both the exported HTML and the running desktop.
When the desktop replaces the exported page, it preserves the page’s JSON-LD
for that path. Navigating away removes those scripts and going back restores
them. The Switch menu links to tools and games without requiring a visitor
to open the Applications folder first.

GitHub Pages uses static HTML for the retired About page, the former experiment
index and merged topic URLs. These files use `noindex`, a canonical link and
a meta refresh. Keep them separate from active tools such as Load Flow,
PID, Mandelbrot, ray tracing and seam carving. A redirect in `public/` at an
active route can hide the application. The [discovery tests](../src/app/__tests__/publicDiscovery.test.ts)
record the expected destinations.
