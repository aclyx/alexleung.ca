import type { Nodes } from "hast";
import { remark } from "remark";
import remarkMath from "remark-math";
import remarkRehype from "remark-rehype";

import { getAllPosts } from "@/lib/blogApi";

const markdown = remark().use(remarkMath).use(remarkRehype);

// Index the labels and image descriptions without hidden link destinations.
function searchText(node: Nodes): string {
  if (node.type === "text") return node.value;
  if (node.type === "element" && node.tagName === "img")
    return String(node.properties.alt ?? "");
  return "children" in node ? node.children.map(searchText).join("") : "";
}

export const dynamic = "force-static";
export function GET() {
  return Response.json(
    Object.fromEntries(
      getAllPosts(["slug", "content"]).map(({ slug, content }) => [
        slug,
        searchText(markdown.runSync(markdown.parse(content))).toLowerCase(),
      ])
    )
  );
}
