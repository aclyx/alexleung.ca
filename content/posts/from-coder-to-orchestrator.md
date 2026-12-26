---
title: "The Review Bottleneck in AI-Assisted Coding"
date: "2026-02-03"
updated: "2026-10-24"
excerpt: "I can have several agents writing code at once. I still have to review each plan and check what the agent actually did."
coverImage: "/assets/blog/from-coder-to-orchestrator/cover.webp"
coverAlt: "Illustration of Alex reviewing code, test results, and a written plan at his desk"
tags:
  - "AI"
  - "Developer Workflow"
series: "AI Tools and Workflows"
seriesOrder: 1
---

In early 2024, I used AI mostly for snippets, error explanations, and small refactors. By 2026, I could have several agents working on larger tasks at once. Each plan still came back to me, and so did the code. I was spending more of my time spelling out constraints and looking for edge cases the agents had missed.

## Reviewing the plan before the code

With Cline, I kept to straightforward work such as boilerplate, test scaffolding, and repetitive refactors. Larger tasks took too much prompt back-and-forth, and code that looked reasonable could still be wrong in ways that were hard to spot. In 2025, I switched to Claude Code and began asking for a plan before implementation.

I could often tell from the plan that the agent was proposing much more than I needed. It was easier to talk through a simpler approach before the agent wrote any code. Even with a good plan, though, the agent would still tell me it was “done” when it had missed an edge case.

## Repository context and checkpoints

A lot of the mistakes came down to things the agent didn’t know about the repository. It’s hard for an agent to work out why a decision was made if nobody wrote it down. I keep my architectural preferences, testing requirements, and coding conventions in the repository so I don’t have to repeat them on every task.

In the brief for a particular task, I can stick to what I want to change, what constraints I’m working with, and what I’d like left alone. I often turn that brief into checkpoints so I can review the work as I go. I run the build, linter, and tests at each one.

Frequent tool calls and retries make a session more expensive. For me it’s worth the cost. Having an agent write the code leaves me more time to think through the plan and judge whether the changes solve the problem.
