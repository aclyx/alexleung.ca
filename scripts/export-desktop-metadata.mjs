import { glob, readFile, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";

import { JSDOM } from "jsdom";

import { readPageMetadata } from "../src/lib/seo/readPageMetadata.ts";

// Window navigation can reuse Next's exact tags without downloading the page
// body or maintaining another catalog of descriptions, images and schemas.
for await (const file of glob("out/**/index.html")) {
  const { window } = new JSDOM(await readFile(file, "utf8"));
  const doc = window.document;
  if (
    doc.querySelector("main#main-content") &&
    doc.querySelector('link[rel="canonical"]')
  ) {
    await writeFile(
      join(dirname(file), "desktop-meta.json"),
      JSON.stringify(readPageMetadata(doc))
    );
  }
  window.close();
}
