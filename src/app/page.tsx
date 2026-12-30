import { FiArrowDown, FiArrowRight } from "react-icons/fi";
import { JsonLd } from "react-schemaorg";

import type { Metadata } from "next";

import type { ProfilePage } from "schema-dts";

import { FragmentDetails } from "@/components/FragmentDetails";
import { Hero } from "@/components/Hero";
import { HomeSectionAnalytics } from "@/components/HomeSectionAnalytics";
import { PageLink } from "@/components/PageLink";
import { RssLink } from "@/components/SimplePage";
import { BROWSER_TOOLS } from "@/constants/browserTools";
import { BROWSER_GAMES } from "@/constants/games";
import { NOW_CONTENT } from "@/constants/now";
import { extraPhotos, postAlbums } from "@/constants/photos";
import { RADIO } from "@/constants/radio";
import { Icon } from "@/features/desktop/Icon";
import { getAllPosts } from "@/lib/blogApi";
import { buildPageMetadata, buildProfilePageSchema } from "@/lib/seo";

const title = "Alex Leung | Software Engineer and Writer";
const description =
  "Hi, I’m Alex Leung. This is my take on a classic Mac desktop. Poke around and you’ll find my writing, photos, tools, and games.";
const path = "/";

export const metadata: Metadata = buildPageMetadata({
  title,
  description,
  socialTitle: "Alex Leung",
  socialDescription: "A very personal computer.",
  path,
});

const applications = [
  ...BROWSER_TOOLS.map(({ href, title, icon }) => ({
    path: href,
    name: title,
    icon,
  })),
  ...BROWSER_GAMES,
  RADIO,
];

function DirectoryLink({
  href,
  icon,
  name,
  detail,
  id,
}: {
  href: string;
  icon: string;
  name: string;
  detail: string;
  id?: string;
}) {
  return (
    <PageLink id={id} className="directory-row" href={href}>
      <Icon name={icon} size={28} />
      <span>{name}</span>
      <small>{detail}</small>
      <FiArrowRight aria-hidden />
    </PageLink>
  );
}

export default function Page() {
  const slugs = getAllPosts(["slug"]).map((post) => post.slug);
  const updated = new Date(NOW_CONTENT.updatedAt).toLocaleDateString("en-US", {
    timeZone: "UTC",
    month: "short",
    day: "numeric",
    year: "numeric",
  });
  return (
    <>
      <JsonLd<ProfilePage>
        item={buildProfilePageSchema({ path, title, description })}
      />
      <HomeSectionAnalytics />
      <div className="simple-rail pb-8">
        <Hero slugs={slugs} />
        <nav
          aria-label="Directory"
          className="divide-y divide-line border-y border-line"
        >
          <DirectoryLink
            href="/blog/"
            id="writing"
            name="Writing"
            icon="folder"
            detail={`${slugs.length} posts`}
          />
          <FragmentDetails>
            <summary className="directory-row">
              <Icon name="apps" size={28} />
              <span>Tools and games</span>
              <small>{applications.length} apps</small>
              <FiArrowDown aria-hidden className="group-open:rotate-180" />
            </summary>
            <div
              id="tools"
              className="grid gap-x-5 pb-4 pl-9 sm:grid-cols-2 sm:pl-12"
            >
              {applications.map(({ name, path, icon }) => (
                <PageLink className="simple-link gap-3" key={path} href={path}>
                  <Icon name={icon} size={21} />
                  {name}
                  <FiArrowRight aria-hidden />
                </PageLink>
              ))}
            </div>
          </FragmentDetails>
          <DirectoryLink
            href="#photos"
            name="Photos"
            icon="photos"
            detail="Portraits and trips"
          />
          <DirectoryLink href="/now/" name="Now" icon="now" detail={updated} />
          <DirectoryLink
            href="/contact/"
            name="Contact"
            icon="mail"
            detail="Email and profiles"
          />
        </nav>
        <div className="mt-2 flex justify-end">
          <RssLink />
        </div>
        <section
          id="photos"
          className="hidden scroll-mt-6 py-8 target:block has-[:target]:block"
        >
          <h2 className="text-editorial-label">Photos</h2>
          <div className="flex flex-wrap gap-x-6">
            {Object.entries(postAlbums).map(([slug, album]) => (
              <PageLink
                key={slug}
                className="simple-link"
                href={`/blog/${slug}/`}
              >
                {album}
              </PageLink>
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
      </div>
    </>
  );
}
