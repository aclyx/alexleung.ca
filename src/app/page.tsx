import { JsonLd } from "react-schemaorg";

import { Metadata } from "next";
import Link from "next/link";

import type { ProfilePage } from "schema-dts";

import { BrowserToolGrid } from "@/app/_components/BrowserToolGrid";
import { Hero } from "@/components/Hero";
import { HomeSectionAnalytics } from "@/components/HomeSectionAnalytics";
import { LinkText } from "@/components/LinkText";
import { ResponsiveContainer } from "@/components/ResponsiveContainer";
import { ResponsiveImage } from "@/components/ResponsiveImage";
import { WritingList } from "@/components/WritingList";
import { BROWSER_GAMES } from "@/constants/games";
import { extraPhotos, postAlbums } from "@/constants/photos";
import { selectedPostSlugs } from "@/constants/profile";
import { RADIO } from "@/constants/radio";
import { getPostBySlug } from "@/lib/blogApi";
import {
  getStaticImageFallback,
  getStaticImageSourceSet,
} from "@/lib/localImageMetadata";
import { buildPageMetadata, buildProfilePageSchema } from "@/lib/seo";

const title = "Alex Leung | Software Engineer and Writer";
const description =
  "Alex Leung built his personal site to feel like a classic Macintosh desktop. Browse his writing and photos, or try his tools and games.";
const path = "/";

export const metadata: Metadata = buildPageMetadata({
  title,
  description,
  socialTitle: "Alex Leung",
  socialDescription: "A very personal computer.",
  path,
});

export default function Page() {
  const selectedPosts = selectedPostSlugs
    .map((slug) =>
      getPostBySlug(slug, [
        "slug",
        "title",
        "date",
        "excerpt",
        "coverImage",
        "unlisted",
      ])
    )
    .filter((post) => post !== null)
    .filter((post) => !post.unlisted);
  const featuredPost = getPostBySlug("two-nights-in-desolation-wilderness", [
    "slug",
    "title",
    "unlisted",
  ]);
  const photo = getStaticImageFallback("homeFeature");
  const featuredPhoto =
    featuredPost && !featuredPost.unlisted ? (
      <figure>
        <Link
          href={`/blog/${featuredPost.slug}/`}
          aria-label={`Read ${featuredPost.title}`}
          className="block rounded-lg focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent-link focus-visible:ring-offset-4 focus-visible:ring-offset-paper"
        >
          <ResponsiveImage
            src={photo.path}
            srcSet={getStaticImageSourceSet("homeFeature")}
            placeholder={photo.placeholder}
            alt="Campsite beside Granite Lake, with backpacks and cooking gear on the granite"
            width={photo.width}
            height={photo.height}
            sizes="(min-width: 1120px) 440px, (min-width: 768px) 40vw, calc(100vw - 2.5rem)"
            className="aspect-[3/2] w-full rounded-lg object-cover"
            pictureClassName="block"
            loading="lazy"
            decoding="async"
          />
        </Link>
        <figcaption className="mt-3 text-sm leading-relaxed text-muted">
          Our first campsite, at Granite Lake, from{" "}
          <LinkText href={`/blog/${featuredPost.slug}/`}>
            {featuredPost.title}
          </LinkText>
          .
        </figcaption>
      </figure>
    ) : null;

  return (
    <>
      <JsonLd<ProfilePage>
        item={buildProfilePageSchema({ path, title, description })}
      />
      <HomeSectionAnalytics />
      <Hero aside={featuredPhoto} />
      <ResponsiveContainer>
        <section
          id="writing"
          aria-labelledby="selected-writing-heading"
          className="py-8 md:py-10"
        >
          <div className="mb-2 flex items-center justify-between gap-5">
            <h2 id="selected-writing-heading" className="text-editorial-label">
              Selected writing
            </h2>
            <div className="flex text-sm">
              <LinkText href="/blog/" standalone>
                All writing →
              </LinkText>
            </div>
          </div>
          <WritingList posts={selectedPosts} headingLevel="h3" />
        </section>
        <section
          id="photos"
          className="hidden scroll-mt-6 py-8 target:block has-[:target]:block"
        >
          <h2 className="text-editorial-label">Photos</h2>
          <div className="flex flex-wrap gap-x-6">
            {Object.entries(postAlbums).map(([slug, album]) => (
              <LinkText key={slug} standalone href={`/blog/${slug}/`}>
                {album}
              </LinkText>
            ))}
          </div>
          <div className="grid gap-6 sm:grid-cols-2">
            {extraPhotos.map((photo) => (
              <figure
                key={photo.key}
                id={"photo-" + photo.key}
                className="scroll-mt-6 target:col-span-full"
              >
                <img
                  loading="lazy"
                  src={photo.src}
                  width={photo.width}
                  height={photo.height}
                  alt={photo.alt}
                  className="mx-auto max-h-[75vh]"
                />
                <figcaption className="mt-2 text-sm">{photo.title}</figcaption>
              </figure>
            ))}
          </div>
        </section>
        <section
          id="tools"
          aria-labelledby="browser-tools-heading"
          className="border-t border-line py-8 md:py-10"
        >
          <h2 id="browser-tools-heading" className="text-editorial-label mb-5">
            Browser tools
          </h2>
          <BrowserToolGrid />
        </section>
        <section
          aria-labelledby="games-heading"
          className="border-t border-line py-8 md:py-10"
        >
          <h2 id="games-heading" className="text-editorial-label mb-2">
            Games and radio
          </h2>
          <div className="flex flex-wrap gap-x-5">
            {BROWSER_GAMES.map((game) => (
              <LinkText key={game.id} href={game.path} standalone>
                {game.name}
              </LinkText>
            ))}
            <LinkText href={RADIO.path} standalone>
              {RADIO.name}
            </LinkText>
          </div>
        </section>
      </ResponsiveContainer>
    </>
  );
}
