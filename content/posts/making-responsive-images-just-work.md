---
title: "One Manifest for Responsive Images"
date: "2026-03-04"
updated: "2026-10-24"
excerpt: "The script that resizes images already knows what it named each file. Now it writes the names and widths to a manifest the whole site can use."
coverImage: "/assets/blog/making-responsive-images-just-work/cover.webp"
coverAlt: "Illustration of Alex measuring framed landscape images labeled sm, md, and lg"
tags:
  - "Next.js"
  - "Developer Workflow"
---

I wanted the images on this site to load faster, so I started generating smaller versions and letting the browser choose a file with `srcSet` and `sizes`. If I changed how the generator named those files, though, I had to track down every script and component that pieced together a filename.

Now the generator writes the paths to a manifest when it creates the images. This site exports static files for GitHub Pages, so the variants exist before deployment. During rendering, components and the Markdown pipeline look up those files in `src/generated/imageVariantManifest.json`.

## Generate files and metadata together

For a blog cover, I put a WebP file under `public/assets/`, set `coverImage` in the frontmatter, and run `yarn image:variants`. It also finds local images in Markdown. `yarn build` runs the command before the static export, so I don’t keep a separate list of images.

I use three widths for cards, two for hero images, and two for inline images. The generator uses those profiles to resize the images with `cwebp` and write the manifest. It reads the dimensions from the files themselves. Here’s the entry for the larger of this post’s two hero images.

```json
"hero": {
  "path": "/assets/blog/making-responsive-images-just-work/cover-hero.webp",
  "width": 1280,
  "height": 854
}
```

I can ask for the hero profile using the original cover image path. The manifest tells me which files to use (`hero-sm` and `hero`) and how wide they are. If I change the widths in the generator, `srcSet` picks up the change on the next build.

## How wide will the image be on the page?

The generator knows how wide each file is, but it doesn’t know whether I’ll use the same photo as a thumbnail or stretch it across the page as a cover. That’s why I left `sizes` in the rendering code. It tells the browser how much room the page has for the image.

For this cover, the image helpers use the largest available hero image for `src` and build `srcSet` from the filenames and widths in the manifest. `ResponsiveImage` passes both to an `img` element along with `sizes`.

For inline images, I write ordinary Markdown. The converter does the same lookup and adds the dimensions, responsive sources, and lazy loading.

The loader rejects a manifest with a missing or empty `cover.card`, `cover.hero`, or `inlineContent` profile. But even with all three profiles defined, a particular image can be missing variants. With fewer than two widths to choose from, the page leaves out `srcSet`. With none, the browser can end up downloading the large original and the page still looks fine.
