import { JsonLd } from "react-schemaorg";

import { Metadata } from "next";

import { CollectionPage, ItemList } from "schema-dts";

import {
  TopicRevealList,
  type TopicLink,
} from "@/app/blog/_components/TopicRevealList";
import { FollowItSubscribeForm } from "@/components/FollowItSubscribeForm";
import { JsonLdBreadcrumbs } from "@/components/JsonLdBreadcrumbs";
import { LinkText } from "@/components/LinkText";
import { PageShell } from "@/components/PageShell";
import { ResponsiveContainer } from "@/components/ResponsiveContainer";
import { Tag } from "@/components/Tag";
import { WritingList } from "@/components/WritingList";
import { selectedPostSlugs } from "@/constants/profile";
import { getAllPosts, getSeriesSummaries } from "@/lib/blogApi";
import { getCoverShareImages } from "@/lib/coverVariants";
import {
  buildBlogCollectionPageSchema,
  buildBlogItemListSchema,
  buildPageMetadata,
} from "@/lib/seo";
import { seriesId } from "@/lib/seriesId";
import {
  getAllTags,
  getTagPath,
  isIndexableTag,
  sortTagsByPopularity,
} from "@/lib/tags";

const title = "Writing | Alex Leung";
const description =
  "Alex Leung's posts: workflow notes on coding agents, write-ups of software projects, book notes, and trip logs.";
const path = "/blog";

function SeriesLinks({
  seriesSummaries,
}: {
  seriesSummaries: ReturnType<typeof getSeriesSummaries>;
}) {
  if (seriesSummaries.length === 0) {
    return null;
  }

  return (
    <div>
      <h2 id="series" className="text-editorial-label mb-2">
        Series
      </h2>
      <div className="flex flex-wrap gap-2">
        {seriesSummaries.map((series) => (
          <Tag key={series.name} href={`#${seriesId(series.name)}`}>
            {series.name}
          </Tag>
        ))}
      </div>
    </div>
  );
}

export function generateMetadata(): Metadata {
  const firstCoverPost = getAllPosts(["coverImage", "coverAlt", "title"]).find(
    (post) => post.coverImage
  );
  return buildPageMetadata({
    title,
    description,
    path,
    images: getCoverShareImages(firstCoverPost),
  });
}

export default function BlogIndex() {
  const allPosts = getAllPosts([
    "title",
    "date",
    "slug",
    "excerpt",
    "series",
    "seriesOrder",
    "coverImage",
  ]);
  const topics: TopicLink[] = sortTagsByPopularity(
    getAllTags().filter(isIndexableTag)
  ).map((topic) => ({
    name: topic.name,
    href: getTagPath(topic.name),
  }));
  const seriesSummaries = getSeriesSummaries();

  const collections = [
    {
      id: "selected",
      name: "Selected writing",
      posts: selectedPostSlugs.flatMap((slug) =>
        allPosts.filter((post) => post.slug === slug)
      ),
    },
    ...seriesSummaries.map(({ name }) => ({
      id: seriesId(name),
      name,
      posts: allPosts
        .filter((post) => post.series === name)
        .sort((a, b) => (a.seriesOrder ?? 0) - (b.seriesOrder ?? 0)),
    })),
  ];

  return (
    <>
      <PageShell
        title="Writing"
        titleId="writing"
        description="Notes on software, AI tools, books, and the occasional trip."
        metadata={
          <div className="space-y-4 pt-2">
            <TopicRevealList topics={topics} />
            <div>
              <SeriesLinks seriesSummaries={seriesSummaries} />
              {collections.map(({ id, name, posts }) => (
                <section
                  key={id}
                  id={id}
                  className="mt-4 hidden scroll-mt-6 target:block"
                >
                  <h2 className="text-editorial-label">{name}</h2>
                  <ol>
                    {posts.map((post) => (
                      <li key={post.slug}>
                        <LinkText standalone href={`/blog/${post.slug}/`}>
                          {post.title}
                        </LinkText>
                      </li>
                    ))}
                  </ol>
                  <LinkText standalone href="#writing">
                    All writing ↑
                  </LinkText>
                </section>
              ))}
            </div>
          </div>
        }
      >
        <ResponsiveContainer className="space-y-8 md:space-y-10">
          <WritingList posts={allPosts} />
          <FollowItSubscribeForm
            analyticsPlacement="blog_index"
            className="my-6"
          />
        </ResponsiveContainer>
      </PageShell>
      <JsonLdBreadcrumbs
        items={[
          { name: "Home", item: "/" },
          { name: "Writing", item: "/blog" },
        ]}
      />
      <JsonLd<CollectionPage>
        item={buildBlogCollectionPageSchema({ path, title, description })}
      />
      <JsonLd<ItemList> item={buildBlogItemListSchema(allPosts)} />
    </>
  );
}
