"""cuts_of.py FLAT.mp4 CUT-MAP.json OUT.json: every picture cut of a flat video for eyes.py and blinkfix.py: hard changes seen in the picture, the cut-map joins and the raw's own jump cuts (raw-jumps.json next to the cut-map), minus the breath joins breathpic.py made continuous."""
import json, subprocess, sys, numpy as np
video, cmap, out = sys.argv[1:4]
W, H = 96, 54
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "scale=%d:%d,format=gray" % (W, H), "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)); fps = 30.0
# a cut is one isolated spike: well over the local median, or (during busy motion, where the median runs high) over 3x
# both neighbouring frames (v15: a raw jump at 9.7 against a median of 2 slipped the median test and landed on a blink)
nb = lambda i: max(d[i - 1] if i else 0, d[i + 1] if i + 1 < len(d) else 0)
cuts = [round((i + 1) / fps, 3) for i, v in enumerate(d) if (v > 5 and v > 5 * (np.median(d[max(0, i - 15):i + 15]) + 0.3)
        and (i == 0 or d[i - 1] < v / 2.5) and (i + 1 >= len(d) or d[i + 1] < v / 2.5)) or (v > 6 and v > 3 * nb(i))]
import os
bj = os.path.join(os.path.dirname(os.path.abspath(cmap)), "breath-joins.json")
gone = json.load(open(bj)) if os.path.exists(bj) else []   # breathpic.py made these joins continuous picture
# the raw's own jump cuts (rawjumps.py), mapped into the flat: a faint one (a small head shift) can sit under the spike
# test above (v18: a 5.4 jump at 560.0 never reached blinkfix and played on a 9-frame blink)
rj = os.path.join(os.path.dirname(os.path.abspath(cmap)), "raw-jumps.json")
segs = json.load(open(cmap))["segments"]
rawc = {round(s["flat_start"] + j - s["src_start"], 3) for j in (json.load(open(rj)) if os.path.exists(rj) else []) for s in segs if s["src_start"] + 0.05 < j < s["src_end"] - 0.05}
allc = sorted(t for t in set(cuts) | rawc | set(json.load(open(cmap))["cuts"]) if not any(abs(t - g) < 0.05 for g in gone)); o = []
for t in allc:
    if o and t - o[-1] < 0.1: continue
    o.append(t)
json.dump(o, open(out, "w")); print(len(o), "cuts")
