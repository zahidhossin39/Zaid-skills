# Writing lessons

Every word on a lesson page is written for a smart person who has never seen this topic. Read this before writing any page, and check each finished page against the checklist at the end.

## Explain

- **Concrete first, then the name.** Show the problem and a tiny working example before the term. "You need to remember the player's score between turns. Write `let score = 10`. That named box is a variable."
- **One idea per paragraph, one new term per paragraph.** A paragraph that introduces two terms becomes two paragraphs.
- **Give every term a plain meaning the first time**, then use the same word every time after. Pick one word and repeat it: if you say "variable", do not later switch to "binding", "identifier" or "name" for the same thing. Once `GLOSSARY.md` has a term, use its word.
- **Name every symbol.** The first time a symbol appears on a page, say its name and how to read it aloud: "`===` (triple equals, read as 'is exactly equal to')". The symbols widget adds hover names, but the prose still names it once.
- **Analogy, then its limit.** An everyday analogy helps once; say where it breaks. "A variable is like a labeled box. Unlike a box, giving it a new value throws the old one away."
- **Real use before toy use.** Say where the idea appears in real software (the Back button is a stack; a login form checks `===`). Toy numbers are fine for the first example only.
- **Say what the learner sees.** Every visual gets a caption that maps its parts to the idea: "Each cube is one item. The number under it is its index."
- **Short sentences.** Aim for under 20 words. Split any sentence with two commas and an "and".

## Plain words

Use plain verbs: is, has, holds, runs, returns, checks, stores. Say "is" rather than "serves as", "stands as" or "boasts". Say "to" rather than "in order to", and "because" rather than "due to the fact that".

Leave out these words entirely: additionally, crucial, delve, enhance, enduring, foster, garner, interplay, intricate, landscape, leverage, pivotal, powerful, robust, seamless, showcase, tapestry, testament, underscore, vibrant, journey, dive into, unlock, empower. Also leave out abstract nouns that pretend to be technical: paradigm, primitive (as a noun outside its real meaning), surface (as in "API surface"), vector (meaning "way"), leverage.

## Shape

- Headings in sentence case, and each heading says what the section teaches ("Changing a variable", not "Mutation Deep Dive").
- No em dashes. Use a period or a comma.
- Colons only before a list or an example.
- Bold only the one term being defined in a paragraph, never whole phrases for emphasis.
- No "not just X, but Y". State the point.
- No forced groups of three. Use the real number of items.
- No "from X to Y" ranges that are not a real scale.
- No emoji in prose. Straight quotes only.
- Name sources. "The MDN guide on variables says..." never "experts say".
- No openers or closers: no "Great question", "Let's dive in", "In this lesson we will explore", "I hope this helps", "Happy coding". Start with the idea; end when the idea is done.

## Feedback text

- Wrong-answer feedback names the exact mix-up. "This prints 10 because line 2 made a new box instead of changing the old one" beats "Not quite, try again."
- Hints go from the idea, to where to look, to a near-answer. The last hint still leaves the final step to the learner.
- Error explanations say what went wrong and what to try, in that order.

## Checklist for every page

Read the page as the learner. Done when every line passes:

- Every new term has a plain meaning where it first appears.
- Every symbol is named once in prose and listed in the page's new-symbols box.
- Every concept section has: what, why, where it is used, a visual with a caption, real code, and common mistakes.
- No word from the leave-out list; no em dash; no heading in title case.
- Each sentence could be read aloud to a friend without sounding like a brochure.
