import { getBrowserToolShareImages } from "@/constants/browserTools";
import { Moonwatch } from "@/features/moonwatch/Moonwatch";
import { buildPageMetadata } from "@/lib/seo";

export const metadata = buildPageMetadata({
  title: "Omega Speedmaster Professional | Alex Leung",
  path: "/experimental/moonwatch/",
  description:
    "Explore a 3D model of the Omega Speedmaster Professional and its calibre 3861 movement. Separate the reverse panda dial, wind the watch, set the time, and operate the chronograph.",
  images: getBrowserToolShareImages("moonwatch"),
});

export default function Page() {
  return <Moonwatch />;
}
