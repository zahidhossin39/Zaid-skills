# Turns raw takes (footage/raw/<take>.mp4 + <take>.cursor.csv) into edited scene clips in assets/footage/:
#  - draws a clean arrow cursor from the logged positions (the recorder captured none), with a press + ripple on clicks
#  - paints over the Windows taskbar strip where it popped up
#  - cuts and speed-ramps: segments of source time, each with its own speed (hard jump between segments)
# Usage: python tools/foot/process.py [clip ...]   (no args = all). Prints each clip's segment map (out time -> src time).
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RAW = os.path.join(ROOT, "footage", "raw")
OUT = os.path.join(ROOT, "assets", "footage")
W, H, FPS = 1920, 1080, 30

# log ms -> video s: video = log/1000 + OFF (measured from the overlay-dim / play-flash frame of each take)
OFF = {"pain": -0.26, "fix": -0.10, "book": -0.18, "quote": -0.17, "menu": -0.11, "redact": -0.14, "scroll": -0.19}
# v6 takes: measured from YouTube's pause freeze (a key press, no detection lag): -0.05 for all of them
OFF.update({k: -0.05 for k in ("recipe", "retype", "tut", "tut-hold", "colour", "explorer")})
# v6 privacy masks, refilled every frame with the colour sampled at (sx, sy) so they follow the overlay dim:
# (x0, y0, x1, y1, (sx, sy), from_src_time)
YT_RECS = (1365, 905, 1920, 1005, (1362, 1000), 0)      # YouTube's recommended videos from other channels
NP_TABS = (1140, 165, 1382, 210, (1130, 200), 0)        # the owner's own Notepad tab names (recipe tab stays)
EX_SIDE = (165, 262, 540, 995, (175, 990), 0)           # Explorer sidebar: the owner's folder names
DARK, LIGHT, ORDER = (15, 15, 16), (27, 27, 29), (244, 245, 247)

# v5.1: montage cuts now include the Copy all click (both reviews: no payoff); quote and redact start after the
# overlay dim (white flash on entry); scroll jumps from the footer to the stitch end (it sat 1.1 s on a still footer).
CLIPS = {
    # name: take, segments [(src0, src1, speed)], clicks (marks), taskbar mask [(x0, x1, colour)]
    "pain": dict(take="pain", seg=[(5.5, 10.3, 1.25), (12.2, 14.3, 1.0), (15.4, 20.4, 2.2), (20.4, 22.7, 1.0)],
                 clicks=["play", "pause", "terminal"], mask=[]),
    "fix": dict(take="fix", seg=[(0.5, 3.9, 1.4), (3.9, 5.3, 1.0), (6.5, 8.3, 1.0), (8.3, 10.9, 1.6), (10.9, 16.4, 2.0), (16.4, 17.4, 1.0)],
                clicks=["copy-all", "paste-click"], mask=[(0, 1920, DARK)], mask_from="esc"),
    "book": dict(take="book", seg=[(0.5, 4.2, 1.8), (4.2, 5.0, 1.0), (6.6, 7.6, 1.0)], clicks=["copy-all"], mask=[]),
    "quote": dict(take="quote", seg=[(0.86, 4.3, 1.8), (4.3, 4.9, 1.0), (7.1, 8.1, 1.0)], clicks=["copy-all"], mask=[]),
    "menu": dict(take="menu", seg=[(1.7, 5.7, 1.8), (5.7, 6.3, 1.0), (8.0, 9.0, 1.0)], clicks=["copy-all"], mask=[]),   # toolbar sits over the taskbar strip here: frame it out with the camera
    "redact": dict(take="redact", seg=[(1.03, 4.0, 1.4), (4.0, 5.6, 1.0), (5.6, 6.9, 1.0), (6.9, 9.6, 1.6), (9.6, 12.31, 1.0)],
                   clicks=["paste-click"], mask=[(0, 1538, ORDER), (1902, 1920, ORDER), (1538, 1902, ORDER, 1041)], mask_from="copy"),   # taskbar around and under the chat window
    "scroll": dict(take="scroll", seg=[(1.1, 5.0, 1.4), (5.0, 12.6, 2.8), (16.1, 16.93, 1.0)], clicks=[], mask=[]),
    # v6. Segment times are video seconds, each placed on the voiceover word noted (story-v6/timeline.json).
    # hook 0-4.32: plays, pauses on "recipe" (1.23), the drag over the caption selects nothing (2.25-3.2, "stuck inside
    # a video"). The picture freezes at 8.68, before YouTube's seek preview pops up (it read as an accidental scrub);
    # the cursor keeps dragging over the frozen frame, and nothing selects.
    "hook": dict(take="recipe", seg=[(5.7, 10.1, 1.0)], clicks=[8000], mask=[], rects=[YT_RECS], freeze_from=8.68),
    # retype 4.32-7.44: typing by hand, still half done when the voice says "or grab it"
    "retype": dict(take="retype", seg=[(0.45, 5.15, 1.5)], clicks=[], mask=[], rects=[NP_TABS, YT_RECS]),
    # grab 7.44-12.35: overlay on "grab", drag on "drag", panel on "real", Copy all on "Paste", paste on "anywhere"
    "grab": dict(take="recipe", seg=[(11.30, 12.55, 1.0), (12.55, 13.85, 1.25), (13.85, 14.45, 1.0), (15.85, 16.56, 2.0), (18.80, 20.45, 1.0)],
                 clicks=[12590, "copy-all", "paste-click"], mask=[], rects=[YT_RECS, NP_TABS[:5] + (18.0,)]),
    # tut 38.17-42.22: pause on "too", overlay on "The", panel on "tutorial", paste 41.32, Enter 41.98
    "tut": dict(take="tut", seg=[(9.85, 10.55, 1.0), (12.25, 15.25, 2.0), (15.25, 15.65, 1.0), (17.55, 17.95, 1.0), (20.35, 21.40, 1.0)],
                clicks=["copy-all", "paste-click"], mask=[], rects=[YT_RECS]),
    "tuthold": dict(take="tut-hold", seg=[(0.2, 0.7, 1.0)], clicks=[], mask=[], rects=[YT_RECS]),    # npm answers
    # colour 42.62-45.53: overlay, I (loupe 43.34), loupe onto the button by "design", pick 44.53, Copied held 1 s
    "colour": dict(take="colour", seg=[(0.70, 1.50, 1.0), (1.50, 3.62, 4.0), (3.62, 4.49, 1.5), (4.49, 5.50, 1.0)],
                   clicks=["pick"], mask=[]),
    # explorer 56.85-60.09: scrolling two hundred look-alike files, then the cursor hunts
    "explorer": dict(take="explorer", seg=[(0.5, 6.1, 2.0), (6.1, 7.2, 2.5)], clicks=[], mask=[], rects=[EX_SIDE]),
}


def cursor_sprite(scale=1.0):
    # Classic arrow, drawn 4x and downsampled; white fill, near-black outline, soft drop shadow. Tip at (pad, pad).
    s = 4
    pts = [(0, 0), (0, 21), (5, 16.5), (8.6, 24.5), (11.6, 23.2), (8.1, 15.4), (14.8, 15.4)]
    k = 1.55 * scale * s
    pad = 10
    w, h = int((16 * 1.55 * scale + 2 * pad) * s), int((26 * 1.55 * scale + 2 * pad) * s)
    P = [(pad * s + x * k, pad * s + y * k) for x, y in pts]
    sh = Image.new("L", (w, h), 0)
    ImageDraw.Draw(sh).polygon([(x + 1.5 * s, y + 2.5 * s) for x, y in P], fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(3 * s))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.paste((0, 0, 0, 255), (0, 0), sh)
    d = ImageDraw.Draw(img)
    d.polygon(P, fill=(255, 255, 255, 255), outline=(20, 20, 22, 255), width=int(1.6 * s))
    img = img.resize((w // s, h // s), Image.LANCZOS)
    return img, pad


def load_log(take):
    pos, marks = [], {}
    for line in open(os.path.join(RAW, take + ".cursor.csv")):
        a = line.strip().split(",", 2)
        if len(a) < 2:
            continue
        if a[1].startswith("#"):
            marks.setdefault(a[1][1:].split("=")[0], int(a[0]))
        else:
            pos.append((int(a[0]), int(a[1]), int(a[2])))
    return np.array(pos, dtype=np.float64), marks


def click_times(take, names, marks, pos):
    out = []
    for n in names:
        if isinstance(n, (int, float)):  # a log time in ms (a mouse-down with no mark of its own)
            t = n
        elif n == "paste-click":  # the click into the terminal/chat before Ctrl+V: last cursor stop before the paste mark
            t = marks["paste"] - 520
        else:
            t = marks[n]
        out.append(t / 1000 + OFF[take])
    return out


def build(name):
    c = CLIPS[name]
    take = c["take"]
    pos, marks = load_log(take)
    off = OFF[take]
    clicks = click_times(take, c["clicks"], marks, pos)
    mask_from = marks[c["mask_from"]] / 1000 + off if c.get("mask_from") else 0
    spr, pad = cursor_sprite(1.0)
    spr_np = np.asarray(spr).astype(np.float32)
    # output frame -> source time
    plan, seg_map, t_out = [], [], 0.0
    for a, b, sp in c["seg"]:
        n = int(round((b - a) / sp * FPS))
        seg_map.append({"out": round(t_out, 3), "src": a, "speed": sp, "dur": round(n / FPS, 3)})
        plan += [a + k * sp / FPS for k in range(n)]
        t_out += n / FPS
    src0 = plan[0]
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{src0:.3f}", "-i", os.path.join(RAW, take + ".mp4"),
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    os.makedirs(OUT, exist_ok=True)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
                            "-movflags", "+faststart", os.path.join(OUT, name + ".mp4")], stdin=subprocess.PIPE)
    fi, frame, held = -1, None, None
    for ts in plan:
        want = int(round((ts - src0) * FPS))
        while fi < want:
            b = dec.stdout.read(W * H * 3)
            if len(b) < W * H * 3:
                break
            frame = np.frombuffer(b, np.uint8).reshape(H, W, 3)
            fi += 1
        if c.get("freeze_from") is not None and ts >= c["freeze_from"]:
            held = held if held is not None else frame   # the picture stops; the cursor (drawn below) keeps moving
            img = held.copy()
        else:
            img = frame.copy()
        # taskbar mask
        if c["mask"] and ts >= mask_from:
            for m in c["mask"]:
                x0, x1, col = m[:3]
                img[(m[3] if len(m) > 3 else 1006):, x0:x1] = col
        for x0, y0, x1, y1, (sx, sy), t_from in c.get("rects", []):
            if ts >= t_from:
                img[y0:y1, x0:x1] = img[sy, sx]
        # cursor position (log ms)
        lt = (ts - off) * 1000
        i = np.searchsorted(pos[:, 0], lt)
        i = min(max(i, 1), len(pos) - 1)
        t0, x0, y0 = pos[i - 1]
        t1, x1, y1 = pos[i]
        f = 0 if t1 == t0 else min(max((lt - t0) / (t1 - t0), 0), 1)
        cx, cy = x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
        # press: shrink 12% for 0.14 s, ripple ring for 0.45 s
        press = 1.0
        for ck in clicks:
            if 0 <= ts - ck < 0.14:
                press = 0.88
            if 0 <= ts - ck < 0.45:
                r = 10 + 44 * (ts - ck) / 0.45
                a = 0.55 * (1 - (ts - ck) / 0.45)
                yy, xx = np.ogrid[-60:61, -60:61]
                ring = np.clip(1 - np.abs(np.sqrt(xx * xx + yy * yy) - r) / 2.2, 0, 1) * a
                X0, Y0 = int(cx) - 60, int(cy) - 60
                xs0, ys0 = max(X0, 0), max(Y0, 0)
                xs1, ys1 = min(X0 + 121, W), min(Y0 + 121, H)
                if xs1 > xs0 and ys1 > ys0:
                    rr = ring[ys0 - Y0:ys1 - Y0, xs0 - X0:xs1 - X0][..., None]
                    reg = img[ys0:ys1, xs0:xs1].astype(np.float32)
                    img[ys0:ys1, xs0:xs1] = (reg * (1 - rr) + 255 * rr).astype(np.uint8)
        s = spr_np if press == 1.0 else np.asarray(spr.resize((int(spr.width * press), int(spr.height * press)), Image.LANCZOS)).astype(np.float32)
        pp = pad * (s.shape[1] / spr_np.shape[1])
        X, Y = int(round(cx - pp)), int(round(cy - pp))
        h, w = s.shape[:2]
        xs0, ys0, xs1, ys1 = max(X, 0), max(Y, 0), min(X + w, W), min(Y + h, H)
        if xs1 > xs0 and ys1 > ys0:
            sp_ = s[ys0 - Y:ys1 - Y, xs0 - X:xs1 - X]
            al = sp_[..., 3:4] / 255
            reg = img[ys0:ys1, xs0:xs1].astype(np.float32)
            img[ys0:ys1, xs0:xs1] = (reg * (1 - al) + sp_[..., :3] * al).astype(np.uint8)
        enc.stdin.write(img.tobytes())
    enc.stdin.close()
    enc.wait()
    dec.kill()
    print(json.dumps({"clip": name, "dur": round(t_out, 3), "segments": seg_map}))
    return {"dur": round(t_out, 3), "segments": seg_map}


if __name__ == "__main__":
    names = sys.argv[1:] or list(CLIPS)
    meta_p = os.path.join(OUT, "clips.json")
    meta = json.load(open(meta_p)) if os.path.exists(meta_p) else {}
    for n in names:
        meta[n] = build(n)
    json.dump(meta, open(meta_p, "w"), indent=1)
