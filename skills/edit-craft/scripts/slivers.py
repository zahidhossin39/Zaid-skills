"""slivers.py: find hard picture changes in a render and flag any two closer than 12 frames (a flashed sliver).

  python slivers.py renders/crypto-lessons-v6.mp4
A change = a frame whose mean abs difference to the previous frame (96x54 grey) is over 6x the local median and over 6.
"""
import subprocess, sys
import numpy as np

f = sys.argv[1]
W, H = 96, 54
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "scale=%d:%d,format=gray" % (W, H), "-f", "rawvideo", "-"], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))
cuts = []
for i, v in enumerate(d):
    med = np.median(d[max(0, i - 15):i + 15]) + 0.5
    iso = (i == 0 or d[i - 1] < v / 3) and (i + 1 >= len(d) or d[i + 1] < v / 3)   # a cut is one spike, motion is a run
    if v > 6 and v > 6 * med and iso:
        cuts.append(i + 1)
fps = 30.0
print("%d hard changes" % len(cuts))
bad = [(a, b) for a, b in zip(cuts, cuts[1:]) if b - a < 12]
for a, b in bad:
    print("SLIVER %6.2fs -> %6.2fs  (%d frames)" % (a / fps, b / fps, b - a))
print("%d slivers" % len(bad))
