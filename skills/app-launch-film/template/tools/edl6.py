"""v6 clock: the voiceover is the clock (motion-doctrine: audio is the clock). Splits vo6.mp3 at quiet points,
opens a gap where the picture needs room, writes assets/vo/vo6-timed.wav and story-v6/timeline.json
(every line and word in film time). Re-run after any VO change; it re-opens every seam."""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "vo", "vo6.mp3")
VO_LEN = 69.68
END_HOLD = 1.6   # v6.1: 2.2 left a 2.6 s frozen end card after the last word (Gemini)
# (cut inside a silence, gap seconds, why)
CUTS = [
    (11.72, 0.35, "stillness before the hard stop"),
    (21.05, 0.70, "the red ring lands on the missed gift card"),
    (28.40, 0.20, "breath into the montage"),
    (39.74, 1.40, "the command is pasted and runs"),
    (41.72, 1.00, "the hex lands in Notepad"),
    (49.14, 1.00, "pull back to the whole page"),
    (51.66, 0.40, "breath before the History turn"),
    (58.18, 0.30, "the search result arrives"),
    (62.48, 0.60, "stillness before the end card"),
]


def g(t):
    """VO time -> film time."""
    return round(t + sum(gap for c, gap, _ in CUTS if c <= t), 3)


def main():
    lines = json.load(open(os.path.join(ROOT, "story-v6", "vo-lines.json"), encoding="utf-8"))
    out = []
    for ln in lines:
        out.append(dict(n=ln["n"], text=ln["text"], start=g(ln["start"]), end=g(ln["end"]),
                        words=[[w, g(t)] for w, t in ln["words"]]))
    total = round(g(VO_LEN) + END_HOLD, 2)
    json.dump(dict(total=total, cuts=CUTS, lines=out), open(os.path.join(ROOT, "story-v6", "timeline.json"), "w", encoding="utf-8"), indent=1)
    # timed VO: segments between cuts, silence between them
    edges = [0.0] + [c for c, _, _ in CUTS] + [VO_LEN]
    parts, labels = [], []
    for i in range(len(edges) - 1):
        parts.append(f"[0:a]atrim={edges[i]}:{edges[i + 1]},asetpts=PTS-STARTPTS[s{i}]")
        labels.append(f"[s{i}]")
        if i < len(CUTS):
            parts.append(f"anullsrc=r=44100:cl=mono,atrim=0:{CUTS[i][1]}[z{i}]")
            labels.append(f"[z{i}]")
    parts.append(f"anullsrc=r=44100:cl=mono,atrim=0:{END_HOLD}[zend]")
    labels.append("[zend]")
    fc = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(labels)}:v=0:a=1[out]"
    dst = os.path.join(ROOT, "assets", "vo", "vo6-timed.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-filter_complex", fc, "-map", "[out]", "-ar", "44100", "-ac", "1", dst], check=True)
    print("film length", total, "s; vo6-timed.wav written")
    for ln in out:
        print(f"{ln['n']:2d} {ln['start']:6.2f}-{ln['end']:6.2f}  {ln['text'][:64]}")


if __name__ == "__main__":
    main()
