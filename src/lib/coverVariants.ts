import {
  getCoverVariantProfile,
  getImageVariantSourceSet,
  getLargestImageVariant,
  type VariantInfo,
} from "@/lib/imageVariantManifest";

type CoverVariant = "card" | "hero";

export function getCoverShareImages(post?: {
  title: string;
  coverImage?: string;
  coverAlt?: string;
}) {
  if (!post?.coverImage) return;
  const hero = getCoverVariant(post.coverImage, "hero");
  return [
    {
      url: hero?.path ?? post.coverImage,
      alt: post.coverAlt || `Cover for ${post.title}`,
      width: hero?.width,
      height: hero?.height,
    },
  ];
}

export function getReaderCover(src: string | undefined, alt: string) {
  if (!src) return null;
  return {
    src: getCoverVariantPath(src, "hero") || src,
    srcSet: getCoverVariantSourceSet(src, "hero"),
    alt,
  };
}

export function getCoverVariantSourceSet(
  src: string | undefined,
  variant: CoverVariant
): string | undefined {
  const variantNames = getCoverVariantProfile(variant);
  return getImageVariantSourceSet(src, variantNames);
}

export function getCoverVariantPath(
  src: string | undefined,
  variant: CoverVariant
): string | undefined {
  return getCoverVariant(src, variant)?.path;
}

export function getCoverVariant(
  src: string | undefined,
  variant: CoverVariant
): VariantInfo | undefined {
  return getLargestImageVariant(src, getCoverVariantProfile(variant));
}
