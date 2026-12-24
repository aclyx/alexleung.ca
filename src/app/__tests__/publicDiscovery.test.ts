import { existsSync, readdirSync, readFileSync } from "node:fs";
import { extname, join, relative } from "node:path";

function readPublicFile(path: string) {
  return readFileSync(join(process.cwd(), "public", path), "utf8");
}

function readPublicBuffer(path: string) {
  return readFileSync(join(process.cwd(), "public", path));
}

function listFilesRecursively(directory: string): string[] {
  return readdirSync(directory, { withFileTypes: true }).flatMap((entry) => {
    const entryPath = join(directory, entry.name);
    return entry.isDirectory() ? listFilesRecursively(entryPath) : [entryPath];
  });
}

describe("public discovery files", () => {
  it("keeps the retired about URL as a static redirect bridge", () => {
    const html = readPublicFile("about/index.html");

    expect(html).toContain('<meta name="robots" content="noindex, follow" />');
    expect(html).toContain('<meta http-equiv="refresh" content="0; url=/" />');
    expect(html).toContain(
      '<link rel="canonical" href="https://alexleung.ca/" />'
    );
    expect(html).toContain('<a href="/">alexleung.ca</a>');
  });

  it("keeps retired experiment URLs as no-index redirect bridges", () => {
    const redirects = [
      { path: "experimental/index.html", destination: "/blog/" },
    ];

    for (const redirect of redirects) {
      const html = readPublicFile(redirect.path);

      expect(html).toContain(
        '<meta name="robots" content="noindex, follow" />'
      );
      expect(html).toContain(`content="0; url=${redirect.destination}"`);
      expect(html).toContain(`href="${redirect.destination}"`);
    }
  });

  it("keeps merged topic URLs as no-index redirect bridges", () => {
    const redirects = [
      { slug: "architecture", destination: "/blog/tags/next-js/" },
      { slug: "review", destination: "/blog/tags/lifestyle/" },
      { slug: "regularization", destination: "/blog/tags/deep-learning/" },
      { slug: "learning", destination: "/blog/tags/reflection/" },
    ];

    for (const redirect of redirects) {
      const html = readPublicFile(`blog/tags/${redirect.slug}/index.html`);

      expect(html).toContain(
        '<meta name="robots" content="noindex, follow" />'
      );
      expect(html).toContain(`content="0; url=${redirect.destination}"`);
      expect(html).toContain('rel="canonical"');
      expect(html).toContain(
        `href="https://alexleung.ca${redirect.destination}"`
      );
    }
  });

  it("does not shadow active experiment routes with redirect bridges", () => {
    const activeRoutes = [
      "mandelbrot",
      "pid-controller",
      "load-flow",
      "ray-tracing",
      "seam-carving",
      "moonwatch",
      "moonwatch/notes",
    ];

    for (const route of activeRoutes) {
      expect(
        existsSync(
          join(process.cwd(), "public", "experimental", route, "index.html")
        )
      ).toBe(false);
    }
  });

  it("keeps only writing and now shortcuts in the web manifest", () => {
    const manifest: {
      background_color: string;
      shortcuts: Array<{ url: string }>;
      theme_color: string;
    } = JSON.parse(readPublicFile("manifest.json"));

    expect(manifest.shortcuts.map((shortcut) => shortcut.url)).toEqual([
      "/blog/",
      "/now/",
    ]);
    expect(JSON.stringify(manifest)).not.toContain("/experimental/");
    expect(manifest).toMatchObject({
      theme_color: "#faf9f5",
      background_color: "#faf9f5",
    });
  });

  it("keeps the install screenshot metadata aligned with its file", () => {
    const manifest: {
      screenshots: Array<{ sizes: string; src: string; type: string }>;
    } = JSON.parse(readPublicFile("manifest.json"));

    expect(manifest.screenshots).toEqual([
      expect.objectContaining({
        src: "/assets/screenshot.webp",
        sizes: "1440x900",
        type: "image/webp",
      }),
    ]);

    const screenshot = readPublicBuffer("assets/screenshot.webp");
    expect(screenshot.subarray(0, 4).toString("ascii")).toBe("RIFF");
    expect(screenshot.subarray(8, 12).toString("ascii")).toBe("WEBP");
  });

  it("keeps every served blog image in a readable WebP container", () => {
    const blogAssets = listFilesRecursively(
      join(process.cwd(), "public", "assets", "blog")
    );
    const violations = blogAssets.flatMap((assetPath) => {
      const displayPath = relative(process.cwd(), assetPath);
      if (extname(assetPath).toLowerCase() !== ".webp") {
        return [`${displayPath}: expected .webp`];
      }

      const image = readFileSync(assetPath);
      if (
        image.length < 16 ||
        image.subarray(0, 4).toString("ascii") !== "RIFF" ||
        image.subarray(8, 12).toString("ascii") !== "WEBP" ||
        image.readUInt32LE(4) + 8 !== image.length
      ) {
        return [`${displayPath}: unreadable RIFF/WEBP container`];
      }

      return [];
    });

    expect(blogAssets.length).toBeGreaterThan(0);
    expect(violations).toEqual([]);
  });

  it("points the text site map at the consolidated profile", () => {
    const llmsText = readPublicFile("llms.txt");

    expect(llmsText).toContain("[Home](https://alexleung.ca/)");
    expect(llmsText).toContain("[Writing](https://alexleung.ca/blog/)");
    expect(llmsText).toContain(
      "[Mandelbrot Explorer](https://alexleung.ca/experimental/mandelbrot/)"
    );
    expect(llmsText).toContain(
      "[PID Controller Simulator](https://alexleung.ca/experimental/pid-controller/)"
    );
    expect(llmsText).not.toContain("/about/");
    expect(llmsText).toContain(
      "[Load Flow Analysis](https://alexleung.ca/experimental/load-flow/)"
    );
    expect(llmsText).not.toContain("[Experiments]");
    expect(llmsText).toContain(
      "[Ray-tracing Room](https://alexleung.ca/experimental/ray-tracing/)"
    );
    expect(llmsText).toContain(
      "[Content-aware Resizing](https://alexleung.ca/experimental/seam-carving/)"
    );
    expect(llmsText).toContain("https://alexleung.ca/experimental/moonwatch/)");
    expect(llmsText).toContain(
      "https://alexleung.ca/experimental/moonwatch/notes/)"
    );
    expect(llmsText).not.toContain("/town-builder/");
    expect(llmsText).not.toContain("/memory-allocator/");
  });
});
