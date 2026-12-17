import { buildPageMetadata } from "@/lib/seo/metadata";

describe("buildPageMetadata", () => {
  it("builds canonical, Open Graph, and Twitter metadata with defaults", () => {
    const metadata = buildPageMetadata({
      title: "Now | Alex Leung",
      description: "Current notes from Alex Leung.",
      path: "/now",
    });

    const openGraph = metadata.openGraph;
    const twitter = metadata.twitter;

    expect(metadata.alternates?.canonical).toBe("https://alexleung.ca/now/");
    expect(metadata.alternates?.types).toEqual({
      "application/rss+xml": [
        {
          url: "https://alexleung.ca/feed.xml",
          title: "Alex Leung's Writing RSS Feed",
        },
      ],
    });
    expect(openGraph?.url).toBe("https://alexleung.ca/now/");
    expect(openGraph?.title).toBe(metadata.title);
    expect(twitter?.title).toBe(metadata.title);
    expect(openGraph?.description).toBe(metadata.description);
    expect(twitter?.description).toBe(metadata.description);

    expect(openGraph).toMatchObject({ type: "website" });

    expect(openGraph?.siteName).toBe("Alex Leung");

    const alt = expect.stringContaining("Macintosh-style desktop");
    expect(openGraph?.images).toEqual([
      {
        url: expect.stringMatching(
          /^https:\/\/alexleung\.ca\/assets\/desktop\/open-graph\.png\?v=[a-f0-9]{12}$/
        ),
        width: 1376,
        height: 720,
        alt,
      },
    ]);
    expect(twitter?.images).toEqual([
      {
        url: expect.stringMatching(
          /^https:\/\/alexleung\.ca\/assets\/desktop\/twitter\.png\?v=[a-f0-9]{12}$/
        ),
        width: 1440,
        height: 720,
        alt,
      },
    ]);
    expect(twitter).toMatchObject({ card: "summary_large_image" });
  });

  it("keeps the SEO title and description separate from both social cards", () => {
    const metadata = buildPageMetadata({
      title: "Alex Leung | Software Engineer and Writer",
      path: "/",
      description: "Alex Leung’s personal site.",
      socialTitle: "Alex Leung",
      socialDescription: "A very personal computer.",
    });

    expect(metadata.title).toBe("Alex Leung | Software Engineer and Writer");
    expect(metadata.description).toBe("Alex Leung’s personal site.");
    for (const card of [metadata.openGraph, metadata.twitter]) {
      expect(card?.title).toBe("Alex Leung");
      expect(card?.description).toBe("A very personal computer.");
    }
  });

  it("normalizes image URLs and uses large-image twitter card when images exist", () => {
    const metadata = buildPageMetadata({
      title: "Blog | Alex Leung",
      description: "Latest writing.",
      path: "/blog",
      images: [
        {
          url: "/assets/screenshot.png",
          alt: "Blog screenshot",
          width: 1200,
          height: 630,
        },
      ],
    });

    const twitter = metadata.twitter;

    expect(metadata.openGraph?.images).toEqual([
      {
        url: "https://alexleung.ca/assets/screenshot.png",
        alt: "Blog screenshot",
        width: 1200,
        height: 630,
      },
    ]);
    expect(twitter?.images).toEqual([
      {
        url: "https://alexleung.ca/assets/screenshot.png",
        alt: "Blog screenshot",
        width: 1200,
        height: 630,
      },
    ]);

    expect(twitter).toMatchObject({ card: "summary_large_image" });
  });

  it("supports overriding metadata type and twitter card", () => {
    const metadata = buildPageMetadata({
      title: "A post | Alex Leung",
      description: "A deep dive post.",
      path: "/blog/deep-dive",
      type: "article",
      twitterCard: "summary",
    });

    const openGraph = metadata.openGraph;
    const twitter = metadata.twitter;

    expect(openGraph).toMatchObject({ type: "article" });

    expect(twitter).toMatchObject({ card: "summary" });
  });
});
