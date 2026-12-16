---
name: ai-code-simplicity-review
description: Simplify verbose code in a specific area without changing behavior. Use for redundant helpers, pass-through abstractions, obvious comments, impossible branches, and duplicated logic.
---

# Simplify code

1. Read the callers, tests and nearby conventions. Identify public behavior, side effects and invariants to preserve. Add a characterization test first if behavior is unclear.
2. Look for wrappers that only rename arguments, types that obscure a simple value, catch blocks that only rethrow, and comments that repeat the syntax. Check assumptions at external boundaries before dropping a guard.
3. Prefer the clearest local expression. Extract shared logic only when the callers share the same responsibility. Keep comments that explain intent, constraints or surprising choices.
4. Run checks that exercise the affected paths. Summarize what changed, why it is easier to follow, and what verified the behavior.

For repository-wide findings use [repo-maintainability-audit](../repo-maintainability-audit/SKILL.md).
For suspected dead code use [unused-code-auditor](../unused-code-auditor/SKILL.md).
