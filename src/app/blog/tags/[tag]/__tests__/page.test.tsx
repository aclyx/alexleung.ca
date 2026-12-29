import { render, screen, within } from "@testing-library/react";

import TagArchivePage, {
  generateMetadata,
  generateStaticParams,
} from "../page";

jest.mock("@/lib/blogApi", () => ({
  getAllPosts: jest.fn(
    (fields?: string[], options?: { includeUnlisted?: boolean }) => {
      const posts = [
        {
          slug: "unlisted",
          title: "Unlisted post",
          date: "2026-04-11T00:00:00.000Z",
          tags: ["Retired Topic"],
          unlisted: true,
        },
        {
          slug: "agent-notes",
          title: "Agent Notes",
          date: "2026-04-10T00:00:00.000Z",
          excerpt: "Thinking through AI workflows.",
          coverImage: "/assets/blog/cover.webp",
          coverAlt: "Alex reviewing code at his desk.",
          tags: ["AI", "Developer Workflow"],
        },
        {
          slug: "deep-learning-review",
          title: "Deep Learning Review",
          date: "2026-03-01T00:00:00.000Z",
          excerpt: "Notes on representation learning.",
          coverImage: undefined,
          tags: ["Deep Learning"],
        },
      ].filter((post) => options?.includeUnlisted || !post.unlisted);

      if (!fields) {
        return posts;
      }

      return posts.map((post) =>
        Object.fromEntries(
          fields.map((field) => {
            const valuesByField: Record<string, unknown> = post;
            return [field, valuesByField[field]];
          })
        )
      );
    }
  ),
}));

function getJsonLdEntries(container: HTMLElement) {
  return [
    ...container.querySelectorAll('script[type="application/ld+json"]'),
  ].map((script) => JSON.parse(script.textContent || "{}"));
}

describe("TagArchivePage", () => {
  it("renders only posts for the requested tag", async () => {
    const view = await TagArchivePage({
      params: Promise.resolve({ tag: "ai" }),
    });

    render(view);

    expect(
      screen.getByRole("heading", { level: 1, name: "AI" })
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Agent Notes" })).toHaveAttribute(
      "href",
      "/blog/agent-notes/"
    );
    expect(screen.queryByText("Deep Learning Review")).not.toBeInTheDocument();
    for (const back of screen.getAllByRole("link", { name: "All writing" })) {
      expect(back).toHaveAttribute("href", "/blog/");
    }
    expect(
      screen.getByRole("heading", { level: 2, name: "2026" })
    ).toBeInTheDocument();

    const article = screen.getByRole("article");
    const row = within(article).getByRole("link", { name: "Agent Notes" });
    expect(within(article).getAllByRole("link")).toHaveLength(1);
    expect(
      within(row).getByRole("heading", { level: 3, name: "Agent Notes" })
    ).toBeInTheDocument();
    expect(row.querySelector("img")).toBeNull();
    expect(row.querySelector("time")).toHaveAttribute(
      "datetime",
      "2026-04-10T00:00:00.000Z"
    );
    expect(
      within(row).queryByText("Thinking through AI workflows.")
    ).not.toBeInTheDocument();
  });

  it("keeps posts without a cover readable without an empty image placeholder", async () => {
    const view = await TagArchivePage({
      params: Promise.resolve({ tag: "deep-learning" }),
    });

    render(view);

    const row = screen.getByRole("link", { name: "Deep Learning Review" });
    expect(within(row).queryByRole("img")).not.toBeInTheDocument();
    expect(within(row).getByText("Mar 1")).toBeInTheDocument();
  });

  it("describes developer workflow beyond coding-agent work", async () => {
    const metadata = await generateMetadata({
      params: Promise.resolve({ tag: "developer-workflow" }),
    });
    expect(metadata.description).toMatch(
      /coding agents, code review, and build tooling/i
    );
  });

  it("generates one static param per unique tag slug", () => {
    expect(generateStaticParams()).toEqual([
      { tag: "retired-topic" },
      { tag: "ai" },
      { tag: "developer-workflow" },
      { tag: "deep-learning" },
    ]);
  });

  it("keeps an empty topic route available without displaying or indexing unlisted posts", async () => {
    const params = Promise.resolve({ tag: "retired-topic" });
    render(await TagArchivePage({ params }));

    expect(
      screen.getByRole("heading", { name: "Retired Topic" })
    ).toBeInTheDocument();
    expect(screen.queryByRole("article")).not.toBeInTheDocument();
    expect(
      screen.getByText(/There are no listed posts in this topic/)
    ).toBeInTheDocument();
    expect((await generateMetadata({ params })).robots).toEqual({
      index: false,
      follow: true,
    });
  });

  it("emits a tag-specific item list identifier", async () => {
    const view = await TagArchivePage({
      params: Promise.resolve({ tag: "ai" }),
    });

    const { container } = render(view);
    const schemas = getJsonLdEntries(container);
    const itemListSchema = schemas.find(
      (schema) => schema["@type"] === "ItemList"
    );

    expect(itemListSchema["@id"]).toBe(
      "https://alexleung.ca/blog/tags/ai/#itemlist"
    );
  });

  it("shares the topic’s first cover with its alt text on both platforms", async () => {
    const metadata = await generateMetadata({
      params: Promise.resolve({ tag: "ai" }),
    });
    const images = [
      {
        url: "https://alexleung.ca/assets/blog/cover.webp",
        alt: "Alex reviewing code at his desk.",
      },
    ];
    expect(metadata.openGraph?.images).toEqual(images);
    expect(metadata.twitter?.images).toEqual(images);
  });

  it("marks single-post tag archives as noindex while preserving follow", async () => {
    const metadata = await generateMetadata({
      params: Promise.resolve({ tag: "ai" }),
    });

    expect(metadata.robots).toEqual({ index: false, follow: true });
  });
});
