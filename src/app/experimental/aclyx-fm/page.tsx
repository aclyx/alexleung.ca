import { RADIO } from "@/constants/radio";
import { buildPageMetadata } from "@/lib/seo";

import { Radio } from "./Radio";

export const metadata = buildPageMetadata({
  path: RADIO.path,
  title: "aclyx FM | Alex Leung",
  description: RADIO.detail,
  images: [
    {
      url: "/assets/aclyx-fm/teahouse.webp",
      width: 836,
      height: 468,
      alt: "A black cat watches the rain from a teahouse window.",
    },
  ],
});

export default function Page() {
  return <Radio />;
}
