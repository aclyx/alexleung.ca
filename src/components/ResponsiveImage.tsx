import type { CSSProperties } from "react";

type ResponsiveImageProps = {
  src: string;
  srcSet?: string;
  alt: string;
  width: number;
  height: number;
  sizes: string;
  placeholder?: string;
  className?: string;
  pictureClassName?: string;
  loading?: "eager" | "lazy";
  fetchPriority?: "high" | "low" | "auto";
  decoding?: "sync" | "async" | "auto";
};

// GitHub Pages serves pre-generated variants, so the browser selects from srcSet.
export function ResponsiveImage({
  placeholder,
  pictureClassName,
  ...image
}: ResponsiveImageProps) {
  const style: CSSProperties & { "--media-preview"?: string } = {
    "--media-preview": placeholder ? `url(${placeholder})` : undefined,
  };
  return (
    <picture className={pictureClassName}>
      <img key={image.src} {...image} style={style} />
    </picture>
  );
}
