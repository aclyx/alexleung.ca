import {
  getCoverShareImages,
  getCoverVariant,
  getCoverVariantPath,
  getCoverVariantSourceSet,
  getReaderCover,
} from "@/lib/coverVariants";

describe("coverVariants", () => {
  test("uses hero dimensions for shares and falls back to the original cover", () => {
    const post = {
      title: "A post",
      coverImage: "/assets/blog/everyone-is-a-builder/cover.webp",
    };
    expect(getCoverShareImages(post)).toEqual([
      {
        url: "/assets/blog/everyone-is-a-builder/cover-hero.webp",
        width: 1280,
        height: 854,
        alt: "Cover for A post",
      },
    ]);
    expect(
      getCoverShareImages({
        ...post,
        coverImage: "/other.webp",
        coverAlt: "A desk",
      })
    ).toEqual([{ url: "/other.webp", alt: "A desk" }]);
    expect(getCoverShareImages({ title: "No cover" })).toBeUndefined();
  });

  test("returns undefined when source is missing", () => {
    expect(getCoverVariantPath(undefined, "card")).toBeUndefined();
  });

  test("returns variant path when generated asset exists on disk", () => {
    expect(
      getCoverVariantPath(
        "/assets/blog/everyone-is-a-builder/cover.webp",
        "card"
      )
    ).toBe("/assets/blog/everyone-is-a-builder/cover-card.webp");
    expect(
      getCoverVariantPath(
        "/assets/blog/everyone-is-a-builder/cover.webp",
        "hero"
      )
    ).toBe("/assets/blog/everyone-is-a-builder/cover-hero.webp");
  });

  test("returns selected variant metadata when generated asset exists", () => {
    expect(
      getCoverVariant("/assets/blog/everyone-is-a-builder/cover.webp", "hero")
    ).toEqual({
      path: "/assets/blog/everyone-is-a-builder/cover-hero.webp",
      width: 1280,
      height: 854,
    });
  });

  test("returns responsive source set when multiple generated variants exist", () => {
    expect(
      getCoverVariantSourceSet(
        "/assets/blog/everyone-is-a-builder/cover.webp",
        "card"
      )
    ).toBe(
      "/assets/blog/everyone-is-a-builder/cover-card-sm.webp 480w, /assets/blog/everyone-is-a-builder/cover-card-md.webp 640w, /assets/blog/everyone-is-a-builder/cover-card.webp 768w"
    );
    expect(
      getCoverVariantSourceSet(
        "/assets/blog/everyone-is-a-builder/cover.webp",
        "hero"
      )
    ).toBe(
      "/assets/blog/everyone-is-a-builder/cover-card-sm.webp 480w, /assets/blog/everyone-is-a-builder/cover-hero-sm.webp 640w, /assets/blog/everyone-is-a-builder/cover-card.webp 768w, /assets/blog/everyone-is-a-builder/cover-hero.webp 1280w"
    );
  });

  test("inlines a small preview without changing the full cover or its alt text", () => {
    const cover = getReaderCover(
      "/assets/blog/everyone-is-a-builder/cover.webp",
      "Cover"
    );
    expect(cover?.src).toBe(
      "/assets/blog/everyone-is-a-builder/cover-hero.webp"
    );
    expect(cover?.alt).toBe("Cover");
    expect(cover?.placeholder).toMatch(/^data:image\/webp;base64,UklGR/);
    expect(cover?.placeholder?.length).toBeLessThan(512);
    expect(
      getReaderCover("/missing.webp", "Cover")?.placeholder
    ).toBeUndefined();
    expect(getReaderCover(undefined, "Cover")).toBeNull();
  });

  test("normalizes relative source paths", () => {
    expect(
      getCoverVariantPath(
        "assets/blog/everyone-is-a-builder/cover.webp",
        "card"
      )
    ).toBe("/assets/blog/everyone-is-a-builder/cover-card.webp");
  });

  test("returns undefined when generated asset does not exist", () => {
    expect(
      getCoverVariantPath("/assets/blog/not-a-real-post/cover.webp", "card")
    ).toBeUndefined();
    expect(
      getCoverVariantPath("/assets/blog/not-a-real-post/cover.jpg", "hero")
    ).toBeUndefined();
  });

  test("returns undefined for source set when enough variants are unavailable", () => {
    expect(
      getCoverVariantSourceSet(
        "/assets/blog/not-a-real-post/cover.webp",
        "card"
      )
    ).toBeUndefined();
  });

  test("returns undefined when source has no extension and generated file is missing", () => {
    expect(
      getCoverVariantPath("/assets/blog/not-a-real-post/cover", "card")
    ).toBeUndefined();
  });
});
