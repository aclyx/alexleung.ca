---
title: "The Review Bottleneck in AI-Assisted Coding"
date: "2026-02-03"
updated: "2026-10-24"
excerpt: "Agents can implement tasks in parallel; reviewing plans, checking edge cases, and coordinating the work still fall to me."
coverImage: "/assets/blog/from-coder-to-orchestrator/cover.webp"
coverAlt: "Illustration of Alex reviewing code, test results, and a written plan at his desk"
tags:
  - "AI"
  - "Developer Workflow"
series: "AI Tools and Workflows"
seriesOrder: 1
---

In early 2024, I used AI mostly for snippets, error explanations, and small refactors. By 2026, I was handing agents larger tasks and spending more of my attention on constraints, review, and the edge cases they missed. Implementation could run in parallel, but the plans and finished changes still came back to me.

## Reviewing the plan before the code

With Cline, I kept to straightforward work such as boilerplate, test scaffolding, and repetitive refactors. Larger tasks took too much prompt back-and-forth, and code that looked reasonable could still be wrong in ways that were hard to spot. In 2025, I switched to Claude Code and began asking for a plan before implementation.

I could often tell from the plan that the agent was proposing much more than I needed. It was easier to talk through a simpler approach before the agent wrote any code. Even with a good plan, though, the agent would still tell me it was “done” when it had missed an edge case.

## Repository context and checkpoints

A lot of the mistakes came down to things the agent didn’t know about the repository. I keep my architectural preferences, testing requirements, and coding conventions in the repository so I don’t have to repeat them on every task. In the brief for a particular task, I can explain what I want to change, what constraints I’m working with, and what I’d like left alone.

I often separate planning from implementation and turn the brief into checkpoints, running build, lint, and tests at each one. That gives me intermediate results to inspect.

This works best when the repository records the context behind its decisions. Agents still struggle with undocumented history, and frequent tool calls and retries add to the cost of a session. But that cost is worth it: delegating implementation leaves more of my time for the plan, the review, and the judgment calls that shape the result.
