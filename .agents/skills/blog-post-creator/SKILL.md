---
name: blog-post-creator
description: Draft, revise, or grade alexleung.ca blog posts, including frontmatter and cover or body imagery. Use for content/posts/*.md and blog writing requests; use site-copy-editor for non-blog copy and site-taste-audit for visual critique.
---

# Blog Post Creator

Write from Alex's facts and intent using the canonical [writing voice](../../../docs/writing-voice.md). Preserve the existing prose where it works. Use [voice-and-structure](references/voice-and-structure.md) for blog surfaces and genre choices, not as a fixed outline.

## Capture the brief

Identify the subject, genre, audience, and requested depth. Record the main takeaway or question, its mechanism and scope, any future aspiration, and what remains unresolved. Distinguish the author's point from the tools and examples that support it: do not narrow a personal reflection into a tool comparison or substitute a convenient repository example for the practice Alex described. When feedback changes the primary aim, update the brief and reconcile the title, excerpt, body, and ending with that priority before polishing individual passages.

Keep the source-fact ledger in the three parts defined in the grader's [intent and facts check](references/blog-post-grader.md#intent-and-facts). Paraphrase meaning faithfully; do not invent biography, practice, chronology, metrics, or confidence. Verify outside factual claims against appropriate sources before including them.

For a technical account, look for the material that could change the story before outlining it. Follow the author's question into the available plans, implementation, experiments, and reports. Compare the initial approach with what shipped, or a headline result with the cases underneath it. Record the strongest relevant observations in the ledger with their sources and test conditions, including useful findings the author did not single out. Distinguish what the evidence shows from what Alex thought or found surprising. Choose details for how they explain the decision or its consequences.

When a missing fact or personal reaction blocks the grader's checks, ask one bundled question while continuing work that does not depend on it. A proposal or open question can proceed from explicit reasoning and assumptions without a completed personal event.

## Draft or revise

- Follow the subject's natural structure. Headings, lists, and a concluding paragraph are useful when they help the reader; none has a required count.
- Use the [core voice](../../../docs/writing-voice.md#core-voice) to find the observation or problem that gives a curious reader a reason to follow the explanation. Check the [title and excerpt](references/voice-and-structure.md#surfaces) against the finished piece, especially after changing its emphasis.
- Treat “deslop” as a request to remove filler, repetition, and generic advice while preserving the requested depth. Keep the reasoning that makes a mechanism useful to the reader; a list of correct assertions can still be an underdeveloped post. Do not compensate with invented anecdotes or padding.
- Read through the headings with the prose. If the thread breaks, try moving the example, explanation, or aside before rewriting sentences. For a [technical walkthrough](../../../docs/writing-voice.md#technical-writing), follow the steps in the order given. Check what the reader can still see or compare after each action. Distinguish what the tool shows from a separate calculation.
- Use [post-template](references/post-template.md) for frontmatter, tags, dates, and file placement. Start a new post at `draft: true`; use the editorial gate below before changing that status.
- Before grading, read the revised passage aloud with its neighbors and apply the [conversational voice check](references/blog-post-grader.md#review-order-and-local-clarity). If feedback repeats, reconsider the passage’s purpose and sequence. Compare with the original and undo edits that only make it sound more casual or lose an inference, qualification, personal detail, or open question.

## Images

For new posts, choose a cover with the [cover workflow](references/cover-prompt-template.md) unless the user asks for post-only output or intentionally defers it. A photograph, screenshot, diagram, or illustration can serve, and a post can go without one. If generation or a required likeness reference is unavailable, provide a usable cover prompt and explain the specific limitation.

Inline images are optional and should clarify a scene, example, or mechanism. Follow [the image workflow](../../../README.md#image-variant-automation).

## Editorial gate

Use the [blog-post-grader](references/blog-post-grader.md) for new posts and meaningful revisions unless the user asks for a rough draft only. Scope local revisions to the affected passage in context, its intent, and changed surfaces; they do not require a new whole-post publication verdict. Spelling, punctuation, and small wording edits that preserve meaning need a contextual reread, not the full editorial loop.

1. Prepare the grader's [review inputs](references/blog-post-grader.md#fresh-context-inputs-and-report) for the chosen scope, including any explicit bare-log/photo-essay mode or editorial waiver. For new technical posts, substantial technical revisions, and requested originality reviews, first ask a separate fresh agent for a short outline of what it would expect to read. Give it only the title, topic, and audience, with no source access. Supply that outline to the grader for comparison after its cold read. Reuse it while the premise stays the same.
2. Start a fresh-context grading subagent with only those inputs and an output location. The rubric specifies the reading order and report.
3. Address material findings, then grade meaningful revisions in a new context. If the same issue survives two passes, reconsider the structure and source material. Continue repairs supported by the brief; ask the user only when a missing fact or substantive direction choice blocks progress. Do not repeat cosmetic edits or solicit permission for ordinary editing.
4. Accept the current prose when no material repairs remain and applicable checks are verified. An earlier revision's review or an image-only review does not establish that. If the user rejects reviewed prose, reopen the relevant judgment and inspect what the review missed. Optional preferences do not require another iteration.
5. Set a new post to `draft: false` when the current prose passes and the user asks to publish or preview normally. Only an explicit editorial-gate waiver permits publishing before it passes.

Choose checks for the change using [AGENTS.md](../../../AGENTS.md#choosing-checks). Report the result and material limitations without reproducing the grader's entire report.

When asked to improve the harness, amend the rule that owns the demonstrated failure instead of adding another checklist. Run the relevant [isolated regression cases](references/coherence-regressions.md) for changes to editorial behavior. A revised rubric alone is not behavioral validation.
