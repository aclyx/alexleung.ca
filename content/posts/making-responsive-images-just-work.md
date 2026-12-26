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

For a blog cover, I add a WebP source under `public/assets/`, reference it in the post’s `coverImage` frontmatter, and run `yarn image:variants`. The same command discovers local images referenced in Markdown. `yarn build` runs it before the static export, so adding a post does not require a separate list of images to process.

The generator defines profiles for different uses: three card widths, two hero widths, and two inline-content widths. It uses those definitions both to generate the files with `cwebp` and to populate the manifest. Each source path maps to the available variants, with dimensions read from the files themselves. For example, the hero entry for this post’s cover is:

```json
"hero": {
  "path": "/assets/blog/making-responsive-images-just-work/cover-hero.webp",
  "width": 1280,
  "height": 854
}
```

For this cover, I can ask for the hero profile using the original image path. The manifest tells me which files to use (`hero-sm` and `hero`) and how wide they are. If I change the widths in the generator, `srcSet` picks up the change on the next build.

## How wide will the image be on the page?

Cover helpers select the largest available variant in the requested profile for `src` and build a width-based `srcSet` from the available entries. `ResponsiveImage` passes those values to a native `img`. For inline images, the Markdown conversion applies the same lookup before producing HTML, adding dimensions and lazy loading along with the responsive sources. The post itself keeps an ordinary Markdown image reference.

I left `sizes` in the rendering code. The generator knows how wide each file is, but it doesn’t know whether I’ll use the same photo as a thumbnail or stretch it across the page as a cover.

A broken manifest and a missing variant fail differently. The loader rejects missing or empty `cover.card`, `cover.hero`, and `inlineContent` profile definitions. An individual blog image can fall back to its source when no matching variant is available. With fewer than two available variants, it gets no `srcSet`. The page can look fine even when the browser has downloaded the large original.
