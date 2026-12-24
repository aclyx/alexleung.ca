import { JsonLd } from "react-schemaorg";

import type { WebPage } from "schema-dts";

import { JsonLdBreadcrumbs } from "@/components/JsonLdBreadcrumbs";
import {
  MOONWATCH_PATH,
  MOONWATCH_PREVIEW,
  MOONWATCH_TITLE,
} from "@/constants/moonwatch";
import { Moonwatch } from "@/features/moonwatch/Moonwatch";
import { buildPageMetadata, buildWebPageSchema } from "@/lib/seo";
import { toAbsoluteUrl } from "@/lib/seo/url";

const watch = {
  title: `${MOONWATCH_TITLE} in 3D`,
  path: MOONWATCH_PATH,
  description:
    "Explore the Omega Speedmaster Professional Moonwatch in 3D. Wind calibre 3861, separate its layers, and follow the chronograph from start to reset.",
};

export const metadata = buildPageMetadata({
  ...watch,
  title: `${watch.title} | Alex Leung`,
  images: [MOONWATCH_PREVIEW],
});

export default function Page() {
  return (
    <>
      <JsonLdBreadcrumbs
        items={[
          { name: "Home", item: "/" },
          { name: MOONWATCH_TITLE, item: watch.path },
        ]}
      />
      <JsonLd<WebPage>
        item={{
          ...buildWebPageSchema(watch),
          image: toAbsoluteUrl(MOONWATCH_PREVIEW.url),
        }}
      />
      <Moonwatch />
    </>
  );
}
