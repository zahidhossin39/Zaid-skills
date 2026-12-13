---
name: edit-craft
description: Editing judgment learned from real edits and their reviews — what makes an AI-made edit read as slop and what a senior editor does instead. Use when planning, storyboarding, reviewing or critiquing a video edit (talking head, explainer, YouTube long-form, shorts), before rendering one, when running a critic loop on a render, or when the user asks what went wrong in an edit. Also the place to record any new editing lesson.
---

# Edit craft

The rules here came from shipped edits that critics and the user picked apart. They sit on top of the pipeline skills (`youtube-edit`, `hyperframes`, `motion-doctrine`): those say *how* to build, this says *what earns a place* and *how to prove the render is clean*.

The **anchor** of a talking-head video is the speaker's face. Every graphic is spent against it: each second off the face must buy more than the face would have given.

## Steps

0. **Cut gate (before any graphic, again after every re-cut).** The flat cut is checked by audio and by eyes, never by transcript alone. In order:
   1. `scripts/edge_snap.py AUDIO cut-list.json --transcript RAW.json --video RAW.mp4`: read every flag against the words, fix the edges. `--video` flags a raw jump cut (the creator's own earlier edit) within 0.4 s inside an edge: it plays as a 2-7 frame sliver and usually drags in a fragment of another take.
   2. apply-cut (youtube-edit).
   3. Picture cuts plus joins → `scripts/eyes.py FLAT eyes.json --cuts CUTS`.
   4. `scripts/breathpic.py` (breaths get the speaker's own held frame), then picture cuts again, then `scripts/blinkfix.py` (L-cut or a hold of at most 6 frames; never a dissolve).
   5. Install the fixed flat; re-transcribe it; check anchors; rescan eyes for the build's open-eye exits.

   Keep mutes in source time. Done = edge_snap quiet, 0 real blinks at cuts, and every anchor found.
1. **Plan gate (before storyboarding).** Read [rules.md](rules.md) and [motion-design.md](motion-design.md) in full. List the 3-4 *landmarks* (full-screen moments) per 5 minutes; everything else rides beside the face (split, side card, corner) or not at all. Each graphic answers a question the viewer has *right then*; name the question or drop the graphic. Done = every planned graphic has its question written next to it.
2. **Pre-render gate.**
   - Run `node scripts/layout_check.mjs PATH/public` on every composition (HyperFrames). It flags OFF (text past the frame edge, an error), SAFE (text in the 5% margin) and EMPTY (a full scene with no text 0.25 s in), in ~3 s, with no render.
   - Then walk the storyboard against every rule in [rules.md](rules.md) "Never" and "Gotchas".

   Done = 0 OFF, every SAFE/EMPTY fixed or accepted with a reason, and each rule checked.
3. **Post-render verification.** Run every check in [verify.md](verify.md) on the actual render file, never on the source compositions. Done = slivers 0, stray words reviewed, faceless runs within limits, widest text state inside title-safe, loudness on target.
4. **Critic loop.** The `edit-critic` agent on the render (recipe in [verify.md](verify.md)), plus a Gemini pass that hears the audio; verify every claim against the file before acting on it. Done = every claim marked confirmed or rejected with the evidence.
5. **Update this skill.** Any new lesson, from a critic, the user, a bug, or research, goes in the same session:
   - the rule itself goes in [rules.md](rules.md) (Do, Never, or Gotchas), with a *why* and a *fix*;
   - a dated entry goes in [lessons-log.md](lessons-log.md) saying where the lesson came from;
   - a new check goes in [verify.md](verify.md) (or a script in `scripts/`).

   Keep one meaning per place: edit an existing rule rather than adding a near-duplicate. Done = the lesson is findable by its leading word.

## Reference

- [rules.md](rules.md): **Do**, **Never** (the slop list) and **Gotchas** (pipeline traps), each with why and fix.
- [motion-design.md](motion-design.md): guardrails for AI-written graphics (palette, type tokens, easing, stagger, holds, data, safe area).
- [verify.md](verify.md): render checks, scripts, and the critic recipe with its known failure modes.
- [lessons-log.md](lessons-log.md): dated history of what each edit taught.
- `scripts/slivers.py RENDER`: flashed frames (two hard cuts < 12 frames apart).
- `scripts/stray_words.py REF.json RENDER.json`: words in the render that the cut never meant to keep.
- `scripts/eyes.py VIDEO OUT.json --cuts CUTS.json`: per-frame eye closure (MediaPipe, model in `models/`), lists cuts that land on a blink with the frame where the eyes open.
- `scripts/blinkfix.py FLAT RAW CUT-MAP EYES.json OUT.mp4 --cuts CUTS.json`: moves those cuts to the open frame, picture only (L-cut from the raw, or a hold of at most 6 frames), and writes `blink-shifts.json`.
- `scripts/breathpic.py FLAT RAW CUT-MAP OUT.mp4 --rt SRC1,SRC2`: gives room-tone breath inserts the speaker's own picture (silent raw J/L-cut, else the next shot's first frame held), and writes `breath-joins.json` (joins that stopped being cuts).
- `scripts/edge_snap.py AUDIO CUT-LIST [--transcript RAW.json] [--video RAW.mp4] [--fix] [--skip I,J]`: cut edges checked by audio level, not the transcript (clipped word tails, the next word's onset), plus raw jump cuts just inside an edge.
- `scripts/layout_check.mjs PUBLIC_DIR`: pre-render text placement and empty entries, using the HyperFrames runtime in headless Chrome.
- One-command pipeline example: `{{PROJECTS}}\Hyperframe\videos\crypto-lessons\render.py`. It runs the gate, renders only changed sections (hash cache), masters, then runs every verify check and prints a pass/fail table. Copy it into new projects.
