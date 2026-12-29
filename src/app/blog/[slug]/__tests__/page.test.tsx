import { render, screen, within } from "@testing-library/react";

import {
  getAllPosts,
  getRelatedPosts,
  getSeriesNavigation,
} from "@/lib/blogApi";

import Post, { generateMetadata, generateStaticParams } from "../page";

jest.mock("@/lib/markdownToHtml", () => ({
  __esModule: true,
  default: jest.fn(async () => "<p>Rendered body</p>"),
}));

jest.mock("@/lib/blogApi", () => ({
  getPostBySlug: jest.fn((slug: string, fields?: string[]) => {
    const post = {
      slug,
      title: "Cover Alt Hero",
      date: "2026-01-01T00:00:00.000Z",
      updated: slug === "revised" ? "2026-03-01T00:00:00.000Z" : undefined,
      content: "Body",
      coverImage: slug === "no-cover" ? undefined : "/assets/blog/cover.webp",
      coverAlt: "A laptop beside a notebook on a desk.",
      excerpt: "A short summary.",
      tags: ["AI"],
      unlisted: slug === "unlisted",
    };

    if (!fields) {
      return post;
    }

    return Object.fromEntries(
      fields.map((field) => {
        const valuesByField: Record<string, unknown> = post;
        return [field, valuesByField[field]];
      })
    );
  }),
  getAllPosts: jest.fn(() => []),
  getRelatedPosts: jest.fn(() => []),
  getSeriesNavigation: jest.fn(() => null),
}));

const mockedGetSeriesNavigation = jest.mocked(getSeriesNavigation);
const mockedGetRelatedPosts = jest.mocked(getRelatedPosts);

describe("Blog post page", () => {
  beforeEach(() => {
    mockedGetSeriesNavigation.mockReturnValue(null);
    mockedGetRelatedPosts.mockReturnValue([]);
  });

  it("exports unlisted URLs and marks them noindex without removing their canonical URL", async () => {
    jest.mocked(getAllPosts).mockReturnValueOnce([
      {
        slug: "unlisted",
        title: "Unlisted",
        date: "2026-01-01",
        tags: [],
        content: "Body",
        draft: false,
        unlisted: true,
      },
    ]);
    expect(await generateStaticParams()).toEqual([{ slug: "unlisted" }]);
    expect(getAllPosts).toHaveBeenLastCalledWith(["slug"], {
      includeUnlisted: true,
    });

    const metadata = await generateMetadata({
      params: Promise.resolve({ slug: "unlisted" }),
    });
    expect(metadata.robots).toEqual({ index: false, follow: true });
    expect(metadata.alternates?.canonical).toBe(
      "https://alexleung.ca/blog/unlisted/"
    );
    render(await Post({ params: Promise.resolve({ slug: "unlisted" }) }));
    expect(screen.getByText("Rendered body")).toBeInTheDocument();

    const listedMetadata = await generateMetadata({
      params: Promise.resolve({ slug: "listed" }),
    });
    expect(listedMetadata.robots).toBeUndefined();
  });

  it("links the topics and archive without repeating desktop recommendations or the email form", async () => {
    mockedGetRelatedPosts.mockReturnValue([
      {
        slug: "another",
        title: "Another post",
        date: "2026-02-01",
      },
    ]);
    render(await Post({ params: Promise.resolve({ slug: "cover-alt-hero" }) }));
    expect(screen.getByRole("link", { name: "AI" })).toHaveAttribute(
      "href",
      "/blog/tags/ai/"
    );
    expect(screen.getByRole("link", { name: "All writing" })).toHaveAttribute(
      "href",
      "/blog/"
    );
    expect(screen.queryByText("Another post")).not.toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Subscribe" })
    ).not.toBeInTheDocument();
  });

  it("uses the article hero for both share cards and falls back only without a cover", async () => {
    const post = await generateMetadata({
      params: Promise.resolve({ slug: "cover-alt-hero" }),
    });
    const hero = [
      {
        url: "https://alexleung.ca/assets/blog/cover.webp",
        alt: "A laptop beside a notebook on a desk.",
      },
    ];
    expect(post.openGraph?.images).toEqual(hero);
    expect(post.twitter?.images).toEqual(hero);

    const plain = await generateMetadata({
      params: Promise.resolve({ slug: "no-cover" }),
    });
    expect(plain.openGraph?.images).toMatchObject([
      { url: expect.stringContaining("/desktop/open-graph.png") },
    ]);
    expect(plain.twitter?.images).toMatchObject([
      { url: expect.stringContaining("/desktop/twitter.png") },
    ]);
  });

  it("uses custom cover alt text for the hero image", async () => {
    const view = await Post({
      params: Promise.resolve({ slug: "cover-alt-hero" }),
    });

    render(view);

    const cover = screen.getByRole("img", {
      name: "A laptop beside a notebook on a desk.",
    });
    expect(cover).toHaveAttribute("loading", "eager");
    expect(cover).toHaveAttribute("fetchpriority", "high");
    expect(screen.getByRole("heading", { level: 1 })).toHaveAttribute(
      "id",
      "post-title"
    );
    expect(document.querySelector("[data-reading-progress]")).toHaveAttribute(
      "aria-hidden",
      "true"
    );
  });

  it("shows only the publish date while keeping the revision date in metadata", async () => {
    const metadata = await generateMetadata({
      params: Promise.resolve({ slug: "revised" }),
    });
    expect(metadata.openGraph).toMatchObject({
      modifiedTime: "2026-03-01T00:00:00.000Z",
    });

    render(await Post({ params: Promise.resolve({ slug: "revised" }) }));

    expect(screen.getByText("January 1, 2026")).toBeInTheDocument();
    expect(screen.queryByText(/^Updated /)).not.toBeInTheDocument();
    expect(document.querySelectorAll("header time")).toHaveLength(1);
    const schema = Array.from(
      document.querySelectorAll('script[type="application/ld+json"]')
    )
      .map((script) => JSON.parse(script.textContent ?? "{}"))
      .find((item) => item["@type"] === "BlogPosting");
    expect(schema?.dateModified).toBe("2026-03-01T00:00:00.000Z");
  });

  it("omits the cover when the post has none", async () => {
    const view = await Post({
      params: Promise.resolve({ slug: "no-cover" }),
    });

    render(view);

    expect(screen.queryByRole("img")).not.toBeInTheDocument();
  });

  it("lists the whole series after the article and marks the current part", async () => {
    const parts = [
      { slug: "previous-part", title: "Previous part title", seriesOrder: 1 },
      { slug: "current", title: "Current part title", seriesOrder: 2 },
      { slug: "next-part", title: "Next part title", seriesOrder: 3 },
      { slug: "last", title: "Final part title", seriesOrder: 4 },
    ];
    mockedGetSeriesNavigation.mockReturnValue({
      name: "Example Series",
      currentPart: 2,
      totalParts: parts.length,
      parts,
      previousPost: parts[0],
      nextPost: parts[2],
    });
    render(await Post({ params: Promise.resolve({ slug: "current" }) }));
    const nav = screen.getByRole("navigation", {
      name: "Example Series series navigation",
    });
    const body = screen.getByText("Rendered body");
    expect(
      body.compareDocumentPosition(nav) & Node.DOCUMENT_POSITION_FOLLOWING
    ).toBeTruthy();
    expect(
      within(nav)
        .getAllByRole("link")
        .map((link) => link.getAttribute("href"))
    ).toEqual(["/blog/previous-part/", "/blog/next-part/", "/blog/last/"]);
    expect(within(nav).getByText("Current part title")).toHaveAttribute(
      "aria-current",
      "page"
    );
  });
});
