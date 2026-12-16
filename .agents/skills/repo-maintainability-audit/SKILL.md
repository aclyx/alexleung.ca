---
name: repo-maintainability-audit
description: Audit the repository for correctness, complexity and architectural risks. Use for broad health reviews, prioritized findings and proposed remediation diffs.
---

# Repository maintainability review

Read the [project overview](../../../README.md) and [agent guidance](../../../AGENTS.md).
Trace the relevant entry points, ownership boundaries and tests. Choose checks
that can confirm suspected problems.

Look for errors in parsing, asynchronous state, I/O and failure handling. For
maintainability findings, show where duplication, coupling or mixed concerns
already make a change risky. A long function or a TODO alone is weak evidence.

Order findings by user impact and likelihood. For each, give the file and line,
the trigger and consequence, the evidence, and a focused fix. Distinguish
confirmed defects from plausible risks. Include a small diff when it clarifies
the fix, with a regression test for changed behavior. Estimate effort and
implementation risk separately. State what remains unverified.

Use a narrower skill for [targeted simplification](../ai-code-simplicity-review/SKILL.md),
[dead code](../unused-code-auditor/SKILL.md) or
[dependency upgrades](../dependency-framework-upgrade-planner/SKILL.md).
