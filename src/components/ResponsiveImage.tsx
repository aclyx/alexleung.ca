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
};

// GitHub Pages serves pre-generated variants, so the browser selects from srcSet.
export function ResponsiveImage({
  placeholder,
  onComplete,
  pictureClassName,
  ...image
}: ResponsiveImageProps) {
  return (
    <picture className={pictureClassName}>
      <img
        {...image}
        style={
          placeholder ? { backgroundImage: `url(${placeholder})` } : undefined
        }
        onLoad={onComplete}
        onError={onComplete}
      />
    </picture>
  );
}
