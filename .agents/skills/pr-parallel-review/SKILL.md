---
name: pr-parallel-review
description: Review a pull request or current branch with six parallel review dimensions. Use only when the user explicitly asks for sub-agents, parallel review, or a six-way PR/branch audit covering security, code quality, bugs, race conditions, test flakiness, and maintainability.
---

# Parallel PR Review

Use this workflow only for an explicit request for parallel or six-way review.
Read the [review dimensions](references/review-dimensions.md) first.

1. Identify the PR’s actual base branch from its metadata. For a branch without a PR, use `main` or `origin/main`. State the base and compare from the merge base.
2. Share the branch names, diff range, changed paths and diff summary with each reviewer. Assign one agent per dimension, in waves if needed. If delegation is unavailable, say so and cover the six dimensions sequentially.
3. Review the diff and inspect surrounding code to verify impact. Collect every result. Mark any timeout or missing evidence as incomplete.
4. Use the six checklist headings in order. Under each, report findings with severity, file references and confidence, or state `No findings` or `Incomplete` with the reason. Distinguish observed problems from plausible risks. Group shared root causes once and cross-reference them. State which checks ran.
