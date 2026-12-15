import {
  getAllPosts,
  getPostBySlug,
  getRelatedPosts,
  getSeriesNavigation,
} from "@/lib/blogApi";
import { getReaderCover } from "@/lib/coverVariants";
import markdownToHtml from "@/lib/markdownToHtml";

export const dynamic = "force-static";
export const dynamicParams = false;
export function generateStaticParams() {
  return getAllPosts(["slug"]).map(({ slug }) => ({ slug }));
}

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ slug: string }> }
) {
  const { slug } = await params;
  const post = getPostBySlug(slug);
  if (!post || post.unlisted) return new Response(null, { status: 404 });
  const series = getSeriesNavigation(slug);
  return Response.json({
    html: await markdownToHtml(post.content),
    cover: getReaderCover(post.coverImage, post.coverAlt || post.title),
    related: getRelatedPosts(slug, { limit: 3 }).map(({ slug }) => slug),
    previous: series?.previousPost?.slug,
    next: series?.nextPost?.slug,
  });
}
