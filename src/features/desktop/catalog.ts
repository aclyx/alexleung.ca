import { BROWSER_TOOLS } from "@/constants/browserTools";
import { extraPhotos, postAlbums } from "@/constants/photos";
import { getAllPosts } from "@/lib/blogApi";
import { getReaderCover } from "@/lib/coverVariants";
import {
  getImageVariant,
  getInlineContentVariantProfile,
  getLargestImageVariant,
} from "@/lib/imageVariantManifest";
import { getAllTags, getTagPath } from "@/lib/tags";

export function buildCatalog() {
  const posts = getAllPosts().map(
    ({
      slug,
      title,
      date,
      excerpt,
      tags,
      series,
      seriesOrder,
      readingTimeMinutes,
      coverImage,
      coverAlt,
      content,
    }) => ({
      slug,
      title,
      date,
      excerpt,
      tags,
      series,
      seriesOrder,
      cover: getReaderCover(coverImage, coverAlt || title),
      minutes:
        readingTimeMinutes ??
        Math.max(1, Math.ceil(content.split(/\s+/).length / 220)),
      photos: postAlbums[slug]
        ? Array.from(
            content.matchAll(
              /^!\[([^\]]*)\]\((\/assets\/blog\/[^)]+\.webp)\)/gm
            ),
            ([, alt, src], index) => {
              const profiles = getInlineContentVariantProfile();
              const image = getLargestImageVariant(src, profiles);
              return {
                alt,
                album: postAlbums[slug],
                title: postAlbums[slug] + " " + (index + 1),
                key:
                  src.split("/").pop()?.replace(".webp", "") ?? String(index),
                src: image?.path ?? src,
                width: image?.width,
                height: image?.height,
                thumb: getImageVariant(src, profiles[0])?.path ?? src,
              };
            }
          )
        : [],
    })
  );
  return {
    posts,
    extraPhotos: extraPhotos.map((photo) => ({
      ...photo,
      thumb: photo.thumb ?? photo.src,
    })),
    tags: getAllTags().map(({ name }) => ({ name, path: getTagPath(name) })),
    tools: BROWSER_TOOLS.map(({ id, title, href, icon, description }) => ({
      id,
      title,
      href,
      icon,
      description,
    })),
  };
}
export type Catalog = ReturnType<typeof buildCatalog>;
