#!/usr/bin/env python3
"""Online-webinar set: Presenter + Slides layouts based on layout F, each with a subtitle area.

Run:  python3 webinar.py [A B ...]   -> png/webinar/*.png (+ preview/)
The subtitle box in the overlay is empty; in OBS put a Text source (or a caption
plugin's output) inside it. Previews show sample subtitle text.
"""
import build as b

C = b.C
ONLINE = "Online · Live Webinar"
SAMPLE = "So the key idea is that agents can plan several steps ahead and use tools on their own."
ITER = []


def sub_box(x, y, w, h, r=14, tag=True):
    """Dark glass box that holds the subtitles (drawn into the overlay)."""
    t = (f'<div class="eyebrow" style="position:absolute;left:18px;top:-11px;font-size:11px;letter-spacing:.2em;'
         f'padding:3px 10px;border-radius:999px;background:var(--brown);color:var(--cream);'
         f'border:1.5px solid rgba(249,239,209,.25)">CC · Subtitles</div>') if tag else ""
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r}px;'
            f'background:rgba(24,12,9,.78);border:1.5px solid rgba(249,239,209,.16);'
            f'box-shadow:0 8px 28px rgba(0,0,0,.35)">{t}</div>')


SAMPLE2 = ("So the key idea is that agents can plan several steps ahead and use tools on their own, "
           "and then check their results before they move on to the next step.")


def sub_text(x, y, w, h, size=30, lines=1, align="center", text=None):
    """Sample subtitle text for previews only."""
    return (f'<div class="abs" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:flex;align-items:center;'
            f'justify-content:{align};padding:0 36px;box-sizing:border-box;text-align:{align};font-size:{size}px;'
            f'font-weight:600;line-height:1.3;color:#fff;-webkit-line-clamp:{lines}">{text or SAMPLE}</div>')


def brand(x, y, w, logo=92, t1=64, t2=34, theme=18, info=True):
    return f'''{b.logo(x, y, logo)}
<div class="abs" style="left:{x}px;top:{y + round(logo * .85)}px;width:{w}px">
  <div style="font-size:{t1}px;font-weight:800;line-height:.88;letter-spacing:-.03em">{C['title1']}</div>
  <div style="font-size:{t2}px;font-weight:800;line-height:1.05;letter-spacing:-.015em;margin-top:6px;white-space:nowrap">{C['title2']}</div>
  <div style="font-size:{theme}px;font-weight:500;color:var(--tan);margin-top:10px;white-space:nowrap">{C['theme']}</div>
  <div class="eyebrow" style="font-size:14px;margin-top:12px">{C['date']}</div>
</div>''' + (f'''
<div class="abs" style="left:{x}px;top:{y + round(logo * .85) + 176}px;width:{w - 6}px;border-top:1.5px solid rgba(249,239,209,.18);padding-top:10px;font-size:15px;font-weight:600;line-height:1.55;color:var(--cream)">
  <div>{C['site']}</div>
</div>''' if info else "")


def base(holes, glass, canvas_top, edge, sponsor_top, sponsor_h=76, k=1.22):
    mtn = edge is not None
    return f"""
{f'<div class="abs" style="left:0;right:0;top:{canvas_top}px;bottom:0;background:var(--color-canvas)"></div>' if mtn else ''}
<div class="abs{' edge-bottom' if mtn else ''}" style="left:0;top:0;width:1920px;height:1080px;--edge-size:{edge or 0}px">
  <div class="mask" style="{b.mask(holes)}">
    <div class="hero deep"></div>
    {''.join(f'<div class="glass" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>' for x, y, w, h in glass)}
  </div>
</div>
{''.join(b.frame(*hh) for hh in holes)}
<div class="abs" style="left:0;top:{sponsor_top}px;width:1920px;height:{sponsor_h}px;display:flex;align-items:center;justify-content:center">{b.sponsor_row(k)}</div>
"""


def ph(SL, CAM):
    return b.ph(*SL[:4], "Slides", 16) + b.ph(*CAM[:4], "Presenter cam", 16)


# ---- A: F, slides a bit smaller, subtitle bar under the slides ----
SL, CAM, SUB = (24, 24, 1312, 738, 16), (1360, 24, 536, 402, 16), (24, 782, 1312, 84)
ITER.append(("A-under-slides",
             base([SL, CAM], [(1360, 446, 536, 420)], 996, 84, 892, 70, 1.18)
             + sub_box(*SUB) + brand(1392, 474, 480),
             (ph(SL, CAM), sub_text(*SUB, size=30)),
             "Like F, with the slides slightly smaller so a subtitle bar fits right under them. "
             "The camera and brand panel on the right grow to match the column."))

# ---- B: F geometry, full-width subtitle bar above the sponsors ----
SL, CAM, SUB = (24, 24, 1344, 756, 16), (1392, 24, 504, 378, 16), (24, 800, 1872, 80)
ITER.append(("B-full-width",
             base([SL, CAM], [(1392, 426, 504, 354)], 1010, 66, 900, 68, 1.12)
             + sub_box(*SUB) + brand(1422, 452, 450),
             (ph(SL, CAM), sub_text(*SUB, size=32)),
             "Same slides and camera as F, with one wide subtitle bar across the whole screen above the sponsors. "
             "Long lines fit on one row; the mountains are smaller to make room."))

# ---- C: exactly F, subtitles laid over the bottom of the slides ----
SL, CAM, SUB = (24, 24, 1344, 756, 16), (1392, 24, 504, 378, 16), (64, 664, 1264, 92)
ITER.append(("C-over-slides",
             base([SL, CAM], [(1392, 426, 504, 354)], 970, 106, 852)
             + sub_box(*SUB, r=12, tag=False) + brand(1422, 452, 450),
             (ph(SL, CAM), sub_text(*SUB, size=32)),
             "Exactly F, with a translucent subtitle box floating over the bottom of the slides, like TV captions. "
             "Keeps the biggest slides; covers the bottom strip of each slide."))

# ---- D: F, the brand panel becomes a live transcript panel ----
SL, CAM, SUB = (24, 24, 1344, 756, 16), (1392, 24, 504, 378, 16), (1392, 426, 504, 354)
ITER.append(("D-transcript-panel",
             base([SL, CAM], [], 970, 106, 852)
             + sub_box(*SUB, tag=True)
             + b.logo(1408 + 504 - 92, 426 + 354 - 64, 56, extra="opacity:.9"),
             (ph(SL, CAM), sub_text(1392, 446, 504, 270, size=27, lines=5, align="left")),
             "Like F, but the brand panel under the camera turns into a transcript box that holds three to five lines of "
             "subtitles. Slides stay full size; the WSS logo sits small in the box's corner."))

# ---- E: H-style centred layout, subtitle bar between the videos and the sponsors ----
SL, CAM, SUB = (24, 40, 1344, 756, 16), (1392, 40, 504, 378, 16), (24, 816, 1872, 76)
ITER.append(("E-centred-bar",
             base([SL, CAM], [(1392, 442, 504, 354)], 1030, 48, 914, 62, 1.08)
             + sub_box(*SUB) + brand(1422, 468, 450),
             (ph(SL, CAM), sub_text(*SUB, size=31)),
             "F's sizes with the low sponsors and small mountains of H, and a full-width subtitle bar between the videos "
             "and the sponsors."))


# ---- F: like B, no mountains, sponsors at the bottom, three-line subtitles ----
SAMPLE3 = SAMPLE2 + " That loop of planning, acting and checking is what we mean by a super-agentic system today, and in the rest of this talk we will look at how to build one step by step."
SL, CAM, SUB = (24, 24, 1344, 756, 16), (1392, 24, 504, 378, 16), (24, 798, 1872, 136)
ITER.append(("F-three-lines",
             base([SL, CAM], [(1392, 426, 504, 354)], None, None, 958, 76, 1.22)
             + sub_box(*SUB, tag=False) + brand(1422, 452, 450),
             (ph(SL, CAM), sub_text(*SUB, size=30, lines=3, text=SAMPLE3)),
             "Based on B with the white mountains removed, the sponsors moved down to the bottom of the screen, "
             "and a taller full-width subtitle bar that holds three lines."))

# ---- G: host + speaker cameras side by side, subtitles (online day) ----
HOST, SPK, SUB = (24, 24, 924, 520, 16), (972, 24, 924, 520, 16), (24, 798, 1872, 136)


def cam_tag(x, y, t):
    return (f'<div class="abs eyebrow" style="left:{x}px;top:{y}px;font-size:14px;letter-spacing:.2em;padding:7px 16px;'
            f'border-radius:999px;background:var(--brown);color:var(--cream);border:1.5px solid rgba(249,239,209,.3)">{t}</div>')


ITER.append(("G-host-speaker",
             base([HOST, SPK], [(24, 568, 1872, 206)], None, None, 958, 76, 1.22)
             + sub_box(*SUB, tag=False)
             + cam_tag(48, 486, "Host") + cam_tag(996, 486, "Speaker")
             + b.logo(64, 608, 126)
             + f'''<div class="abs" style="left:230px;top:600px;width:1000px">
  <div style="display:flex;align-items:baseline;gap:18px;white-space:nowrap">
    <span style="font-size:72px;font-weight:800;line-height:1;letter-spacing:-.03em">{C['title1']}</span>
    <span style="font-size:48px;font-weight:800;line-height:1;letter-spacing:-.015em">{C['title2']}</span></div>
  <div style="font-size:24px;font-weight:500;color:var(--tan);margin-top:14px">{C['theme']}</div>
</div>
<div class="abs" style="right:64px;top:600px;width:auto;text-align:right;border-left:1.5px solid rgba(249,239,209,.18);padding-left:28px">
  <div class="eyebrow" style="font-size:16px">{C['date']}</div>
  <div style="font-size:22px;font-weight:700;margin-top:14px">{C['site']}</div>
  <div style="font-size:18px;font-weight:500;color:var(--tan);margin-top:6px">{C['social']} · {C['email']}</div>
</div>''',
             (b.ph(*HOST[:4], "Host cam", 16) + b.ph(*SPK[:4], "Speaker cam", 16),
              sub_text(*SUB, size=30, lines=3, text=SAMPLE3)),
             "For the online day: host and speaker cameras side by side (each 924×520), a wide WSS-11 panel under them, "
             "and F's three-line subtitle bar and bottom sponsors. Host 924×520 at x 24, y 24; speaker 924×520 at x 972, y 24; "
             "subtitles 1872×136 at x 24, y 798."))

# ---- H: slides only + subtitles (online day) ----
SL, SUB = (24, 24, 1344, 756, 16), (24, 798, 1872, 136)
ITER.append(("H-slides-only",
             base([SL], [(1392, 24, 504, 756)], None, None, 958, 76, 1.22)
             + sub_box(*SUB, tag=False)
             + b.logo(1432, 92, 150)
             + f'''<div class="abs" style="left:1432px;top:262px;width:440px">
  <div style="font-size:112px;font-weight:800;line-height:.88;letter-spacing:-.03em">{C['title1']}</div>
  <div style="font-size:42px;font-weight:800;line-height:1.08;letter-spacing:-.015em;margin-top:14px">Winter Seminar<br>Series</div>
  <div style="font-size:22px;font-weight:500;color:var(--tan);margin-top:22px;line-height:1.35;text-wrap:balance">{C['theme']}</div>
  <div class="eyebrow" style="font-size:15px;margin-top:26px">{C['date']}</div>
</div>
<div class="abs" style="left:1432px;top:668px;width:430px;border-top:1.5px solid rgba(249,239,209,.18);padding-top:14px;font-size:18px;font-weight:600;line-height:1.6">
  <div>{C['site']}</div><div style="color:var(--tan);font-weight:500">{C['social']}</div>
</div>''',
             (b.ph(*SL[:4], "Slides", 16), sub_text(*SUB, size=30, lines=3, text=SAMPLE3)),
             "For the online day: F with the camera removed. Slides stay 1344×756 at x 24, y 24; the whole right column "
             "becomes a tall WSS-11 panel. Same three-line subtitle bar (1872×136 at x 24, y 798) and bottom sponsors."))


# ---- I: like G, no WSS-11 panel, taller cameras ----
HOST, SPK, SUB = (24, 24, 924, 750, 16), (972, 24, 924, 750, 16), (24, 798, 1872, 136)
ITER.append(("I-host-speaker-tall",
             base([HOST, SPK], [], None, None, 958, 76, 1.22)
             + sub_box(*SUB, tag=False)
             + cam_tag(48, 716, "Host") + cam_tag(996, 716, "Speaker"),
             (b.ph(*HOST[:4], "Host cam", 16) + b.ph(*SPK[:4], "Speaker cam", 16),
              sub_text(*SUB, size=30, lines=3, text=SAMPLE3)),
             "Like G with the WSS-11 panel removed and the host and speaker cameras made taller to fill the space "
             "(each 924×750, not 16:9: crop the camera to fill). Host at x 24, y 24; speaker at x 972, y 24; "
             "subtitles 1872×136 at x 24, y 798."))


# ---- J: like I, without the Host / Speaker labels ----
ITER.append(("J-two-cams-no-labels",
             base([HOST, SPK], [], None, None, 958, 76, 1.22) + sub_box(*SUB, tag=False),
             (b.ph(*HOST[:4], "Camera 1", 16) + b.ph(*SPK[:4], "Camera 2", 16),
              sub_text(*SUB, size=30, lines=3, text=SAMPLE3)),
             "Same as I without the Host and Speaker labels. Two cameras, each 924×750, at x 24, y 24 and x 972, y 24; "
             "subtitles 1872×136 at x 24, y 798."))


# ---- K: like H, no WSS-11 panel, 16:9 slides centred, subtitles ----
SLK, SUB = (288, 24, 1344, 756, 16), (24, 798, 1872, 136)
ITER.append(("K-slides-centred",
             base([SLK], [], None, None, 958, 76, 1.22) + sub_box(*SUB, tag=False),
             (b.ph(*SLK[:4], "Slides", 16), sub_text(*SUB, size=30, lines=3, text=SAMPLE3)),
             "Like H without the WSS-11 panel: 16:9 slides (1344×756) centred at x 288, y 24, with the three-line "
             "subtitle bar (1872×136 at x 24, y 798) and sponsors at the bottom."))

# ---- L: like K without subtitles, bigger centred slides ----
SLL = (160, 28, 1600, 900, 16)
ITER.append(("L-slides-centred-no-subs",
             base([SLL], [], None, None, 958, 76, 1.22),
             (b.ph(*SLL[:4], "Slides", 16), ""),
             "Like K without the subtitle bar, so the 16:9 slides grow to 1600×900, centred at x 160, y 28, with the "
             "sponsors at the bottom."))


def main():
    sd = b.ROOT / "scenes"
    pd = b.ROOT / "png" / "webinar"
    (pd / "preview").mkdir(parents=True, exist_ok=True)
    only = b.sys.argv[1:]
    for name, body, phs, _desc in ITER:
        if only and not any(name.startswith(o) for o in only):
            continue
        stem = f"webinar-02-{name}"
        (sd / f"{stem}.html").write_text(b.page(body, False), encoding="utf-8")
        (sd / f"{stem}.preview.html").write_text(b.page(phs[0] + body + phs[1], False), encoding="utf-8")
        b.render(sd / f"{stem}.html", pd / f"{stem}.png")
        b.render(sd / f"{stem}.preview.html", pd / "preview" / f"{stem}.png")
        print("rendered", name)


if __name__ == "__main__":
    main()
