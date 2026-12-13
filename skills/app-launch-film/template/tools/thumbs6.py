# v6 History tiles: swaps the three v5-only tiles (the git error terminal, the v5 tutorial terminal, the mock video
# player) for real grabs from the v6 takes, and makes the end card's pasta callback from the hook video itself.
# Run after thumbs5.py (keeps its other tiles). Raw frames have no cursor (recorded with draw_mouse=0).
import json, os, subprocess, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
F = lambda *p: os.path.join(ROOT, *p)
OUT = F("assets", "footage", "thumbs")
RAW = F("footage", "raw")
tmp = os.path.join(RAW, "_t6.png")


def frame(take, t):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", os.path.join(RAW, take + ".mp4"), "-frames:v", "1", tmp], check=True)
    return Image.open(tmp).convert("RGB")


def cover(img, box=None, focus=0.5):
    if box:
        img = img.crop(box)
    W, H = 680, 304
    k = max(W / img.width, H / img.height)
    im = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    x = (im.width - W) // 2
    y = int((im.height - H) * focus)
    return im.crop((x, y, x + W, y + H))


names = json.load(open(os.path.join(OUT, "tiles.json")))
NEW = {
    4: ("npm", cover(frame("tut-hold", 2.0), (980, 90, 1900, 490), 0.0)),          # the command ran: npm answers
    9: ("recipe", cover(frame("recipe", 9.5), (560, 500, 1345, 880), 0.45)),       # the caption grabbed off the video
    14: ("tutorial", cover(frame("tut", 11.0), (375, 300, 1530, 880), 0.85)),      # the coding tutorial, banner in view
}
for i, (nm, im) in NEW.items():
    im.save(os.path.join(OUT, f"t{i}.jpg"), quality=90)
    names[i] = nm
json.dump(names, open(os.path.join(OUT, "tiles.json"), "w"))
# the pasta callback: the hook's paused frame (pot + "Boil 1 lb of spaghetti"), above YouTube's control bar
frame("recipe", 7.95).crop((541, 300, 1363, 848)).save(F("assets", "footage", "pasta-cc.jpg"), quality=90)
os.remove(tmp)
print("tiles:", names)
