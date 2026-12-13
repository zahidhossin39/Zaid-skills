# Writes index.html for v6: the timed voiceover, the scene hosts from story-v6/hosts.json (built by build6.py),
# captions on top, and the sfx block that tools/sfx6.py fills. Gaps with no scene yet get a labelled slate so the
# film plays end to end while takes are pending. v5's index.html is in git (tag skyshot-v5 history).
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open(os.path.join(ROOT, "story-v6", "timeline.json"), encoding="utf-8"))
TOTAL = TL["total"]
hosts = json.load(open(os.path.join(ROOT, "story-v6", "hosts.json")))
p = os.path.join(ROOT, "index.html")
old = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
m = re.search(r"\s*<!-- sfx -->.*?<!-- /sfx -->", old, re.S)
sfx = m.group(0) if m and "vo6" in m.group(0) else "\n      <!-- sfx -->\n      <!-- /sfx -->"

rows = []
for i, (n, a, d) in enumerate(sorted(hosts, key=lambda h: h[1])):
    rows.append(f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{a}" data-duration="{d}" '
                f'data-track-index="{i + 1}" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index: {i + 1}"></div>')
# slates for the stretches no scene covers yet
cov = sorted((a, a + d) for _, a, d in hosts)
gaps, t = [], 0.0
for a, b in cov:
    if a - t > 0.05:
        gaps.append((t, a))
    t = max(t, b)
if TOTAL - t > 0.05:
    gaps.append((t, TOTAL))
for j, (a, b) in enumerate(gaps):
    rows.append(f'      <div id="slate{j}" class="clip slate" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="{40 + j}" style="z-index: 1">'
                f'pending take · {a:.1f}–{b:.1f} s</div>')
if os.path.exists(os.path.join(ROOT, "compositions", "cap6.html")):
    rows.append(f'      <div id="cap6" data-composition-id="cap6" data-composition-src="compositions/cap6.html" data-start="0" data-duration="{TOTAL}" '
                f'data-track-index="30" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index: 30"></div>')
rows.append(f'      <audio id="vo6" class="clip" src="assets/vo/vo6-timed.wav" data-start="0" data-duration="{TOTAL}" data-track-index="31" data-volume="1"></audio>')

html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0f0f10; }}
      .slate {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; background: #15181b;
        color: #5d676d; font: 700 44px/1 "Inter", sans-serif; letter-spacing: 0.02em; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
{chr(10).join(rows)}{sfx}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(p, "w", encoding="utf-8", newline="\n").write(html)
print("index.html:", len(hosts), "scenes,", len(gaps), "slates,", TOTAL, "s")
