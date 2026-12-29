import { JsonLd } from "react-schemaorg";

import { Metadata } from "next";
import { notFound } from "next/navigation";

import { BlogPosting } from "schema-dts";

import { CoverImage } from "@/components/CoverImage";
import { JsonLdBreadcrumbs } from "@/components/JsonLdBreadcrumbs";
import { PageLink } from "@/components/PageLink";
import { SimplePage } from "@/components/SimplePage";
import {
  getAllPosts,
  getPostBySlug,
  getRelatedPosts,
  getSeriesNavigation,
} from "@/lib/blogApi";
import { getCoverShareImages, getReaderCover } from "@/lib/coverVariants";
import { formatIsoDateForDisplay } from "@/lib/date";
import markdownToHtml from "@/lib/markdownToHtml";
import {
  buildBlogPostingSchema,
  buildPageMetadata,
  toCanonical,
} from "@/lib/seo";
import { getTagPath } from "@/lib/tags";

import { ArticleBody } from "./_components/ArticleBody";
import { BlogPostAnalytics } from "./_components/BlogPostAnalytics";
import { ReadingProgress } from "./_components/ReadingProgress";

export const dynamicParams = false;

export async function generateMetadata(props: Props): Promise<Metadata> {
  const { slug } = await props.params;
  const post = getPostBySlug(slug, [
    "title",
    "excerpt",
    "coverImage",
    "coverAlt",
    "date",
    "updated",
    "unlisted",
  ]);

  if (!post) {
    return notFound();
  }

  const title = `${post.title} | Alex Leung`;
  const description =
    post.excerpt || `Read ${post.title} on Alex Leung's blog.`;
  const path = `/blog/${slug}`;

  const metadata = buildPageMetadata({
    title,
    description,
    path,
    type: "article",
    images: getCoverShareImages(post),
  });

  return {
    ...metadata,
    ...(post.unlisted ? { robots: { index: false, follow: true } } : {}),
    authors: [{ name: "Alex Leung", url: toCanonical("/") }],
    openGraph: {
      ...metadata.openGraph,
      type: "article",
      publishedTime: new Date(post.date).toISOString(),
      modifiedTime: new Date(post.updated || post.date).toISOString(),
    },
  };
}

export async function generateStaticParams() {
  return getAllPosts(["slug"], { includeUnlisted: true }).map(({ slug }) => ({
    slug,
  }));
}

type Props = {
  params: Promise<{
    slug: string;
  }>;
};

export default async function Post({ params }: Props) {
  const { slug } = await params;
  const post = getPostBySlug(slug, [
    "title",
    "date",
    "updated",
    "slug",
    "content",
    "coverImage",
    "coverAlt",
    "excerpt",
    "tags",
  ]);

  if (!post) {
    return notFound();
  }

  const content = await markdownToHtml(post.content);
  const relatedPosts = getRelatedPosts(post.slug);
  const seriesNavigation = getSeriesNavigation(post.slug);
  const cover = getReaderCover(
    post.coverImage,
    post.coverAlt || `Cover for ${post.title}`
  );

  return (
    <>
      <JsonLdBreadcrumbs
        items={[
          { name: "Home", item: "/" },
          { name: "Writing", item: "/blog" },
          { name: post.title, item: `/blog/${post.slug}` },
        ]}
      />
      <JsonLd<BlogPosting>
        item={buildBlogPostingSchema({
          slug: post.slug,
          title: post.title,
          description: post.excerpt,
          coverImage: post.coverImage,
          date: post.date,
          updated: post.updated,
          tags: post.tags,
        })}
      />
      <BlogPostAnalytics slug={post.slug} title={post.title} />
      <ReadingProgress startId="post-title" endSelector="main article .prose" />
      <SimplePage
        title={post.title}
        id="post-title"
        backToWriting
        metadata={
          <div className="flex flex-wrap items-baseline gap-x-2.5 gap-y-1">
            <time dateTime={post.date}>
              {formatIsoDateForDisplay(post.date)}
            </time>
            {post.tags.map((tag) => (
              <span className="inline-flex items-baseline gap-2.5" key={tag}>
                <span aria-hidden>·</span>
                <PageLink
                  className="text-accent-link underline decoration-accent-link/40 underline-offset-4 hover:decoration-current"
                  href={getTagPath(tag)}
                >
                  {tag}
                </PageLink>
              </span>
            ))}
          </div>
        }
      >
        <article className="[overflow-wrap:anywhere]">
          {cover ? (
            <CoverImage {...cover} className="mb-6 sm:mx-0 md:mb-8" priority />
          ) : null}
          <ArticleBody
            slug={post.slug}
            article={{
              html: content,
              related: relatedPosts.map(({ slug }) => slug),
              previous: seriesNavigation?.previousPost?.slug,
              next: seriesNavigation?.nextPost?.slug,
            }}
          />
          {seriesNavigation && (
            <nav
              aria-label={`${seriesNavigation.name} series navigation`}
              className="mt-10"
            >
              <h2 className="text-editorial-heading mb-3">
                {seriesNavigation.name}
              </h2>
              <ol>
                {seriesNavigation.parts.map((part, index) => (
                  <li
                    key={part.slug}
                    className="grid min-h-11 grid-cols-[66px_minmax(0,1fr)] items-baseline gap-3"
                  >
                    <span className="font-mono text-sm text-muted">
                      Part {index + 1}
                    </span>
                    {part.slug === post.slug ? (
                      <span aria-current="page" className="py-2.5">
                        {part.title}
                      </span>
                    ) : (
                      <PageLink
                        href={`/blog/${part.slug}/`}
                        className="py-2.5 text-accent-link underline decoration-accent-link/40 underline-offset-4 hover:decoration-current"
                      >
                        {part.title}
                      </PageLink>
                    )}
                  </li>
                ))}
              </ol>
            </nav>
          )}
        </article>
      </SimplePage>
    </>
  );
}
