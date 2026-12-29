import { FiArrowLeft } from "react-icons/fi";

import { PageLink } from "@/components/PageLink";

export function PlaygroundLinks({
  current,
}: {
  current?: "ray-tracing" | "seam-carving";
}) {
  return (
    <nav
      aria-label={current ? "More playgrounds" : "Tools"}
      className="standalone-only mt-11 flex flex-wrap justify-between gap-x-6 border-t border-line pt-2"
    >
      <PageLink className="simple-link" href="/#tools">
        <FiArrowLeft aria-hidden /> Tools and games
      </PageLink>
      {current === "ray-tracing" && (
        <PageLink className="simple-link" href="/experimental/seam-carving/">
          Content-aware resizing
        </PageLink>
      )}
      {current === "seam-carving" && (
        <PageLink className="simple-link" href="/experimental/ray-tracing/">
          Ray tracing
        </PageLink>
      )}
    </nav>
  );
}
