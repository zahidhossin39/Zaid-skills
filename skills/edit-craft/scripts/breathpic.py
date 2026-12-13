"""breathpic.py FLAT RAW CUT-MAP OUT.mp4 --rt 193.62,497.82 [--speech 8]
A room-tone breath insert carries another moment's picture. Covering it with a still reads as a freeze, and a dissolve
from the frame before to the frame after double-exposes the face whenever the head moved (v16: two faces, two
crosses, five times). Give the breath the speaker's OWN silent frames instead, from the raw:
  - J-cut: the raw frames just before the next segment starts (he is about to speak), continuous INTO the next shot;
  - L-cut: the raw frames just after the previous segment ends, continuous OUT of the last shot.
Usually he talks straight through on both sides (that's why a breath was inserted). Then the next shot's first frame
is held through the breath: a still face in silence that starts speaking reads as a pause, and only one cut remains.
A J/L candidate counts only when the raw audio under it is silence or breath (he isn't mouthing dropped words: 95th
percentile 10 ms RMS under --speech x the noise floor) and the raw picture has no jump cut inside it. The quieter one
wins (J on a tie); with neither, the frame before the breath is held. The audio stays room tone.
Writes OUT.mp4 (flat audio copied) and breath-joins.json next to CUT-MAP: the flat times of joins that are now
continuous picture (cuts_of.py drops them, so the blink checks don't "fix" a cut that is gone)."""
import json, os, subprocess, sys
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

flat, raw, cmap_p, outp = sys.argv[1:5]
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
RT = [float(x) for x in arg("--rt", "").split(",") if x]
SPEECH = float(arg("--speech", 8))
segs = json.load(open(cmap_p))["segments"]
W, H, fps = 1920, 1080, 30.0
FB = W * H * 3

pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", raw, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
au = np.frombuffer(pcm, np.int16).astype(np.float32)
rms = np.sqrt((au[: len(au) // 160 * 160].reshape(-1, 160) ** 2).mean(1)); floor = np.percentile(rms, 5)

_lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=mpt.BaseOptions(model_asset_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models", "face_landmarker.task")),
    output_face_blendshapes=True, num_faces=1))

def closure(img):
    """eyeBlink blendshape, 0 open .. 1 shut (eyes.py's measure); 1.0 with no face"""
    r = _lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(img[::3, ::3])))
    if not r.face_blendshapes:
        return 1.0
    b = {c.category_name: c.score for c in r.face_blendshapes[0]}
    return (b["eyeBlinkLeft"] + b["eyeBlinkRight"]) / 2

def grab(t, n):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.4f" % t, "-i", raw, "-frames:v", str(n), "-vf", "scale=%d:%d" % (W, H),
                        "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, H, W, 3)

def candidate(t0, n, ta):
    """n+1 raw frames from t0 (n breath frames plus the frame that joins the neighbouring shot), with the n frames'
    audio starting at ta: (loudness score, frames), or None when he's talking or the raw jumps inside"""
    if t0 < 0:
        return None
    lv = rms[int(ta * 100):int((ta + n / fps) * 100) + 1]
    if not len(lv) or np.percentile(lv, 95) > SPEECH * floor:
        return None
    fr = grab(t0 + 0.2 / fps, n + 1)   # one extra frame: the step into (or out of) the neighbouring shot
    if len(fr) < n + 1:
        return None
    g = fr[:, ::20, ::20].mean(axis=3).astype(np.float32)
    steps = np.abs(np.diff(g, axis=0)).mean(axis=(1, 2))
    if steps.max() > 12:
        return None
    return float(np.percentile(lv, 95)), fr

isrt = lambda s: any(abs(s["src_start"] - r) < 0.02 for r in RT)
runs, i = [], 0
while i < len(segs):
    if isrt(segs[i]):
        j = i
        while j + 1 < len(segs) and isrt(segs[j + 1]):
            j += 1
        runs.append((i, j)); i = j + 1
    else:
        i += 1

plan, joins = {}, []
for i, j in runs:
    a, b = segs[i]["flat_start"], segs[j]["flat_end"]
    F0, F1 = int(round(a * fps)), int(round(b * fps)); n = F1 - F0
    prv = segs[i - 1] if i > 0 else None
    nxt = segs[j + 1] if j + 1 < len(segs) else None
    jc = candidate(nxt["src_start"] - n / fps, n, nxt["src_start"] - n / fps) if nxt else None   # n lead-in frames, then the shot's first
    lc = candidate(prv["src_end"] - 1 / fps, n, prv["src_end"]) if prv else None                 # the shot's last frame, then n tail frames
    if not jc and not lc and nxt and closure(grab(nxt["src_start"] + 0.2 / fps, 1)[0]) >= 0.4:
        # the next shot opens on a blink: every other option leaves a cut onto shut eyes (blinkfix can't extend a hold
        # after a breath without freezing him mid-word). A J-cut makes the blink play mid-shot instead; accept quieter
        # lip movement under the room tone (3x the speech limit) for these 0.13-0.23 s (v3 critic: 5 eyes-shut cuts)
        SPEECH, keep_speech = SPEECH * 3, SPEECH
        jc = candidate(nxt["src_start"] - n / fps, n, nxt["src_start"] - n / fps)
        SPEECH = keep_speech
    if jc and (not lc or jc[0] <= lc[0] * 1.2):
        for k in range(n):
            plan[F0 + k] = jc[1][k]
        joins.append(round(b, 3)); how = "J-cut (lead-in to the next line, %.0fx floor)" % (jc[0] / floor)
    elif lc:
        for k in range(n):
            plan[F0 + k] = lc[1][k + 1]
        joins.append(round(a, 3)); how = "L-cut (tail of the last line, %.0fx floor)" % (lc[0] / floor)
    elif nxt and closure(grab(nxt["src_start"] + 0.2 / fps, 1)[0]) < 0.4:
        # he talks straight through in the raw on both sides (the reason a breath was inserted): hold the NEXT shot's
        # first frame. A still face in silence that then starts speaking reads as a pause before the line, and the
        # breath's far edge stops being a cut (one jump cut, not two)
        fr = grab(nxt["src_start"] + 0.2 / fps, 1)
        for k in range(n):
            plan[F0 + k] = fr[0]
        joins.append(round(b, 3)); how = "hold the next shot's first frame (no silent raw)"
    else:   # the closing breath, or the next shot opens on a blink: hold the last frame (blinkfix sees the cut after it)
        for k in range(n):
            plan[F0 + k] = F0 - 1
        how = "hold the last frame"
    print("BREATH %8.3f-%8.3f  %2d frames  %s" % (a, b, n, how))

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", flat, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", "%g" % fps, "-i", "-",
                        "-i", flat, "-map", "0:v", "-map", "1:a", "-c:a", "copy", "-c:v", "libx264", "-preset", "fast", "-crf", "15",
                        "-g", "30", "-keyint_min", "30", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                        "-colorspace", "bt709", "-color_range", "tv", "-movflags", "+faststart", outp], stdin=subprocess.PIPE)
need = {v for v in plan.values() if isinstance(v, int)}
keep, i = {}, 0
while True:
    b = dec.stdout.read(FB)
    if len(b) < FB:
        break
    if i in need:
        keep[i] = b
    r = plan.get(i)
    if r is None:
        enc.stdin.write(b)
    elif isinstance(r, int):
        enc.stdin.write(keep[r])
    else:
        enc.stdin.write(np.ascontiguousarray(r).tobytes())
    i += 1
enc.stdin.close(); enc.wait(); dec.wait()
json.dump(joins, open(os.path.join(os.path.dirname(os.path.abspath(cmap_p)), "breath-joins.json"), "w"))
print("%d breaths, %d now continuous picture -> %s" % (len(runs), len(joins), outp))
