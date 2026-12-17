type ResponsiveImageProps = {
  src: string;
  srcSet?: string;
  alt: string;
  width: number;
  height: number;
  sizes: string;
  placeholder?: string;
  onComplete?: () => void;
  className?: string;
  pictureClassName?: string;
  loading?: "eager" | "lazy";
  fetchPriority?: "high" | "low" | "auto";
  decoding?: "sync" | "async" | "auto";
  priority?: boolean;
};

export function ResponsiveImage({
  src,
  srcSet,
  alt,
  width,
  height,
  sizes,
  placeholder,
  onComplete,
  className,
  pictureClassName,
  loading,
  fetchPriority,
  decoding,
  priority,
}: ResponsiveImageProps) {
  return (
    <picture className={pictureClassName}>
      {/* Static export on GitHub Pages uses pre-generated image variants, so a native img with srcSet/sizes is simpler than next/image here. */}
      <img
        src={src}
        srcSet={srcSet}
        alt={alt}
        width={width}
        height={height}
        sizes={sizes}
        style={
          placeholder ? { backgroundImage: `url(${placeholder})` } : undefined
        }
        onLoad={onComplete}
        onError={onComplete}
        className={className}
        loading={priority ? "eager" : loading}
        fetchPriority={fetchPriority}
        decoding={decoding}
      />
    </picture>
  );
}
