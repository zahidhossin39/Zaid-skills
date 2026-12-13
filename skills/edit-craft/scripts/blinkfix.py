"""blinkfix.py FLAT RAW CUT-MAP EYES.json OUT.mp4 --cuts footage-cuts.json [--rt 193.62,497.82] [--max 8] [--min 0.55] [--cap 6]
Move every jump cut that lands on a blink to the first open-eye frame, picture only (the audio and so every word time
stay put). For the k blink frames after the cut, the outgoing shot carries on:
  - our own join, raw continuous past the outgoing segment's end: the next k RAW frames (a k-frame L-cut);
  - otherwise (a cut already in the raw, or the raw jumps): the outgoing shot's last frame held, at most 6 frames
    (0.2 s). Never a dissolve between takes: it double-exposes the face or the body (v15, v16).
Run breathpic.py first: room-tone breaths then carry the speaker's own held frame, and a cut after one is a plain hold.
Writes OUT.mp4 (flat audio copied) and blink-shifts.json next to CUT-MAP: [[old_cut, new_cut], ...] so scene edges
snap to the moved picture cuts. Run eyes.py on OUT.mp4 afterwards: 0 cuts should land on a blink."""
import json, subprocess, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from eyes import report

flat, raw, cmap_p, eyes_p, outp = sys.argv[1:6]
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
cuts = json.load(open(arg("--cuts"))); cuts = cuts["cuts"] if isinstance(cuts, dict) else cuts
RT = [float(x) for x in arg("--rt", "").split(",") if x]
MAXK = int(arg("--max", 8))
MINC = float(arg("--min", 0.55))
RS_MAX = int(arg("--resync", 5))    # frames a post-breath cut may skip (picture ahead of the voice by at most this)
RS_EVERY = 12                       # one repeated frame per 12 while the picture falls back into sync
CAP = int(arg("--cap", 6))       # longest hold: 6 frames (0.2 s) reads as a freeze to some reviewers (v19: Gemini counted ten); 4 is gentler   # 0.45-0.55 is mostly heavy lids or a downward look, not a blink: leave those
cm = json.load(open(cmap_p)); segs = cm["segments"]
E = json.load(open(eyes_p)); fps, clo = E["fps"], E["closure"]
W, H = 1920, 1080
FB = W * H * 3

def grab(src, t, n):
    """n frames from src starting at time t (accurate seek), as an array"""
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.4f" % t, "-i", src, "-frames:v", str(n), "-vf", "scale=%d:%d" % (W, H),
                        "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)

plan = {}     # flat frame index -> replacement frame (array) ; built lazily below
shifts, log = [], []
for f in report(fps, clo, cuts):
    k = f["open_at_frame"]
    if f["closure"] < MINC:
        log.append("LEAVE  %8.3f  closure %.2f (heavy lids, not a blink)" % (f["cut"], f["closure"])); continue
    if not k or k > MAXK:
        log.append("SKIP   %8.3f  open at +%s frames (limit %d)" % (f["cut"], k, MAXK)); continue
    F = int(round(f["cut"] * fps))
    seg = next((s for s in segs if abs(s["flat_end"] - f["cut"]) < 0.02), None)
    if seg and any(abs(seg["src_start"] - r) < 0.02 for r in RT):
        # the breath before this cut is already a held frame and his voice starts on the cut: holding on would freeze
        # his face while he talks (v17: 0.63 s still under "So please"). A blink at a pause is the lesser evil.
        # RESYNC instead: skip the first kk shut frames so the shot opens on open eyes, then win the kk frames back
        # by showing one frame twice every RS_EVERY frames. The picture leads the voice by kk/30 s at the cut
        # (<=133 ms, inside lip-sync tolerance for picture-first) and is back in sync ~1.5 s later. (v4 critic: five
        # eyes-shut cuts, all straight after a breath hold.)
        kk = min(k, RS_MAX)
        nxt_cut = min([int(round(c * fps)) for c in cuts if c > f["cut"] + 0.01] or [10 ** 9])
        # one repeated frame per 12, or per 9 / 7 when the next cut is close (a 0.8-1.5 s catch-up instead of 2 s)
        N = next((kk * e for e in (RS_EVERY, 9, 7) if F + kk * e + kk < nxt_cut), kk * RS_EVERY)
        if F + N + kk < nxt_cut and not any(F + j in plan for j in range(N)):
            for j in range(N):
                plan[F + j] = ("g", F + kk + j - int(round(kk * j / N)))
            log.append("RESYNC %8.3f  closure %.2f  skip %d shut frames, back in sync over %d" % (f["cut"], f["closure"], kk, N)); continue
        log.append("LEAVE  %8.3f  closure %.2f (after a breath hold: a longer hold would freeze him mid-word)" % (f["cut"], f["closure"])); continue
    how = "hold"
    # holds reuse a frame from the decode stream itself (by index): a seek to "cut - 1 frame" can land on the
    # incoming frame and freeze the very blink it was meant to hide
    # a breath's picture is already the speaker's own held frame (breathpic.py runs first): a cut after it holds that
    # frame like any other, never the frame before the breath (a jump back in time)
    if seg and not any(abs(seg["src_start"] - r) < 0.02 for r in RT):
        fr = grab(raw, seg["src_end"] + 0.2 / fps, k)   # mid-frame, so the seek can't round to the wrong frame
        last = grab(flat, f["cut"] - 1.5 / fps, 1)[0].astype(np.int16)
        # raw continuous? each step's mean change stays small (a jump cut in the raw is a big one)
        steps = [np.abs(last - fr[0].astype(np.int16)).mean()] + [np.abs(fr[i].astype(np.int16) - fr[i - 1]).mean() for i in range(1, len(fr))]
        if len(fr) == k and max(steps) < 12:
            rep = list(fr); how = "L-cut"
        else:
            rep = [F - 1] * k
    else:
        rep = [F - 1] * k
    # never a dissolve between takes: even when the faces line up, the body double-exposes (v16: two crosses on his
    # chest at 2:27.8 and 4:44.4, after the face-region test had passed them). Hold at most 6 frames (0.2 s) and cut.
    if how == "hold" and k > CAP:
        k = CAP; rep = rep[:k]; how = "hold (capped at %d)" % CAP
    for i in range(k):
        plan[F + i] = rep[i]
    shifts.append([f["cut"], round(f["cut"] + k / fps, 3)])
    log.append("FIX    %8.3f  +%d frames  %s" % (f["cut"], k, how))

# the other side of a cut: a shot that LEAVES on closing eyes (v17: an 11-frame "again," ended on two shut frames).
# Hold its last open frame over up to 3 closing frames; the picture still cuts on the same frame.
val = lambda i: 1.0 if i < 0 or i >= len(clo) or clo[i] is None else clo[i]
for c in cuts:
    F = int(round(c * fps)); j = 0
    while j < 3 and val(F - 1 - j) >= MINC:
        j += 1
    if j and val(F - 1 - j) < 0.35 and not any(F - 1 - i in plan for i in range(j + 1)):
        for i in range(j):
            plan[F - 1 - i] = F - 1 - j
        log.append("FIX    %8.3f  -%d frames  out-blink: last open frame held into the cut" % (c, j))

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", flat, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", "%g" % fps, "-i", "-",
                        "-i", flat, "-map", "0:v", "-map", "1:a", "-c:a", "copy", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                        "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-colorspace", "bt709", "-color_range", "tv", "-movflags", "+faststart", outp], stdin=subprocess.PIPE)
need = {v for v in plan.values() if isinstance(v, int)} | {v[1] for v in plan.values() if isinstance(v, tuple) and v[0] != "g"}
keep = {}
i = 0
while True:
    b = dec.stdout.read(FB)
    if len(b) < FB: break
    if i in need: keep[i] = b
    if i in plan:
        v = plan[i]
        if isinstance(v, tuple) and v[0] == "g":     # a frame from later in the flat (RESYNC): fetched on demand
            enc.stdin.write(np.ascontiguousarray(grab(flat, (v[1] + 0.2) / fps, 1)[0]).tobytes())
        elif isinstance(v, tuple):
            a = np.frombuffer(keep[v[1]], np.uint8).reshape(H, W, 3).astype(np.float32)
            enc.stdin.write(((1 - v[3]) * a + v[3] * v[2].astype(np.float32)).round().astype(np.uint8).tobytes())
        else:
            enc.stdin.write(keep[v] if isinstance(v, int) else v.tobytes())
    else:
        enc.stdin.write(b)
    i += 1
enc.stdin.close(); enc.wait()
json.dump(shifts, open(os.path.join(os.path.dirname(cmap_p), "blink-shifts.json"), "w"))
print("\n".join(log)); print("%d cuts moved, %d frames written" % (len(shifts), i))
