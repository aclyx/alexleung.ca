import sitemap from "@/app/sitemap";
import { BROWSER_TOOLS } from "@/constants/browserTools";
import { getAllPosts } from "@/lib/blogApi";

jest.mock("@/constants/now", () => ({
  NOW_PAGE_LAST_UPDATED_ISO: "2026-10-18",
}));

jest.mock("@/lib/blogApi", () => ({
  getAllPosts: jest.fn(() => [
    {
      slug: "my-post",
      date: "2026-01-10T00:00:00.000Z",
      updated: "2026-01-20T00:00:00.000Z",
      tags: ["AI", "Deep Learning"],
    },
    {
      slug: "second-post",
      date: "2026-01-25T00:00:00.000Z",
      updated: "2026-09-05T00:00:00.000Z",
      tags: ["Deep Learning"],
    },
  ]),
}));

describe("sitemap", () => {
  it("emits canonical trailing-slash URLs for primary and indexable tag pages", () => {
    const entries = sitemap();
    expect(entries).toEqual(
      expect.arrayContaining([
        expect.objectContaining({ url: "https://alexleung.ca/" }),
        expect.objectContaining({ url: "https://alexleung.ca/now/" }),
        expect.objectContaining({ url: "https://alexleung.ca/blog/" }),
        expect.objectContaining({ url: "https://alexleung.ca/contact/" }),
        expect.objectContaining({
          url: "https://alexleung.ca/experimental/mandelbrot/",
          lastModified: new Date("2026-08-29"),
          priority: 0.6,
        }),
        expect.objectContaining({
          url: "https://alexleung.ca/experimental/pid-controller/",
          lastModified: new Date("2026-10-17"),
          priority: 0.5,
        }),
        expect.objectContaining({
          url: "https://alexleung.ca/blog/tags/deep-learning/",
        }),
      ])
    );

    const blogPostEntry = entries.find(
      (entry) => entry.url === "https://alexleung.ca/blog/my-post/"
    );
    const tagEntry = entries.find(
      (entry) => entry.url === "https://alexleung.ca/blog/tags/deep-learning/"
    );

    expect(blogPostEntry).toBeDefined();
    expect(tagEntry).toBeDefined();
    expect(
      entries.find((entry) => entry.url === "https://alexleung.ca/")
        ?.lastModified
    ).toEqual(new Date("2026-10-18"));
    expect(
      entries.find((entry) => entry.url === "https://alexleung.ca/blog/")
        ?.lastModified
    ).toEqual(new Date("2026-09-05"));
    expect(
      entries.find((entry) => entry.url === "https://alexleung.ca/contact/")
        ?.lastModified
    ).toEqual(new Date("2026-08-29"));
    expect(
      entries.some(
        (entry) => entry.url === "https://alexleung.ca/blog/tags/ai/"
      )
    ).toBe(false);
  });

  it("omits retired routes while indexing active experiment pages", () => {
    const entries = sitemap();
    const urls = entries.map((entry) => entry.url);

    expect(urls.includes("https://alexleung.ca/about/")).toBe(false);
    for (const { href } of BROWSER_TOOLS) {
      expect(urls).toContain(`https://alexleung.ca${href}`);
    }
    expect(urls).not.toContain("https://alexleung.ca/experimental/");
    expect(urls).toContain(
      "https://alexleung.ca/experimental/moonwatch/notes/"
    );
    expect(urls.every((url) => !new URL(url).search)).toBe(true);
    expect(urls).toContain("https://alexleung.ca/experimental/last-local/");
    expect(urls).toContain("https://alexleung.ca/experimental/patch-bay/");
    expect(urls).toContain("https://alexleung.ca/experimental/aclyx-fm/");
    expect(urls).not.toContain("https://alexleung.ca/experimental/clockwerx/");
    expect(urls).not.toContain("https://alexleung.ca/experimental/kickturn/");
    expect(new Set(urls).size).toBe(urls.length);
    for (const route of ["ray-tracing", "seam-carving"]) {
      expect(entries).toContainEqual(
        expect.objectContaining({
          url: `https://alexleung.ca/experimental/${route}/`,
          lastModified: new Date("2026-10-18"),
          priority: 0.5,
        })
      );
    }
    expect(urls).not.toContain(
      "https://alexleung.ca/experimental/town-builder/"
    );
    expect(urls).not.toContain(
      "https://alexleung.ca/experimental/memory-allocator/"
    );
  });

  it("updates the homepage and Now lastModified values when Now is newer than the posts", () => {
    const entries = sitemap();
    const homeEntry = entries.find(
      (entry) => entry.url === "https://alexleung.ca/"
    );
    const nowEntry = entries.find(
      (entry) => entry.url === "https://alexleung.ca/now/"
    );

    expect(homeEntry?.lastModified).toEqual(new Date("2026-10-18"));
    expect(nowEntry?.lastModified).toEqual(homeEntry?.lastModified);
  });

  it("uses a post update newer than Now for the homepage lastModified value", () => {
    jest.mocked(getAllPosts).mockReturnValueOnce([
      {
        slug: "newer-post",
        title: "Newer post",
        date: "2026-10-20T00:00:00.000Z",
        tags: [],
        draft: false,
        unlisted: false,
        content: "",
      },
    ]);
    const homeEntry = sitemap().find(
      (entry) => entry.url === "https://alexleung.ca/"
    );

    expect(homeEntry?.lastModified).toEqual(
      new Date("2026-10-20T00:00:00.000Z")
    );
  });
});
