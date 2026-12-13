"""edge_snap.py AUDIO.wav CUT-LIST.json [--transcript RAW.json] [--video RAW.mp4] [--fix] [--win 0.2]
Every kept segment's edges, checked by the AUDIO (10 ms RMS), not the transcript: a transcriber's language model
"hears" a clipped word whole ("yourse-" came back as "yourself."), so a word-level transcript can't prove an edge is clean.

An end is clipped when speech energy sits between the cut and the next quiet dip within --win seconds (the word tail
runs past the cut; the cut itself may sit in a dip between syllables). A start is clipped when speech energy sits
between the previous quiet dip and the cut (the attack or the first consonant is cut off). Words matter more than levels: read each flag against the transcript before --fix (a "tail" past an end can be the
next word you meant to drop, e.g. "coin | the"). --skip I,J leaves those segments alone. With --fix, each flagged edge moves to that dip (+5 ms) unless the move would overlap the
neighbouring kept segment. Prints one line per edge it flags."""
import json, sys, wave
import numpy as np

wav, clp = sys.argv[1], sys.argv[2]
FIX = "--fix" in sys.argv
WIN = float(sys.argv[sys.argv.index("--win") + 1]) if "--win" in sys.argv else 0.2
f = wave.open(wav); sr = f.getframerate(); n = f.getnchannels()
a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32)
if n > 1: a = a.reshape(-1, n).mean(1)
hop = sr // 100
rms = np.sqrt((a[: len(a) // hop * hop].reshape(-1, hop) ** 2).mean(1))
floor = np.percentile(rms, 5)
R = lambda t: rms[min(len(rms) - 1, max(0, int(t * 100)))]

cl = json.load(open(clp)); kept = cl["kept"]; moved = 0
SKIP = {int(x) for x in sys.argv[sys.argv.index("--skip") + 1].split(",")} if "--skip" in sys.argv else set()
for i, s in enumerate(kept):
    if s["end"] - s["start"] < 0.6 or i in SKIP: continue                     # room-tone inserts and slivers: leave
    # end: loud at the cut, quieter dip within WIN after it
    e = s["end"]; i0, i1 = int(e * 100), int((e + WIN) * 100)
    j = i0 + int(np.argmin(rms[i0:i1])); dip = rms[j]
    # clipped = speech energy between the cut and the next dip (the cut can sit in a dip BETWEEN syllables: "your|self")
    next_start = min((k["start"] for k in kept if k["start"] >= e - 1e-6 and k is not s), default=1e9)
    if j > i0 + 1 and dip < 8 * floor and rms[i0:j].max() > max(3 * dip, 6 * floor) and j / 100 < next_start - 0.05:
        ne = round(j / 100 + 0.005, 3)
        print("END   seg %2d  %8.3f  rms %5.0f -> dip %5.0f at %8.3f (+%.0f ms)" % (i, e, R(e), dip, ne, 1000 * (ne - e)))
        if FIX: s["end"] = ne; moved += 1
    # start: loud at the cut, quieter dip within WIN before it
    st = s["start"]; i0, i1 = max(0, int((st - WIN) * 100)), int(st * 100)
    if i1 - i0 < 3 or st < 0.25: continue
    j = i0 + int(np.argmin(rms[i0:i1])); dip = rms[j]
    prev_end = max((k["end"] for k in kept if k["end"] <= st + 1e-6 and k is not s), default=-1)
    if j < i1 - 1 and dip < 8 * floor and dip < R(st) and rms[j + 1:i1 + 1].max() > max(3 * dip, 6 * floor) and j / 100 > prev_end + 0.05:
        ns = round(j / 100 + 0.005, 3)
        print("START seg %2d  %8.3f  rms %5.0f -> dip %5.0f at %8.3f (%.0f ms)" % (i, st, R(st), dip, ns, 1000 * (ns - st)))
        if FIX: s["start"] = ns; moved += 1
# second test: an edge inside a word's span in the RAW transcript (a cut can sit in the dip between syllables,
# "in|stead", where the level test sees silence)
if "--transcript" in sys.argv:
    W = json.load(open(sys.argv[sys.argv.index("--transcript") + 1], encoding="utf-8"))
    for i, s_ in enumerate(kept):
        if s_["end"] - s_["start"] < 0.6 or i in SKIP: continue
        for side in ("start", "end"):
            t = s_[side]
            for w in W:
                if w["start"] + 0.07 < t < w["end"] - 0.07:
                    # the transcriber stretches a sentence-final word into the pause after it: count it only when the
                    # part of the word left on the far side of the cut actually has sound
                    lo, hi = (int(t * 100), int(w["end"] * 100)) if side == "end" else (int(w["start"] * 100), int(t * 100))
                    peak = rms[lo:hi].max() if hi > lo else 0
                    if peak > 10 * floor:
                        print("INSIDE seg %2d %-5s %8.3f  inside %r [%.2f-%.2f], cut-off part peaks at %.0f" % (i, side, t, w["text"], w["start"], w["end"], peak))
# third test: the RAW picture can hold its own jump cuts (the creator's in-camera or earlier edit). One within ~12 frames
# inside a kept edge plays as a flashed sliver of another take (v14: "a few quid." ran 2 frames past a raw jump at 121.07)
if "--video" in sys.argv:
    import subprocess
    g = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[sys.argv.index("--video") + 1], "-vf", "scale=96:54,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = np.frombuffer(g, np.uint8).reshape(-1, 54, 96).astype(np.float32); d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
    _n, _d = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", sys.argv[sys.argv.index("--video") + 1]], capture_output=True, text=True).stdout.strip().split("/"); vf = int(_n) / int(_d)   # the file's own rate, never assumed
    # one isolated spike: over the local median, or (busy motion lifts the median) over 3x both neighbouring frames
    nb = lambda i: max(d[i - 1] if i else 0, d[i + 1] if i + 1 < len(d) else 0)
    jumps = [(i + 1) / vf for i, v in enumerate(d) if (v > 6 and v > 6 * (np.median(d[max(0, i - 15):i + 15]) + 0.3)
             and (i == 0 or d[i - 1] < v / 2.5) and (i + 1 >= len(d) or d[i + 1] < v / 2.5)) or (v > 6 and v > 3 * nb(i))]
    for i, s_ in enumerate(kept):
        for j in jumps:
            if s_["start"] + 0.02 < j < s_["start"] + 0.4 or s_["end"] - 0.4 < j < s_["end"] - 0.02:
                side = "start" if j < s_["start"] + 0.4 else "end"
                print("JUMP  seg %2d %-5s raw picture jumps at %8.3f, %.0f ms inside the edge: move the %s %s it" % (i, side, j, 1000 * min(abs(j - s_["start"]), abs(s_["end"] - j)), side, "past" if side == "start" else "before"))
print("noise floor %.0f; %s" % (floor, "%d edges moved" % moved if FIX else "dry run (--fix to apply)"))
if FIX:
    cl["kept_seconds"] = round(sum(k["end"] - k["start"] for k in kept), 2)
    json.dump(cl, open(clp, "w"), indent=1)
