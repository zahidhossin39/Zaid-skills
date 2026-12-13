# v6 sound. No room tone. Every effect sits on a real event:
#  - footage: the recorder's own marks (cursor log), mapped through each clip's cut-and-ramp segments
#    (assets/footage/clips.json) and then through the shot that shows it (each <video>'s data-start and
#    data-media-start in compositions/*.html, placed by story-v6/hosts.json). A moment the edit cut out makes no sound.
#  - graphics: the scene timelines' own times (the voiceover clock, story-v6/timeline.json).
#  - seams: every capture-card seam is a screenshot being taken (shutter on the bracket snap, whip on the cut);
#    every whip gets its whip, the one rack cut its whoosh.
# Uses the cleaned effects in assets/sfx5n (tools/sfx5.py: trimmed, high-passed, denoised, loudness-matched).
# Rewrites the <!-- sfx --> block in index.html. Run after root6.py.
import json, os, re, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from build6 import word, TL

SR = 22050
SFX = os.path.join(ROOT, "assets", "sfx5n")


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


META = {}  # name -> (duration, loudest moment)
for f in os.listdir(SFX):
    n = f[:-4]
    if "-" in n:
        continue  # cut copies made by an earlier run
    a = load(os.path.join(SFX, f))
    env = np.sqrt(np.convolve(a * a, np.ones(256) / 256, "same"))
    META[n] = (round(len(a) / SR, 3), round(env.argmax() / SR, 3))

# ---------------------------------------------------------------- footage event clock
pg = {"__file__": os.path.join(ROOT, "tools", "foot", "process.py")}
exec(open(pg["__file__"], encoding="utf-8").read().split("if __name__")[0], pg)
CLIPS = json.load(open(os.path.join(ROOT, "assets", "footage", "clips.json")))
HOSTS = {h[0]: h[1] for h in json.load(open(os.path.join(ROOT, "story-v6", "hosts.json")))}
SHOTS = []  # (clip, film start, film end, media offset)
attr = lambda tag, k, d=None: float(re.search(k + r'="([\d.]+)"', tag).group(1)) if re.search(k + r'="([\d.]+)"', tag) else d
for cid, start in HOSTS.items():
    html = open(os.path.join(ROOT, "compositions", cid + ".html"), encoding="utf-8").read()
    for m in re.finditer(r'<video[^>]*src="assets/footage/([\w-]+)\.mp4"[^>]*>', html):
        tag = m.group(0)
        a = start + attr(tag, "data-start")
        SHOTS.append((m.group(1), a, a + attr(tag, "data-duration"), attr(tag, "data-media-start", 0.0)))
MARKS = {}


def at(clip, mark, dt=0.0):
    """Film time of a recorder mark (a name, or a log time in ms) + dt seconds of SOURCE time; None if not on screen."""
    take = pg["CLIPS"][clip]["take"]
    if take not in MARKS:
        MARKS[take] = pg["load_log"](take)[1]
    ms = mark if isinstance(mark, (int, float)) else MARKS[take][mark]
    t = ms / 1000 + pg["OFF"][take] + dt
    for sg in CLIPS[clip]["segments"]:
        if sg["src"] <= t < sg["src"] + sg["dur"] * sg["speed"] + 1e-6:
            o = sg["out"] + (t - sg["src"]) / sg["speed"]
            for c, a, b, med in SHOTS:
                if c == clip and med - 1e-6 <= o and a <= a + (o - med) < b - 0.03:
                    return a + (o - med)
    return None


E = []


def ev(t, snd, v, al="on", dur=None):
    if t is None:
        return
    if snd in ("click", "error", "select") and al == "on":
        al = "pk"  # slow attacks: their loudest moment on the picture
    E.append((round(t, 3), snd, v, al, dur))


def texture(t0, t1, snd, v):
    """A long texture (typing, scrolling) from back-to-back copies; the last one cut to fit."""
    if t0 is None or t1 is None:
        return
    D = META[snd][0] - 0.08
    t = t0
    while t < t1 - 0.15:
        ev(t, snd, v, dur=min(D, t1 - t))
        t += D


DOWN = -(0.52 + 0.20)   # Drag(): mouse down 120+80 ms before the 520 ms move; the 'dragged' mark is the mouse up
DIM = -0.145            # the overlay dims 0.145 s before Wait-Overlay's mark (frame diff, v6 takes)


V6 = {"recipe", "retype", "tut", "tut-hold", "colour", "explorer"}   # v5 takes' OFF was measured on the dim itself


def grab(c, key, panel=True):
    """The capture motif: Alt+S, the overlay (shutter), the drag, the key, the panel."""
    dim = DIM if pg["CLIPS"][c]["take"] in V6 else 0.0
    ev(at(c, "overlay", dim - 0.08), "key", .45); ev(at(c, "overlay", dim - 0.03), "key", .45)
    ev(at(c, "overlay", dim), "shutter", .36)
    ev(at(c, "dragged", DOWN), "click", .36); ev(at(c, "dragged"), "clickb", .28)
    ev(at(c, "key-" + key), "key", .55)
    if panel:
        ev(at(c, "key-" + key, 0.25), "pop", .3)


# ---- r1: the hook. K pauses; the drag selects nothing; K again (the mouse-up restarted it)
ev(at("hook", "pause"), "key", .45)
ev(at("hook", 8000), "click", .38); ev(at("hook", "try-select"), "clickb", .3)
ev(at("hook", "repause"), "key", .35)
texture(TL["lines"][1]["start"] + 0.12, TL["lines"][2]["start"] - 0.05, "typing", .3)   # the old way, by hand
grab("grab", "T")
ev(at("grab", "copy-all"), "click", .5); ev(at("grab", "copy-all", 0.08), "chime", .42)
ev(at("grab", "paste", -0.52), "click", .45)
ev(at("grab", "paste"), "key", .45); ev(at("grab", "paste", 0.06), "key", .45); ev(at("grab", "paste", 0.15), "pop", .3)
ev(word(2, "all") - 0.1, "error", .26)                                                # the red ring on "11": a mistake

# ---- r3: the scary one. Marker passes by hand, the miss (red ring), rewind, then the real take
for w in ("email", "phone"):
    ev(word(7, w), "scroll", .2, dur=0.42)                                            # the marker drags across
ev(word(7, "gift"), "error", .38)
ev(word(8, "skyshot") - 0.32, "swish", .3, "pk")                                      # rewind
grab("redact", "S", panel=False)
for i in range(4):
    ev(at("redact", "key-S", 0.3 + i * 0.08), "pop", .26)
ev(at("redact", "redact"), "key", .5); ev(at("redact", "redact", 0.05), "stamp", .5)
ev(at("redact", "copy"), "key", .45); ev(at("redact", "copy", 0.06), "key", .45)
ev(at("redact", "paste", -0.52), "click", .45)
ev(at("redact", "paste"), "key", .45); ev(at("redact", "paste", 0.15), "pop", .32)
ev(at("redact", "send"), "enter", .5); ev(at("redact", "send", 0.05), "send", .45)

# ---- r5: the montage, the same grab motif three times
for c in ("quote", "book", "menu"):
    grab(c, "T")
    ev(at(c, "copy-all"), "click", .42)

# ---- r6: at work, too. The tutorial: pause, grab, Copy all, paste in the terminal, Enter, npm answers
ev(at("tut", "pause"), "key", .45)
grab("tut", "T")
ev(at("tut", "copy-all"), "click", .5); ev(at("tut", "copy-all", 0.08), "chime", .42)
ev(at("tut", "paste", -0.52), "click", .45)
ev(at("tut", "paste"), "key", .45); ev(at("tut", "paste", 0.06), "key", .45)
ev(at("tut", "enter"), "enter", .55)
ev(HOSTS["r6"] + 4.05, "pop", .2)                                                     # npm's answer appears
# the loupe: I, it glides onto the button, the click copies the hex
ev(at("colour", "overlay", DIM - 0.08), "key", .45); ev(at("colour", "overlay", DIM - 0.03), "key", .45)
ev(at("colour", "overlay", DIM), "shutter", .36)
ev(at("colour", "key-I"), "key", .55); ev(at("colour", "key-I", 0.1), "swish", .16, "pk")
ev(at("colour", "pick"), "click", .48); ev(at("colour", "pick", 0.08), "chime", .42)

# ---- r8: six screenshots of one page, a burst of shutters (the waterfall entry's own times)
t = 0.18
for gp in [0.0, 0.16, 0.135, 0.115, 0.1, 0.085]:
    t += gp
    ev(HOSTS["r8"] + t, "shutter", .2)

# ---- r9: L, it scrolls and stitches by itself, then the whole page, then pages / chats / documents
grab("scroll", "L", panel=False)
s0, s1 = at("scroll", "key-L", 0.3), at("scroll", "stitched", -0.02)
if s0 and s1:
    texture(s0, s1, "scroll", .26)
    ev(s0, "stitch", .26, dur=min(META["stitch"][0], s1 - s0))
t_end = s1 if s1 else HOSTS["r9"] + 3.6
ev(t_end + 0.06, "chime", .46)
ev(t_end + 0.6, "zoom", .36, "pk")                                                    # the pull-back to one image
ev(t_end + 0.85, "pop", .24)                                                          # "One image · 6,253 px tall"
ev(word(14, "web") - 0.08, "swish", .22, "pk")                                        # the nudge into the left slot
for w in ("chats", "documents"):
    ev(word(14, w) - 0.1, "pop", .28)

# ---- r11: two hundred look-alikes scrolled by hand
texture(HOSTS["r11"] + 0.08, HOSTS["r11"] + 2.75, "scroll", .24)

# ---- h6 History: the grid runs down, click the search, type "trattoria", there it is
h = HOSTS["h6"]
texture(h + 0.2, h + 1.1, "scroll", .2)
TT = word(16, "tratoria") - 0.15
ev(TT - 0.12, "click", .45)
ev(TT, "typing2", .34, dur=0.85)
F = word(16, "there") - 0.45
ev(F, "swish", .15, "pk"); ev(F + 0.4, "chime", .42)

# ---- k8 end card: five stars lock into the logo, the GitHub button, the pasta comes back
k = HOSTS["k8"]
for i in range(5):
    ev(k + 0.25 + i * 0.07, "pop", .2)
ev(k + 1.38, "logo", .5, "pk")
ev(k + 1.78, "swish", .15, "pk")
ev(word(17, "links"), "pop", .24)
ev(word(18, "make") - 0.1, "swish", .2, "pk"); ev(word(18, "make") - 0.05, "pop", .26)

# ---- seams
CARD = [29.93, 38.17, 45.53, 56.85]                                        # capture-card seams
WHIP = [4.32, 7.44, 42.62, 48.25, 60.09, 68.57] + [a for c, a, b, m in SHOTS if c in ("book", "menu")]
busy = lambda t: any(abs(t - e[0]) < 0.3 for e in E)
for c in CARD:
    if not busy(c - 0.62):   # 45.53: the bracket snap would land on the loupe's click and chime
        ev(c - 0.62, "shutter", .26)
    ev(c, "whip", .4, "pk")
for c in WHIP:
    ev(c, "whip", .38, "pk")
ev(word(5, "okay"), "whoosh", .3, "pk")                                    # the rack into "the scary one"

lines = []
# a tonal pad (C# major, not noise) under the end card, ~13 dB under the effects, faded by the last frame
PAD0, END = HOSTS["k8"] - 0.2, TL["total"] - 0.05
PD = END - PAD0
subprocess.run(["ffmpeg", "-v", "quiet", "-y", "-i", os.path.join(ROOT, "assets", "vo", "pad-raw.mp3"), "-af",
                f"atrim=end={PD:.3f},highpass=f=90,afade=t=in:d=0.6,afade=t=out:st={PD - 1.6:.3f}:d=1.6", "-ar", "44100", "-ac", "2", "-b:a", "192k",
                os.path.join(ROOT, "assets", "vo", "pad6.mp3")], check=True)
lines.append(f'      <audio id="pad-end" class="clip" src="assets/vo/pad6.mp3" data-start="{PAD0:.3f}" data-duration="{PD:.3f}" '
             f'data-volume="0.12" data-track-index="18"></audio>')
missing = 0
for i, (t, snd, v, al, dur) in enumerate(sorted(E, key=lambda e: e[0])):
    D, P = META[snd]
    st = max(0.0, t - (P if al == "pk" else 0))
    d = min(D, dur) if dur else D
    d = min(d, TL["total"] - st)
    f = snd
    if d < D - 0.01:   # cut short: a copy that fades out by its own end (a hard stop clicks)
        f = f"{snd}-{int(d * 1000)}"
        fd = min(0.12, d / 3)
        out = os.path.join(SFX, f + ".mp3")
        if not os.path.exists(out):
            subprocess.run(["ffmpeg", "-v", "quiet", "-y", "-i", os.path.join(SFX, snd + ".mp3"), "-af",
                            f"atrim=end={d:.3f},afade=t=out:st={d - fd:.3f}:d={fd:.3f}", "-b:a", "192k", out], check=True)
    lines.append(f'      <audio id="sfx-{i:03d}" class="clip" src="assets/sfx5n/{f}.mp3" data-start="{st:.3f}" data-duration="{d:.3f}" '
                 f'data-volume="{v}" data-track-index="{20 + i % 4}"></audio>')

p = os.path.join(ROOT, "index.html")
s = open(p, encoding="utf-8").read()
s, n = re.subn(r"(<!-- sfx -->).*?(\s*<!-- /sfx -->)", lambda m: m.group(1) + "\n" + "\n".join(lines) + m.group(2), s, flags=re.S)
assert n == 1, "sfx block not found"
open(p, "w", encoding="utf-8", newline="\n").write(s)
print(len(lines), "sounds")
for t, snd, v, al, dur in sorted(E, key=lambda e: e[0]):
    print(f"  {t:6.2f} {snd}")
