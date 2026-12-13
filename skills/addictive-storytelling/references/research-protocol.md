# Research protocol — building the Material Bank

Goal: find raw material the viewer can't predict — the real character, the fresh incident, the misconception, the specific number, the image — and prove every fact.

## Depth tiers

| Tier | Use for | Searches | Material Bank target |
|---|---|---|---|
| **Quick** | quick mode, punch-ups, evergreen simple topics | ~5–8 | 8+ items |
| **Standard** | most videos, ads, any news-driven short | ~10–15 | 15+ items |
| **Deep** | long-form, documentary, VSL | ~20–40 (searching yourself: bank items after each round of 5–10) | 30+ items |

Pick the **higher** of the format's tier and the topic's: a 30-second short about last week's news is Standard, not Quick — fresh facts must be confirmed.

Targets per type: ≥1 misconception, ≥1 character, ≥3 visuals, every fact sourced. These are targets, not quotas to fill: if honest searching finds no real item of a type, record `searched — none found` and move on. A forced character is worse than none; the engine can run on stakes and a clock without a named person.

## Who does the searching

- **Direct search** (web search / fetch) for quick and standard tiers — it's faster than briefing an agent.
- **Fresh news (past ~30 days):** run your own direct searches alongside any delegated research — delegated agents often return stale or generic results for live news, and finding the story is the whole job here.
- **Precedence:** the environment's tool rules beat this file. If delegation is unavailable or disallowed, search directly and note it in the package; delegated output gets the same source-opening check as anything else.
- **Delegate** for deep tiers or when several independent questions can run in parallel, following the environment's research rule (e.g. the user's global instructions route research to a `Spawn-Gemini` / research agent). Send the research brief below; ask for the Material Bank format back.
- **`last30days`** skill (if installed; otherwise search recent posts directly), when the topic is live (news, trends, launches, controversy): what people are actually saying right now — the best source of audience language and fresh angles.

Agent research output is a claim, not proof: a delegated item marked `verified` with no URL you can open is `unverified` until you open one. open the sources behind anything that becomes a hook, a number on screen, or a head fake. When a source page won't load, say which facts rest on search snippets only and mark them `single-source`.

## Research passes

1. **Map the topic.** What is it, why does it matter now, who are the players, what's the timeline? (Orientation only; don't stop here.)
2. **Saturation scan.** Search the platform(s) for the top existing videos/posts on the topic. You can see titles, view counts, dates, descriptions, comment sections, and sometimes transcripts — not the videos themselves. For ads, the evidence is other ads, not vendor web pages: Meta Ad Library, TikTok Creative Center (Top Ads), LinkedIn Ad Library, Google Ads Transparency Center — filter by country and category. Record 3–5 real competitor titles (with URLs), and pull 2–3 transcripts of the top performers (a transcript tool, the platform's own transcript, or a detailed beat summary from the page when no transcript is reachable — say which). The grader compares the draft against these, so the "better than typical" verdict rests on real videos. From that evidence, name the **default take** and state its evidence level ("inferred from 12 titles + 2 transcripts"). A title is a promise, not the delivery: don't claim to know a competitor's hook from its title alone. Mine the comments for questions the videos didn't answer — that gap is often the angle. Proven title/hook *structures* in the niche go in the Material Bank as swipe-file items.
3. **Hunt the surprising.** Primary sources, data, court filings, earnings calls, studies, interviews, long-form journalism. The anomaly, the counter-intuitive number, the forgotten origin, the person nobody talks about.
4. **Freshness pass** (live topics): developments from the last 30–90 days, with dates. A stale "recent" fact is a credibility bomb. If the news broke recently but the events are older, say both dates.
5. **Audience pass** (CONVERT/TRUST especially): Reddit, comment sections, reviews, forums, Facebook groups — **in the audience's language and country** (Bangla students talk in Bangla/Banglish groups, not English Reddit). Collect their words for pain and desire, verbatim. If forums won't load, use search snippets, review sites, Q&A sites, and YouTube comments visible in search — and state the evidence level.
6. **Visual pass.** What can be *shown*: footage, screenshots, photos, maps, charts, documents, objects, demos, places. For modes C/D this pass decides which lens can work at all.
7. **Policy pass** (paid ads, health, finance, income): the platform's rules for this claim category — see `formats/ads-and-conversion.md` → Platform policy.

## The research brief (for delegated research)

```
Research for a <format> video. Topic: <topic>. Goal: <goal>. Audience: <who + awareness, country, language>.
Candidate angles to test: <lenses, if known>.
Find: surprising facts & specific numbers; real characters (people/companies) with stakes;
incidents & recent news (dated); misconceptions vs the truth; what top existing videos say
(titles/transcripts — state evidence level); audience language (verbatim, in their language);
things that can be shown visually.
Return a Material Bank table: # | Type | Item | Story use | Source | Date | Status.
For video/podcast sources, paste the exact transcript excerpt with its timestamp; a URL alone can't be checked. No transcript tool and no published transcript? Keep the item `unverified` with "transcript not fetched" — never reconstruct the words.
Fiction: replace the Find list with a World Bank request — the setting's rules, sensory details, genre expectations to meet and the one to break, structural reference works.
Search in rounds of 5–10, then return one compiled table; don't pad to hit a count.
Never invent numbers or quotes; mark anything unconfirmed as unverified; say "none found" rather than stretch.
Source = the full page URL (not a domain) plus the sentence that supports the item. Reviews, Reddit, and forums are audience-language sources, never `verified` facts.
```

## Material Bank format

| # | Type | Item | Story use | Source | Date | Status |
|---|---|---|---|---|---|---|
| 1 | misconception | "Most people think X; actually Y" | head fake at ~40% | URL | 2026-08 | verified |

Types: fact · number · character · incident · news · misconception · conflict/stakes · audience-language · visual · quote · swipe (proven structure).
Quotes and claims from video or audio carry the verbatim transcript excerpt and timestamp in the Item cell — the grader can read text, not watch a 40-minute video.
Status: `verified` (primary source or two independent sources) · `single-source` · `unverified` (keep out of hooks and on-screen numbers) · `user-supplied` (use as given; confirm before publishing).

## Truth rules

- Platforms require labelling realistic AI-generated or altered content (YouTube, TikTok, Meta disclosure toggles) — note it in production notes when AI visuals are used. Trending sounds in the app's library are often not cleared for paid ads or business accounts; ads use licensed or commercial-library music.

- AI-generated visuals never depict real, identifiable people or real events as if filmed; label reconstructions as illustrations.

- Numbers exactly as the source states them — never rounded to look clean or "made odd" to look credible; both are fabrication. When sources disagree, use the defensible range or the conservative figure and say so.
- A quote is a quote only if sourced verbatim; otherwise paraphrase and attribute.
- Contested claims are presented as contested. The head fake must survive a fact-check in the comments.
- Health, finance, legal: no promised outcomes; separate evidence from opinion; flag claims that need a professional's review.
- The creator's experiences, testimonials, and results come only from the user or the vault — otherwise a story slot.
- **Criticizing people or companies:** go after tactics and claims, not character. Name a person or company as bad actor only with documented facts (court records, regulator actions, credible reporting), attribute them, and give their side where it exists. "Scam" is an accusation — prefer "the pitch leaves out…" unless a regulator or court said it.

## Done when

The Material Bank meets the tier target (or records "none found"), every item has a status, and you can name: the default take (with evidence level), the best misconception (head fake), the best character or stakes (engine), and the three strongest visuals.
