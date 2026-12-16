# alexleung.ca

Personal website and writing hub for Alex Leung. Built with Next.js 16, React 19, TypeScript, and Tailwind CSS.

![Homepage screenshot](./public/assets/screenshot.webp)

## Installation & Setup

1. Clone the repo.
2. Use the Node.js version pinned in [.nvmrc](.nvmrc).

   ```bash
   nvm use
   ```

3. Enable Corepack and check the Yarn version against `packageManager` in [package.json](package.json).

   ```bash
   corepack enable
   corepack install
   yarn --version
   ```

4. Install dependencies:

   ```bash
   yarn install --immutable
   ```

5. Configure the repository Git hooks:

   ```bash
   yarn prepare
   ```

6. Start the development server:

   ```bash
   yarn dev
   ```

   App runs at `http://localhost:3000`.

## Development Commands

- `yarn dev` — start development server
- `yarn prepare` — configure repo Git hooks path (`.githooks`)
- `yarn image:variants` — generate image variants and refresh image variant manifest
- `yarn image:variants:stage` — generate and stage variants for staged post/image changes
- `yarn build` — generate image variants and build the static export (`out/`) with analytics disabled by default
- `yarn build:prod` — build static export (`out/`) with analytics enabled for a production deploy
- `yarn lint` — run ESLint, Prettier, Knip and the agent harness checks
- `yarn lint:harness` — validate agent guidance links and skill metadata
- `yarn lint:unused` — run the pinned Knip unused-code check
- `yarn lint:fix` — auto-fix lint/format issues
- `yarn test` — run agent harness tests and Jest
- `yarn typecheck` — run TypeScript check (`tsc --noEmit`)
- `yarn test:watch` — run tests in watch mode
- `yarn test:coverage` — run tests with coverage
- `yarn perf:lighthouse` — run Lighthouse CI against static export (`out/`)
- `yarn deploy` — build and deploy `out/` to GitHub Pages

> This project targets static export deployment, so there is no runtime Next.js production server command.

Google Analytics is gated behind `NEXT_PUBLIC_ENABLE_ANALYTICS=true`, so analytics stays off for ordinary `yarn build`, CI verification builds, and Lighthouse runs unless a production deploy explicitly opts in. Both the GitHub Actions deploy workflow and the manual `yarn deploy` flow enable analytics via `yarn build:prod`. Playwright does not rely on this flag because its shared fixture aborts requests to Google Tag Manager and Google Analytics even when tests target the live site.

See [Playwright testing](docs/playwright-testing-design.md) for smoke and visual
commands, host alternatives and baseline updates. For Lighthouse on Codespaces,
see [Chrome setup](docs/codespaces.md).

## Post Visibility

Posts are listed by default. Set `unlisted: true` in frontmatter to keep a
published post at its existing URL while removing it from the writing archive,
topics, series navigation, related posts, RSS, and sitemap. Unlisted posts use
`noindex, follow`; they remain public to anyone with the URL. Existing topic URLs
also remain available, even if no listed posts remain in a topic.

Use `draft: true` for unpublished posts. Drafts are excluded from the static
export and cannot be read at a public URL. The static post-route generator uses
`getAllPosts({ includeUnlisted: true })` to preserve unlisted URLs; ordinary
discovery queries use the default filter. Keep manual homepage selections limited
to listed posts.

See [publishing and notifications](docs/blog-notification-report.md) for the release and RSS checks.

## Image Variant Automation

1. Install the WebP tools and check `cwebp -version`. The generator can exit successfully after skipping conversion when the encoder is missing.
2. Convert source images to metadata-stripped WebP under `public/assets/blog/<slug>/`. Renaming another format won’t work. Keep Playwright snapshots in PNG format.
3. Set `coverImage` and `coverAlt` for a cover. Use ordinary Markdown image links with descriptive alt text for inline images.
4. Run `yarn image:variants`. The [generator](scripts/generate-image-variants.mjs) also runs during builds. The [pre-commit hook](.githooks/pre-commit) runs `yarn image:variants:stage` for staged changes when enabled.
5. Verify and commit the sources, variants and [manifest](src/generated/imageVariantManifest.json) together. Covers need card and hero variants. Inline images need both content sizes. Check the actual paths and dimensions against the manifest.

## Documentation

The [maintainer guides](docs/README.md) cover desktop behavior, routes, writing,
design and individual tools. See [AGENTS.md](AGENTS.md) for local verification
and pull request guidance.

## Licensing

Split-license model:

- Code and configuration: [MIT License](./LICENSE)
- Content and media assets: [CC BY-NC 4.0](./LICENSE-CONTENT)

If a file contains a different license notice, that notice takes precedence.
