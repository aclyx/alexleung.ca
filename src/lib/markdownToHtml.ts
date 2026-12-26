import type { Element, Root, RootContent } from "hast";
import type { Schema } from "hast-util-sanitize";
import rehypeKatex from "rehype-katex";
import rehypePrettyCode from "rehype-pretty-code";
import rehypeSanitize, { defaultSchema } from "rehype-sanitize";
import rehypeStringify from "rehype-stringify";
import { remark } from "remark";
import remarkMath from "remark-math";
import remarkRehype from "remark-rehype";

import { BASE_URL } from "@/constants";
import {
  getImagePlaceholder,
  getImageVariantSourceSet,
  getInlineContentVariantProfile,
  getLargestImageVariant,
  type VariantInfo,
} from "@/lib/imageVariantManifest";

const sanitizeSchema: Schema = {
  ...defaultSchema,
  attributes: {
    ...defaultSchema.attributes,
    pre: [...(defaultSchema.attributes?.pre || []), ["className"]],
    code: [...(defaultSchema.attributes?.code || []), ["className"]],
    span: [...(defaultSchema.attributes?.span || []), ["className"], ["style"]],
    div: [...(defaultSchema.attributes?.div || []), ["className"]],
    math: [...(defaultSchema.attributes?.math || []), ["xmlns"]],
    annotation: [...(defaultSchema.attributes?.annotation || []), ["encoding"]],
    mtable: [...(defaultSchema.attributes?.mtable || []), ["columnalign"]],
    mtd: [...(defaultSchema.attributes?.mtd || []), ["columnalign"]],
    svg: [
      ...(defaultSchema.attributes?.svg || []),
      ["xmlns"],
      ["width"],
      ["height"],
      ["viewBox"],
    ],
    path: [...(defaultSchema.attributes?.path || []), ["d"]],
    line: [
      ...(defaultSchema.attributes?.line || []),
      ["x1"],
      ["x2"],
      ["y1"],
      ["y2"],
      ["stroke"],
      ["stroke-width"],
    ],
    img: [
      ...(defaultSchema.attributes?.img || []),
      ["width"],
      ["height"],
      ["loading"],
      ["decoding"],
      ["fetchPriority"],
      ["sizes"],
      ["srcSet"],
    ],
  },
  tagNames: [
    ...(defaultSchema.tagNames || []),
    "math",
    "annotation",
    "semantics",
    "mrow",
    "mi",
    "mn",
    "mo",
    "msup",
    "msub",
    "mfrac",
    "msqrt",
    "mspace",
    "mtable",
    "mtr",
    "mtd",
    "svg",
    "path",
    "line",
  ],
};

function visitElements(
  nodes: readonly RootContent[],
  visitor: (node: Element) => void
) {
  for (const node of nodes) {
    if (node.type !== "element") {
      continue;
    }

    visitor(node);
    visitElements(node.children, visitor);
  }
}

// Only these silent illustrations have an AV1 encode and inline controls.
const articleClips = new Map([
  ["/assets/video/moonwatch-winding.mp4", { name: "mainspring", level: "04" }],
  [
    "/assets/video/moonwatch-beat.mp4",
    { name: "balance and escapement", level: "04" },
  ],
  [
    "/assets/video/moonwatch-reset.mp4",
    { name: "chronograph reset", level: "04" },
  ],
]);

function videoSource(src: string, type: string): Element {
  return {
    type: "element",
    tagName: "source",
    properties: { src, type },
    children: [],
  };
}

// Only interpolate build-generated assets into CSS, never a Markdown URL.
function mediaStyle(src: string, variant?: VariantInfo, poster = false) {
  if (!variant) return;
  const ratio = `--media-ratio: ${variant.width} / ${variant.height}`;
  const preview = getImagePlaceholder(src);
  if (!preview) return ratio;
  const layers = poster ? `url("${variant.path}"), ` : "";
  return `${ratio}; --media-preview: ${layers}url(${preview})`;
}

function rehypePostLinksAndMedia() {
  const inlineContentVariantProfile = getInlineContentVariantProfile();

  return (tree: Root) => {
    let section = 0;
    const photos = new Set<string>();
    visitElements(tree.children, (node) => {
      // Share the same fragment identifiers as desktop Reader and Photos.
      if (node.tagName === "h2" || node.tagName === "h3") {
        section++;
        node.properties.id ??= "section-" + section;
      }
      const href = node.properties.href;
      if (node.tagName === "a" && typeof href === "string") {
        const url = URL.parse(href, BASE_URL);
        if (
          url &&
          (url.protocol === "https:" || url.protocol === "http:") &&
          (url.origin !== BASE_URL ||
            (url.pathname.startsWith("/assets/") &&
              url.pathname.endsWith(".html")))
        ) {
          node.properties.target = "_blank";
          node.properties.rel = ["noopener", "noreferrer"];
        }
      }

      // A linked poster remains a playable link in ordinary Markdown readers.
      const [poster] = node.children;
      if (
        node.tagName === "a" &&
        typeof href === "string" &&
        /^\/assets\/video\/[\w-]+\.mp4$/.test(href) &&
        node.children.length === 1 &&
        poster?.type === "element" &&
        poster.tagName === "img" &&
        typeof poster.properties.src === "string"
      ) {
        const label = String(poster.properties.alt || "Play video");
        const clip = articleClips.get(href);
        const src = poster.properties.src;
        const still = getLargestImageVariant(src, inlineContentVariantProfile);
        const style = mediaStyle(src, still, true);
        node.tagName = "video";
        node.properties = {
          controls: true,
          playsInline: true,
          preload: "none",
          ...(clip ? { muted: true } : { src: href }),
          width: still?.width,
          height: still?.height,
          poster: still?.path ?? src,
          ariaLabel: label,
        };
        node.children = [
          {
            type: "element",
            tagName: "a",
            properties: { href },
            children: [{ type: "text", value: label }],
          },
        ];
        if (clip) {
          node.children.unshift(
            videoSource(
              href.replace(/\.mp4$/, ".av1.mp4"),
              `video/mp4; codecs="av01.0.${clip.level}M.08"`
            ),
            videoSource(href, "video/mp4")
          );
        }

        // Print engines can omit both video frames and CSS backgrounds.
        // Keep the Markdown image and reuse the video’s cached poster.
        const video = { ...node };
        poster.properties = {
          dataPrintPoster: true,
          src: video.properties.poster,
          alt: label,
          width: still?.width,
          height: still?.height,
        };
        node.tagName = "span";
        node.properties = { dataClip: clip?.name, style };
        node.children = [poster, video];
        return;
      }

      if (node.tagName !== "img" || node.properties.dataPrintPoster) {
        return;
      }

      const properties = (node.properties ||= {});
      const src = properties.src;
      if (typeof src !== "string" || !src.startsWith("/")) {
        return;
      }

      const key = src.match(/^\/assets\/blog\/.*\/([^/]+)\.webp$/)?.[1];
      if (key && !photos.has(key)) {
        properties.id = "photo-" + key;
        photos.add(key);
      }
      const primaryVariant = getLargestImageVariant(
        src,
        inlineContentVariantProfile
      );
      const primarySrc = primaryVariant?.path || src;
      properties.src = primarySrc;
      properties.style = mediaStyle(src, primaryVariant);
      properties.loading = "lazy";
      properties.decoding = "async";
      properties.fetchPriority = "low";
      properties.sizes = "(min-width: 1024px) 896px, 100vw";

      const srcSet = getImageVariantSourceSet(src, inlineContentVariantProfile);
      if (srcSet) {
        properties.srcSet = srcSet;
      }

      if (primaryVariant) {
        properties.width = primaryVariant.width;
        properties.height = primaryVariant.height;
      }
    });
  };
}

export default async function markdownToHtml(markdown: string) {
  const result = await remark()
    .use(remarkMath)
    .use(remarkRehype)
    .use(rehypeKatex)
    .use(rehypePrettyCode, {
      theme: "github-dark",
      keepBackground: true,
    })
    .use(rehypeSanitize, sanitizeSchema)
    .use(rehypePostLinksAndMedia)
    .use(rehypeStringify)
    .process(markdown);

  return result.toString();
}
