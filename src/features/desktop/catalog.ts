import { BROWSER_TOOLS } from "@/constants/browserTools";
import { extraPhotos, getAlbumPhotos } from "@/constants/photos";
import { getAllPosts } from "@/lib/blogApi";
import { getReaderCover } from "@/lib/coverVariants";
import {
  getImageVariant,
  getInlineContentVariantProfile,
  getLargestImageVariant,
} from "@/lib/imageVariantManifest";
import { getAllTags, getTagPath } from "@/lib/tags";

export function buildCatalog() {
  const profiles = getInlineContentVariantProfile();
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
      photos: getAlbumPhotos(slug, content).map((photo) => {
        const image = getLargestImageVariant(photo.src, profiles);
        return {
          ...photo,
          src: image?.path ?? photo.src,
          width: image?.width,
          height: image?.height,
          thumb:
            getImageVariant(photo.src, "thumb")?.path ??
            getImageVariant(photo.src, profiles[0])?.path ??
            photo.src,
        };
      }),
    })
  );
  return {
    posts,
    extraPhotos: extraPhotos.map((photo) => ({
      ...photo,
      thumb:
        photo.thumb ?? getImageVariant(photo.src, "thumb")?.path ?? photo.src,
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
