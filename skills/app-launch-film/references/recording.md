# Recording takes

The kit (`template/tools/rec/`): `Input.ps1` (Win32 input, cursor logger, `Wait-Overlay`, `Close-Overlay`, `Assert-Mine`, `Start-Rec` = ffmpeg ddagrab), `Terminal.ps1` (`Open-Term`/`Close-Term`), `find_button.py` (finds a UI button by colour in a frame), `Takes6.ps1` (one `-Take` per beat; probe takes save one frame, recorded takes save mp4 + cursor csv with `#mark` lines). Run from the project root in PowerShell: `.\tools\rec\Takes6.ps1 -Take <name>`.

## Safety

- Every input first runs `Assert-Mine`: the foreground window must be one of ours, or the script aborts.
- Confirm the app's overlay is open (`Wait-Overlay`) before any drag; a blind drag moves the user's own windows.
- Our windows cover the screen (app-mode Chrome on a throwaway profile, topmost) so nothing private is filmed. Frames of the user's tabs, sidebars or chats get deleted after processing, and masked in the clips.
- Never record the app's real history or gallery of the user's screenshots: build that scene from the film's own footage.

## Recording

- Screen is DPI-scaled: call `SetProcessDpiAwarenessContext(-4)` first; Chrome needs `--force-device-scale-factor=1`.
- Record with `draw_mouse=0` (monochrome cursors render as white boxes); `process.py` draws the cursor from the log.
- Log ms → video s: `OFF = −0.05` (measured on a key press, e.g. YouTube's pause freeze). The overlay mark lags the overlay's dim by ~0.15 s (detection poll).
- Check one frame of every take before moving on; re-take on any doubt.

## Gotchas met

- The app's capture hotkey works (Alt+S for Sky Shot); PrintScreen is owned by Snipping Tool.
- A drag on a YouTube player counts as a click (playback resumes) and pops a seek preview: press K right after; in the edit, freeze the frame before the preview.
- Move the mouse off the player (~1500, 960) and wait ~1.7 s so YouTube's control bar fades before a grab.
- YouTube autoplays a stranger's video at the end, shows ads and popups: reopen the URL before each take, pick a timestamp far from a mid-roll, use a one-click take for "Skip".
- Windows OCR misreads fractions (1/2 → 112), double dashes and "https://": grab lines without them.
- Notepad autocorrects misspellings and pops a suggestion box: a typo shot uses a doubled digit ("11 lb"); press Esc after typing.
- Windows Terminal resizes itself ~1 s after launch: re-apply SetWindowPos after 900 ms.
- The taskbar pops above topmost windows after an overlay closes: keep selections above y ≈ 1000.
- Chrome profiles cache same-name images: rename a page's image when it changes.
