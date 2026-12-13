# Motion design guardrails

These are for the graphics an AI writes (HTML/GSAP, Remotion, After Effects scripts) to ride over a speaker. Read them before writing any composition. They are the tells that make a graphic look machine-made, phrased as instructions.

**Sources:**
- research of 2026-11-04 (`crypto-lessons/research/gemini-motion-slop.md`, `gemini-talkinghead-craft.md`, `github-repos.md`), from designer forums, School of Motion, video-use, autocut and video-editor-skills;
- my own critic loops.

The numbers are starting points, not laws: tune them on the render. Rules marked (unverified) came from one source and haven't yet been tested in a shipped edit.

## A design system before the first scene

- **One palette with meaning.** One background tone, one foreground tone and one accent, plus at most one semantic pair (good/bad). Write it down before the HTML. **Why:** a rainbow of accents reads like an AI default.
- **Four type tokens only:** Display, Headline, Body and Meta, fixed per video. At 1080p, body ≥ 24 px and meta ≥ 18 px. Uppercase labels get +0.08-0.15em tracking; big display numbers get -0.02 to -0.04em. Numbers use `font-variant-numeric: tabular-nums`, so count-ups don't jitter.
- **Two typefaces at most:** a heavy display face for the headline and number, and a plain text face.
- **One treatment per recurring beat:** the same position, colour, type and ease every time ("Buy instead" ×5, the lesson numbers). Number them as progress ("2 of 5"). **Why:** a viewer learns a pattern and then reads it in half a second; three treatments read as assembled.

## Surfaces and icons

- **Opaque surfaces over footage**, with a crisp edge. No glassmorphism blur over the presenter, and no glow on everything.
- **No full-frame linear gradient on dark backgrounds:** it bands in H.264 and is the default AI look. Use a tinted solid or a localized radial glow.
- **The same corner glow on every scene is a template tell.** Vary the light per scene, or drop it.
- **No emoji as icons.** Monochrome single-stroke SVG, matched to the type's stroke weight. No redrawn brand logos, either: use the real mark or the word.
- **Break the bento grid.** A row of identical icon-label cards is the AI default. Give the primary claim ~60% of the visual weight; a pair of compared cards may stay symmetric but must be centred on their own axes.
- **Anchor to thirds or the split panel**, never a centred card floating in the dead space over the speaker.

## Motion

- **Seek-safe.** Use `fromTo` (or `set` + `to`) in clip timelines, never bare `from`.
- **Sibling elements don't share one ease and one duration.** Scale the duration with the size: ~0.2 s for a badge, ~0.4 s for a card, ~0.8 s for a camera or panel move.
- **Entrances decelerate** (`expo.out` / `power4.out`); **exits accelerate** (`power3.in`) and run 25-30% faster than the entrance. Never a passive opacity-only fade as the only exit, and never linear easing.
- **Stagger 2-4 frames (60-120 ms)** between siblings, 500 ms total at most. Never fade everything up 30 px with the same stagger.
- **At most two groups move at once.** The order is hero metric, then supporting copy, then metadata.
- **No idle motion:** no bobbing, breathing or floating loops. A graphic holds still while it's being read; a slow push on evidence (the artwork, a chart) is the one exception.
- **Count-ups only for change or accumulation**, 0.4-0.6 s with `expo.out`. Keep static facts static.
- **Spatial logic:** a thing exits the way the next thing enters (see `motion-doctrine`). Nothing appears from nowhere.

## Timing against speech

- **Arrive 3-6 frames before the stressed word**, so the graphic is readable as the word lands. (A graphic that arrives late reads as a reaction.)
- **Hold = 1.5 s + 0.35 s per word on screen**, and ≥ 2.5 s for any card. Keep evidence up for the whole verbal description plus 12-24 frames.
- **Leave once the point lands:** about 1 s after the last beat (see rules.md, long static hold). The hold formula is the minimum; the beat decides the exit.
- **Simple card 3-7 s, complex diagram 8-14 s, accent 0.5-2 s** (video-use).

## Data

- **Every chart or stat card carries a quiet source line** (who, what, year).
- **Bar axes start at zero.** Geometry matches the number (lie factor 1.0). The annotation quotes the line at the point it marks.
- **One primary number per screen;** mute everything else. Round to 3 significant figures ("$91.8M", "£3.97M").
- **No decorative spline curves:** plot real points or use bars.

## Safe area

- **Title-safe:** 96 px left/right and 54 px top/bottom at 1080p.
- **Keep the bottom ~120 px clear of anything critical.** The YouTube scrub bar covers it on hover.
- **Count on the widest state** (after count-ups, every label in).

## Cutting (picture), for the motion designer to respect

- **Every cut lands on open eyes:** ≥ 3 open frames after the cut, including returns from a full-screen graphic to the face. Check with `scripts/eyes.py`; fix with `scripts/blinkfix.py` (footage) or by moving the scene exit (graphics).
- **Punch-ins change the framing only on a jump cut**, never mid-shot. Scenes open at 100%.
- **Alternate framing (100% / 112-118%) to make jump cuts read as a second camera**, but hold each framing ≥ 6 s: cuts in between stay naked at the current framing. Punching in and out on 1-2 s cuts is whiplash. Scale on the eye line (transform-origin at the eyes, ~27% down for a chest-up shot), or the face jumps up 25-40 px. (crypto-lessons-2 research r1: Maxwell Ridgeway, Premiere Gal, Yousef Creative, frame-checked by Gemini; build.py `PUNCH`/`PUNCH_HOLD`.)
- **Chapter changes get a transition; ordinary jump cuts don't.** A page sliding over the face, a whip, or a zoom-through marks a new section. On every ordinary cut it reads as a template.

## A concrete system that reads professional: paper & ink (crypto-lessons-2)

Source: research r2 (Johnny Harris, Vox, Patrick Boyle, Ben Felix, How Money Works; palettes sampled from frames) and the user's verdict that navy panels with neon red/cyan/amber, radial glows and grid washes "totally look like AI slop" (2026-11-05). Implementation: `crypto-lessons-2/design.py`.
- **Ground:** warm paper `#EFE9DD` with a faint static grain, ink `#17140F`, secondary ink `#5E574B`, hairline rules `#CDC3B1`. Over footage, text is paper-white with a short soft shadow, never a glow.
- **One accent:** highlighter yellow `#FFD54A`, `mix-blend-mode: multiply`, swiped on the word. Red `#C9361F` and green `#1F7448` only mean lose/keep.
- **Type:** an editorial serif for headlines and big numbers (Instrument Serif), a grotesk for body (Inter Tight), a mono for labels, axes and sources (JetBrains Mono, caps, +0.08em).
- **Surfaces:** full-frame graphics are a sheet of paper that slides up over the speaker and leaves upward (one vector both ways). Real screenshots sit on the paper with a directional shadow and a 0.8-1.2° tilt. Tags over the footage are small paper slips, right third, title-safe.
- **Charts:** drawn from real data (exchange or Yahoo series), ink line, hairline grid, mono axis labels, one annotated point per beat (serif number + mono caption), source line bottom-left.

## De-templating (consistent without looking machine-made)

Source: `crypto-lessons/research/gemini-detemplate.md` (Vox, Johnny Harris and finance-channel editors; mostly unverified). The v12 critic's main craft note was "every title the same two-tone headline, the same dark split ~12 times, cards all alike".

- **Scene families.** Give every graphic one family (data, document, quote, story, artifact, map), and don't repeat the same container within ~80 s. Count your splits: more than about 3-4 dark-panel splits in 5 minutes reads as one template.
- **No formula headline.** Don't colour "the last word of every title". Some scenes need no headline at all: a big number or a quote stands alone.
- **Scale contrast:** a huge metric next to small tracked metadata beats five mid-size lines.
- **Real material over drawings:** a real headline, filing, app screenshot or source chart (credited) beats a redrawn one. Download only with permission and keep the credit on screen.
- **Hand-made touches, used sparingly:** cards rotated by uneven small angles (-1.8° to +1.5°), directional shadows instead of zero-offset glows, a highlighter swipe (`mix-blend-mode: multiply`) on a document line.
- **Depth with the speaker:** at most once per video, a signature move: a big number *behind* his head (segmentation matte), or a picture-in-picture shrink when data needs the whole frame.
- **Conflicts with the face-first rules:** a "60% graphics" quota or a corner PIP of the speaker trades away the face. Keep the faceless limits in rules.md; use these moves only inside them.
