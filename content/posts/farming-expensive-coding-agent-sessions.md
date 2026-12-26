---
title: "Farming Expensive Agent Sessions"
date: "2026-06-14"
updated: "2026-10-24"
excerpt: "I ask Codex to turn my corrections into instructions for next time. “Too wordy” might mean cut the repetition and keep the reasoning."
coverImage: "/assets/blog/farming-expensive-coding-agent-sessions/cover.webp"
coverAlt: "Illustration of Alex in a straw hat holding a basket of vegetables in a sunlit field"
tags:
  - "AI"
  - "Developer Workflow"
  - "Reflection"
series: "AI Tools and Workflows"
seriesOrder: 4
draft: false
---

I’m spending far more tokens on coding agents than I used to, and I’m fine with that. If I have to correct Codex on one task, I’d like it to get that part right on the next one. I call this “farming the session”: asking Codex to reflect on what went wrong and save the fixes in `AGENTS.md` or the relevant skill.

“Too wordy” might mean repeated points should go while detailed reasoning stays. If that becomes “write shorter answers,” Codex can obey the new rule and still miss what I wanted. That’s why I want Codex to read my feedback alongside the original request and draft before it proposes a change.

I also have jobs that review sessions automatically so I don’t have to remember to ask every time. Several corrections on different blog drafts might come down to the same preference. One instruction in the writing skill could cover them all. If there’s already a rule for it, I’d like Codex to fix that one. Either way, I want to see which comments prompted the change so I can check that it reflects my taste.

Once the guidance is saved, the next test is whether Codex can use it without the original conversation. A successful retry in the same session still has my corrections in context; an [eval](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) can compare old and revised instructions over several fresh runs on new tasks. I’d like to one-shot every task I give an agent. Until then, I’ll keep iterating on these sessions and farming them.
