---
name: addictive-storytelling
description: Write the story and script for any video — YouTube long-form, Shorts/Reels/TikTok, ads, VSLs, explainers, brand films, faceless voiceover, text-on-screen, or wordless motion-graphics/animation. Researches the topic, pulls only the relevant frameworks from the user's Obsidian second brain, fills gaps from the web, then engineers angle, hooks, re-hooks, structure, and CTA for the goal (viral reach, sales/conversion, trust, teaching, brand feeling). Use whenever the user wants a video script, hook, story, ad concept, storyboard, or a video idea turned into a script; asks how to tell a story about a topic; wants an existing script punched up; wants a competitor video's story reverse-engineered; or wants to know why a posted video underperformed — even if they never say "story".
---

# Addictive Storytelling

Turn a topic into a video story people can't stop watching — and that does the job the video exists for.

Work like a **director**, not a typist: a chain of decisions — goal → material → angle → story → rendering — where every line of the script is forced by those decisions. Spend the effort upstream: a great story badly rendered is fixable; a mediocre story perfectly rendered is still mediocre. The story (Story Spec) is written before the delivery mode shapes it, and it's tested by readers who didn't write it.

## How this skill loads

This file holds only what every run needs. The rest is **just-in-time**:
- **Step cards** — `references/steps/<n>-*.md`, one per pipeline step. Open a card when you reach its step and work it until its *Done when* holds; then open the next. Don't read ahead — the later steps pull attention off the current one.
- **Router** (below) — which playbook a video's format, mode, or goal adds.
- **Knowledge index** — `references/knowledge-index.md` maps every concept (a structure, a hook move, a policy rule, a worked example) to its file and section. When you need something not in front of you, look it up there and read only that section.
- **Vault** — the user's Obsidian second brain, via `references/knowledge-map.md`; then the web.

## Core rules (hold these through every step)

1. **Goal first.** The goal re-weights everything (Goal levers below). Every default you choose is flagged.
2. **Truth.** Never invent statistics, quotes, studies, events, testimonials, or the creator's experiences; numbers stay exactly as sourced. Details: `research-protocol.md` → Truth rules.
3. **Self-sufficient story.** Whatever the user gives — a one-line topic or a full brief — the story stands at full strength on what you have plus what research finds. Build the engine, hook, turn, and payoff from sourced material, the viewer-as-character, or second-person scenes — never from facts only the user could supply. User-only material (product details, proof, personal stories) is an optional **upgrade slot**, marked where it would slot in, never load-bearing — when it's missing, pick the lens that doesn't need it (the market's problem, a documented case, the viewer's own situation).
4. **Beat the default take.** The angle must say something the typical video on the topic doesn't — or the kill check tells the user so.
5. **Every beat earns its place:** it opens, advances, or closes a loop (FEEL pieces and bumpers: moves the emotion curve). Beats join by "therefore" or "but", never "and then".
6. **Best of 3 before writing:** three mini-specs, ranked by a fresh reader; build from the winner (skipped in quick mode and for bumpers).
7. **The author never grades its own work.** Scores come from fresh subagents that actually ran. No subagent tool → a labelled self-check capped at 80 (`quality-rubric.md` Part 3); tests not run at all → `UNGRADED DRAFT`.
8. **The vault is read-only and read narrowly:** 2–4 pages per video, applied not quoted.

## Pipeline

| Step | Card | Output |
|---|---|---|
| 1. Brief | `steps/1-brief.md` | 10-field Story Brief, defaults flagged |
| 2. Knowledge | `steps/2-knowledge.md` | vault notes + format playbook, gaps listed |
| 3. Deep dive | `steps/3-deep-dive.md` | Material Bank (fiction: World Bank) |
| 4. Angle | `steps/4-angle.md` | lens + four anchors |
| 5. Story Spec | `steps/5-story-spec.md` | best-of-3 winner → engine + timed beat map |
| 6. Render | `steps/6-render.md` | script in the mode template + hook variants |
| 7. Stress-test | `steps/7-stress-test.md` | scorecard from an independent grader |
| 8. Deliver | `steps/8-deliver.md` | story package file + chat summary |

**Entry modes:** the user brings a script (punch-up), a transcript to cut (conversation mining), raw clips (paper edit), a competitor video (teardown), a posted video's numbers (post-mortem), a series or repurpose, a re-render in another mode, or says "quick" → read `references/entry-modes.md` first for which steps change.

## Router — what each video adds

| If the video is… | Also read (when its step comes) |
|---|---|
| short-form (≤90s) | `formats/short-form.md` |
| long-form or mid-form | `formats/long-form.md` |
| an ad, a VSL, or CONVERT as the primary goal | `formats/ads-and-conversion.md` |
| FEEL / brand film | `formats/ads-and-conversion.md` → FEEL |
| mode C (text-on-screen) or D (wordless) | `formats/visual-first.md` + the format's playbook |
| any health, finance, or income claim | `formats/ads-and-conversion.md` → Platform policy |
| charts or numbers on screen, any mode | `formats/visual-first.md` → Visual honesty |
| any CTA to an offer (primary or secondary goal) | `formats/ads-and-conversion.md` → CTA craft |
| AI-generated visuals | `research-protocol.md` → Truth rules |
| fiction, skit, dramatization | `steps/1-brief.md` → Fiction; `architectures.md` → Scene craft · Dialogue and skits |
| from existing footage | `architectures.md` → Footage-first |
| non-English | `output-templates.md` → Non-English timing |

First run of the session: skim the `worked-example.md` example closest to this video's format and mode (the index lists them) before Step 5 — it shows what a finished pass, and a failed one, look like.

## Numbers (single source of truth — other files point here and never restate values)

| Quantity | Value |
|---|---|
| Hook window | 0–3s (the stop/scroll decision happens inside it) |
| Short-form length | 15–90s (REACH sweet spot 20–40s) |
| Mid-form (1.5–5 min) | long-form playbook with short-form pacing: 30–45s segments, short-form spoken rate and re-hook cadence, long-form intro compressed to ~15s; route by the long-form column |
| Spoken rate, long-form | 130–150 wpm (dense TEACH: 120–140) → 12 min ≈ 1,560–1,800 words (dense TEACH: ~1,450–1,700) |
| Spoken rate, short-form & ads | 150–180 wpm (2.5–3 words/s) → 30s ≈ 75–90 words · 45s ≈ 112–135 · 60s ≈ 150–180 |
| VSL | 150–170 wpm, typically 10–25 min → ~1,500–4,250 words; budget per VSL section, not per minute |
| Under 10s (bumpers) | one image, one idea, brand visible — no engine, anchors, or loops; scored on the rubric's bumper subset |
| On-screen text (mode C) | ~0.4s per word + 0.5s hold per card, min ~1s → 30s ≈ 40–55 words total (leave room for held images at the turn and end) |
| On-screen text (mode D) | labels only: ≤3 words per shot, on at most every other shot, ~15 words per 45s plus the end card — more than that is mode C; legal lines and the end card don't count |
| Re-hook cadence | short-form every 5–8s · long-form every segment transition and at least every 60–90s · ads every 3–5s in the hook and proof beats (one mechanism/demo beat may run up to ~8s unbroken) |
| Visual change | short-form every 2–4s · mode D every 1.5–3s (deliberate sub-1.5s accent cuts are fine) · long-form a pattern interrupt every 30–60s |
| Run budget | short-form/ads: best-of-3 (1 call) + 2–3 passes × (describer + reader + 2 graders) ≈ 9–13 subagent calls · long-form ≈ 13–17 · quick mode: none. Extra passes past this budget (max 5): only those rubric Part 3b says are earned — Part 3b wins over this budget |
| Reward cadence | short-form a payoff (a fact, laugh, image, or reveal the viewer keeps) every 6–10s · long-form every 60–90s — loops open curiosity; rewards keep the trust that the curiosity will pay |

Long-form clocks nest: a visual reset every 30–60s, a reward every 60–90s, a re-hook at every segment transition. Rates are English defaults; for other languages use the table in `references/output-templates.md` § Non-English timing, then time one read-aloud of the hook and scale. Count words with a tool (a one-line script or `wc`), never by eye, the way a voice actor reads: a written number counts as its spoken words ("13,90 €" = 3), a hyphenated compound is one word, a code-switched token is one word, `[n]` markers and `⟦confirm⟧` tags don't count; mode C counts card text only. Treat all benchmarks as practitioner rules of thumb; the user's own analytics beat them.

## Goal levers — the goal re-weights everything downstream

| Lever | REACH | CONVERT | TRUST | TEACH | FEEL |
|---|---|---|---|---|---|
| Audience width | broadest | ideal buyer only | existing/niche community | whoever has the problem | brand's audience |
| Hook (by awareness) | curiosity, spectacle, story | pain-exact, mechanism, proof | BTS, personal, contrarian belief | problem-first, mystery | striking image, human moment |
| Vocabulary | layman | niche jargon as a *filter* | insider | every term defined inline | sensory, minimal |
| Proof | spectacle, surprise | third-party results > own results > demonstrated skill | process transparency | worked examples | truth of the moment |
| Pacing | compressed, dense | problem-matched, room for proof | conversational | clarity pyramid | music-led, lets images breathe |
| CTA | soft: share/follow, or the loop itself | ads/VSL: right after the strongest proof · organic: soft mention right after the second "aha", main CTA at the end | woven, low-pressure | end: save, apply, next video | brand/tagline, late |
| Judged by | 3-s hold, completion, shares | qualified clicks, leads, sales | comments, DMs, saves | completion, saves | recall, sentiment |

**Two goals:** the primary goal sets structure, hook, and pacing; the secondary gets one beat (usually the CTA or the Meaning Bridge). A REACH video with a CONVERT secondary uses a free resource as the CTA, not a pitch — a pitch mid-video tanks the reach it depends on.

