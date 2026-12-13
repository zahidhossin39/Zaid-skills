# Verify

Run on the **render file**: what shipped, not what was intended.

In a youtube-edit project, also run its `verify-render.py` (black runs, BT.709 tags, bitrate, A/V offset, and clipped words with `--words`).

## Render checks

1. **Slivers:** `python scripts/slivers.py RENDER.mp4`. Target 0. Each hit is a flashed frame between two hard cuts.
2. **Edges by audio:** `python scripts/edge_snap.py AUDIO.wav cut-list.json` (dry run) on the cut list before every flat render. Never trust a transcript to prove a word is whole: Parakeet returned "yourself." for an audible "yourse-". Each flag shows the edge, its level and the nearest dip. Read the words there, because a "tail" past an end can be the next word you meant to drop. Then fix by hand or with `--fix --skip I,J`. Add `--transcript RAW.json` to also flag edges inside a word whose cut-off part has sound. That catches a cut sitting in the dip *between syllables* ("in|stead"), which the level test reads as silence. **Don't wave INSIDE flags away as "the transcriber stretching a final word"**: in v14 I dismissed seven, and Gemini then heard every one clipped ("wealth-", "cryp-", "quick-…-ly", "NF-…-Ts", "car-", "ridicu-", "predic-"). Read a 10 ms level profile past the cut: 100-200 ms of speech, then a dip, then the next word means the word was cut. Move the end to that dip. Two traps go the other way. edge_snap's own `END` fix moves an end to the *next* dip, which can pull in the first syllable of the word you dropped ("again | ex-plain", "yourself | So"). And a stressed final syllable ("your-SELF") is louder than the start, so it isn't the next word. **To drop a word, end inside the silence before its onset as the profile shows it** (the first rise off the floor), never at the transcript's start time: v17's "money | Be-" ended 75 ms before the transcript's "because", yet the profile showed "Be-" rising 160 ms earlier. The transcriber can also drop a word altogether and stretch its neighbour over it ("mil." covered a spoken "You").

   Neither test is decisive for a fast talker with no pauses between sentences (most edges have under 50 ms of quiet). So use them to rank suspects, then confirm with a model that listens (Gemini with audio): in v13 it heard "yourse-", "inst-", "don'-", "coin th-", "Pak, a-" and "-pose", and all six were real.
3. **Stray words:**
   1. Extract 16 kHz mono, then re-transcribe the render (Windows: `youtube-edit/scripts/transcribe.py AUDIO.wav -d OUT`).
   2. Run `python scripts/stray_words.py FLAT.json OUT/transcript.json`.
   3. Confirm each hit by level (RMS per 50 ms), then mute or keep:
     - a leaked fragment sits 5-15 dB under the speech around it;
     - a transcriber rewording sits at speech level;
     - a hit over room tone (≈ -55 dB) is a hallucination, typically a "So" or "But" in front of the next word. After a mute the transcriber often invents one.
4. **Faceless runs:** sample 1 fps and list runs with no footage on screen. The hook allows ≤ 2 s and the body ≤ ~6 s per run. A cheap test is the background's signature colour share per frame; confirm with a contact sheet.
5. **Title-safe and widest state:** grab full-res stills at each scene's *last* beat (after count-ups and with all labels in) and check edges ≥ ~90 px.
6. **Seams:** 0.2 s strips (`fps=5,tile`) across each full-scene entry and exit. Look for empty canvas, a pop, or a frame of the wrong shot.
7. **Loudness:** `ebur128=peak=true`. Target -14 LUFS integrated and true peak ≤ -1 dB, and the floor never at digital zero.
8. **10 fps scrub of every graphic window** (`fps=10,scale=480:-1,tile=10x3` from 0.3 s before entry to 0.3 s after exit). Look for these named failures:
   - an animation that plays twice;
   - a one-frame flash;
   - text that lands too late to read before it leaves;
   - a graphic over the face or a gesturing hand;
   - lips drifting after a picture patch (blinkfix holds).

   This catches what 1 fps stills miss (source: Duncan Rogoff's Claude-edit workflow, `crypto-lessons/research/youtube-workflows.md`).
9. **Blink cuts:** `python scripts/eyes.py RENDER.mp4 eyes.json --cuts CUTS.json`, where CUTS is every hard picture change in the render (footage cuts and graphic exits back to the face). Target 0 cuts with the first 3 frames averaging closure > 0.45. Closure is MediaPipe's eyeBlink blendshape (0 open, 1 shut). Looking down also reads high, so confirm a flag on a still. Frame-difference "cuts" in a render include fast natural head moves inside a split's half-frame face (v14 flagged two natural blinks this way). Keep a change only when it sits within 2 frames of a known footage cut or changes a fifth of the frame at once (a graphic leaving: ~0.25-0.36 of the frame at 96x54; a footage jump cut is ~0.1).
10. **Contact sheets:** `fps=1/2,scale=384:216,drawtext=timestamp,tile=5x4` for the whole-video read. Before stating a layout claim from a sheet (position, clipping), confirm it on a full-res still. Sheets mislead.

## Critic loop

- **Use the `edit-critic` agent** (`~/.claude/agents/edit-critic.md`): one fixed brief, so every version is judged the same way. Pass it the render, `REVIEW_DIR` and a neutral description; it makes its own frames and sheets if they're missing.
- **Blind:** a fresh agent with no knowledge of the edit's intent. Give it the render (or a 720p proxy), 1 fps frames, sheets and a transcript, plus a dimension list:
  - story and pacing;
  - cutting;
  - motion graphics;
  - layout and type;
  - colour;
  - slop tells;
  - on-screen accuracy.

  Ask for timestamped findings ranked by viewer harm, each with a fix.
- **Neutral brief:** describe the video in the speaker's own words. A wrong premise in the prompt (e.g. "5 *crypto* investments" when the speaker says "five investments") becomes a fake finding.
- **Second model:** a model that watches video with audio (Gemini via `agy`, e.g. `gemini-4-argon-medium`) hears what frame-based critics can't.
- **Verify every claim** before acting. Known failure modes:
  - Gemini "heard" six clipped words that a word-level transcript showed whole and off any cut. It also invented leftover fragments and stumbles.
  - Frame critics misjudge positions from small sheets.
  - Confirm audio claims with a re-transcription plus RMS per 0.1 s, and visual claims with full-res stills.
  - Gemini on v13: of 12 "clipped word" claims, 0 were real (the render transcript has every word whole). But its "stray fragment" (a "-pose" tail the transcriber spelled "Both") and its "frozen face while he talks" claims were real. Trust its leak and freeze calls, distrust its clipping calls, and check all of them.
  - The stray-word check can't see a leak that is already in the flat cut: the reference transcript contains it too. Read the flat transcript at every cut edge for fragments (a word that doesn't fit the sentence).
- **Scores drift between critic runs** (v12 7, v13 6.5, after real fixes): a fresh critic finds new things each round. Track the count of verified, objective defects per version, not the score.
- **Stop rule:** when scores plateau and new notes turn subjective, stop iterating on taste and finish the objective bugs.

- **Gemini's clipped-word claims, crypto-lessons-2 v1:** 0 of 8 held up. Profiles showed "I think", "I get it", "car" and "remember" intact, each with a clean dip at the edge. Its picture claim ("frozen face on every page exit") was half right: the footage played under the pages, but 2 of the 4 exits it named revealed a breath hold. Measure frame-to-frame motion in the render against the flat before acting.

**Gemini flash-high on crypto-lessons-2 v2 (2026-11-05): 1 of 5 checkable claims held.**
- **False:** a "mid-word splice through 'Just'". 175.03 is a picture cut inside one continuous raw take, the speaker's own jump cut, and the audio has no join there. Check `cut-map.json` segments before you believe an audio-splice claim.
- **False:** "0 ms breathless joins at every sentence". These were read off transcript word adjacency. The examples sat inside continuous takes, and real joins carry room-tone pauses.
- **False:** "the punch-in crops his mouth". Stills at 30.5 and 128.6 s show the whole mouth and chin.
- **False:** "frozen body parts under page slides". The top-strip frame difference stays at 0.2-2.3 up to each slide. A held frame reads 0.0-0.1.
- **True:** the capture's body text says "mutual funds" while he says "hedge funds". Fix: crop to the table.

**Gemini flash on v3 (2026-11-05): not blind.** It ran in the same review folder after the critic had written `critic-review.md`, and its timestamps copied the critic's to the millisecond. The two audio claims it added were false: an "and / and I'm" stutter (the raw has one "And", after his own jump) and an "I I'm" stumble (the raw says "at least. I'm thinking"). **Rule:** start Gemini first, or give it a folder without the critic's file. A second reviewer that reads the first one adds no signal.
