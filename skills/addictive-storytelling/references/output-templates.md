# Output templates

## Story package (the saved file)

Two parts. **Part A is the shoot sheet** — everything the creator needs to film, edit, and post, readable in two minutes. **Part B is the appendix** — the reasoning and evidence, for when they want to check or change a decision. Most readers stop after Part A, so nothing they need to act on lives only in Part B.

```markdown
# <Working title>
<one line: angle + goal + format · score · graded by — the score fills in only after Step 7; until then this line reads UNGRADED DRAFT; quick mode reads `QUICK — Part 1 tests: <n> pass / <n> fail`>

# Part A — Shoot sheet

## Hook
Recommended stack: Visual / Text / Spoken
Packaging: long-form 3 titles + 2 thumbnail concepts · short-form cover text + caption first line · ads headline + primary text

## Script
<mode template below>
Word count: <n, counted with a tool> (~<seconds>s at the rate in SKILL.md → Numbers) — mode D: shot timings sum, plus any label/legal text word count

## Hook variants (3–5) and how to test them
archetype · visual · text · spoken

## Open items — before you shoot
Story slots (each: what moment is needed and why) · Assumptions to check · Claims to confirm (single-source, user-supplied) · Offer/proof gaps (CONVERT) · Policy notes (paid ads)

## Production notes
Delivery (tone, pauses, emphasis; mode A: performance and blocking notes for key lines) · asset/b-roll list · music plan (track mood per section, where it drops out, where it hits) and SFX · captions · handoff skill

# Part B — Appendix

## Brief
Topic · Goal (primary/secondary) · Audience + awareness · Format & platform · Delivery mode · Language/voice · CTA · Constraints

## Angle
Default take (with evidence level) · Lenses pitched · Winner + runner-up with their arguments · Logline · Big Question · Promise · Last Line

## Story Spec
Structure · Engine: character / at risk / clock
| Time | Beat | Connector (therefore/but) | Loop opened/closed | Device | Tension 1–5 |
Hinge lines · Head fake (+ where planted) · Meaning Bridge · CTA placement · Delivery plan

## Scorecard
<rubric table · tests · comparative verdict · what each pass fixed · who graded>

## Knowledge used
Vault pages (one line each on what was used) · References · Gaps + sources to ingest

## Sources
<numbered Material Bank sources used in the script, with dates and status>

## Draft wiki note (optional)
<durable knowledge from this run's research as a wiki page draft: frontmatter `tags`, `created`, `updated`, `sources` (the vault's convention), a kebab-case filename, claims with their source links — the user decides whether to ingest>

<!-- Series mode: add a Series bible (characters, running bits, open promises, callbacks). Post-mortem: add "Lesson:" lines. -->
```

The tension column (1 = calm, 5 = peak) is a sanity graph and an edit instruction: it should rise overall, dip briefly after each payoff, and never sit flat for long — and the music, cut speed, and delivery energy follow it (faster cuts and a building track into 4–5, a held shot or silence at the peak, a breath after).

## Mode A/B — A/V script (talking head, or voiceover + visuals)

| Time | Visual (shot / b-roll / graphic) | Audio (spoken, exactly as said) | On-screen text | SFX / music |
|---|---|---|---|---|
| 0:00 | CU: <subject mid-action> | "<hook line>" | <≤5 words> | <sound> |

- Long-form: mark a `[PATTERN INTERRUPT: …]` row on beat changes, at least every 30–60s (b-roll sequence, map, cutaway, sound drop) so the editor sees where the visual reset goes.
- Visual column: shot type (CU, MS, WS, POV, screen recording, graphic, map, b-roll) + what moves. For mode A mark `A-ROLL` (creator on camera) vs `B-ROLL`.
- Audio column: the exact words, one sentence per line, with `[pause]` and *emphasis* marks where delivery matters.
- Story slots stay visible: `[STORY SLOT: …]`.
- For AI-generated b-roll, add a generation prompt under the visual when the user's pipeline uses one: subject + action + setting + camera (shot size, movement) + lighting/mood + aspect ratio — e.g. "hand pushing through a cooler's plastic strip curtain, milk crates behind, POV dolly-in, cold fluorescent light, 9:16".

## Mode C — text-on-screen card timeline

| Time | Visual under the text | Text card (exact words) | Music / SFX |
|---|---|---|---|
| 0:00–0:02 | <image in motion> | <≤5 words> | <build> |

One card = one thought, usually 3–7 words (hard ceiling ~12). Timing per SKILL.md → Numbers. The turn and payoff land on the music's drop; the last card should work as the first card of the replay.

## Mode D — wordless storyboard

| # | Time | Shot (framing + motion) | On-screen text (if any; overlay or in-scene) | Viewer understands | Sound / music | Transition |
|---|---|---|---|---|---|---|
| 1 | 0:00–0:02 | <what is seen, concrete> | <— or the label/number> | <the one idea this shot delivers> | <cue> | <cut / match / whip> |

Include: the protagonist and its want, the palette with meanings (protagonist color, threat color, resolved color), the recurring sound meanings, and the cold-read result.

## Non-English timing

Words per minute isn't comparable across languages, so start from these figures and then time one native read-aloud of the hook to scale.

| Language | VO pace (wpm) | Syllables/s (corpus) | On-screen text max (chars/s) |
|---|---|---|---|
| English | SKILL.md → Numbers | 6.2 | 17–20 |
| German | 130–140 (long compounds: fewer words, same time) | 6.0 | 17 ⟦verify per current Netflix guide⟧ |
| Spanish | 170–190 ⟦estimate: faster syllables; ≈ same time per idea as English, ~15–20% more words⟧ | 7.8 | 17–20 |
| Hindi / Bangla | 130–150 ⟦industry estimate⟧ | — | 17 |
| Arabic | 130–140 ⟦industry estimate⟧ | — | 17–20 ⟦verify⟧ |

Sources: Pellegrino et al. 2011, "A Cross-Language Perspective on Speech Information Rate" (syllables/s); Netflix Timed Text Style Guides per language (chars/s). The chars/s figures are reading **ceilings** for subtitles, so mode C cards should sit well under them; keep the 0.4s/word rule for English; for other languages time each card as 0.5s + characters ÷ 12 (comfortably under the ceiling). Writing in the target language from the start beats translating an English budget, and translated scripts almost always need trimming. Subtract 10–15% for breaths and holds.

## Chat summary (what the user sees in chat)

```
Angle: <one line — and the default take it beats>
Hook: <spoken or text line> (+ what's on screen)
Score: <n>/100 — graded by <independent subagent | self-graded> — <one-line honest note>
Assumed: <defaults to check>
Open story slots: <n> — <one line each> → send me the real moments and I'll drop them in
Offer/proof gaps: <CONVERT only, one line>
Knowledge gaps: <one line> (draft wiki note in the package)
Next: <handoff skill> · Saved: stories/<file>.md
```
Skip lines that are empty. Keep it under ~12 lines — the package holds the rest.
