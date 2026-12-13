# Knowledge map — vault-first, just-in-time retrieval

The user's second brain is an Obsidian **LLM wiki** at `{{SECOND_BRAIN}}` (if that path doesn't exist, look for a folder with `wiki/index.md` near the working directory, or ask once; with no vault, go web-only and say so). `raw/` holds immutable sources (YouTube transcripts, articles); `wiki/` holds distilled pages (`concepts/`, `youtube/`, `entities/`, `sources/`, `comparisons/`, `skills/`) plus `wiki/index.md`, a one-line-per-page catalog.

Read the vault with your file tools (Read, plus a content-search tool such as Grep / Glob — or `Select-String` in PowerShell) on the path — Obsidian does not need to be running. The `obsidian` CLI (`obsidian vault="Second Brain" search query="..."`) is an optional extra when the app is open.

**This skill never edits the vault.** Gaps are reported to the user, who ingests new sources through the vault's own workflow (`{{SECOND_BRAIN}}/CLAUDE.md` → Ingest).

## The retrieval ladder

Climb only as far as the need requires. Stop at the first rung that answers it.

0. Every vault path in these references is a snapshot — confirm it exists before relying on it; the vault changes weekly.
1. **Need map (below)** — the known pages for each knowledge need. Read the listed page; read only the section you need when a page is long.
2. **Index search** — the vault grows. Search `{{SECOND_BRAIN}}/wiki/index.md` for the need's keywords (e.g. `hook`, `retention`, `ad`, `animation`, `sales`, the topic's niche). Index lines are one-line summaries, so this is cheap. Read matching pages that aren't in the map.
3. **Un-ingested sources** — list `{{SECOND_BRAIN}}/raw/youtube/unprocessed/` filenames. A relevant unprocessed transcript can be read directly (skim headings first; transcripts are long) — tell the user it's worth ingesting.
4. **Skill references** — this skill's own `references/` files cover what the vault currently lacks (format craft, wordless visual grammar, ads, story structures, rubric).
5. **Web** — only for needs none of the above answer, and always for topic facts/news (Step 3). Record these as **gaps**.

Raw transcripts (`raw/youtube/processed/`) are the most expensive read. Open one only when you need a verbatim example of a technique, and read just the relevant chapter.

**Vault missing or unreachable** (different machine, moved path): look for it once (`**/wiki/index.md` under likely drives); otherwise proceed from the skill references alone and say so in the package.

## Need map

Paths are relative to `{{SECOND_BRAIN}}/wiki/`. Pick needs from the brief — a typical video needs 2–4 of these, not all.

| Knowledge need | When it applies | Read |
|---|---|---|
| Hook archetypes, visual-hook 10× rule, announcement anti-pattern, hook rotation | every video (Step 5 hook stack) | `concepts/video-hooks.md` (sales-focused examples: `youtube/5-video-hooks-that-turn-views-into-sales.md`) |
| Addictive retention loop: stakes, Big Question, head fake, re-hook hinge phrases | REACH, any narrative with a twist | `concepts/dopamine-prediction-loop.md` (source detail: `youtube/the-neuroscience-of-addictive-storytelling.md`) |
| Open loops, South Park therefore/but, reliving vs retelling, Meaning Bridge, AI-content limits | long-form, TRUST, any personal story | `concepts/attention-architecture.md` |
| Scene immersion — Place, Action, Speech, Thoughts | any anecdote or scene; story slots | `concepts/past-storytelling-framework.md` |
| Problem-Pursuit-Payoff (40/40/20), Storytelling Wheel (3 Whys), 6 social formats | creator journey, TRUST, personal brand, short-form formats | `concepts/problem-pursuit-payoff.md` |
| Viral vs conversion, Avatar Framing, Broad-to-Narrow, Double Aha, Emotional Transformation 5-step, proof hierarchy | CONVERT, TEACH | `concepts/conversion-storytelling.md` |
| Rhythm (jagged edge), conversational tone, Nolan ending-first, story lenses, show-while-you-tell | short-form, voice pass in Step 6 | `youtube/six-storytelling-techniques-for-short-form-content.md` |
| Platform economics (TikTok reach vs YouTube/newsletter conversion), 3 S's calibration, swipe file, comment mining, product ladder | platform choice, CTA choice, CONVERT | `concepts/content-business-operating-system.md` |
| Personal-brand positioning: contrarian beliefs, association, worldbuilding | creator-brand videos, series | `youtube/the-art-of-personal-branding.md` |
| Persuasion open→close, first-4-seconds authority, certainty (product/person/company), action & pain thresholds | VSLs, sales videos, high-ticket CONVERT | `concepts/straight-line-sales-system.md` |
| Handling objections (written for live calls — adapt: pre-empt the objection with proof) | VSLs, product-aware audiences | `concepts/objection-looping.md` |
| Vocal delivery / tonality notes for talking head | mode A delivery notes | `concepts/sales-tonality.md` |
| Automated scoring & critique loops, agent failure modes | series mode, batch scripting | `concepts/multi-agent-content-systems.md` |

The page descriptions above are claims last verified 2026-10-01. If a page doesn't deliver what its row promises, use this skill's own reference for that need and report the stale row as a gap.

### Goal → default reading set

Start here, then add from the need map as the brief demands.

| Goal | Read |
|---|---|
| REACH | video-hooks · dopamine-prediction-loop · six-storytelling-techniques |
| CONVERT | video-hooks · conversion-storytelling · (straight-line-sales-system for VSL/high-ticket) |
| TRUST | attention-architecture · past-storytelling-framework · problem-pursuit-payoff |
| TEACH | conversion-storytelling (Broad-to-Narrow + Double Aha sections) · dopamine-prediction-loop |
| FEEL | past-storytelling-framework · attention-architecture |

### Creator context

Search once per session: search `wiki/index.md` and `wiki/` filenames for `creator profile`, `story bank`, `brand voice`, `about me`, `my offer`, `audience`. If a page exists, read it — real stories, voice, offers, and audience beat every default. If none exists, note it under gaps (a creator profile is the single highest-value page the vault could add for this skill). Also read `stories/creator-profile.md` (the skill's own file beside the packages, not the vault) if it exists. When the user fills a story slot or gives real numbers, offers, or audience facts, append them there with the date — so the next video starts with them instead of empty slots.

## Known gaps (as of 2026-10-01 — verify against `wiki/index.md` before reporting; the vault grows)

Check `wiki/index.md` for what exists now; report as a gap any need from the list above with no page (likely: wordless storytelling, ad structures and policy, long-form packaging, classic structures, brand-film craft, a creator profile).

When you discover a new gap, name a concrete source to ingest (a book, a creator video, a platform guide).
