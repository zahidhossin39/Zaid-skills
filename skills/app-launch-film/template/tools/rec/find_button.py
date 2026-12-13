# Finds Sky Shot's light-cyan "Copy all" button in a screen grab and prints "x,y" (its centre).
# Usage: python tools/rec/find_button.py frame.png
# Light cyan pill (~130,212,225). Clusters on a 4 px grid; picks the lowest pill-sized cluster
# (the toolbar's Save button is the same colour but sits above the panel).
import sys
from PIL import Image

im = Image.open(sys.argv[1]).convert("RGB")
W, H = im.size
px = im.load()
S = 4
cells = set()
for y in range(0, H, S):
    for x in range(0, W, S):
        r, g, b = px[x, y]
        if b > 200 and g > 185 and r < 160 and r > 90:
            cells.add((x // S, y // S))
seen, boxes = set(), []
for c in cells:
    if c in seen:
        continue
    stack, pts = [c], []
    seen.add(c)
    while stack:
        cx, cy = stack.pop()
        pts.append((cx, cy))
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (cx + d[0], cy + d[1])
            if n in cells and n not in seen:
                seen.add(n)
                stack.append(n)
    xs = [p[0] * S for p in pts]
    ys = [p[1] * S for p in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    if 100 <= w <= 200 and 28 <= h <= 64:   # Copy all is ~112 px wide; the toolbar Save (~84) is excluded
        boxes.append(((min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2, w, h))
if not boxes:
    print("none")
    sys.exit(1)
x, y, w, h = max(boxes, key=lambda b: b[1])
print(f"{x},{y}")
