"""stray_words.py: find words in a RENDER that are not in the intended cut (leaked fragments from dropped takes).

  python stray_words.py REF.json RENDER_TRANSCRIPT.json [--offset 0]
REF.json is the transcript the edit was built from (the flat cut); RENDER_TRANSCRIPT.json is a fresh transcript of the
rendered file (both [{"text","start","end"}, ...]). Re-transcribe the render, never reuse the reference: the point is to
hear what actually shipped. --offset = render time minus reference time if the render has a lead-in.
Transcribers word the same speech differently run to run, so a word only counts as stray when difflib marks it as an
INSERTION (no replaced word on the other side); review each hit by ear or by its level before muting it.
"""
import argparse, difflib, json, re

ap = argparse.ArgumentParser()
ap.add_argument("ref"); ap.add_argument("render"); ap.add_argument("--offset", type=float, default=0.0)
a = ap.parse_args()
norm = lambda s: re.sub(r"[^a-z0-9%£$]", "", s.lower())
R = [w for w in json.load(open(a.ref, encoding="utf-8")) if norm(w["text"])]
X = [w for w in json.load(open(a.render, encoding="utf-8")) if norm(w["text"])]
sm = difflib.SequenceMatcher(None, [norm(w["text"]) for w in R], [norm(w["text"]) for w in X], autojunk=False)
hits = 0
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "insert":
        hits += 1
        ctx = " ".join(w["text"] for w in X[max(0, j1 - 4):j1]) + " [[" + " ".join(w["text"] for w in X[j1:j2]) + "]] " + " ".join(w["text"] for w in X[j2:j2 + 4])
        print("STRAY %7.2f-%7.2f  %s" % (X[j1]["start"], X[j2 - 1]["end"], ctx))
print("%d stray insertions (ratio %.3f)" % (hits, sm.ratio()))
