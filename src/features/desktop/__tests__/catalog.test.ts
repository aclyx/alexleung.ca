import { join } from "node:path";

import sharp from "sharp";

import { getInlineContentVariantProfile } from "@/lib/imageVariantManifest";

import { buildCatalog } from "../catalog";

it("uses small 4:3 thumbnails only in the Photos contact sheet", async () => {
  const { posts, extraPhotos } = buildCatalog();
  const photos = posts.flatMap((post) => post.photos);
  expect(photos.find((photo) => photo.key === "mossy-cave")).toMatchObject({
    title: "Mossy Cave",
    album: "Southern Utah",
    alt: expect.stringContaining("overhanging orange rock"),
    src: "/assets/blog/trip-to-southern-utah/mossy-cave-content.webp",
  });
  expect(getInlineContentVariantProfile()).not.toContain("thumb");

  for (const { src, thumb } of [...photos, ...extraPhotos]) {
    expect(thumb).not.toBe(src);
    const image = await sharp(join("public", thumb)).metadata();
    expect(image).toMatchObject({ format: "webp", width: 360, height: 270 });
  }
});
