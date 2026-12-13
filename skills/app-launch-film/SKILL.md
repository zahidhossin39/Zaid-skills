---
name: app-launch-film
description: Launch film for the user's own app, built from real screen recordings of the real app with a natural voiceover as the clock, rendered in HyperFrames. Use when asked for a launch video, promo, feature explainer or demo film of an app the user built (desktop or web), or to re-cut one made this way.
---

# App launch film

A 60–90 s explainer: everyday problem → the app solves it, shown in **takes** (real recordings of the real app on the user's PC), cut to a voiceover whose word timings are the film's clock. Worked example: `{{PROJECTS}}\Hyperframe\videos\skyshot-launch` (Sky Shot v6.1: `story-v6/`, `tools/`, `REVIEW.md`). The pipeline scripts are in `template/tools/`; [references/template.md](references/template.md) says what each does and what to change.

Load first: `hyperframes` (render contract), `motion-doctrine` (seams). The story step uses `addictive-storytelling`; research goes to `Spawn-Gemini`.

## Steps

1. **Story and script.** Run `addictive-storytelling` for a voiceover script (~190 words for 75 s). Shape: triple hook in 0–3 s; everyday examples first, technical ones (code, design) in the middle; a **plant** early that a later feature pays off; the last line calls back the hook. Every line names an action the app really does (check its README or source). Done when a fresh grader scores the script ≥ 70 and every line maps to one take you can record.
2. **Voiceover.** ElevenLabs speech (eleven_v4, a warm conversational voice, no "AI read"), then transcribe and split at silences into the timed VO (`edl*.py` → `timeline.json`, every word in film time). Done when `timeline.json` holds every word and you have listened for clipped words.
3. **Sources.** Pages and props are your own (made-up orders, chats, sites, never a real organisation). Real YouTube = Creative Commons (CC BY) videos found through Gemini; write the credits into `DESCRIPTION.md` now. Done when every take's source exists and every third-party clip has its credit line.
4. **Takes.** Ask the user for a **hands-off window** (AskUserQuestion in Claude Code, ask_question in Antigravity) before any scripted input, then record with the takes script, one take per beat. Rules and gotchas: [references/recording.md](references/recording.md). Done when every planned take has `footage/raw/<take>.mp4` + `.cursor.csv`, a frame you looked at proves its action happened, every frame that caught private content is deleted, and every window you opened is closed.
5. **Clips.** In `foot/process.py`, place each take's segments on the VO words (cut and speed-ramp; cursor drawn from the log; **privacy masks** over the user's tab names, sidebars, other channels' videos). Done when a contact sheet of every clip shows each mask holding, each click on its word, and no private text.
6. **Scenes.** Build scenes with the `shot()` rig, the seam vocabulary, captions and keycaps ([references/scenes.md](references/scenes.md)). Done when `check --json` has 0 errors and you have read snapshots of every scene's key moments and every seam (±0.05 s).
7. **Sound.** `sfx*.py` puts every effect on a recorder mark or timeline event (no room tone, no noise bed). Done when each sound sits on its visible action in a listen-through of the preview.
8. **Render and review.** Render `-q delivery --video-frame-format png`, run `master.py`, copy the mastered file over `{{PROJECTS}}\Hyperframe\videos\final video\<project>.mp4` (one file per video, always the latest), then make a share copy under 30 MB (`crf 23`) and send it with SendUserFile. Run two blind reviews in separate folders after a commit: the `edit-critic` agent (model opus, effort high) and Gemini via agy (check `agy models`, use the strongest Gemini listed, prompt like `review-v6-gemini/prompt.md` in the worked example). Done when every finding of both reviews is fixed and re-checked in frames, or written into `REVIEW.md` as known with its reason, and the lessons are logged in `edit-craft`.

Commit at each done step; ask before any `git push`.
