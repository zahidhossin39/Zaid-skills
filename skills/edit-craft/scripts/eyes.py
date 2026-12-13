"""eyes.py VIDEO OUT.json [--cuts CUTS.json] [--fps N]
Per-frame eye closure for a talking head (MediaPipe face landmarker blendshapes, eyeBlink L/R averaged, 0 open .. 1 shut),
then a report of every cut whose incoming shot lands on a blink.

A cut is flagged when the first 3 frames after it average closure > 0.45, or the head is missing.
For each flag it prints the first frame (offset from the cut) that starts 3 frames under 0.35: slip the in-point to it.
CUTS.json is a list of times or {"cuts": [...]} (footage-cuts.json, cut-map.json).
--skip-noface: ignore cuts to a frame with no face (a full-screen graphic); use it on a finished render."""
import json, subprocess, sys, os
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision

MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "models", "face_landmarker.task")
W, H = 640, 360

def scan(video):
    n, d = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                           "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split("/")
    fps = int(n) / int(d)
    opts = vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path=MODEL),
                                        running_mode=vision.RunningMode.VIDEO, output_face_blendshapes=True, num_faces=1)
    lm = vision.FaceLandmarker.create_from_options(opts)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", "scale=%d:%d" % (W, H), "-pix_fmt", "rgb24",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    out, i = [], 0
    while True:
        buf = p.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(buf, np.uint8).reshape(H, W, 3))
        r = lm.detect_for_video(img, int(i * 1000 / fps))
        if r.face_blendshapes:
            b = {c.category_name: c.score for c in r.face_blendshapes[0]}
            out.append(round((b["eyeBlinkLeft"] + b["eyeBlinkRight"]) / 2, 3))
        else:
            out.append(None)
        i += 1
    return fps, out

def report(fps, c, cuts, skip_noface=False):
    flags = []
    for t in cuts:
        f0 = int(round(t * fps))
        head = [x for x in c[f0:f0 + 3]]
        if not head or (skip_noface and all(x is None for x in head)): continue   # a cut to a graphic, no face to check
        vals = [1.0 if x is None else x for x in head]
        if np.mean(vals) > 0.45:
            # first frame that starts 3 open frames in a row (a blink starting at +1 counts as landing on it)
            ok = next((k for k in range(0, 20) if all(f0 + k + j < len(c) and c[f0 + k + j] is not None and c[f0 + k + j] < 0.35 for j in range(3))), None)
            flags.append({"cut": t, "closure": round(float(np.mean(vals)), 2), "open_at_frame": ok})
    return flags

if __name__ == "__main__":
    video, outp = sys.argv[1], sys.argv[2]
    cuts = []
    if "--cuts" in sys.argv:
        j = json.load(open(sys.argv[sys.argv.index("--cuts") + 1]))
        cuts = j["cuts"] if isinstance(j, dict) else j
    if os.path.exists(outp) and "--rescan" not in sys.argv:
        d = json.load(open(outp)); fps, c = d["fps"], d["closure"]
    else:
        fps, c = scan(video)
        json.dump({"fps": fps, "closure": c}, open(outp, "w"))
    flags = report(fps, c, cuts, "--skip-noface" in sys.argv)
    for f in flags:
        print("BLINK  cut %8.3f  closure %.2f  open at +%s frames" % (f["cut"], f["closure"], f["open_at_frame"]))
    print("%d of %d cuts land on a blink" % (len(flags), len(cuts)))
