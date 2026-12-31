# Playwright testing

The [configuration](../playwright.config.ts) runs [smoke tests](../playwright/tests/smoke/)
in Chromium and WebKit with desktop and phone profiles. [Visual tests](../playwright/tests/visual/)
compare desktop and mobile Chromium screenshots against Linux baselines.
The same suite checks the [public share images](architecture-seo-status.md#social-previews).
Updating baselines can change those images too.

## Choose a target

By default Playwright builds the static export and serves `out/` at
`http://127.0.0.1:3000`. Outside CI it can reuse a server on that port.
Check which server is running before relying on the results. A development
server can hide errors in the exported files.

Set `PLAYWRIGHT_BASE_URL` to use an existing server and skip the build.
For example, `PLAYWRIGHT_BASE_URL=https://alexleung.ca yarn test:e2e` tests the
published site.

Import `desktopTest` (fresh profile) or `test` (saved Simple View) from the
[shared fixture](../playwright/fixtures/stableRendering.ts). Both block Google
Tag Manager and Analytics before navigation in every browser context, including
popups, `browser.newPage()` and `browser.newContext()`. Use type-only imports
from `@playwright/test` in specs.

## Run the checks

| Check             | Docker (default)              | Host if Docker is unavailable      |
| ----------------- | ----------------------------- | ---------------------------------- |
| Smoke             | `yarn test:e2e`               | `yarn test:e2e:host`               |
| Visual comparison | `yarn test:e2e:visual`        | `yarn test:e2e:visual:host`        |
| Update baselines  | `yarn test:e2e:visual:update` | `yarn test:e2e:visual:update:host` |

For a focused check with local dependencies and browsers installed, pass a
file or test name to the underlying script. For example, run
`yarn playwright:smoke:run playwright/tests/smoke/blog-and-contact.spec.ts`.
To isolate a timeout, rerun failed tests from the same suite with
`--last-failed --workers=1` before changing assertions or time limits.

Inspect the actual, expected and diff images in `test-results/playwright/`.
When a UI or content change explains the difference, update the baselines,
review the changed PNGs and rerun the comparison. Commit only intentional
changes and mention them in the PR. Keep the [Compose image](../docker-compose.yml)
aligned with `@playwright/test` in [package.json](../package.json).
If Docker fails at startup, check free disk space and the
[environment notes](agent-environments.md).

## Optional Moonwatch tests

The regular smoke suite checks all five tabs in a single viewer session,
including browser history and the return from model notes. Separate checks
cover the 314-pixel layout and both pages with JavaScript disabled. Unit tests
for the movement still run on every PR.

Run the [detailed interactions](../playwright/tests/moonwatch/mechanics.spec.ts)
after changing the 3D model, camera, crown, hands, escapement or chronograph.
Use `yarn test:e2e:moonwatch` in Docker or
`PLAYWRIGHT_SUITE=moonwatch yarn test:e2e:host` on the host. Both run just
these interactions on the same four browser profiles. To run them in GitHub
Actions, choose [Moonwatch interaction tests](../.github/workflows/moonwatch.yml),
select **Run workflow** and pick a branch. PR and deployment checks skip them.

## CI and deployment

[PR checks](../.github/workflows/pr-checks.yml) and the
[main workflow](../.github/workflows/build-deploy.yml) run both suites in Docker.
Compose passes through `CI` to enable retries and reject focused tests.
Deployment requires the verification and Playwright jobs to pass. Live smoke
tests wait for `/deploy-meta.json` to contain the new commit SHA so a cached
version of the site cannot satisfy the check.
