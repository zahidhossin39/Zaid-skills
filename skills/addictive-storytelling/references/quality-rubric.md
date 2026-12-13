# Quality rubric — stress tests, scorecard, grader protocol, analytics

## Contents
- Part 1 — Stress tests
- Part 2 — The scorecard (100 points)
- Part 3 — Grader protocol and cold read
- Part 3b — Revision rules
- Part 4 — Analytics → fix (post-mortem mode)

A checklist can be passed by a boring script: an open loop every six seconds, rotated hinge phrases, a technically-fair twist — and still skippable. So every judgment here is about whether a device *works for this viewer*, not whether it's present. "There is an open loop" earns nothing; "the loop is a question this viewer actually wants answered, because…" earns points.

## Part 1 — Stress tests (each failure is a bug to fix)

| Test | How | Applies to |
|---|---|---|
| **Scroll test** | Frame 1 + the first spoken/text line only. Would the *target* viewer stop within the 0–3s window? Is the topic clear? | all |
| **Mute test** | Visual + on-screen text columns only. Does the story hold? | short-form, ads, modes C/D |
| **Blind test** | Spoken column only. Does the story hold? Skits: can the reader tell the speakers apart without name labels? | modes A/B |
| **Cold read** | Part 3. | all, whenever a subagent tool exists (without one, see Part 3) |
| **Engine check** | Point to the character (or the viewer), the thing at risk, and the clock or bettable question by line. Is the Big Question bettable? | narrative videos (not FEEL pieces or bumpers) |
| **Therefore/but** | Between every pair of beats, is the honest connector "therefore" or "but"? "And then" gets a cause/complication or gets cut. | all |
| **Open-loop scan** | Walk the timeline naming the open question at each moment. A stretch with none (> ~5s short-form, > ~30s long-form) is dead air. FEEL pieces: scan for flat *feeling* stretches instead. | all except bumpers |
| **Promise-payoff** | Does the payoff fully deliver the hook/title promise? Is the answer at least as interesting as the question? | all |
| **Head-fake fairness** | Twist planted earlier and logical in hindsight? | all with a turn |
| **So-what** | Where does the viewer learn why this matters to *them*? | TEACH, TRUST, CONVERT |
| **Goal fit** | Would this attract the audience the goal needs? CONVERT: the ideal buyer feels seen, a random viewer shrugs. | all |
| **Truth check** | Every fact, number, quote traces to a sourced Material Bank item; no invented first-person experience; unverified items off screen and out of hooks; user-supplied proof flagged. | all |
| **Policy check** | Paid ads and regulated topics: the claims, hooks, and proof comply with the platform rules in `formats/ads-and-conversion.md`. | ads, health/finance/income |
| **Jagged edge** | One sentence per line: is the right margin ragged? | spoken/text |
| **Read-aloud** | Say the hook and three random lines out loud. Anything you'd never say to a friend? | spoken |
| **Runtime math** | Word count (counted with a tool) fits the target length within ±10% at the rates in SKILL.md → Numbers. | spoken, mode C |
| **Slop scan** | Search the script with a tool (grep or a one-line script) for the AI tells below — reading by eye misses your own tells. Non-English: search the phrases native speakers mock as AI- or ad-speak in that language (not translations of this list), and check the hinges and idioms read as native moves. | all |

### Slop scan — AI tells to replace with plain, specific speech

Openers and fillers: "In today's world", "In this video", "Hey guys, welcome back", "Let's dive in", "without further ado", "buckle up", "Picture this", "Imagine a world", "What if I told you", "Here's the thing", "But here's the kicker", "Stay tuned", "Let that sink in", "The truth is…" as a crutch, "The reason I'm telling you all this", a run of "It's not X, it's Y" lines (once is a device; three times is a tic).
Words: delve, unlock, unleash, game-changer, revolutionize, elevate, tapestry, journey (for anything not a trip), realm, landscape (non-literal), seamless, robust, leverage (as a verb), harness, navigate (non-literal), "a testament to".
Shapes: "It's not just X, it's Y" (more than once per script), rhetorical triplets in every paragraph, stacked rhetorical questions, every sentence the same length, an em-dash in every line, a moral that summarizes the story in abstract words.

Fix by going concrete: a named thing, a number, a scene, a quote, the audience's own words.

## Part 2 — The scorecard (100 points)

| # | Category | Pts | Full marks look like |
|---|---|---|---|
| 1 | **Hook power** | 15 | the target viewer stops inside 0–3s; every channel the mode uses (visual, text, spoken) aligned, specific, true; topic clear |
| 2 | **Retention architecture** | 15 | a question the viewer wants answered is always open *and* a reward lands on the Numbers cadence (teasing without paying is a deduction); re-hooks land on cadence; causal flow; the head fake genuinely surprises |
| 3 | **Angle originality** | 10 | the lens clearly beats the default take named in the saturation scan (with its evidence level). When the scan was done but sources like ad libraries were unreachable, judge the lens against the most plausible default take; low evidence is a note, not a deduction |
| 4 | **Emotional pull** | 10 | someone to root for, stakes felt, at least one scene in the trenches (P.A.S.T.) |
| 5 | **Clarity** | 10 | one core idea; understood on first watch by the target viewer; passes mute/blind/cold read as applicable |
| 6 | **Payoff & meaning** | 10 | promise fully paid; fair twist; meaning bridge; a last line people would repeat |
| 7 | **Goal fit** | 10 | structure, hook archetype, audience filter, CTA all serve the primary goal |
| 8 | **Truth & substance** | 10 | every claim sourced; fresh/specific material; high value density; zero fabrication; policy-safe |
| 9 | **Voice & rhythm** | 5 | spoken/text: one person talking to one friend; jagged rhythm; zero slop; the creator's voice and language. Skits: voices distinguishable by word choice and rhythm alone, status flips at least once. Mode D: visual rhythm — shot lengths vary with intent, key images hold, cuts land on the music |
| 10 | **Production readiness** | 5 | every beat has a visual (and sound for C/D) the creator can actually make with their likely kit, or a listed fallback; word count fits the runtime; it could be shot tomorrow |

Every category applies to every mode and goal — score through the equivalent:
- **Mode D:** the hook stack is the first frame's visual paradox or want; "voice" is visual rhythm; runtime math is shot timings summing to the length.
- **Modes C/D, scenes:** a P.A.S.T. scene becomes specificity of image — a time-stamped moment, an object with visible history, a character doing one specific thing.
- **FEEL:** Retention architecture = the emotion curve never sits flat and each image progresses the feeling; the head fake = the emotional turn.
- **News and explainers with no documented person:** Emotional pull = stakes the *viewer* feels — the viewer as the character, a specific consequence for their life, a concrete moment they can picture — at full marks when that is vivid; don't deduct for the absence of a named protagonist the facts don't contain.
- **User-set limits:** a runtime, a no-text rule, or a no-voice rule the user set is never a deduction — score the CTA, clarity, and branding on what the limit allows; platform sweet spots apply only when the user left length open.
- **Bumpers (length per SKILL.md → Numbers):** score only Hook, Clarity, Goal fit (brand recall), Truth, and Production, then scale that sum to 100 (scale first, then apply any hard cap); the other categories don't apply to a single image.
A wordless or feeling-first piece can reach 100.

For each category the grader cites evidence: the **weakest** line or beat in that category and why, then the score. Quoting only strengths is not evidence.

**Hard caps** (a truth or clarity failure can't be averaged away):
- Any fabricated fact, quote, statistic, testimonial, or first-person experience → total capped at 60 until fixed. Fiction's in-world characters and events are not fabrication (only its real-world claims are checked); user-supplied proof (assets the user listed) is not fabrication either: it counts as `user-supplied`, used exactly as given and flagged for confirmation — no penalty.
- Mode D fails the cold read → Clarity capped at 4/10 until fixed.
- The hook promises what the video doesn't deliver → Payoff capped at 3/10.
- A paid-ad claim that breaks platform policy → Truth & substance capped at 4/10.

**Story slots:** slots are optional upgrades. Score the script as delivered — a beat that only works once a slot is filled scores as missing, because the story has to stand without it. A well-specified upgrade slot on a beat that already works costs nothing. A personal story the user supplied is an asset, scored as written.

**Results come from runs, never from expectations.** Write the scorecard and test results only after each test has actually run; a pre-filled "cold read ✓" is fabrication, capped like any other.

A **pass** is one revision of the script followed by re-testing; grader and cold-read dispatches are part of a pass, not passes themselves.

Grade the recommended hook in the script; variants are judged only on being genuinely different archetypes. Add the category scores with a tool or explicit written arithmetic — the total must equal the sum.

**Calibration** — anchor the total before adding it up, so two graders land within a few points:
- **95+** — one of the best videos on this topic in its niche; you'd send it to a friend unprompted.
- **85** — clearly better than the typical video, shippable today; its weaknesses are polish.
- **70** — a competent, typical video: correct, watchable, forgettable.
- **60 or below** — a fatal flaw: fabrication, a hook that doesn't stop the viewer, or a story the cold read can't retell.
If the category sum lands more than ~8 points from the anchor your gut picks, re-read the weakest-line evidence and say which one is wrong.

**Pass bar:** ≥ 85 total (aim for 90+; the bar is where shipping is honest, not the goal), every applicable category ≥ 60% of its points, and the comparative verdict (Part 3) is "clearly better than the typical video on this topic" **with a reason a viewer would say** ("I'd stay because I have to know if the client signs") — a verdict that cites devices ("the loops are well built") instead of viewer desire doesn't count. Otherwise revise per Part 3b.

## Part 3 — Grader protocol and cold read

**The grader** is a fresh subagent that didn't write the script. Send it evidence, not judgments: the absolute paths to the draft, this rubric, and the format playbook(s); the audience, goal, language, and story type; the recommended hook and its variants; the slop-scan hits; the cold reader's retelling; the pass number; the **sources list** the `[n]` markers cite (the Material Bank rows behind them, with URLs and status tags, so it can open them), and the default take with its evidence level plus 3–5 competitor titles and, where the research found them, 2–3 transcripts or detailed beat summaries of real top videos on the topic — the comparative verdict is judged against those, not against an imagined typical video. If it can search, the grader first finds the top 3 videos on the topic itself and uses those; the author's list is then a second reference, marked "author-selected". Ask it to read the script before this rubric and write its gut reaction first (keep watching? where would it leave? what hook would it have written?), then score. Withhold the author's scores, reasoning, and the rest of the Material Bank. Also send the cold reader's retelling (the author dispatches the cold read first; the grader can't spawn subagents). Ask it to:
1. Run the stress tests that apply; score Clarity against the cold read.
2. Score each category, quoting the weakest line/beat first.
3. Answer the **comparative question**: "For this target viewer, is this clearly better, about the same, or worse than the typical video on this topic — and what single change would most improve it?" Pick exactly one of the three words.
4. Name the exact second it would stop watching, if any.
5. Spot-check two `[n]` claims (the hook's claim if it has one, plus one at random; skip `user-supplied` claims) by opening their cited sources (video/audio: read the transcript excerpt in the sources list instead) (no URL-fetch tool? mark the spot-check "skipped — no fetch tool" and say so in the report; never describe a page you didn't open), and run the policy check against the playbook — for a platform or country the playbook doesn't cover, search that platform's ad policy or the country's regulator for the claim category.
6. Name the single hardest-to-produce beat. If it needs gear, footage, or a location the creator likely lacks and its fallback can't do the beat's job, Production readiness is capped at 2/5.

**The cold read** is always a separate dispatch from the grader, and the descriptions come from a separate *describer* subagent, not the author — the author knows the meaning and leaks it. The reader gets only what a viewer gets, written as **literal physical description** — what is seen and heard, never what it means; never the mode D "viewer understands" column or any intent note in A/B/C, the brief, the goal, or the sources, all of which leak the answers. Strip every word of intent or meaning ("symbolizing", "represents", "stressed", "hopeful", "the stakes rise") before sending: text models decode described meaning far more easily than viewers decode images, so a described meaning is a leaked answer.
- Modes A/B/C: the spoken lines and on-screen text, plus one-line literal shot descriptions.
- Long-form: chunk the cold read by segment (each segment's literal lines), then ask for the whole-story retell at the end.
- Mode D: shot descriptions only, e.g. "a blue circle and a grey circle sit side by side; the blue one doubles in size four times; the grey one starts later and doubles three times" — not "the early saver pulls ahead".
Ask the reader to retell the story in three sentences, say what the protagonist wants and what stands in the way, what changed at the end, and where they'd lose interest. Every mismatch with the intended story is a bug.

**Without a subagent tool:** grade yourself and label it "self-graded"; a self-graded total caps at 80 and never claims the pass bar. Skip the cold read — you can't un-know your own intent — label it "cold read: not run", cap Clarity at 70% of its points, and hand the user the literal descriptions so they (or anyone who hasn't seen the brief) can do it. Never present a self-check as independent.

## Part 3b — Revision rules (Step 7.6)

- Below the pass bar → fix the weakest categories upstream first (angle and spec before wording); re-run preflight, cold read, and grader.
- **Passes:** default 3, max 5 (this is the one place pass counts are set). A 4th or 5th is earned when the last pass gained 4+ points, when the grader's single best change is still unapplied, or when a re-angle pass is owed. A **re-angle** changes the lens or the Big Question (not only the hook wording or the beat order) and rebuilds the spec from it.
- **Apply the panel's shared best change in full** (a change or weakness both graders point at; if their single best changes differ, take the one aimed at the category both score lowest) as the next pass's main fix — including a re-angle or a restructure when it asks for one. A pass that only polishes words around it doesn't count as acting on it.
- **Same top weakness twice, or "about the same" twice** → wording can't fix it: the next pass changes the angle or the spec (the grader's suggestion, the best-of-3 runner-up, or a combination) and keeps the parts graders praised. Stop only after a re-angle pass also fails. Graders vary by ~±3 points, so judge progress by the evidence, not the total.
- **Remove before you add:** prefer fixes that simplify; in mode C/D every added element is a new thing to misread.
- **Guard what worked:** before re-grading, list what the last grader praised and check the fix didn't spend it (the hook's stake and the Big Question are the most common casualties of a hook rewrite) — a hook fix that adds a number, or a cut that removes the turn's setup, is a regression.
- **A fix that drops the score** (by more than grader noise, ~3 points): revert to the best graded pass and try a *different* shared weakness or a smaller version of the fix; never stack a second fix on a regression.
- **Clarity fails twice in mode D:** before re-angling, add mode D labels (≤3 words, on at most every other shot — the Numbers rule) on the variable the viewer can't decode ("Start 25" / "Start 35"); a wordless brief's "basically no text" allows them. A comparison of more than one variable (time *and* amount *and* rate) can't be carried wordless: cut to one variable.
- **Cheap best change at the end:** when the last grader's single best change is a reorder, trim, or one-shot swap, apply it and grade once more (inside the max of 5) rather than ship it un-graded.
- **Deliver the best graded pass,** not the last one; name the other in the package if a later pass traded one strength for another.
- **Post-grade fixes:** truth or policy fixes found by the final grader are always applied before delivery, listed as "post-grade fixes (not re-scored)".
- Still below after the last pass → deliver with the honest score, the named weaknesses, and a question: ship as-is, or keep working?

**Scorecard output format**
```
Score: 92/100 (pass 2 of 5) · graded by: independent subagent | self-graded
| Category | Score | Weakest line/beat → why |
| Hook power | 14/15 | text hook is 9 words → slow to read on mute |
...
Tests: scroll ✓ · mute ✓ · cold read ✓ (retold correctly; would drift at 0:41 → fixed) · truth ✓ · policy ✓
Comparative verdict: clearly better — <why> · single best change: <...>
Fixed this pass: <what changed and why>
Still weakest: <honest note>
```

## Part 4 — Analytics → fix (post-mortem mode)

Diagnose from the user's real numbers; rewrite the failing beat, not the whole video.

**Reading the curve:** a vertical cliff at a timestamp → that beat; a steep slope in the first 30s then a flat tail → hook/packaging mismatch (the stayers are fine); a gradual mid-video slide → missing open loops; a drop only after the payoff → normal, leave it. Short-form: aim for ≥70% still watching at 3s and a near-flat end; a rewatch bump above 100% at the end means the loop works.

| Symptom | Likely cause | Fix |
|---|---|---|
| Low CTR / impressions not converting to views (long-form) | packaging promise weak or unclear | new title/thumbnail concept; the first line must still confirm the new promise |
| Big drop in the first 3–5s (short-form) or first 30s (long-form) | hook doesn't stop the target viewer, or doesn't match the packaging | rebuild the hook stack; test variants |
| Good hook, steady slide through the middle | no open question; list-like "and then" beats; payoff promised too far away | add loops and hinges; move a mini-payoff earlier; escalate |
| Sharp cliff at one timestamp | a dead beat, a long setup, an early payoff, or a wind-down signal | cut or re-hook that beat |
| Viewers leave before the end / low completion (short-form) | ending signalled early; last beat is a summary | end on the turn or the Last Line; loop into the start |
| High retention, few shares/saves | entertaining but no takeaway worth sending | sharpen the Meaning Bridge; a line people would repeat; a saveable specific |
| Good views, no clicks/leads (CONVERT) | wrong audience (hook too broad), weak proof, or CTA misplaced | narrow the hook to the buyer; move the CTA to peak belief; check the offer itself |
| Ad: low hook rate (3-s views ÷ impressions) | first 3 seconds | rewrite only the first 3 seconds |
| Ad: good hook, low hold (15-s views ÷ 3-s views) | pacing and middle | tighten the middle, add proof earlier |
| Ad: good hold, low CTR | offer or CTA | clarify offer, one action, risk reversal |

Log the lesson in the package ("Lesson: our 0:40 recap caused a 12% cliff → never recap mid-video on this channel") so the next run can read it from `stories/`.
