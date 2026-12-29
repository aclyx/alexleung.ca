import { JsonLd } from "react-schemaorg";

import { Metadata } from "next";

import { WebPage } from "schema-dts";

import { JsonLdBreadcrumbs } from "@/components/JsonLdBreadcrumbs";
import { NowEntry } from "@/components/NowEntry";
import { SimplePage } from "@/components/SimplePage";
import { NOW_CONTENT, NOW_PAGE_LAST_UPDATED_DISPLAY } from "@/constants/now";
import { buildPageMetadata, buildWebPageSchema } from "@/lib/seo";

const title = "Now | Alex Leung";
const description =
  "Current notes from Alex Leung on learning, reading, and everyday life.";
const path = "/now";

export const metadata: Metadata = buildPageMetadata({
  title,
  description,
  path,
});

export default function NowPage() {
  return (
    <>
      <JsonLdBreadcrumbs
        items={[
          { name: "Home", item: "/" },
          { name: "Now", item: "/now" },
        ]}
      />
      <JsonLd<WebPage>
        item={buildWebPageSchema({
          path,
          title,
          description,
        })}
      />

      <SimplePage
        title="Now"
        id="now"
        metadata={
          <time dateTime={NOW_CONTENT.updatedAt}>
            Updated {NOW_PAGE_LAST_UPDATED_DISPLAY}
          </time>
        }
      >
        <div className="max-w-[665px] space-y-8 text-[17px] leading-relaxed md:text-lg">
          {NOW_CONTENT.entries.map((entry) => (
            <NowEntry key={entry.id} entry={entry} className="space-y-1.5" />
          ))}
        </div>
      </SimplePage>
    </>
  );
}
