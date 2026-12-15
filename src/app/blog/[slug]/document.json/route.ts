import {
  getAllPosts,
  getPostBySlug,
  getRelatedPosts,
  getSeriesNavigation,
} from "@/lib/blogApi";
import {
  getCoverVariantPath,
  getCoverVariantSourceSet,
} from "@/lib/coverVariants";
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
    cover: post.coverImage
      ? {
          src: getCoverVariantPath(post.coverImage, "hero") || post.coverImage,
          srcSet: getCoverVariantSourceSet(post.coverImage, "hero"),
          alt: post.coverAlt || post.title,
        }
      : null,
    related: getRelatedPosts(slug, { limit: 3 }).map(({ slug }) => slug),
    previous: series?.previousPost?.slug,
    next: series?.nextPost?.slug,
  });
}
