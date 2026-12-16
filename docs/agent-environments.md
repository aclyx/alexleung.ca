# Agent Environments

Use this reference for environment failures, not application test failures. Report the attempted command and observed error; do not describe an unrun suite as passed.

## Windows/WSL worktrees

- If a WSL worktree was created by Windows git, the worktree `.git` file may point at a Windows-style `//wsl.localhost/...` gitdir that WSL git cannot resolve automatically.
- When WSL-only tooling such as `node`, `yarn`, or `gh` must operate on that worktree, run from WSL with explicit environment variables that point at your own checkout metadata: `GIT_DIR=<path-to-main-repo>/.git/worktrees/<worktree-name>` and `GIT_WORK_TREE=<path-to-this-worktree>`.
- The worktree name is usually visible in the worktree `.git` file. Use the WSL path to the primary checkout that owns the shared `.git/worktrees/` directory for `<path-to-main-repo>`, and use `pwd` for `<path-to-this-worktree>`. Validate the setup with `git status --short --branch` before running other WSL git commands.
- When pushing a rebased PR branch from one of these worktrees, prefer WSL `git` / WSL `gh` with those explicit `GIT_DIR` / `GIT_WORK_TREE` values, because Windows-side SSH auth may be unavailable even when WSL GitHub auth works.
- When updating an existing remote PR branch after a rebase, prefer `git push --force-with-lease` over plain `--force`.

## Browser startup failures

If the browser fails to start from Windows on a WSL checkout, check the Git
paths above and try the [Docker or host commands](playwright-testing-design.md).
Record the failing command, the error and the environment. A timeout or failed
assertion after the browser starts needs separate investigation.

## Host build cannot start a subprocess

A restricted host can prevent the production compiler from binding its subprocess port. If the error is an environment restriction and Docker is available, use the repository's Playwright container for the build:

```bash
docker compose run --rm playwright-smoke /bin/bash -lc 'set -euo pipefail; mkdir -p /tmp/pw-home; corepack enable; corepack install; yarn install --immutable; yarn --version; yarn build'
```

This uses the same container and dependency setup as the browser suites. Inspect the exit status and build output; do not classify ordinary compiler failures as environment restrictions. Report that the build ran in Docker. See [Playwright testing](playwright-testing-design.md) for smoke and visual commands.
