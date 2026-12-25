import { LinkText } from "@/components/LinkText";

export function PlaygroundLinks({
  current,
}: {
  current: "ray-tracing" | "seam-carving";
}) {
  return (
    <nav
      aria-label="More playgrounds"
      className="mt-12 flex flex-wrap gap-x-6 gap-y-2 border-t border-line pt-5 text-sm"
    >
      {current === "ray-tracing" ? (
        <LinkText standalone href="/experimental/seam-carving/">
          Content-aware resizing
        </LinkText>
      ) : (
        <LinkText standalone href="/experimental/ray-tracing/">
          Ray tracing
        </LinkText>
      )}
      <LinkText standalone href="/#tools">
        All browser tools
      </LinkText>
    </nav>
  );
}
