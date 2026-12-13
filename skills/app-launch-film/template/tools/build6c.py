"""v6 scenes built on the new real takes (tools/foot/process.py clips hook, retype, grab, tut, tuthold, colour, explorer):
  r1  0-12.35   the hook: a real YouTube recipe, the drag selects nothing; the old way (typing it, with a typo);
                or grab it: Sky Shot, T, Copy all, pasted into Notepad. Rack-exit into r3 ("the scary one").
  r6  38.17-45.53  at work, too: grab the command off a real coding tutorial, paste, it runs; the colour loupe.
  r11 56.85-60.09  two weeks later: the old way to find a screenshot, a folder of two hundred look-alikes.
Each clip's time 0 sits on its shot's start (the cuts inside the clips are already placed on the voiceover's words).
Run after build6.py (it rewrites hosts.json); appends to hosts.json like build6b.py."""
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import build6 as b6
from build6 import TL, word, shot, comp, write, entry_js, exit_js

CLIPS = json.load(open(os.path.join(ROOT, "assets", "footage", "clips.json")))
PILL_CSS = """
    .pill { position: absolute; padding: 14px 26px; border-radius: 18px; background: rgba(16, 22, 24, 0.9); color: #fff;
      font: 700 38px/1 "Nunito", sans-serif; opacity: 0; box-shadow: 0 12px 30px rgba(0,0,0,0.3); white-space: nowrap; }
    .pill b { color: #ffc56b; font-weight: 800; }
    .ring { position: absolute; left: 0; top: 0; overflow: visible; }
    .ring path { fill: none; stroke: #ff4d4f; stroke-width: 5; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 1 1;
      stroke-dashoffset: 1; filter: drop-shadow(0 0 5px rgba(255, 77, 79, 0.35)); }
"""


def ring_path(cx, cy, rx, ry, turn=1.12, a0=-0.35, n=44):
    """A hand-drawn marker ring: a bit more than one turn, the radius drifting so the ends don't meet."""
    pts = []
    for k in range(n + 1):
        f = k / n
        a = a0 - 2 * math.pi * turn * f
        dr = 1 + 0.07 * f + 0.03 * math.sin(f * 9)
        pts.append((cx + rx * dr * math.cos(a), cy + ry * dr * math.sin(a)))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def draw_ring(sel, t, L):
    return [f'tl.set("{sel}", {{ opacity: 1 }}, {L(t):.3f});',
            f'tl.fromTo("{sel} path", {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: 0.42, ease: "power2.out", immediateRender: false }}, {L(t):.3f});']


# ------------------------------------------------------------------ r1: the hook, the old way, grab it
def r1():
    t0, t1 = 0.0, word(5, "okay")                       # 0 -> 12.35
    tB, tC = TL["lines"][1]["start"], TL["lines"][2]["start"]   # 4.32 "You could pause", 7.44 "Or grab it"
    L = lambda x: round(x - t0, 3)
    t_paste = tC + 3.267                                  # grab clip: the Notepad segment begins (paste lands +0.35)
    ring = f'<svg class="ring" id="r1-ring" viewBox="0 0 1920 1080" width="1920" height="1080" style="opacity:0"><path pathLength="1" d="{ring_path(1127, 303, 34, 24)}" /></svg>'
    parts = [
        # A: real YouTube, tight on the recipe's own caption (v6 critic: half the frame was black pillarbox); the
        # player's red progress bar stays in, the page row with other channels' videos stays out
        shot("r1", "r1-a", "hook", t0, tB, 0, [(t0, 1.6, 952, 563, 0, ""), (t0, 1.78, 952, 600, tB - t0, "sine.inOut")], "", "whip", t0),
        # B: the old way, typing it by hand next to the paused video, still half done when the cut comes
        # (Notepad whole in frame, from its title bar down: no black corner above it)
        shot("r1", "r1-b", "retype", tB, tC, 0, [(tB, 1.5, 1285, 505, 0, ""), (tB, 1.56, 1285, 492, tC - tB, "sine.inOut")], "whip", "whip", t0, over=ring),
        # C: or grab it. The capture overlay with its toolbar in frame and its hint bar out of it (the caption owns
        # the top), then onto the pasted text
        shot("r1", "r1-c", "grab", tC, t1, 0, [(tC, 1.2, 960, 512, 0, ""), (t_paste, 1.5, 1330, 470, 0, ""),
                                               (t_paste, 1.7, 1320, 455, t1 - t_paste, "sine.out")], "whip", "rack", t0),
    ]
    body = "\n".join(h for h, _ in parts)
    # the hook asks the film's question (v6 critic: "Yes, you can copy this." fought "it's stuck inside a video")
    body += '\n    <div id="r1-hook" class="hook"><b class="ln">Can you <em>copy</em> this?</b></div>'
    js = [k for _, j in parts for k in j]
    js += draw_ring("#r1-ring", word(2, "all") - 0.1, L)
    # the hook line lands with the first frame and leaves with shot A's whip
    th = 0.12
    js += [f'tl.set("#r1-hook .ln", {{ opacity: 1 }}, {th});',
           f'tl.fromTo("#r1-hook .ln", {{ y: 26 }}, {{ y: 0, duration: 0.3, ease: "power4.out", immediateRender: false }}, {th});',
           f'tl.to("#r1-hook", {{ x: -230, duration: 0.3, ease: "power4.in" }}, {L(tB) - 0.3:.3f});',
           f'tl.to("#r1-hook", {{ opacity: 0, duration: 0.22, ease: "none" }}, {L(tB) - 0.24:.3f});']
    css = PILL_CSS + """
    .hook { position: absolute; left: 0; top: 70px; width: 1920px; text-align: center; font: 800 76px/1.1 "Nunito", sans-serif;
      letter-spacing: -0.01em; color: #fff; white-space: nowrap; }
    .hook .ln { display: inline-block; opacity: 0; font-weight: inherit; padding: 22px 44px 28px; border-radius: 28px;
      background: rgba(16, 22, 24, 0.92); box-shadow: 0 18px 50px rgba(0, 0, 0, 0.3); }
    .hook em { font-style: normal; color: #ffc56b; }
"""
    dur = round(t1 - t0, 3)
    write("r1", comp("r1", dur, body, css, js))
    return ("r1", t0, dur)


# ------------------------------------------------------------------ r6: at work, too (tutorial command, colour loupe)
def r6():
    t0, t1 = TL["lines"][11]["start"], TL["lines"][12]["start"]   # 38.17 -> 45.53
    L = lambda x: round(x - t0, 3)
    tH = t0 + 4.03                                     # tut clip ends: npm answers (tut-hold)
    tK = 42.62                                         # the colour take ("the exact colour" 42.53)
    t_panel, t_paste = t0 + 2.2, t0 + 3.0              # tut clip: panel segment, terminal segment
    t_pick = tK + 0.8 + (3.62 - 1.5) / 4.0 + (4.49 - 3.62) / 1.5   # colour clip: the click that copies the hex (44.53)
    parts = [
        # banner + terminal; push onto the panel during the grab; then up into the terminal for the paste and the run
        shot("r6", "r6-t", "tut", t0, tH, 0, [(t0, 1.22, 1137, 470, 0, ""), (t0 + 0.75, 1.32, 1060, 490, 1.4, "power2.inOut"),
                                              (t_paste, 1.62, 1400, 330, 0, ""), (t_paste, 1.8, 1420, 250, tH + 0.42 - t_paste, "sine.out")], "card", "", t0),
        shot("r6", "r6-h", "tuthold", tH, tK, 0, [(tH, 1.8, 1420, 250, 0, "")], "", "whip", t0),
        # the loupe: wide on the dimmed site, then in on the button as the loupe arrives
        shot("r6", "r6-k", "colour", tK, t1, 0, [(tK, 1.08, 960, 590, 0, ""), (tK + 0.68, 1.7, 600, 790, 0.6, "power3.inOut")], "whip", "card", t0,
             over=""),
    ]
    body = "\n".join(h for h, _ in parts)
    body += f'\n    <div id="r6-hex" class="pill hex"><i></i><b>#F2B35B</b> copied</div>'
    js = [k for _, j in parts for k in j]
    js += [f'tl.set("#r6-hex", {{ opacity: 1 }}, {L(t_pick):.3f});',
           f'tl.fromTo("#r6-hex", {{ y: 22 }}, {{ y: 0, duration: 0.3, ease: "power4.out", immediateRender: false }}, {L(t_pick):.3f});']
    js += [k for k in exit_js("card", "#r6-hex", L(t1)) if "brk" not in k and "scale: 0.84" not in k]
    css = PILL_CSS + """
    .hex { left: 1180px; top: 700px; font-size: 44px; padding: 16px 28px 18px; display: flex; align-items: center; gap: 16px; }
    .hex i { width: 40px; height: 40px; border-radius: 12px; background: #F2B35B; box-shadow: inset 0 0 0 2px rgba(255,255,255,0.5); }
    .hex b { font-family: "Inter", sans-serif; font-weight: 700; color: #fff; letter-spacing: 0.01em; }
"""
    dur = round(t1 - t0, 3)
    write("r6", comp("r6", dur, body, css, js))
    print("  r6: npm answers", round(tH, 2), "colour", tK, "pick", round(t_pick, 2))
    return ("r6", t0, dur)


# ------------------------------------------------------------------ r11: two weeks later, the folder of look-alikes
def r11():
    t0, t1 = TL["lines"][14]["start"], word(15, "where") + 0.6     # 56.85 -> 60.09 (History takes over)
    L = lambda x: round(x - t0, 3)
    parts = [shot("r11", "r11-e", "explorer", t0, t1, 0, [(t0, 1.63, 1138, 604, 0, ""), (t0, 1.74, 1150, 610, t1 - t0, "sine.inOut")], "card", "whip", t0)]
    body = parts[0][0] + '\n    <div id="r11-date" class="pill" style="left: 96px; top: 84px"><b>Oct 26</b></div>'   # the caption says "two weeks later"
    js = parts[0][1]
    td = word(15, "two")
    js += [f'tl.set("#r11-date", {{ opacity: 1 }}, {L(td):.3f});',
           f'tl.fromTo("#r11-date", {{ y: 18 }}, {{ y: 0, duration: 0.3, ease: "power4.out", immediateRender: false }}, {L(td):.3f});',
           f'tl.to("#r11-date", {{ x: -230, duration: 0.3, ease: "power4.in" }}, {L(t1) - 0.3:.3f});',
           f'tl.to("#r11-date", {{ opacity: 0, duration: 0.22, ease: "none" }}, {L(t1) - 0.24:.3f});']
    dur = round(t1 - t0, 3)
    write("r11", comp("r11", dur, body, PILL_CSS, js))
    return ("r11", t0, dur)


if __name__ == "__main__":
    new = [r1(), r6(), r11()]
    hp = os.path.join(ROOT, "story-v6", "hosts.json")
    ids = {h[0] for h in new}
    hosts = sorted([h for h in json.load(open(hp)) if h[0] not in ids] + new, key=lambda h: h[1])
    json.dump(hosts, open(hp, "w"), indent=1)
    print("hosts:", [(h[0], h[1], h[2]) for h in hosts])
