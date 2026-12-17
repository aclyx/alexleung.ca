# Working on alexleung.ca

Alex’s site exports static HTML from Next.js to GitHub Pages. Start with the
[README](README.md) for setup and commands or the [docs index](docs/README.md)
for a specific feature.

## Working tree and tools

- Check `git status` before editing. For files with existing changes, inspect both the working and staged diffs. Preserve unrelated edits, stage only your changes, and pause if the user’s changes conflict with the task. Review the final diff, including generated files.
- Use the Node version in [.nvmrc](.nvmrc) and the Yarn version in [package.json](package.json). Run `corepack install` and verify `yarn --version` matches before using scripts or hooks. Use `corepack yarn` to bootstrap if needed. Update `yarn.lock` with `yarn install` when dependencies change.
- Before relying on the image hook, check `git config core.hooksPath`. Run `yarn prepare` if it isn’t `.githooks`. See [environment troubleshooting](docs/agent-environments.md) for WSL, Docker and build issues.

## Choosing checks

Use judgment before committing or opening a PR. Choose local checks that can
catch likely regressions in the change. Expand coverage for shared code, risky
changes or unexpected results. The full local suite is optional. GitHub Actions
still runs the [PR checks](.github/workflows/pr-checks.yml) and
[deployment checks](.github/workflows/build-deploy.yml).

- **Docs and skills.** Check formatting and links. Use `yarn lint:harness` for agent guidance and skills. For editorial rubric changes, run the relevant isolated cases from the blog skill.
- **Posts.** Check the exported page, links, assets and visibility. For publication, verify the listing and [RSS feed](docs/blog-notification-report.md). Check affected snapshots when the post changes a listing.
- **Code.** Choose relevant lint, type, unit and build checks. Use [Playwright](docs/playwright-testing-design.md) for browser behavior and visual changes. Check mobile and desktop for typography, layout or copy that wraps differently.

Investigate failures and fix regressions introduced by your change. Prefer
file-scoped fixes. Report what ran, any failures or blocked checks, and the
remaining risk. Separate unrelated issues from regressions. You can open a PR
when local checks are blocked. Explain what CI still needs to verify.

## Site conventions

- Keep exported pages usable by direct URL. Use trailing slashes on page links and leave file URLs such as `/feed.xml` unchanged. Preserve [redirects for retired URLs](docs/architecture-seo-status.md#routes-and-search).
- For blog posts use [blog-post-creator](.agents/skills/blog-post-creator/SKILL.md), including its editorial review before publication. Use [site-copy-editor](.agents/skills/site-copy-editor/SKILL.md) for other site copy, including metadata, and [site-taste-audit](.agents/skills/site-taste-audit/SKILL.md) for design or tone critique. Follow the [writing voice](docs/writing-voice.md) and [design system](docs/design-system.md).
- Use the page’s hero or dedicated artwork for Open Graph and Twitter. While the default cards show the desktop, [refresh both screenshots](docs/architecture-seo-status.md#social-previews) whenever the first visit changes, including new writing that appears in Finder.
- Follow the [image workflow](README.md#image-variant-automation) for blog images. Check that generation ran when sources changed. A successful exit can still mean `cwebp` was missing.

## Pull requests

- Create commits and PRs when requested. Default to a ready PR without labels. Keep commit messages and PR descriptions focused on the change and its verification. Omit tool attribution.
- For review feedback, confirm the PR and read its conversation, inline comments and reviews before editing. Summarize the requested fixes and flag missing context. Ask for the PR number only if you cannot identify it.
- After pushing, report the PR and any known issues. Monitor CI when requested or when needed to complete the task, such as verifying a deployment.
- For plans, estimate effort by scope or size.
