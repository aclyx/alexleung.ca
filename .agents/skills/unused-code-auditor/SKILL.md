---
name: unused-code-auditor
description: Identify unused files, symbols, imports, unreachable branches and dependencies. Use for evidence-backed deletion proposals or requested dead-code removal.
---

# Unused code audit

1. Read the entry points and configuration, including [package scripts](../../../package.json) and [Knip settings](../../../knip.json). Start with `yarn lint:unused` or reuse a current `yarn lint` result, which includes Knip.
2. Verify each candidate independently. Search names, paths, aliases and re-exports. Check file-based routes, metadata, dynamic imports, string lookups, public APIs, side effects, tests, hooks, generated files and build tooling.
3. For each finding, report the candidate, the tool result and reference searches, remaining uncertainty, and the suggested edit. Defer deletion when runtime behavior or ownership is unclear.
4. When asked to remove confirmed dead code, keep the patch reversible. Clean up affected imports, exports and dependency entries together. Update the lockfile for dependency changes. Run the relevant type, build or behavior checks from [AGENTS.md](../../../AGENTS.md).
