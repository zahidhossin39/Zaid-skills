# Scenes

## The rig

`build6.py` holds the helpers every scene uses: `word(line, word)` (film time of a VO word), `cam_js` (camera keys in film time, clamped so footage covers the frame), `shot()` (one take inside a multi-shot scene: data-start, media offset, camera, entry and exit seams), `entry_js`/`exit_js`, `comp()`. A clip's time 0 sits on its shot's start; a clip that ends early holds a still of its last (or a clean) frame.

## Seams (the current is LEFT)

- **card**: the app's capture brackets snap on, the frame shrinks into a screenshot card and whips left. Only where a capture happens.
- **whip**: cut-the-curve, ±230 px, mirrored power4.
- **rack**: the one visible focus-pull cut (the hard stop into the second hook).
- Fades only go half way (exit 1 → 0.5, entry 0.75 → 1). A full fade leaves one near-black frame at every cut; measure frame luma at each cut ±3 frames.

## Picture

- Cut on the word that names the picture ("a book title"); place each take's action on its word.
- Hold every result (Copied, a hex value, a found item) ≥ 1 s.
- A plant must be readable on screen when planted (show the clean source, not a panel over it).
- Frame the app's own hint bar fully out or fully in; the caption owns the top during capture shots.
- Frame third-party YouTube tight on the content (less pillarbox), the player's progress bar in, the page's recommended videos out (masked too).
- A privacy beat never shows the private data again after the redaction: cover the page with the redacted capture itself and make what's left opaque, and let the capture be the carrier into where it is pasted.
- Count what the voice counts ("all four": tick each find 1–4).
- End card: the app's real logo and tagline, lockup centred on the frame, clip-path reveals with negative insets (a 0 inset cuts the drop shadow into a box), a slow push to the last frame, a callback to the hook.

## Captions

`build_cap6.py`: one dark pill, Nunito 800, accent `#ffc56b`, the phrase arrives whole (26 px rise). `|` splits phrases, `*word*` = accent (regex; assert no `*` survives), `~` = timed but hidden (hide where on-screen text already says it, e.g. the hook line). `TOP` ranges move captions to the top while the app's toolbar owns the bottom; keep a sentence in one position. Keycaps (`KEYS`) on the real key presses, positioned clear of the action.
