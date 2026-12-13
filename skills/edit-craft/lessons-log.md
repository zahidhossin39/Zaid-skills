# Lessons log

Newest first. One entry per lesson source: date, project, where it came from, what changed in the skill.

## 2026-11-29 · skyshot-launch v5 → v5.1 (critic 6/10, Gemini 4 Hydrogen High 5.5/10)
- Both: five caption styles, empty pills typing in, red on reassurance lines, lines over terminal text. Now one system: solid pill, whole line arrives with its pill, one accent. Rule added.
- Both: removing room tone left 47-57% digital zero (3.4 s open, 4.3 s end card). Filled with sources that mean something: the on-screen video's own narration (cut by the pause click) and a tonal pad under the end card. Effects normalised by loudness, not peak (30 dB spread).
- Both: real footage leaks — the OS taskbar with personal icons, and the real unredacted page left readable under "Nothing private sent.". Camera framing plus a focus dim. Rule added to the OS-chrome rule.
- Both: a raster still upscaled by a dive zoom stair-steps; render stills at the deepest zoom's resolution.
- Gemini: a carrier shrinking onto empty wall reads as "vanishing"; fade the destination in behind it so it lands into something.

## 2026-11-29 · skyshot-launch v4.1 → v5 (the owner's own review)
- Owner: scene 1's HTML mock looked broken and unprofessional. v5 records the real app (tools/rec), burns in the cursor and speed-ramps (tools/foot/process.py). Rule added: real product, recorded.
- Owner: "a lot of background noise". Cause: the v4.1 room-tone bed I added on Gemini's advice against digital silence. The rule "never let the mix fall to digital silence" is now "fill gaps with sound design, never a synthetic drone"; effects are cleaned (high-pass, denoise, faded tails).
- Owner: examples must be relatable (quote, book, menu, a whole website hero to footer) and scrolling capture works in any app, not just a browser.
- My snapshot pass: titles sat on UI content; pill beds were a fixed 900 px and the text overflowed them (now they hug the line); the taskbar leaked into two takes (masked / framed out).

## 2026-11-29 · skyshot-launch v4 → v4.1 (critic 7/10, Gemini 4 Hydrogen High 6.2/10)
- Both: the History tile showed the unredacted shot (a build-order bug), and the sent copy gained an arrow and steps that were never drawn. Fixed, and rules added.
- Both: the carrier title bled into the next scene, and the label stack collided with belt items. Rules added.
- Both: the black-box wipe read as a glitch because it never filled the frame. It now fills 0.1 s early.
- Gemini: the sun hole's hard edge. It is now a feathered mask. Also: dead air before the dive and on the end card, the letters sound 15-20 dB hot, and loudness at -23.9 LUFS. Fixed with a riser, room tone to the end, the master script, and the letters -8 dB.
- Critic: the end card was too short (+1.5 s), the S1 payoff read for 0.9 s (+0.5 s), "One key" had no key ("Press C."), and the keycap panel sat under the terminal.
- motion-doctrine audit (the user's own skill) found three seam breaks that the critics didn't name: a dead frame at S2→S3, a ping-pong after by-hand, and a lost carrier at S4→S5. The doctrine's seam-gate.mjs can't see inside sub-composition hosts, so I verified frame by frame instead.

## 2026-11-29 · skyshot-launch v3 → v4 build (user feedback: "portray the feature properly")
- User: OCR on a screenshot full of keys was a bad example. Every feature now opens on its real pain: unselectable video text, a photo, a dialog, a reel, a five-shot pile, 214 unsearchable shots, an eyeballed colour. Rule added.
- The sound is ElevenLabs Sound Effects v3, about 4 calls a minute on the free plan. Levels varied by 35 dB, so the takes are normalised before the mix. Rule added.
- The transitions:
  - whips that the next scene enters mid-flight;
  - a redaction box that grows to swallow the frame;
  - a stitched image that shrinks into the History tile its window builds around;
  - a dive into the sun that comes out through a hole in the orange.
  Rule added for the dive.
- Titles in screen space were each placed against a contact sheet. One was moved off a belt item; one cursor was re-parked.

## 2026-11-29 · skyshot-launch v2 → v3 (critic 7/10, Gemini 6.0/10)
- Both: the raw window showed the secrets after Save (my v1 continuity fix). The shelf is now docked on the right edge, and the pin/save frame keeps the secrets out of view, so no move is needed after Save.
- Both: the box→star morph read as shards. Rebuilt as two stages (squeeze in place, glide straight and bloom), with the impact on the last bloom.
- Critic: hook titles and the tooltip were too short. The hook is +0.4 s and the tooltip hold is +0.6 s. The pin beat is +1.0 s, for the real Pinning tooltip, which replaced the "Pin it." title.
- Gemini: the riser peaked after the lock. I measured its envelope; it now ends on its climb's top at the lock, 6 dB lower. The error tone is +7 dB. A soft whoosh now plays while the arrow draws.
- The "Offline OCR" title sat next to the app's "Re-read with AI" button. It now reads "Copy the text. Secrets stay out." That is true: the OCR text leaves out the redacted values.
- Smaller fixes: Sam's message time now matches the log; the generic editor got icons; the scrims are lighter (0.45); the lockup is 60 px higher; the claim sits off the ridge.

## 2026-11-29 · skyshot-launch v1: product launch film, two reviews (Gemini 4 Hydrogen High via agy, edit-critic on Opus 5.5)

**Source:** both critics scored v1 5.5/10. Verified against full-res stills: live window kept the redactions after Save (P0), flyer boxes leaked letters in the claim shot (P0), black box invisible on a dark .env panel, white titles at 1.8-3.4:1, opening title collided with the camera push, label pushed out of its button by CSS specificity, chat CSS leaking into nested screenshot copies.
**Rejected:** "stray Save click" (real flow: Pinning is a toggle, Save finishes), "Re-read with AI contradicts Offline" (real UI; reworded the title to "Offline OCR"), "replace DO MORE." (the brand's own tagline).
**Skill changes:** six Gotchas in rules.md (live app never edited; flyers start on the real pieces; dark box needs light ground; backing fades with title; child-combinator scoping; shiftChildren re-timing).
**Model note:** agy no longer lists gemini-4-argon-*; the Gemini review ran on gemini-4-hydrogen-high.

## 2026-11-19 · crypto-exp1: reference study (two Rourke tutorials) and the user's two complaints

**Source:**
- The user: the last edit "didn't go to the actual website and screenshot it with the parts highlighted", and "cutting from one sentence to another wasn't smooth, it feels cut".
- Two reference videos (cDb-wPq0Iyk, M59zhPRXg1I), analysed by Gemini 4 Neon High via agy (`videos/refs/gemini-*.md`) and by me from cut detection and contact sheets (`videos/refs/sheets/`).

**What the references do, measured:**
- Average shot length is 6.9 s and 8.9 s. The intro runs 4-5 s per shot, and on-screen elements change every 2-4 s.
- On-camera stretches punch 10-25% at every sentence cut.
- Screen beats keep the face in a circle bubble, bottom-left.
- Pages are pushed into, with a box or marker on the exact item.
- A bed runs under talk stretches, with soft whooshes on panels and clicks on highlights.

**Why our joins felt cut:**
- Source time jumps on every join (0.1 → 6.8 → 13.9 → 42.4 → 115 s), and each join has the same 0.13-0.23 s room-tone gap.
- The speaker leaves < 0.1 s of quiet before 20 of 22 kept lines, so no real breath exists to borrow. 16 "inhale" candidates in the raw were all fricatives inside words.
- The fix had to be visual and musical. Each join is covered, in order of preference, by:
  1. a page with a bubble over it;
  2. a framing change on every exposed cut;
  3. a creep inside each shot;
  4. a ducked bed.

**New in the skill:** rules.md
- Do: "Hide every join the viewer could see", and "Show the page in a browser, and point at the exact thing".
- Face first: now with the bubble.
- Sound: the bed.
- Never: "Ads in the evidence", "Ring before the bubble lands".
- Gotchas: blocked sites, the overlay lint, the STYLE import order, page handover.

**Tools:** `crypto-exp1/tools/page.mjs` (DOM-measured highlight boxes, ad stripping, `--click`), `tools/hlcheck.py`, `browser.py`, and master.py's bed and SFX mixing.

## 2026-11-05 · crypto-lessons-2 v4 review: critic 7/10 (Opus high), Gemini flash 7.8 (blind this time)

**New technique: RESYNC (blinkfix).** A cut straight after a breath hold that opens on shut eyes used to be left alone, because a longer hold freezes him mid-word. Now the shot skips its first k shut frames (k ≤ 4), so the cut lands on open eyes. The picture then repeats one frame in every 12 until it is back in sync, about 1.5 s later. The picture leads the voice by at most 133 ms at the cut, inside lip-sync tolerance (picture-first is the forgiving direction).

**Verified true from Gemini this round:** the "f" of "yourself" was clipped. The keep ended at 18.615, inside the decay of "-self", and the faint fricative sat at 18.64-18.65. When a sentence ends on a fricative before a pause, extend the edge through the first ~20 ms high-ZCR burst after the voiced part.

**Fixed for v5:**
- The restart "I would, for me personally," is cut, with both edges inside his own silence.
- The 20-year SPIVA cell is highlighted exactly, and the other columns are veiled at 93%.
- The 2008 chart gets ~4 s fully drawn.
- The "home" tag phrase now matches its own line. The old "live in" matched 28 s earlier, after a cut removed "live in somewhere".
- "99.9%" is labelled MY ESTIMATE.
- The Guardian excerpt ends on its full sentence. The rest of the line is covered with a patch in the capture's own white, not paper colour.

**Pattern:** after every re-cut, re-check every `s.at()` phrase that sat inside or next to removed words. A short fallback ("Live in") silently matches an earlier occurrence.

## 2026-11-05 · crypto-lessons-2 v3 review: critic 7/10 (Opus high)

**Verified and fixed for v4:**
- **Show the thing he mocks.** "It's just a picture… like a white cue ball" played over a headline card for 17 s. The article's own lead image (Pak's "Merge", two merging white spheres) now replaces the headline on "just a picture". Find the artwork inside the source article: its og:image or the hero figure. Capture the page there rather than downloading the file.
- **Crop out the part of the evidence that argues with him.** The Decrypt subhead "sold more than 266,000 tokens" sat under his "this NFT". Crop the capture to the headline, and caption with the article's own words that support him ("a record for one artwork by a living artist").
- **Dim the columns he doesn't cite.** A paper-coloured veil (82%) over the 1-15-year SPIVA columns. Only the 20-year column he quotes (92%) reads.
- **A chart leaves when the sentence changes subject.** "THE 2008 CRASH" stayed up through "gold is a great hedge against inflation". It also caused a page → 0.2 s face flash → page sequence into the next chapter. Exit on the new clause and give the face 2-3 s before the next page.
- **Trim restatement in the long face-only stretches** (property tail: "all your problem… headache", "somewhere I can enjoy… live in it"). Edges are set by ZCR (see rules: join edges).
- **One type system.** The landlord list was the only sans-serif text in the film. Moved it to the house serif.
- **A tag beside the face moves with the punch-in.** At 1.12 his hair reached the top-left tag. Put late tags beside the shoulder.

**Open (not fixed yet):** cuts that land on closed eyes straight after a breath hold. blinkfix leaves them because a longer hold would freeze him while he speaks. The fix belongs in breathpic: when the next shot opens on a blink, pick a J-cut or a different held frame so the blink plays mid-shot, not on the cut. Also, `eyes.json` from a *render* misreads gaze on punched-in frames (critic: open read as shut and back). Judge blink cuts on the flat's eyes file plus stills.

## 2026-11-05 · crypto-lessons-2 v2 review: critic 7/10 (Opus high; Gemini argon-low out of quota)

Every finding was checked against stills, eyes.json or the transcript before it was fixed.

**Cut:**
- Cut the hook preamble ("Now, before I explain... this is the exact reason I'm making this video for you, my friends, because"). Keep the one-line promise ("I'd rather you learn from my mistakes...").
- Cut a point he makes twice in a row. "You cannot cash anything out..." came right before "the reason I couldn't sell...".
- Cut a three-"shitloads" tangent.
- Cut a filler "I get it", which also removed a cut onto a blink.

**Graphics:**
- **A window that collapses goes invisible.** A tag's `tout = min(..., next_word - x)` can end up shorter than its entrance animation. Gold's "instead" tag lived 0.31 s, and index funds' never rendered. The recurring device then looked inconsistent ("3 of 5"). Fix: `overlaps.py` now fails any tag or kick under 1.5 s. When a window is squeezed, move the neighbour, not the beat.
- **Don't print the punchline before he says it.** The thesis card was fully set 4.3 s early. Reveal the second line on its words.
- **Captions in his voice.** "HIS RULE", "HIS FIGURE" read as an outside annotator (an AI-edit tell). Write "MY RULE", "MY ESTIMATE".
- **Don't print a number that argues with him.** He says "at least 80% over five years". The scorecard says 77%. Show only the column that agrees (20-year, 92%) rather than captioning the disagreement.
- **Evidence that contradicts its caption.** "…for a picture." sat under a headline about 266,000 tokens. Drop the caption.
- **A draw-on line shows a stray dot before it draws.** `strokeDasharray = L` with `offset = L` leaves the next dash's round cap at the far end. Fix: dasharray `L, L+20`, and hide the path until its draw starts.
- **Panel content inherits the panel's labels.** When the 0.1% number replaced the Doge chart, the "DOGECOIN, US$ / BINANCE" header and source stayed. Fade the lab and src with the content they describe.
- **Literal homepage B-roll** (lamborghini.com over his safety reason) is a see-say. Cut it and stay on his face.
- **Serif lines over the footage need a dark bed** where they cross lit skin: a radial gradient under the text, fading with it.
- **The recurring device lands on its spoken cue** ("number three"), not on the topic word 2.5 s later.

## 2026-11-05 · crypto-lessons-2 v2 prep: five gate failures from re-timed pages

Moving pages off breath holds (`clear_in` / `clear_out`) shifted their times, and the lint/layout gate caught five collisions before render:
- **Two pages moving at once.** `clear_in` pulled the thesis page 0.8 s earlier, so it slid up while the liquidity page was still sliding out. Fix: when the next page starts before the current one ends, the current page doesn't exit. It stays under (`exit_up=False`, `tout` = next page's real `tin`) while the new page slides over it.
- **A tag said during a panel lands on the panel.** The "0.1%" tag (top right) sat on the Dogecoin panel's −87% callout. Fix: anything said while a panel is up goes on the panel. The chart fades out (0.3 s) and the number takes its place as the panel's own content.
- **Serif display numbers reach above their line box.** At `line-height:.92`, a 130-170 px Instrument Serif number's ascenders overlap a mono label placed 35-40 px above it. Fix: leave 70-95 px between the label's top and the number's top.
- **The layout probe reads the stage at t=1.0.** A page that starts in the first 0.5-1.0 s of a section is mid-slide there, and its rows read as off-frame. Fix: start a section-opening page by 0.45 s, so its 0.5 s slide is done by 1.0 s.

## 2026-11-05 · crypto-lessons-2 v1 (fresh re-cut, paper & ink redesign): critic 6.5/10 on the first render

The old project's 20 rounds peaked at 7. The fresh re-cut with the new design system scored 6.5 on its first render, and the critic called the paper design and the dated evidence its strengths.

**Verified faults and their fixes:**
- **Two scenes in one section shared an element id** (`#s5-led` for the chapter ledger and the recap). The recap's `fromTo(opacity 0)` hid the chapter's "instead" column, so the ledger "contradicted itself". Fix: unique ids per scene; grep for duplicate `id="` before rendering.
- **A 0.27 s mini-shot between two of the creator's own raw jumps** read as a glitch and caught a blink. Fix: cut it out at the jump frames ("It was crazy. | Have a look", raw 486.92 / 487.19). His jumps are safe edit points.
- **A cut onto a long close (≥ 12 frames)** can't be slipped by blinkfix. Fix: open a full page 0.5-0.8 s before that cut, so the cut happens under paper. Four of the eight blink cuts were fixed this way.
- **Chart callouts offset from their point** (`ex - 250, ey - 170`) landed on the line. Fix: put the callout in the chart's empty region (top-left of a rising series, above the last spike of a falling one) and keep only the dot on the point.
- **A homepage hero** ("The most trusted crypto trading app", Sign up) read as an ad, and its mock phone balances read as his. Fix: show a marketing page only when the claim is about the brand itself. Otherwise use a paper slip with his own words.
- **Faceless runs:** a full-frame list or a 15 s chart costs the face. Fix: a paper split panel (footage slides 430 px left, paper takes the right 54%) for lists, long charts and headline + number layouts. Keep full pages for a single landmark line or real document.

## 2026-11-04: crypto-lessons v19 Gemini review (Gemini 4 Argon with audio 5.5/10)

**A cut that fixes one complaint can delete another line's reason.** Dropping the retold hook ("imagine ... seeing 3.97 mil") was right, but the body still needed the cause it carried: "From a few quid, it turned to like 3.97 mil" had been cut long before, while the imagine line was doing its job. Without either, "worth about a quid ... oh my God, I can cash some out" made no sense. The line is restored, and the phone now opens at £1.00 and climbs to £3.97M on it.

**Rule:** after removing a line, read the story aloud from the cut transcript and ask what each remaining sentence depends on.

**Freezes vs blinks:** Gemini counted ten 0.13-0.5 s frozen faces (breath holds and blink holds), while the critic counts blink cuts. blinkfix now takes `--cap`. The crypto chain uses 4 frames, and breaths are shorter (0.23 s). This trades a few more frames of closing eyes for less visible freezes.

**False again:** a clipped "old" (he never says it).

## 2026-11-04: crypto-lessons v19 blind critic (edit-critic 6.5/10)

**Root cause of the "broken ending", found in round eight.** The raw holds a full outro after the closing line: a recap sentence, "let me know in the comments", a community link and a pointer to his next video ("somewhere over here", pointing up-left). The paper cut dropped all of it, and every critic since v9 flagged the ending as broken, dead or missing a CTA. v20 restores a trimmed version (about 28 s). The recap board builds under his own recap line, a card sits on the link, and the end-screen slot goes where he points. The rule is now at the top of rules.md.

**Other confirmed findings:**
- "You can, of course, cash anything out": his reversal cue "But I was an idiot." had been cut.
- The NFT frame's push-in ran past x=1920.
- The phone label wrapped.
- A board exit left a 0.57 s face before the next cut.
- An exit landed on eyes that shut on frame 4. open_exit now needs six open frames.

## 2026-11-04: crypto-lessons v18 blind critic (edit-critic 7/10)

**Confirmed and fixed in v19:**
- The intro retold the hook ("imagine ... 3.97 mil"). This was the third review in a row to flag it. The story now starts on "Coinbase gave me a gift crypto coin". The phone carries the £3.97M figure on screen, so no line is lost.
- A silent 11-frame face before the s3 board (a breath hold at the section start), then three cuts in 2.5 s. The board now opens on the section's first frame and stays past the blink cut after the next breath. It exits on open eyes, so three cuts and a blink play under it.
- Text before its word: "Guess one" showed 3.7 s early; the gold chips showed as dim placeholders that were readable 3-7 s early. Each element now enters on its own word.
- A count-up on a sourced stat flashed wrong values (70%+, 79%+). It now lands whole on the word.
- The chart's highlight band ran 40 px past its data points.
- The WHY NOT card was drawn over his raised hand.
- "Macro-cap" (his slip) became "Large-cap".

**Not changed:** the recap board after the closing line. That's the ending rule (line alone, then the board builds with a sound bed), and the critic's "end on his face" contradicts two earlier rounds.

**Blink cuts after breaths can't be slipped:** the voice starts on the cut (0 ms lead-in), so moving the in-point cuts a word. Cover them with a graphic, as at s3, or accept them.

**Rule:** a placeholder that shows readable text is a reveal. Show an empty outline or nothing.

## 2026-11-04: crypto-lessons v18 render checks (all PASS after two pipeline bugs)

**Lip sync drift found by comparing cut positions.** The render's picture cuts sat 2-3 frames after the flat's from the second section on. Each of three sections rendered one frame long (durations rounded up), and the concat added them. master.py now trims each section to its exact frame count, and render.py has a sync row.

**The checks had the wrong frame rate.** render.py read the 30 fps render as 29.97, so reported times drifted. Real footage cuts failed the near-a-known-cut test and dropped out of the blink check. That's why the v17 critic found blink cuts that the check never listed.

## 2026-11-04: crypto-lessons v17 checks and reviews (edit-critic 7/10; Gemini 4 Argon with audio 5.5/10)

**Render checks, two real FAIL rows:**
- A 9 s faceless run: the depreciation chart outstayed its line. It now leaves at the second "60%".
- A blink cut at 16.3: the outgoing shot shut its eyes over its last two frames. blinkfix has an out-blink pass now (hold the last open frame over up to 3 closing frames).

**Two fixes stacked into a freeze.** A breath hold (breathpic) followed by a blinkfix hold kept his face still for 0.63 s while "So please" played. blinkfix now leaves a blink after a breath alone, and render.py skips cuts at a breath's end.

**Gemini, audio confirmed (two of seven cutting claims):**
- "mil. | You" at the story trim. The transcriber dropped "You" entirely and stretched "mil." over it, so the transcript showed a clean edge.
- "money | Be-" again. I had set the end just before the transcript's "because" (500.10), but the profile shows "Be-" rising from silence at 499.94.

**Rule:** to drop a word, end the segment inside the silence BEFORE its onset as the 10 ms profile shows it (the first rise from the floor). The transcript's start time can be 150 ms late, and a word can be missing from it altogether.

**Gemini false claims:** a clipped "old" (he says "three to five years," then "preferably"; the card said "years old", so the card was wrong, not the cut), the "and" after "don't" (the end pad starting under the board), and "don't see" (he never says "see").

**Critic, confirmed:**
- Two cuts on blinks that no check saw. One was a raw jump under the detector's floor (5.4); the critic found it by running eyes.py on every cut it detected itself.
- The NFT price said twice ("listed", then "sold"). The first line went.
- "Hundreds of businesses" never names the product. Both reviewers flagged it, so the card now reads "An index fund", with his words underneath.
- The "Earning £2,000" label showed 3 s before he said it.
- A 0.36 s "again," sliver in the hook. It was dropped: "what I personally never buy, and more importantly…".

**Raw jump mid-line:** "assets that | don't require me" is the creator's own cut, inside a kept segment. It now plays as a punch-in (scale 1.1 on the jump), so the size change reads as a chosen cut.

## 2026-11-04: crypto-lessons v16 reviews (edit-critic 6.5/10; Gemini 4 Argon with audio 5.5/10, up from 4.5)

**The fix I made last round caused the critic's top finding.** There were five double exposures:
- three were build.py's breath morph-dissolves;
- two were blinkfix dissolves that had passed the face-region test while the body still doubled.

**Rules changed:**
- Dissolves between takes are banned outright.
- Breaths get the speaker's own frames from `breathpic.py`. Around the inserted breaths he talks straight through in the raw, so no silent frames exist there. The script holds the next shot's first frame, checking first that its eyes are open.

**Gemini, audio confirmed:**
- "predic | tion" and "NFT | s" were still split. I had moved the breath to the end of a syllable, not of the word.
- "money | Be-" carried the dropped word's first syllable.
- The closing "don't" lost its "t".

**Critic:**
- The hook still had a stumble.
- There were 40 s between the promise and item 1.
- Labels didn't match his words: "Top-10" vs his "macro cap", "~80%" vs "at least 80%".
- The chart left mid-line.

**Process:**
- The `--video` raw-jump test in edge_snap still used the median rule alone. It now uses the neighbour test too.
- Both critics now flag heavy-lid cuts (closure 0.45-0.55) as blinks, so the blinkfix floor moved to 0.45.

## 2026-11-04: crypto-lessons v15 reviews (edit-critic 7/10; Gemini 4 Argon with audio 4.5/10)

**Sources:** `review-v15/critic-review.md` and `gemini-review.md`. I checked every claim on stills or 10 ms level profiles before acting.

**Confirmed (both critics):**
- the Merge art cut to his bare face for 10 frames, then slid back in;
- phone and bars text overlapped mid-dissolve;
- the opening story ran too long;
- the SPIVA card said "fund managers" where he says hedge funds;
- the ending: the board built beside the closing line, then a near-silent hold.

**Confirmed (Gemini, with audio):**
- seven clipped word ends, all of which edge_snap had flagged INSIDE and I had waved off;
- three breath inserts sitting inside words;
- stray onsets "ex-" and "S-";
- a 9-frame double-exposed face from a blinkfix dissolve.

**Confirmed (critic):**
- a jump cut onto closed eyes at 3:47. It was a raw jump cut that the hand-kept list and the median test both missed.

**False:**
- Gemini's "double-rendered ghost text" on struck board rows (full-res stills are clean);
- the critic's "£2,000 mislabelled" (he equates earning with disposable income).

**Rules added or widened:**
- board verdict harsher than the speaker;
- double-exposed face;
- broken ending (fifth data point);
- literal-noun now excludes the recommended items' own logos;
- breath inserts only at word boundaries;
- two-test raw jump detection;
- never dismiss INSIDE flags.

**Tools:**
- blinkfix dissolves only when the face region lines up (mean grey change < 12), otherwise holds <= 6 frames;
- rawjumps.py-style scan of the whole raw.

## 2026-11-04: crypto-lessons v14 render checks (3 FAIL rows, 2 of them real)

**Source:** the render.py verify table on v14, each row checked on frames and audio.

**Real:**
- **Sliver at 39.0 s:** the raw had its own jump cut at 121.07 and the kept segment ran 2 frames past it. edge_snap.py now takes `--video RAW` and flags any raw jump within 0.4 s inside an edge. It found three more: each was 2-7 frames of another take, with a fragment of its audio.
- **Raw breath footage at 143.6 s and at the end:**
  - a section opened on a breath, so its "frame before" was the breath itself;
  - the closing breath had no next shot, so the s5 build crashed.

**False:**
- the stray "so" sat inside a room-tone insert at -45 dB;
- both "blink cuts" were natural blinks with fast head moves inside a split, not cuts.

render.py now skips room-tone windows for strays, and checks blinks only on known cuts or changes covering most of the frame.

**Learned:** I had silenced the s5 build (`> /dev/null`), so its crash went unseen. The composer had already written HTML that passed lint, so v14's s5 rendered half-built. Never silence a build step.

## 2026-11-04: crypto-lessons v13 reviews (edit-critic 6.5/10; Gemini 4 Argon with audio 5.5/10)

**Gemini earned its place this round.**
- Its "clipped word" list mostly looked false against the render transcript.
- An audio-level check then proved five edges real: "yourse-", "don'-", "coin th-", "Pak, a-", and "-pose" spelled "Both".
- Lesson: transcripts can't verify edges, so I wrote `edge_snap.py`.

**Pipeline bug:** a flat-time mute in `master.py` outlived two re-cuts and silenced "in" ("invested in NVIDIA"). Mutes now live in source time, and the leak itself was fixed at the edge.

**Freezes:** breath-insert freezes (0.37-0.5 s) and blink holds showed a still face while he talked or paused. Both now dissolve to the next frame.

**From the critic (verified):**
- the story retold the hook (£3.97M said 4×, on screen ~45 s), so "From a few quid… what the hell is going on?" was cut;
- the phone rewind read as a crash;
- the diversification caption was cut off at ">";
- board openers were 4.8-6.4 s for one row change;
- the Merge redraw was labelled as real;
- the gold reasons and the card had two left edges;
- the grid sat 29 px under the card;
- skin read magenta (G/R 0.62).

**Not acted on:** "templated look" (partly addressed in v12-v13; diminishing returns), the end-screen layout (no designed end screen in scope), and footage softness (it's the source).

## 2026-11-04: crypto-lessons v12 blind critic (edit-critic agent, 7/10)

**Source:** `review-v12/critic-review.md`, from the new `edit-critic` agent. It's a different, stricter critic than v11's 7.5, so the scores aren't comparable one to one.

**Verified:**
- the board labels drifted from the speech and the card ("S&P 500 index");
- the gold panel was empty for 3.4 s;
- the 66.0 jump cut lands on a 1.5 s eye-close, under a split slide;
- the "couldn't sell" point is explained twice;
- 15 s of bare face for the car-safety reason;
- the ending was cut off (2.6 s).

**Rejected, with evidence:** "the face snaps back while the panel is still sliding". The 10 fps strip shows panel and footage moving together; power3.inOut just crosses the middle in ~2 frames. Softened to power2.inOut 0.7 s anyway, and the real fault (a cut inside the slide) is fixed by handing off on the cut.

**Rejected:** "the hook's £0 contradicts 'on paper'". He says it disappeared, and the phone scene is earlier in the story.

**New rules:** label drift, empty panel, cut inside a move; the broken-ending row now has its fourth data point.

**Tooling:**
- `render.py`'s blink row first counted slides as cuts. It now needs an isolated jump plus closure ≥ 0.55.
- Full-scene exits and punch-ins now land on open eyes automatically (`build.py open_exit`, using `eyes-flat.json`).

## 2026-11-04: crypto-lessons v12 build + research round

**Sources:**
- research by Gemini: `crypto-lessons/research/gemini-motion-slop.md` and `gemini-talkinghead-craft.md`;
- research by Sonnet browser agents: `github-repos.md` and `youtube-workflows.md`;
- the v11 critic's open items.

**Added to the skill:**
- `motion-design.md`: guardrails for AI-written graphics (palette, four type tokens, easing by size, exits faster than entrances, stagger caps, at most two moving groups, no idle motion, hold formula, data honesty, safe area);
- `eyes.py`, a MediaPipe blink scan;
- `blinkfix.py`, which moves picture cuts to open eyes, picture only;
- a blink-cuts row in the render checks;
- a 10 fps named-failure scrub in verify.md.

**Learned building it:**
- **The blink threshold needs a floor.** Closure 0.45-0.55 at a cut was the speaker's heavy lids or a downward look, every time I checked on stills. Only ≥ 0.55 is a blink worth moving. Of 20 flags, 11 were real.
- **A "hold" must reuse a frame from the decode stream, not a seek.** `ffmpeg -ss (cut - 1 frame)` landed on the incoming frame and froze the very blink it was meant to hide; the 6-frame step check caught it.
- **A long eye close (~1.5 s at 65.9) can't be slipped.** The fix was structural: keep the face on screen across it. The liquidity bars moved into the split panel, which also removed the only faceless run over 8 s.
- **One panel, many states.** The phone, sell order and liquidity bars are one split, and so are the artwork and gold. This fixes the yo-yo and the evidence-leaves-early notes together.
- **The off-centre card was a template bug, not design:** a `%%` left in a snippet reused without `%` formatting, so the browser dropped `top:50%`. Now a Gotcha.
- **The paper cut drops whole sentences, not halves.** The critic's suggested cut ("...I do not want." straight into "For me...") would have left a dangling fragment. Cutting the whole "People that have loads of money... shitloads of money" sentence flows.

## 2026-11-04: retro items 2, 4 and 5

**Added:**
- the `edit-critic` agent (`~/.claude/agents/edit-critic.md`): the v11 critic brief, which worked, made generic. A neutral premise, the 7 dimensions, proof on a full-res still for layout and blink claims, no audio claims from stills;
- `check.py` in crypto-lessons: the gate as one command (anchors + lint + layout), which `render.py` now calls;
- a project README mapping the scripts.

**Learned:**
- **Keep a pre-commit gate to seconds.** Lint + layout took ~4 min per section while another session rendered, so the hook runs anchors only (~2 s), and lint + layout stay in the render gate.

## 2026-11-04: crypto-lessons v11 blind critic (7.5/10; the loop has gone 6 → 7 → 7.5)

**Source:** a fresh critic on v11 (`review-v11/critic-review.md`).

**Verified on frames:**
- the "To make money" card's internals are off-centre;
- the shot at 3:20.5 opens on closed eyes, and the one at 1:55.2 on heavy lids;
- the chart callout claims 60% where the line shows 45% at year 3, which is my own data.

**Rules added:** evidence leaves early, yo-yo graphic, many treatments for one beat, annotation vs data, card internals off-centre.

**Rules widened:**
- literal-noun cutaway now covers brand tiles;
- spoiled payoff now covers labels that reveal early.

**Ending, third try:**
- v10 held the recap 4 s and was called too short;
- v11 held it 8.5 s, silent, and was called dead air.

The lesson is the silent, static hold, not the length: build the recap under the closing line.

**Still open:**
- **Blink cuts:** eight of them, mostly jump cuts already in the source footage. Fixing them needs the flat cut redone (slip in-points 3-6 frames).
- **Tangent:** a 22 s bodyguard tangent, which is a paper-cut decision.

## 2026-11-04: retro tooling

**Added:**
- `layout_check.mjs`, which catches the v9 "over 20 years" clip (box ending at x=1931) that four critic rounds missed;
- `render.py` (gate, cached render, master, verify table);
- a pointer from youtube-edit to this skill.

**Learned:**
- **The layout check has to probe settled moments.** At clip edges the panels are mid-slide; probe at +1.0 s and at end -0.7 s.
- **Faceless detection:** a set-colour heuristic is unreliable in dark shots; skin-tone share > 4% matches the real full-screen scenes.
- **Stray-word triage needs a 50 ms-bin median**, because word boundaries are loose. A real leak sat ~4 dB under its neighbours, so the fail margin is 3 dB.
- **youtube-edit already had `verify-render.py --words`** for clipped words; it went unused because nothing pointed at it.

## 2026-11-04: crypto-lessons v10 blind critic (7/10, up from 6-6.5)

**Source:** a fresh Claude critic on v10 that confirmed its layout claims on full-res stills (`review-v10/critic-review.md`).

**Verified on frames:**
- the first frame lands on half-closed eyes with the hook number not yet drawn and the mic visible;
- The Merge's plaque (title + $91.8M) shows for only ~1 s.

**New Never rows:** cut on closed eyes, flashed payoff, retail clip-art, story told twice.

**Rule sharpened: Broken ending.** v10 overcorrected the v9 tiny end card with a 4 s hold. The rule is now a 6-8 s hold plus an outro or end-screen area.

**Process:** a critic that pulls its own full-res stills produced fewer false layout claims than the earlier sheet-only critics.

## 2026-10-29: crypto-lessons v9 → v10 ({{PROJECTS}}\Hyperframe\videos\crypto-lessons)

**Sources:**
- my own senior-editor pass on v9 (6/10);
- Gemini 4 Argon watching the 720p proxy with audio (4.5/10);
- Gemini research on AI-edit slop (31 sources, unverified; `review-final/research-ai-slop.md`);
- five earlier blind Claude critic rounds (6 → 7, then a plateau).

**What the v9 edit got wrong** (each now a rule in rules.md):
- **Faceless hook:** 12 s in the hook with no face.
- **Literal-noun cutaway:** a pool-table cue ball and clip-art gold bars.
- **Repeated hero move:** £3.97M shown 5 times in the first minute.
- **Text off frame:** "over 20 years" ran past the frame edge.
- **Leaked words:** a stray "both" from a dropped take.
- **Long static hold:** 5-10 s on several slides.
- **Empty-canvas entry:** scene edges snapped earlier than their titles.
- **Caption wallpaper:** 11 pull-quotes.
- **Orbiting chips:** pills around the head.
- **Desktop cursor on a phone.**
- **Badges on the head** during splits.
- **Broken ending:** a tiny recap on a black frame.

**Process lessons** (in verify.md):
- verify critic claims, because Gemini's clipped-word claims were false;
- keep the critic brief neutral;
- confirm sheet-based layout claims at full res (I wrongly claimed captions sat in 5 positions; they all share one baseline);
- re-transcribe the render, since the stray word was invisible in the source transcript.

**Pipeline gotchas** (in rules.md): snapping to cuts, freeze frames over breaths, the real fps, lint hard-kills and contrast, voice from the flat cut, mute + room tone, split continuity across sections, count-up width, and cached footage after a tail change.

**Still open after v10** (not yet fixed in that project): the board strikes items before the argument, no sound design yet, one template for every scene, the SPIVA wording vs the speaker, The Merge shown as a vector recreation, the gauge geometry, and the grade (magenta skin vs green wall).

## 2026-12-02 — skyshot-launch v6 (VO explainer, real screen takes): critic 6/10, Gemini 4 Hydrogen High 6.5/10
- **A privacy payoff must never show the private data again.** After the redaction the live (unredacted) page came back, "dimmed" at 78% and still readable; at 90% it was still faintly readable. Fix: the redacted capture itself covers the page (lifts off as a screenshot card), the page under it goes fully opaque.
- **Caption markup leaked:** `*"trattoria"*…` printed its asterisks because the accent parser only matched whole words. Parse with a regex and assert no `*` survives.
- **Full opacity fades on whips leave one near-black frame (luma 12/255)**; both reviewers called it a black flash. Fade halfway (exit 1→0.5, entry 0.75→1) and let the motion carry the cut. Measure frame luma at every cut ±3 frames.
- **Captions at the top stack on the app's own hint bar.** Frame the camera so the app's hint bar is fully out (or fully in), never half.
- **A hook line that contradicts the voice confuses** ("Yes, you can copy this" over "it's stuck inside a video"); ask the film's question instead ("Can you copy this?").
- **YouTube shows a seek preview when you drag on the player**: it reads as an accidental scrub. Freeze the frame before it and keep drawing the cursor drag on top.
- **Cut on the word that names the picture** ("a book title"), not a phrase early; hold every result (Copied, a hex value) ≥1 s.
- **A plant must be readable**: the OCR panel hid "Trattoria da Lucia"; hold the clean source image under "you'll want it later".
- **Clip-path reveals cut drop shadows into a visible box**: use negative insets.
- **Capture-bracket seams only where a capture happens**; elsewhere a whip.

## 2026-12-03 — skyshot-launch v7 (owner: v6.1 "boring", "very low quality", backdated YouTube clips)
- **Sharpness by construction:** Sky Shot UI rendered from the app's own CSS, pages captured 2x headless, YouTube video as 4K canvas frames, and the YouTube page shell rebuilt in HTML from real facts (a recording had Chrome's debugging bar and Claude's orange border baked in at 1080p). Rule in rules.md Do.
- **Music:** the Gemini track's natural breath + hit offset onto the hook → sting cut (Do). Bed ducked with a sidechain compressor, scripted in bed7.py.
- **Sound logged by the animation helpers** (Gotchas): no hand-timed list to drift.
- **immediateRender traps** (Gotchas): a flash, a star burst and an in-scene whip each painted their from-state from frame 0.
- **Embed over caption** for "millions of views" (Do).
- **Sources must be this year's, famous and funny** (owner): the research brief asks for Oct-Dec uploads, 1M+ views, a funny hook, and on-screen text verified in a real frame at an exact timestamp. Gemini verified frames with yt-dlp and ffmpeg. Any Windows OCR target avoids "://", double dashes and fractions.

## 2026-12-03 — skyshot-launch v7 → v7.1 (Gemini Hydrogen High 7/10, critic 6/10)
Both reviewers flagged the same polish slips. Each was checked on a still before fixing; Gemini's "1-frame black flash", "Lake Ween" and the out-of-order dates turned out false.
- **An overlay that "replaces" footage text must cover all of it.** Notepad covered 10 of 11 list lines, so "2 tbsp Garlic" read as a stranded box. A scrim only dims it. Size the window past the source's bounding box. (Gotchas)
- **A payoff must settle ≥1.2 s before the cut.** The stitched-page pull-back was anchored to the last VO word and held 0.3 s. Anchor it to an earlier word ("stitches") and speed up the action before it. (Do)
- **An in-scene list window opens already filled.** An empty History window held for 1.2 s under "8 shots" read as dead air and a contradiction.
- **A whip-in from x:+230 exposes the composition ground at the left edge.** Extend the backdrop past the travel (inset-left -320px). (Gotchas)
- **A clip-path text reveal can leave a 1-px sliver before it starts.** Keep the element at opacity 0 until the reveal frame. (Gotchas)
- **Spaces between inline-block word spans collapsed in the render** ("yourscreenshot"). Use margin-right: 0.26em, not literal spaces. Break titles deliberately with a `<br>`; never let one word orphan. (Gotchas)
- **A camera push on a text page must keep the column's left margin.** Cropped line starts read as broken; pick the zoom from the column width.
- **Captions go where the subject isn't**, per beat. Move them to the top over an OCR panel's Copy button, and to the bottom when the zoomed subject sits at the top.
- **A counter pill swaps its label with the number**, never after it.
- Open for v8 (the owner decides): Trick 1's sources are selectable web pages, which undercuts "can't". Both reviewers flagged it; use a photo of a real page or a quote image instead. Text grab also takes about 25 s across 4 beats, versus 6 s each for scroll and search.
