# v6 captions: the one caption system from v5 (solid dark pill, white Nunito, warm-yellow accent, whole phrase
# arrives together: binary on, 26 px rise, power4.out), now cut into spoken phrases and timed to the voiceover's
# words (story-v6/timeline.json). Phrases move to the top while Sky Shot's own toolbar sits at the bottom of the
# frame, and are skipped where the picture already prints the same words (end card line, the page/chat/doc tags).
# Syntax: "|" splits a line into phrases, *word* = accent, a phrase starting with "~" is timed but not shown.
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open(os.path.join(ROOT, "story-v6", "timeline.json"), encoding="utf-8"))
PX = 54
PHRASES = {
    1: "~You found the perfect recipe… | ~and it's stuck inside a video.",   # the hook line owns the text channel here
    2: "You could pause, squint, | and type it all out…",
    3: "or *grab* it.",
    4: "One drag, and it's *real* *text.* | Paste it anywhere.",
    5: "Okay. Now the *scary* one.",
    6: "Support wants a screenshot | of your order.",
    7: "So you black out your email… | your phone… | and miss the *gift* *card* *number.*",
    8: "Sky Shot catches *all* *four,* | gift card included, | and blacks them out *for* *good.*",
    9: "Support sees the order. | Not your *gift* *card.*",
    10: "And grabbing text works | on *anything* you can see.",
    11: "A quote off a photo. | A book title. | That *menu* from your trip, | grab that too. | You'll want it *later.*",
    12: "At work, too: | the command from a coding tutorial… | the *exact* *colour* from a design.",
    13: "Ever screenshot a long page | in *six* *pieces?*",
    14: "Press *L,* and Sky Shot scrolls | and stitches the whole thing | into *one* *image.* | ~Web pages, chats, documents.",
    15: "Now, remember that *menu?* | Two weeks later… | where was that restaurant?",
    16: "No digging. | Type *“trattoria”*… | there it is. | Sky Shot reads the words | *inside* every shot you take.",
    17: "~Oh, and it's free. Works offline, on Windows, Mac and Linux. Link's below.",
    18: "Now go make that *pasta.*",
}
TOP = [(7.4, 10.75), (22.1, 26.3), (29.9, 41.6), (42.5, 45.5), (48.2, 52.1)]   # Sky Shot's toolbar, panel or loupe owns the bottom
# keycaps on the real key presses: (id, film time, key[, left, top])
KEYS = [("kT1", 9.62, "T"), ("kS", 23.37, "S"), ("kT2", 40.22, "T"), ("kI", 43.34, "I", 1660, 520), ("kL", 48.62, "L")]
Y_BOT, Y_TOP = 884, 64


def toks(s):
    return re.findall(r"[A-Za-z0-9'’]+", s.replace("Sky Shot", "SkyShot"))


def html_line(text):
    # *word* -> accent, punctuation outside the stars included (v6: `*“trattoria”*…` printed its asterisks)
    out = re.sub(r"\*([^*\s][^*]*?)\*", r"<em>\1</em>", text)
    assert "*" not in out, text
    return out


items = []
for ln in TL["lines"]:
    words = ln["words"]
    i = 0
    for ph in [p.strip() for p in PHRASES[ln["n"]].split("|")]:
        hidden = ph.startswith("~")
        n = len(toks(ph.lstrip("~").replace("*", "")))
        seg = words[i:i + n]
        assert len(seg) == n, (ln["n"], ph)
        i += n
        items.append(dict(text=ph.lstrip("~"), a=seg[0][1], last=seg[-1][1], hidden=hidden))
    assert i == len(words), (ln["n"], i, len(words))
for k, it in enumerate(items):
    nxt = items[k + 1]["a"] if k + 1 < len(items) else TL["total"]
    it["b"] = round(min(nxt - 0.02, max(it["last"] + 0.6, it["a"] + 0.55)), 3)
divs, times = [], []
for k, it in enumerate(items):
    if it["hidden"]:
        continue
    top = any(a <= it["a"] < b for a, b in TOP)
    y = Y_TOP if top else Y_BOT
    divs.append(f'    <div class="tt" id="c{k}" style="left: 0; width: 1920px; text-align: center; top: {y}px"><b class="ln">{html_line(it["text"])}</b></div>')
    times.append(f'["#c{k}", {it["a"]:.3f}, {it["b"]:.3f}]')
for kid, t, key, *pos in KEYS:
    kx, ky = pos or (110, 560)
    divs.append(f'    <div class="tt key" id="{kid}" style="left: {kx}px; top: {ky}px"><b class="ln"><span class="kp"><kbd>{key}</kbd></span></b></div>')
    times.append(f'["#{kid}", {t:.3f}, {t + 1.0:.3f}]')

html = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; pointer-events: none; }}
    .tt {{ position: absolute; font: 800 {PX}px/1.12 "Nunito", sans-serif; letter-spacing: -0.01em; color: #ffffff; white-space: nowrap; }}
    .tt .ln {{ display: inline-block; opacity: 0; font-weight: inherit; padding: 20px 36px 24px; border-radius: 24px;
      background: rgba(16, 22, 24, 0.92); box-shadow: 0 18px 50px rgba(0, 0, 0, 0.28); }}
    .tt em {{ font-style: normal; color: #ffc56b; }}
    .tt.key .ln {{ padding: 0; background: none; box-shadow: none; font-size: 44px; }}
    .tt.key span.kp {{ display: inline-flex; align-items: center; gap: 14px; padding: 16px 22px; border-radius: 22px;
      background: rgba(16, 22, 24, 0.92); box-shadow: 0 16px 44px rgba(0, 0, 0, 0.3); }}
    .tt.key kbd {{ font: 700 1em/1 "Inter", sans-serif; color: #f4f6f7; padding: 14px 20px; border-radius: 12px; min-width: 1.2em; text-align: center;
      background: linear-gradient(#3a4348, #2a3135); box-shadow: inset 0 -4px 0 rgba(0, 0, 0, 0.35), 0 0 0 1px rgba(255, 255, 255, 0.08); }}
  </style>
  <div id="root" data-composition-id="cap6" data-width="1920" data-height="1080">
{chr(10).join(divs)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const T = [
      {(","+chr(10)+"      ").join(times)}
    ];
    T.forEach(([id, a, b]) => {{
      const ln = id + " .ln";
      tl.set(ln, {{ opacity: 1 }}, a);
      tl.fromTo(ln, {{ y: 26 }}, {{ y: 0, duration: 0.3, ease: "power4.out", immediateRender: false }}, a);
      tl.to(ln, {{ opacity: 0, y: -12, duration: 0.14, ease: "power2.in" }}, b - 0.14);
    }});
    tl.to({{}}, {{ duration: {TL["total"]} }}, 0);
    window.__timelines["cap6"] = tl;
  </script>
</template>
"""
open(os.path.join(ROOT, "compositions", "cap6.html"), "w", encoding="utf-8", newline="\n").write(html)
print("wrote compositions/cap6.html:", len(times), "captions/keys")
