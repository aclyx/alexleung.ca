import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";

import sharp from "sharp";

const config = "src/constants/photos.ts";
const manifest = "src/generated/imageVariantManifest.json";

async function fixture(t) {
  // Keep the copy of the generator under the project so it can resolve packages.
  const cache = path.resolve(".cache");
  fs.mkdirSync(cache, { recursive: true });
  const cwd = fs.mkdtempSync(path.join(cache, "photos-"));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  const git = (...args) => execFileSync("git", args, { cwd, encoding: "utf8" });
  const write = (file, data) => {
    const target = path.join(cwd, file);
    fs.mkdirSync(path.dirname(target), { recursive: true });
    fs.writeFileSync(target, data);
  };
  git("init", "--quiet");
  const script = "scripts/generate-image-variants.mjs";
  write(script, fs.readFileSync(script));
  const photo = await sharp({
    create: { width: 4, height: 3, channels: 3, background: "red" },
  })
    .webp()
    .toBuffer();
  write("public/trip.webp", photo);
  write("content/posts/trip.md", "/trip.webp");
  const configure = (album, extras) =>
    write(
      config,
      `
    export const postAlbums: Record<string, string> = ${JSON.stringify(album)};
    export const extraPhotos = ${JSON.stringify(extras)};
    export function getAlbumPhotos(slug: string, content: string) {
      return [{ src: content }];
    }
  `
    );
  configure({ trip: "Trip" }, []);
  git("add", "src", "content", "public");
  return {
    configure,
    git,
    run: () =>
      spawnSync(process.execPath, [script, "--staged", "--stage-generated"], {
        cwd,
        encoding: "utf8",
      }),
  };
}

test("unstaged photo additions and album removals leave the staged thumbnails intact", async (t) => {
  const { configure, git, run } = await fixture(t);
  configure({}, [{ src: "/new.webp" }]);
  const result = run();
  assert.equal(result.status, 0, result.stderr);
  const { sources } = JSON.parse(git("show", `:${manifest}`));
  assert.deepEqual(Object.keys(sources), ["/trip.webp"]);
  assert.equal(sources["/trip.webp"].variants.thumb.path, "/trip-thumb.webp");
  git("ls-files", "--error-unmatch", "public/trip-thumb.webp");
});

test("a missing photo in the staged list still blocks the commit", async (t) => {
  const { configure, git, run } = await fixture(t);
  configure({}, [{ src: "/missing.webp" }]);
  git("add", config);
  configure({}, []);
  const result = run();
  assert.equal(result.status, 1);
  assert.match(result.stderr, /Missing staged photo: \/missing\.webp/);
});
