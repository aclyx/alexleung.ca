"use client";

import { useState } from "react";

import { ResponsiveImage } from "@/components/ResponsiveImage";

type CoverImageProps = {
  src: string;
  srcSet?: string;
  alt: string;
  sizes: string;
  placeholder?: string;
  className?: string;
  priority?: boolean;
};

export function CoverImage({
  src,
  srcSet,
  alt,
  sizes,
  placeholder,
  className = "",
  priority = false,
}: CoverImageProps) {
  const [loaded, setLoaded] = useState<string>();
  return (
    <div className={`overflow-hidden rounded-lg ${className}`.trim()}>
      <ResponsiveImage
        src={src}
        srcSet={srcSet}
        alt={alt}
        width={1200}
        height={630}
        sizes={sizes}
        placeholder={loaded === src ? undefined : placeholder}
        onComplete={() => setLoaded(src)}
        pictureClassName="block w-full"
        priority={priority}
        loading={priority ? "eager" : "lazy"}
        fetchPriority={priority ? "high" : "auto"}
        decoding={priority ? "sync" : "async"}
        className="aspect-[16/9] w-full bg-cover bg-center bg-no-repeat object-cover object-center"
      />
    </div>
  );
}
