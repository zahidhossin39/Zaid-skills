# The template scripts

Copy `template/tools/` into the new project's `tools/`. Every script finds the project from its own path, so paths stay relative. The numbers in names (6) are the worked example's version; keep or rename.

| File | Does | Change for a new film |
|---|---|---|
| `rec/Input.ps1`, `rec/Terminal.ps1`, `rec/find_button.py` | input, cursor log, overlay checks, terminals | the app's process name, hotkey and overlay check in `Input.ps1` |
| `rec/Takes6.ps1` | one `-Take` per beat | write the new beats; keep `Assert-Mine`, `Rec`, `Front`, `Grab` |
| `foot/process.py` | takes → clips (segments, cursor, masks) → `assets/footage/clips.json` | `OFF`, `CLIPS`, the mask rects |
| `edl6.py` | VO split at silences + gaps → timed wav + `story-v6/timeline.json` | `CUTS`, `END_HOLD` |
| `build6.py`, `build6c.py` | scenes (helpers + scene functions), write `story-v6/hosts.json` | scene functions; keep the helpers |
| `build_cap6.py` | captions + keycaps | `PHRASES`, `TOP`, `KEYS` |
| `root6.py` | `index.html` from hosts (slates fill gaps) | nothing |
| `sfx6.py` | every effect on a mark or event (run last: `root6` empties the sfx block) | the event list, `CARD`/`WHIP` seams |
| `master.py` | loudness master (~−15.5 LUFS, peak < −1 dBTP) | nothing |
| `thumbs6.py` | gallery tiles and callback image from takes | the frames |

Build order: `process.py` → `build6.py` → (other scene scripts) → `build_cap6.py` → `root6.py` → `sfx6.py` → `check` → render → `master.py`.
