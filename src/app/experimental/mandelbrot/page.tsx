import { FiArrowRight } from "react-icons/fi";
import { JsonLd } from "react-schemaorg";

import { Metadata } from "next";

import { WebPage } from "schema-dts";

import { JsonLdBreadcrumbs } from "@/components/JsonLdBreadcrumbs";
import { PageLink } from "@/components/PageLink";
import { PageShell } from "@/components/PageShell";
import { ResponsiveContainer } from "@/components/ResponsiveContainer";
import { getBrowserToolShareImages } from "@/constants/browserTools";
import {
  MANDELBROT_DESCRIPTION,
  MANDELBROT_PAGE_TITLE,
  MANDELBROT_PATH,
  MANDELBROT_TITLE,
} from "@/constants/mandelbrot";
import { buildPageMetadata, buildWebPageSchema } from "@/lib/seo";

import { PlaygroundLinks } from "../_components/PlaygroundLinks";
import { MandelbrotExplorer } from "./_components/MandelbrotExplorer";

export const metadata: Metadata = buildPageMetadata({
  title: MANDELBROT_PAGE_TITLE,
  description: MANDELBROT_DESCRIPTION,
  path: MANDELBROT_PATH,
  images: getBrowserToolShareImages("mandelbrot"),
});

export default function MandelbrotPage() {
  return (
    <>
      <JsonLdBreadcrumbs
        items={[
          { name: "Home", item: "/" },
          { name: MANDELBROT_TITLE, item: MANDELBROT_PATH },
        ]}
      />
      <JsonLd<WebPage>
        item={buildWebPageSchema({
          path: MANDELBROT_PATH,
          title: MANDELBROT_PAGE_TITLE,
          description: MANDELBROT_DESCRIPTION,
        })}
      />

      <PageShell
        title={MANDELBROT_TITLE}
        titleId="mandelbrot-explorer"
        action={
          <PageLink
            className="simple-link"
            href="/blog/small-interactive-tools-with-a-coding-agent/"
          >
            Why deep zooms need more digits <FiArrowRight aria-hidden />
          </PageLink>
        }
      >
        <MandelbrotExplorer />
        <ResponsiveContainer>
          <PlaygroundLinks />
        </ResponsiveContainer>
      </PageShell>
    </>
  );
}
