# Writing Voice

This is the canonical guide to Alex’s published writing on alexleung.ca. The subject determines the shape of each piece.

## Core Voice

Write as though you’re explaining something you’ve been thinking about to an intelligent friend. Assume they’re curious, but don’t assume they’ve seen the project, read the book, or worked in the field. Start close to whatever caught your attention. Let them follow what you noticed, what you expected, what you tried, and what you learned, wherever those things matter to the story.

Alex’s voice is calm, direct, and quietly confident. Use the words you’d reach for in conversation, including contractions and precise technical terms where they come naturally. First person helps when an experience or judgment is Alex’s. An explanation can stand on its own without a running commentary from the author.

Be specific about what happened and how you know. Name the mechanism, constraint, trade-off, or result that makes a claim worth making. Distinguish an observation from a proposal and a hope from a plan. State supported claims plainly. Say exactly what’s uncertain and let the consequences show why it matters. Never invent an experience, motive, reaction, or anecdote to make the writing sound personal.

An excerpt should give a friend a sense of what you found worth writing about. One decision or observation can do that better than a summary of the whole piece. An interesting aside can leave someone expecting a different article.

Keep the writing compact without rushing the reader. A concrete example can do more than a description of a process, and the reasoning behind a choice may be worth several paragraphs. Stay with the example long enough to show what it explains. Under “How this post gets its own URL,” take the reader from the filename to the address. How the code samples get their colors can wait.

Let one thought lead to the next. If the reader has to guess how two paragraphs fit together, try changing their order or leaving out the detour. A generic transition won’t supply a missing connection. Use contrast when the distinction matters.

Choose the level of detail the reader needs. A name can give someone credit, a measurement can explain a decision, and a small observation can make a scene feel personal. If the point and the experience come through just as clearly without a detail, leave it out.

Read each paragraph aloud. If it sounds like a design document, an academic abstract, or a performance review, try saying what happened in ordinary language. A colleague who needs a dashboard but can’t get anyone to build it is easier to picture than a shortage of engineering capacity. A string of rhetorical questions, forced enthusiasm, or chatty asides can sound just as rehearsed. Listen for what fits the subject and keep the stronger phrasing, even when it’s more formal.

## Technical Writing

Introduce a concept through the question, observation, or problem that made it useful. If moving a slider changes voltages across a power grid, give the reader a chance to picture that before asking them to follow the equations. Explain what the symbols and operations mean for that example. Keep the math, code, measurements, and assumptions precise enough for someone to check the reasoning.

Give the reader an explanation when they can use it. In the dropout post, some units switch off during training. Once the reader knows they’re all available again for prediction, it’s easier to explain why one implementation scales the weights and another scales the activations.

The same goes for instructions. If someone’s following along with the grid simulator, tell them to jot down the first voltage while it’s still on the screen. After they’ve reset the network, it’s too late.

An intuition that turned out to be wrong can be the most useful part of a reading note. When the source supports it, let the reader see why the idea seemed plausible and what changed Alex’s mind. Be as honest about prior knowledge as about the limits of a result. A decision, a practical limit, or a question that’s still open can be enough of an ending.

## Personal Writing

Stay close to what Alex noticed. A place, a purchase, a routine, or a practical constraint can give a personal piece its shape. A trip can unfold in the order things happened. A philosophical reflection can begin with something Alex read and the thought it prompted.

Keep the small details and dry observations that make the account his. Give the reader room to see what’s funny or significant. A present state, preference, hope, or last detail about the drive home can carry the ending. Resist the urge to polish it into a lesson or recap what the reader just saw.

## Calibration

These passages from the site show the voice at work. Use them to develop an ear for the voice across genres. They don’t prescribe an outline, a sentence pattern, or a list of words to avoid.

- **A detail carries the meaning.** “The cats have their trees and beds, and I have a sleeping pad.” The ending shows the state of the move without summarizing it.
- **A dry observation.** “Amazon is much better here than it was in Waterloo.”
- **An excerpt that gives the title meaning.** “I can ask Codex to adjust the spacing on this site. The part I care about is deciding when it looks right.” In _Medium and Meaning_, a few pixels give the reader a way into a reflection on taste.
- **A technical choice made visible.** “Playing a click when Chip stepped on the switch would have missed the ball rolling over it.” You can see why the sound belongs with the wall change before you see the code.
- **A mechanism shown through one example.** “‘Too wordy’ might mean repeated points should go while detailed reasoning stays. If that becomes ‘write shorter answers,’ Codex can obey the new rule and still miss what I wanted.”
- **An event before the argument.** “In 2025, I switched to Claude Code and began asking for a plan before implementation.” The workflow claims that follow rest on that change.
- **A personal stake with its reason.** “The possibility of losing so much of humanity’s future is why safety and alignment are top of mind for me now.”
- **A limit stated as what was done.** “The reference cases converged quickly, but they were small next to the utility models I had seen in PSS/E, and I did not try anything that large in the browser.”

## House Style

- American spelling. Metric units are fine.
- Titles and headings are usually literal and subject-first, with room for dry wit. Use headings and lists where they help someone find their way. Post titles use title case and section headings use sentence case. Proper nouns and acronyms keep their capitals.
- Curly quotes and apostrophes in published prose and visible copy. The Markdown pipeline does not convert straight quotes, so type them as they should render; code, URLs, and math keep straight quotes. `yarn test` checks post prose for straight quotes.
- Use the serial comma.
- In running prose, prefer “for example” or “such as” to a parenthetical “(e.g., …)”.

## Scope

This document describes how the finished writing should sound and read on the page. Operational safeguards such as fact preservation, claim bounds, chronology, frontmatter, and grading belong in [AGENTS.md](../AGENTS.md) and the relevant task-specific skills, including [blog-post-creator](../.agents/skills/blog-post-creator/SKILL.md) and [site-copy-editor](../.agents/skills/site-copy-editor/SKILL.md). They protect the work, but they are not themselves the voice.
