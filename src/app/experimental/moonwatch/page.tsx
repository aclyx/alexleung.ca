import { getBrowserToolShareImages } from "@/constants/browserTools";
import { Moonwatch } from "@/features/moonwatch/Moonwatch";
import { buildPageMetadata } from "@/lib/seo";

export const metadata = buildPageMetadata({
  title: "Inside the Moonwatch | Alex Leung",
  path: "/experimental/moonwatch/",
  description:
    "Explore a 3D model of the Omega Speedmaster calibre 3861. Separate the reverse panda dial, wind the watch, set the time, and operate the chronograph.",
  images: getBrowserToolShareImages("moonwatch"),
});

export default function Page() {
  return <Moonwatch />;
}
