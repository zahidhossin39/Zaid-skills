"""v6 scenes. Times come from story-v6/timeline.json (film time, the voiceover is the clock); each scene converts
film time to its own local time. Seam vocabulary (motion-doctrine; the current is LEFT):
  card  = chapter seam: Sky Shot's capture brackets snap onto the frame, the frame shrinks into a screenshot card
          and whips left; the next scene arrives from the right, retracting 1.08 -> 1 (Z sign matches: both shrink)
  whip  = ordinary seam (cut-the-curve: exit x 0 -> -230 power4.in, entry +230 -> 0 power4.out from 0.35 opacity)
  rack  = the one visible cut (the hard stop into "the scary one"): focus pull, both sides push forward
Camera keys: (t, scale, cx, cy, dur, ease), t in FILM seconds; (cx, cy) is put at frame centre, clamped so the
footage always covers the frame."""
import json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "compositions")
TL = json.load(open(os.path.join(ROOT, "story-v6", "timeline.json"), encoding="utf-8"))
W = {}
for ln in TL["lines"]:
    for w, t in ln["words"]:
        W.setdefault((ln["n"], w.strip(".,:;?!").lower()), t)


def word(n, w):
    return W[(n, w)]


def clamp(s, cx, cy):
    tx, ty = 960 - s * cx, 540 - s * cy
    return round(min(0, max(1920 - 1920 * s, tx)), 1), round(min(0, max(1080 - 1080 * s, ty)), 1)


def cam_js(sel, keys, t0):
    out = []
    for t, s, cx, cy, d, ease in keys:
        tx, ty = clamp(s, cx, cy)
        lt = round(t - t0, 3)
        if d == 0:
            out.append(f'tl.set("{sel}", {{ x: {tx}, y: {ty}, scale: {s} }}, {max(0, lt)});')
        else:
            out.append(f'tl.to("{sel}", {{ x: {tx}, y: {ty}, scale: {s}, duration: {d}, ease: "{ease}" }}, {lt});')
    return out


BRACKETS = '<div class="brk"><i class="c tl"></i><i class="c tr"></i><i class="c bl"></i><i class="c br"></i></div>'
SEAM_CSS = """
    .shot { position: absolute; inset: 0; overflow: hidden; transform-origin: 50% 50%; }
    .cam { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0 0; }
    .cam > video, .cam > img.full { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }
    .brk { position: absolute; inset: 34px; opacity: 0; }
    .brk .c { position: absolute; width: 74px; height: 74px; border: 0 solid #ffffff; filter: drop-shadow(0 2px 10px rgba(0, 0, 0, 0.45)); }
    .brk .tl { left: 0; top: 0; border-left-width: 7px; border-top-width: 7px; border-top-left-radius: 14px; }
    .brk .tr { right: 0; top: 0; border-right-width: 7px; border-top-width: 7px; border-top-right-radius: 14px; }
    .brk .bl { left: 0; bottom: 0; border-left-width: 7px; border-bottom-width: 7px; border-bottom-left-radius: 14px; }
    .brk .br { right: 0; bottom: 0; border-right-width: 7px; border-bottom-width: 7px; border-bottom-right-radius: 14px; }
"""


# v6.1: the fades only go half way (exit 1 -> 0.5, entry 0.75 -> 1). Full fades left one near-black frame on every
# whip (luma 12/255 at the cut), which both v6 reviews read as a black flash; the motion carries the cut instead.
def entry_js(kind, sel):
    if kind == "whip":
        return [f'tl.fromTo("{sel}", {{ x: 230, opacity: 0.75 }}, {{ x: 0, opacity: 1, duration: 0.34, ease: "power4.out", immediateRender: false }}, 0);']
    if kind == "card":
        return [f'tl.fromTo("{sel}", {{ x: 230, scale: 1.08, opacity: 0.75 }}, {{ x: 0, scale: 1, opacity: 1, duration: 0.4, ease: "power4.out", immediateRender: false }}, 0);']
    if kind == "rack":
        return [f'tl.fromTo("{sel}", {{ scale: 0.97, filter: "blur(14px)" }}, {{ scale: 1, filter: "blur(0px)", duration: 0.5, ease: "power2.out", immediateRender: false }}, 0);']
    return []


def exit_js(kind, sel, dur):
    if kind == "whip":
        return [f'tl.to("{sel}", {{ x: -230, duration: 0.3, ease: "power4.in" }}, {dur - 0.3:.3f});',
                f'tl.to("{sel}", {{ opacity: 0.5, duration: 0.22, ease: "none" }}, {dur - 0.24:.3f});']
    if kind == "card":
        b = sel + " > .brk"
        return [f'tl.set("{b}", {{ opacity: 1 }}, {dur - 0.62:.3f});',
                f'tl.fromTo("{b}", {{ scale: 1.05 }}, {{ scale: 1, duration: 0.16, ease: "power3.out", immediateRender: false }}, {dur - 0.62:.3f});',
                f'tl.to("{sel}", {{ scale: 0.84, borderRadius: 30, boxShadow: "0 40px 90px rgba(0,0,0,0.5)", duration: 0.4, ease: "power3.in" }}, {dur - 0.4:.3f});',
                f'tl.to("{sel}", {{ x: -230, duration: 0.3, ease: "power4.in" }}, {dur - 0.3:.3f});',
                f'tl.to("{sel}", {{ opacity: 0.5, duration: 0.2, ease: "none" }}, {dur - 0.22:.3f});']
    if kind == "rack":
        return [f'tl.to("{sel}", {{ scale: 1.03, filter: "blur(14px)", duration: 0.26, ease: "power2.in" }}, {dur - 0.26:.3f});']
    return []


def comp(cid, dur, body, css, js, ground="#0f0f10"):
    return f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; overflow: hidden; background: {ground}; }}
    {SEAM_CSS}
    {css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + k for k in js).strip()}
    tl.to({{}}, {{ duration: {dur:.3f} }}, 0);
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""


def write(cid, html):
    open(os.path.join(OUT, cid + ".html"), "w", encoding="utf-8", newline="\n").write(html)
    print("wrote compositions/%s.html" % cid)


# ------------------------------------------------------------------ r3: the scary one (redaction)
def marker_path(x0, x1, y, rows=3, amp=9):
    """A fast marker zigzag across one line of text: left-right passes stepping down; returns (d, points)."""
    pts = []
    for i in range(rows * 2):
        x = x0 if i % 2 == 0 else x1
        yy = y - amp + (2 * amp) * i / (rows * 2 - 1)
        pts.append((x + (6 if i % 2 else -6) * (i % 3 == 1), round(yy, 1)))
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    return d, pts


def r3():
    t0 = word(5, "okay")                      # 12.35: the hard stop
    t1 = TL["lines"][9]["start"]              # 29.93: into the montage
    dur = round(t1 - t0, 3)
    t_ask = word(6, "support")
    t_email, t_phone = word(7, "email"), word(7, "phone")
    t_gift = word(7, "gift")
    t_sky = word(8, "skyshot")                # 22.25: the real take begins
    MS = 0.9                                  # media offset into redact.mp4 (S lands on "catches all four")
    t_jump = t_sky + (5.14 - MS)              # jump cut inside the camera move to the chat: skip the cursor's trip
    MB = 6.44                                 # second piece starts just before the paste
    t_send = t_jump + (7.625 - MB)            # the clip's send
    # marker passes on the clean frame (source px): email 1218-1402 y415, phone 1218-1333 y450
    e_d, e_pts = marker_path(1208, 1414, 415)
    p_d, p_pts = marker_path(1208, 1344, 450)

    def pen_keys(pts, start, total):
        segs = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
        L = sum(segs)
        out, t = [f'tl.set("#r3-pen", {{ x: {pts[0][0]}, y: {pts[0][1]} }}, {start:.3f});'], start
        for (x, y), s in zip(pts[1:], segs):
            d = total * s / L
            out.append(f'tl.to("#r3-pen", {{ x: {x}, y: {y}, duration: {d:.3f}, ease: "none" }}, {t:.3f});')
            t += d
        return out

    L = lambda a: round(a - t0, 3)
    js = entry_js("rack", "#r3-shot")
    js += cam_js("#r3-cam", [
        (t0, 1.16, 960, 470, 0, ""),
        (t0 + 0.9, 1.22, 980, 470, 1.15, "sine.inOut"),           # stillness, then a slow push: the order page
        (t_ask, 1.95, 1684, 880, 0.75, "power3.inOut"),          # support asks for a screenshot
        (word(6, "order") + 0.25, 1.78, 1300, 468, 0.8, "power3.inOut"),   # the delivery box
        (t_sky - 0.3, 1.34, 1000, 480, 0.65, "power3.inOut"),    # pull back as Sky Shot's overlay opens
        (t_sky + (3.56 - MS) - 0.2, 1.5, 1160, 470, 0.9, "power3.inOut"),  # bars burn in
    ], t0)
    # to the chat when copied, then into the image support receives. Unclamped: the chat sits on the screen's right
    # edge, so the camera centres it and the dark page and the dark ground beyond the screen frame it evenly
    # (v6 critic: two thirds of the frame was a grey void beside an edge-jammed chat)
    for t_, s_, cx_, cy_, d_ in ((t_sky + (4.79 - MS), 1.9, 1720, 795, 0.9), (t_send + 0.05, 2.4, 1720, 855, 0.75)):
        js.append(f'tl.to("#r3-cam", {{ x: {960 - s_ * cx_:.1f}, y: {540 - s_ * cy_:.1f}, scale: {s_}, duration: {d_}, ease: "power3.inOut" }}, {L(t_):.3f});')
    # the old way: a marker blacks out email and phone by hand, skips the gift card
    js += [f'tl.set("#r3-pen", {{ opacity: 1 }}, {L(t_email) - 0.35:.3f});',
           f'tl.fromTo("#r3-pen", {{ x: 1500, y: 640 }}, {{ x: {e_pts[0][0]}, y: {e_pts[0][1]}, duration: 0.33, ease: "power3.out", immediateRender: false }}, {L(t_email) - 0.35:.3f});']
    for pid, d_, pts, ts in (("e", e_d, e_pts, t_email), ("p", p_d, p_pts, t_phone)):
        js += [f'tl.fromTo("#r3-m{pid}", {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: 0.42, ease: "none", immediateRender: false }}, {L(ts):.3f});']
        js += pen_keys(pts, L(ts), 0.42)
        if pid == "e":
            js += [f'tl.to("#r3-pen", {{ x: {p_pts[0][0]}, y: {p_pts[0][1]}, duration: {t_phone - t_email - 0.44:.3f}, ease: "power2.inOut" }}, {L(t_email) + 0.42:.3f});']
    # the pen drifts past the gift card line without stopping, and leaves
    js += [f'tl.to("#r3-pen", {{ x: 1480, y: 500, duration: 0.5, ease: "power2.inOut" }}, {L(t_phone) + 0.45:.3f});',
           f'tl.to("#r3-pen", {{ x: 1640, y: 760, opacity: 0, duration: 0.4, ease: "power2.in" }}, {L(t_phone) + 1.0:.3f});']
    # the miss: a red ring draws around the gift card number
    js += [f'tl.set("#r3-ring", {{ opacity: 1 }}, {L(t_gift):.3f});',
           f'tl.fromTo("#r3-ring path", {{ strokeDashoffset: 1 }}, {{ strokeDashoffset: 0, duration: 0.45, ease: "power2.out", immediateRender: false }}, {L(t_gift):.3f});',
           f'tl.fromTo("#r3-ring", {{ scale: 1.12 }}, {{ scale: 1, duration: 0.45, ease: "power3.out", immediateRender: false }}, {L(t_gift):.3f});']
    # rewind into the right way: the ring and the marks un-draw, then the real take runs from the same frame
    rw = L(t_sky) - 0.32
    js += [f'tl.to("#r3-ring path", {{ strokeDashoffset: 1, duration: 0.18, ease: "power2.in" }}, {rw:.3f});',
           f'tl.to("#r3-mp", {{ strokeDashoffset: 1, duration: 0.16, ease: "power2.in" }}, {rw + 0.08:.3f});',
           f'tl.to("#r3-me", {{ strokeDashoffset: 1, duration: 0.16, ease: "power2.in" }}, {rw + 0.14:.3f});',
           f'tl.set("#r3-still", {{ opacity: 0 }}, {L(t_sky):.3f});']
    # "all four": a count badge lands on each find as Sky Shot outlines it (v6 critic: the voice names three fields)
    for i in range(4):
        tb = t_sky + (2.02 - MS) + 0.3 + i * 0.08          # key-S (clip 2.02) + 0.3 + i * 0.08: the finds light up
        js += [f'tl.set("#r3-n{i + 1}", {{ opacity: 1 }}, {L(tb):.3f});',
               f'tl.fromTo("#r3-n{i + 1}", {{ scale: 0.4 }}, {{ scale: 1, duration: 0.3, ease: "back.out(1.7)", immediateRender: false }}, {L(tb):.3f});']
    js += [f'tl.to(".r3-n", {{ opacity: 0, duration: 0.2, ease: "power2.in" }}, {L(t_sky + (3.56 - MS)) - 0.1:.3f});']
    # the payoff: the redacted capture lifts off the page as a screenshot card, and the live page underneath (the real
    # app, unredacted) goes dark. After the capture the data never shows again (v6 critic #1: it was dimmed, readable).
    t_close = t_sky + (4.68 - MS)                          # the overlay closes at clip 4.70
    t_paste = t_jump + (6.54 - MB)                         # Ctrl+V in the chat (clip 6.54): the image lands there
    # ...and it is the carrier: it shrinks and flies into the chat on the paste, the real pasted image takes over
    js += [f'tl.set("#r3-card", {{ opacity: 1 }}, {L(t_close):.3f});',
           f'tl.fromTo("#r3-card", {{ scale: 1 }}, {{ scale: 0.96, duration: 0.15, ease: "power3.out", immediateRender: false }}, {L(t_close) + 0.03:.3f});',
           f'tl.to("#r3-card", {{ x: 764, y: 402, scale: 0.16, duration: 0.4, ease: "power3.in" }}, {L(t_paste) - 0.4:.3f});',
           f'tl.to("#r3-card", {{ opacity: 0, duration: 0.12, ease: "none" }}, {L(t_paste) - 0.1:.3f});',
           f'tl.fromTo("#r3-card", {{ boxShadow: "0 0 0 0 rgba(0,0,0,0)" }}, {{ boxShadow: "0 30px 80px 0 rgba(0,0,0,0.55)", duration: 0.55, ease: "power3.out", immediateRender: false }}, {L(t_close) + 0.03:.3f});',
           f'tl.to(".r3-dim", {{ opacity: 1, duration: 0.35, ease: "power2.out" }}, {L(t_close):.3f});']
    js += exit_js("card", "#r3-shot", dur)
    body = f"""    <div class="shot" id="r3-shot">
      <div class="cam" id="r3-cam">
        <video id="r3-v" class="clip" src="assets/footage/redact.mp4" data-start="{L(t_sky)}" data-duration="{t_jump - t_sky:.3f}" data-media-start="{MS}" muted playsinline></video>
        <video id="r3-v2" class="clip" src="assets/footage/redact.mp4" data-start="{L(t_jump)}" data-duration="{dur - L(t_jump):.3f}" data-media-start="{MB}" muted playsinline></video>
        <img id="r3-still" class="full" src="assets/footage/redact-clean.png" alt="" />
        <svg id="r3-ink" viewBox="0 0 1920 1080" width="1920" height="1080">
          <path id="r3-me" pathLength="1" d="{e_d}" />
          <path id="r3-mp" pathLength="1" d="{p_d}" />
        </svg>
        <svg id="r3-ring" viewBox="0 0 1920 1080" width="1920" height="1080"><path pathLength="1" d="M1468,470 C1470,440 1350,452 1300,454 C1240,456 1196,462 1196,486 C1196,512 1262,516 1330,515 C1400,514 1468,508 1466,480 C1464,462 1440,452 1418,449" /></svg>
        <div id="r3-dim" class="r3-dim"></div>
        <div class="r3-dim" style="left:1902px;width:18px"></div>
        <div class="r3-dim" style="left:1530px;width:372px;top:1041px;height:39px"></div>
        <img id="r3-card" src="assets/footage/redact-shot.png" alt="" />
        {"".join(f'<b class="r3-n" id="r3-n{i + 1}" style="top:{y - 17}px">{i + 1}</b>' for i, y in enumerate((414, 450, 486, 522)))}
        <svg id="r3-pen" viewBox="0 0 64 64" width="64" height="64"><g transform="rotate(-38 32 32)"><rect x="25" y="4" width="15" height="40" rx="4" fill="#2b2f33" /><rect x="25" y="16" width="15" height="6" fill="#ff6b3d" /><path d="M25 44 L40 44 L35 56 L30 56 Z" fill="#1a1c1f" /><rect x="30" y="55" width="5" height="5" fill="#000" /></g></svg>
      </div>
      {BRACKETS}
    </div>"""
    css = """
    #r3-ink, #r3-ring { position: absolute; left: 0; top: 0; overflow: visible; }
    #r3-ink path { fill: none; stroke: #111214; stroke-width: 24; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 1 1; stroke-dashoffset: 1; opacity: 0.97; }
    #r3-ring { opacity: 0; transform-origin: 1332px 484px; }
    #r3-ring path { fill: none; stroke: #ff4d4f; stroke-width: 6; stroke-linecap: round; stroke-dasharray: 1 1; stroke-dashoffset: 1; filter: drop-shadow(0 0 6px rgba(255, 77, 79, 0.35)); }
    .r3-dim { position: absolute; left: 0; top: 0; width: 1530px; height: 1080px; background: #0f0f10; opacity: 0; }   /* opaque (at 0.9 the data was still faintly readable), the stage ground's colour */
    #r3-card { position: absolute; left: 404px; top: 320px; width: 1104px; height: 476px; opacity: 0; transform-origin: 50% 50%;
      outline: 3px solid #ffffff; border-radius: 4px; }
    .r3-n { position: absolute; left: 1466px; width: 34px; height: 34px; border-radius: 50%; background: #ffc56b; color: #1a1408;
      font: 800 21px/34px "Nunito", sans-serif; text-align: center; opacity: 0; box-shadow: 0 4px 12px rgba(0,0,0,0.3); }
    #r3-pen { position: absolute; left: -48px; top: -53px; opacity: 0; }
"""
    write("r3", comp("r3", dur, body, css, js))
    return ("r3", t0, dur)


# ------------------------------------------------------------------ shared: one footage shot inside a multi-shot scene
def shot(cid, sid, clip, a, b, media, cam, entry, exit_, t0, over="", vid_extra=""):
    """A real take in a camera rig, visible over film time [a, b) inside scene cid that starts at film t0."""
    L = lambda x: round(x - t0, 3)
    sel = f"#{sid}"
    js = [f'tl.set("{sel}", {{ opacity: 0 }}, 0);', f'tl.set("{sel}", {{ opacity: 1 }}, {L(a)});'] if a > t0 + 0.01 else []
    js += cam_js(f"#{sid}-cam", cam, t0)
    js += [k.replace(", 0);", f", {L(a)});") if k.endswith(", 0);") else k for k in entry_js(entry, sel)]
    js += [k for k in exit_js(exit_, sel, L(b))]
    if b < 9999:
        js.append(f'tl.set("{sel}", {{ opacity: 0 }}, {L(b)});')
    html = f"""    <div class="shot" id="{sid}">
      <div class="cam" id="{sid}-cam">
        <video id="{sid}-v" class="clip" src="assets/footage/{clip}.mp4" data-start="{L(a)}" data-duration="{round(b - a, 3)}" data-media-start="{media}" muted playsinline{vid_extra}></video>
        {over}
      </div>
      {BRACKETS}
    </div>"""
    return html, js


# ------------------------------------------------------------------ r5: everyday montage (quote, book, menu)
def r5():
    t0 = TL["lines"][9]["start"]             # 29.93 "And grabbing text works on anything you can see"
    t1 = TL["lines"][11]["start"]            # 38.17 "At work, too"
    dur = round(t1 - t0, 3)
    COPY = {"quote": 2.74, "book": 3.04, "menu": 3.04}   # copy-all, in clip time
    # v6.1: the book cut lands on "a book title" (v6 critic: it came under "A quote off a photo"), which also holds
    # the quote's Copied result for a full second
    t_q, t_b, t_m = t0, word(11, "book") - 0.33, word(11, "that")   # 33.60
    want = {"quote": word(11, "quote") - 0.05, "book": word(11, "title") + 0.08, "menu": word(11, "grab")}
    med = {k: round(max(0.0, COPY[k] - (want[k] - st)), 2) for k, st in (("quote", t_q), ("book", t_b), ("menu", t_m))}
    med["book"] = 1.25          # the book's T lands on "book", its panel on "title"; the cut comes before Copy all
    clip_dur = {k: json.load(open(os.path.join(ROOT, "assets", "footage", "clips.json")))[k]["dur"] for k in ("quote", "book", "menu")}
    quote_end = t_q + (clip_dur["quote"] - med["quote"])
    menu_end = t_m + (clip_dur["menu"] - med["menu"])
    # cameras keep Sky Shot's hint bar out of frame (the caption owns the top) and its toolbar and panel in
    parts = [
        shot("r5", "r5-q", "quote", t_q, t_b, med["quote"], [(t_q, 1.2, 1000, 530, 0, ""), (t_q + 0.4, 1.26, 1010, 525, t_b - t_q - 0.4, "sine.inOut")], "card", "whip", t0),
        shot("r5", "r5-b", "book", t_b, t_m, med["book"], [(t_b, 1.3, 960, 480, 0, ""), (t_b, 1.34, 960, 480, t_m - t_b, "sine.inOut")], "whip", "whip", t0),
        shot("r5", "r5-m", "menu", t_m, t1, med["menu"], [(t_m, 1.3, 900, 588, 0, ""), (t_m, 1.36, 890, 600, min(2.4, menu_end - t_m), "sine.inOut")], "whip", "card", t0),
    ]
    body = "\n".join(h for h, _ in parts) + '\n    <div id="r5-date"><b>Oct 12</b> · Rome</div>'
    js = [k for _, j in parts for k in j]
    # the quote clip ends before the book cut: hold its last frame (Copied)
    if quote_end < t_b:
        body = body.replace('<video id="r5-q-v"', '<img id="r5-q-last" class="full" src="assets/footage/quote-last.png" alt="" />\n        <video id="r5-q-v"')
        body = body.replace(f'data-duration="{round(t_b - t_q, 3)}" data-media-start="{med["quote"]}"', f'data-duration="{round(quote_end - t_q - 0.02, 3)}" data-media-start="{med["quote"]}"')
    # the menu clip ends before the scene: Esc, and the photo itself is back, clean, "Trattoria da Lucia" readable,
    # under "You'll want it later" (Gemini: the T panel hid the name the History search finds later)
    if menu_end < t1:
        body = body.replace('<video id="r5-m-v"', '<img id="r5-m-last" class="full" src="assets/footage/menu-clean.png" alt="" />\n        <video id="r5-m-v"')
        body = body.replace(f'data-duration="{round(t1 - t_m, 3)}" data-media-start="{med["menu"]}"', f'data-duration="{round(menu_end - t_m, 3)}" data-media-start="{med["menu"]}"')
        js += cam_js("#r5-m-cam", [(menu_end, 1.45, 960, 600, 0, ""), (menu_end, 1.62, 960, 590, t1 - menu_end, "sine.out")], t0)
    js += [f'tl.fromTo("#r5-date", {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power4.out", immediateRender: false }}, {round(word(11, "trip") - t0, 3)});',
           f'tl.to("#r5-date", {{ opacity: 0, duration: 0.2, ease: "power2.in" }}, {dur - 0.7:.3f});']
    css = """
    #r5-date { position: absolute; left: 96px; top: 84px; padding: 14px 26px; border-radius: 18px; background: rgba(16, 22, 24, 0.9);
      color: #fff; font: 700 38px/1 "Nunito", sans-serif; opacity: 0; box-shadow: 0 12px 30px rgba(0,0,0,0.3); }
    #r5-date b { color: #ffc56b; font-weight: 800; }
"""
    write("r5", comp("r5", dur, body, css, js))
    print("  montage media offsets", med, "menu clip ends", round(menu_end, 2))
    return ("r5", t0, dur)


# ------------------------------------------------------------------ r8: the old way for long pages (six pieces)
WALL = "linear-gradient(160deg, #efe9df 0%, #e4ddd1 45%, #d6cdbf 100%)"


def r8():
    t0 = TL["lines"][12]["start"]            # 45.53 "Ever screenshot a long page in six pieces?"
    t1 = word(14, "press")                   # 48.25
    dur = round(t1 - t0, 3)
    # a messy pile of six viewport screenshots of the same page (real crops of the stitched result, uneven steps)
    spots = [(250, 150, -4), (720, 110, 2.5), (1190, 170, -1.5), (330, 540, 3), (800, 590, -2.5), (1270, 520, 4)]
    cards, js = [], ["tl.set('.r8-c', { opacity: 0 });"]
    for i, (x, y, r) in enumerate(spots, 1):
        cards.append(f'      <div class="r8-c" id="r8-c{i}" style="left:{x}px;top:{y}px;transform:rotate({r}deg)"><img src="assets/footage/pieces/piece{i}.png" alt="" /><p>Screenshot ({i}).png</p></div>')
    gaps = [0.0, 0.16, 0.135, 0.115, 0.1, 0.085]   # an accelerating cascade (waterfall entry), binary on
    t = 0.18
    for i, gp in enumerate(gaps, 1):
        t += gp
        js += [f'tl.set("#r8-c{i}", {{ opacity: 1 }}, {t:.3f});',
               f'tl.fromTo("#r8-c{i}", {{ y: 70 }}, {{ y: 0, duration: 0.2, ease: "power4.out", immediateRender: false }}, {t:.3f});']
    # the gap nobody notices: piece 3 and piece 4 don't meet (a red seam marks it on "pieces")
    js += entry_js("card", "#r8-shot") + exit_js("whip", "#r8-shot", dur)
    body = f"""    <div class="shot" id="r8-shot">
      <div class="r8-wall"></div>
{chr(10).join(cards)}
      {BRACKETS}
    </div>"""
    css = f"""
    .r8-wall {{ position: absolute; inset: 0; background: {WALL}; }}
    .r8-c {{ position: absolute; width: 420px; padding: 10px 10px 0; background: #fff; border-radius: 10px; box-shadow: 0 18px 40px rgba(40, 30, 20, 0.28); }}
    .r8-c img {{ display: block; width: 400px; height: 208px; object-fit: cover; object-position: top; border-radius: 4px; }}
    .r8-c p {{ font: 600 19px/1 "Inter", sans-serif; color: #5a5148; padding: 10px 2px 12px; }}
    #r8-gap {{ position: absolute; left: 1150px; top: 448px; width: 260px; height: 0; border-top: 5px dashed #ff4d4f; opacity: 0; transform-origin: 0 50%; }}
"""
    write("r8", comp("r8", dur, body, css, js, ground="#d6cdbf"))
    return ("r8", t0, dur)


# ------------------------------------------------------------------ r9: scrolling capture -> one image -> pages, chats, documents
def r9():
    t0 = word(14, "press")                   # 48.25
    t1 = TL["lines"][14]["start"]            # 56.85 "Now, remember that menu?"
    dur = round(t1 - t0, 3)
    KEY_L, STITCHED = 2.44, 5.8              # scroll.mp4 clip time
    med = round(KEY_L - (word(14, "l") + 0.05 - t0), 2)
    t_end = t0 + (STITCHED + 0.08 - med)     # cut on the stitched mark: the result lands on "one image"
    L = lambda x: round(x - t0, 3)
    IW, IH = 1919, 6253
    top0 = 990 - IH
    s0, c0 = 1.17, (960, 505)
    tx0, ty0 = clamp(s0, *c0)
    s1 = 880 / IH
    tx1, ty1 = 960 - s1 * IW / 2, 500 - s1 * (top0 + IH / 2)
    t_list = word(14, "web")                 # 53.89: web pages, chats, documents
    # the page slides into the left slot; a stitched chat and a stitched document arrive beside it (real Sky Shot output)
    slots = {"page": 560, "chat": 960, "doc": 1360}
    js = entry_js("whip", "#r9-shot")
    js += cam_js("#r9-cam", [(t0, 1.14, 960, 505, 0, ""), (t0, 1.17, 960, 505, t_end - t0, "sine.inOut")], t0)
    js += [f'tl.set("#r9-res", {{ opacity: 1 }}, {L(t_end):.3f});',
           f'tl.set("#r9-pcam", {{ x: {tx0}, y: {ty0}, scale: {s0} }}, 0);',
           f'tl.to("#r9-last", {{ opacity: 0, duration: 0.35, ease: "power1.out" }}, {L(t_end) + 0.05:.3f});',
           f'tl.to("#r9-pcam", {{ x: {tx1:.1f}, y: {ty1:.1f}, scale: {s1:.5f}, duration: 1.2, ease: "expo.inOut" }}, {L(t_end) + 0.05:.3f});',
           f'tl.fromTo("#r9-dim", {{ opacity: 0, x: 120 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power3.out", immediateRender: false }}, {L(t_end) + 0.85:.3f});',
           f'tl.to("#r9-dim", {{ opacity: 0, duration: 0.2, ease: "power2.in" }}, {L(t_list) - 0.3:.3f});',
           # nudge curve (slow-fast-slow) into the left slot: 10% / 65% / 25% of the travel
           # absolute targets (relative "-=" values capture their base at init and fight the previous writer)
           f'tl.to("#r9-pcam", {{ x: {tx1 - (960 - slots["page"]) * 0.10:.1f}, duration: 0.12, ease: "power3.in" }}, {L(t_list) - 0.2:.3f});',
           f'tl.to("#r9-pcam", {{ x: {tx1 - (960 - slots["page"]) * 0.75:.1f}, duration: 0.11, ease: "none" }}, {L(t_list) - 0.08:.3f});',
           f'tl.to("#r9-pcam", {{ x: {tx1 - (960 - slots["page"]):.1f}, duration: 0.38, ease: "power4.out" }}, {L(t_list) + 0.03:.3f});']
    for i, (k, w) in enumerate((("chat", "chats"), ("doc", "documents"))):
        tt = L(word(14, w)) - 0.1
        js += [f'tl.set("#r9-{k}", {{ opacity: 1 }}, {tt:.3f});',
               f'tl.fromTo("#r9-{k}", {{ y: 80 }}, {{ y: 0, duration: 0.24, ease: "power4.out", immediateRender: false }}, {tt:.3f});']
    js += [f'tl.set(".r9-tag", {{ opacity: 0 }}, 0);']
    for k, w in (("page", "web"), ("chat", "chats"), ("doc", "documents")):
        js += [f'tl.set("#r9-t{k}", {{ opacity: 1 }}, {L(word(14, w)):.3f});']
    # the three results keep moving under the last words: a slow push in (Gemini: a 1.5 s still hold)
    tp = L(word(14, "documents")) + 0.3
    js += [f'tl.fromTo("#r9-res", {{ scale: 1 }}, {{ scale: 1.045, duration: {dur - 0.62 - tp:.3f}, ease: "sine.inOut", immediateRender: false }}, {tp:.3f});']
    js += exit_js("card", "#r9-shot", dur)
    tall = lambda k, src, w: (f'<div class="r9-tall" id="r9-{k}" style="left:{slots[k] - w / 2:.0f}px;width:{w:.0f}px">'
                              f'<img src="{src}" alt="" /></div>')
    body = f"""    <div class="shot" id="r9-shot">
      <div class="r9-wall"></div>
      <div class="cam" id="r9-cam">
        <video id="r9-v" class="clip" src="assets/footage/scroll.mp4" data-start="0" data-duration="{L(t_end):.3f}" data-media-start="{med}" muted playsinline></video>
      </div>
      <div id="r9-res">
        <div id="r9-pcam">
          <img id="r9-last" src="assets/footage/scroll-stitched.png" alt="" />
          <img id="r9-page" src="assets/footage/scroll-result.png" alt="" />
          <div id="r9-dim">One image<small>6,253 px tall</small></div>
        </div>
        {tall("chat", "assets/footage/chat-result.png", 300)}
        {tall("doc", "assets/footage/notes-result.png", 300)}
        <b class="r9-tag" id="r9-tpage" style="left:{slots['page'] - 150}px">Web page</b>
        <b class="r9-tag" id="r9-tchat" style="left:{slots['chat'] - 150}px">Chat</b>
        <b class="r9-tag" id="r9-tdoc" style="left:{slots['doc'] - 150}px">Document</b>
      </div>
      {BRACKETS}
    </div>"""
    css = f"""
    .r9-wall {{ position: absolute; inset: 0; background: {WALL}; }}
    #r9-res {{ position: absolute; inset: 0; opacity: 0; background: {WALL}; transform-origin: 960px 520px; }}
    #r9-pcam {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; transform-origin: 0 0; }}
    #r9-last {{ position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; }}
    #r9-page {{ position: absolute; left: 0; top: {top0}px; width: {IW}px; height: {IH}px; border-radius: 6px;
      box-shadow: 0 0 0 1px rgba(30, 40, 44, 0.1), 0 40px 120px rgba(40, 30, 20, 0.28); }}
    #r9-dim {{ position: absolute; left: {IW + 90}px; top: {top0 + IH / 2 - 260}px; font: 600 300px/1 "Inter", sans-serif; color: #2a2f2c; white-space: nowrap; opacity: 0; letter-spacing: -0.02em; }}
    #r9-dim small {{ display: block; font-size: 190px; color: #7a6f60; margin-top: 60px; }}
    .r9-tall {{ position: absolute; top: 60px; height: 880px; opacity: 0; display: flex; justify-content: center; }}
    .r9-tall img {{ height: 880px; width: auto; border-radius: 6px; box-shadow: 0 0 0 1px rgba(30, 40, 44, 0.1), 0 30px 80px rgba(40, 30, 20, 0.25); }}
    .r9-tag {{ position: absolute; top: 966px; width: 300px; text-align: center; font: 800 30px/1 "Nunito", sans-serif; color: #2a2f2c; }}
"""
    write("r9", comp("r9", dur, body, css, js, ground="#d6cdbf"))
    return ("r9", t0, dur)


SCENES = [r3, r5, r8, r9]

if __name__ == "__main__":
    hosts = [f() for f in SCENES]
    json.dump(hosts, open(os.path.join(ROOT, "story-v6", "hosts.json"), "w"), indent=1)
