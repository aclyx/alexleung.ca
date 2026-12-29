import { FiArrowDown } from "react-icons/fi";
import { JsonLd } from "react-schemaorg";

import { Metadata } from "next";

import { CollectionPage, ItemList } from "schema-dts";

import { FragmentDetails } from "@/components/FragmentDetails";
import { JsonLdBreadcrumbs } from "@/components/JsonLdBreadcrumbs";
import { PageLink } from "@/components/PageLink";
import { RssLink, SimplePage, SubscribeLink } from "@/components/SimplePage";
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
    "series",
    "seriesOrder",
  ]);
  const topics = sortTagsByPopularity(getAllTags().filter(isIndexableTag));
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
      <SimplePage
        title="Writing"
        id="writing"
        action={<RssLink />}
        footer={<SubscribeLink />}
      >
        <div className="-mt-5 mb-6 md:-mt-7">
          <FragmentDetails>
            <summary className="simple-link list-none [&::-webkit-details-marker]:hidden">
              Topics and series{" "}
              <FiArrowDown aria-hidden className="group-open:rotate-180" />
            </summary>
            <div id="topics" className="flex flex-wrap items-baseline gap-x-4">
              <h2 className="min-w-14 text-sm font-semibold">Topics</h2>
              {topics.map(({ name }) => (
                <PageLink
                  key={name}
                  className="simple-link underline decoration-accent-link/40 underline-offset-4"
                  href={getTagPath(name)}
                >
                  {name}
                </PageLink>
              ))}
            </div>
            {!!seriesSummaries.length && (
              <div
                id="series"
                className="flex flex-wrap items-baseline gap-x-4"
              >
                <h2 className="min-w-14 text-sm font-semibold">Series</h2>
                {seriesSummaries.map(({ name }) => (
                  <a
                    key={name}
                    className="simple-link underline decoration-accent-link/40 underline-offset-4"
                    href={`#${seriesId(name)}`}
                  >
                    {name}
                  </a>
                ))}
              </div>
            )}
          </FragmentDetails>
          {collections.map(({ id, name, posts }) => (
            <section
              key={id}
              id={id}
              className="mt-4 hidden scroll-mt-6 target:block"
            >
              <h2 className="text-editorial-heading">{name}</h2>
              <ol>
                {posts.map((post) => (
                  <li key={post.slug}>
                    <PageLink
                      className="simple-link"
                      href={`/blog/${post.slug}/`}
                    >
                      {post.title}
                    </PageLink>
                  </li>
                ))}
              </ol>
              <a className="simple-link" href="#writing">
                All writing ↑
              </a>
            </section>
          ))}
        </div>
        <WritingList posts={allPosts} />
      </SimplePage>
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
