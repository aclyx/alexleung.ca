import { getAllPosts } from "@/lib/blogApi";

export const dynamic = "force-static";
export function GET() {
  return Response.json(
    Object.fromEntries(
      getAllPosts(["slug", "content"]).map(({ slug, content }) => [
        slug,
        content.toLowerCase(),
      ])
    )
  );
}
