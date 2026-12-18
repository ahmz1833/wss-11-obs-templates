#!/usr/bin/env python3
"""Alternative layouts for the no-fields Presenter + Slides scene (02).

Run:  python3 iterations_02.py      -> png/no-fields/02-iterations/*.png (+ preview/)
"""
import build as b

C = b.C
SP = lambda n, h, k=1.0: f'<img src="../assets/sponsors/{n}.svg" style="height:{round(h*k)}px;display:block">'


def label(t, k=1.0, color="var(--tan)"):
    return (f'<span class="eyebrow" style="font-size:{round(13*k)}px;letter-spacing:.18em;'
            f'white-space:nowrap;color:{color}">{t}</span>')


def row(items, k=1.0, gap=30, lab=None, justify="flex-start", lab_color="var(--tan)"):
    return (f'<div style="display:flex;align-items:center;justify-content:{justify};gap:{round(gap*k)}px">'
            + (label(lab, k, lab_color) if lab else "") + "".join(SP(n, h, k) for n, h in items) + "</div>")


def sponsor_grid(k=1.0, cols=2, cell_h=58):
    n_sp = len(b.SPONSORS)
    span = lambda i: "grid-column:1/-1;" if (n_sp % cols and i == n_sp - 1) else ""
    cells = "".join(f'<div style="{span(i)}height:{round(cell_h*k)}px;display:flex;align-items:center;justify-content:center">'
                    f'{SP(n, h, k)}</div>' for i, (n, h) in enumerate(b.SPONSORS))
    return (f'<div style="display:flex;flex-direction:column;align-items:center;gap:{round(14*k)}px">'
            f'{label("Hosted by", k)}{row(b.HOSTS, k, 34, justify="center")}'
            f'<div style="width:70%;height:1.5px;background:rgba(249,239,209,.18);margin:{round(8*k)}px 0"></div>'
            f'{label("Sponsored by", k)}'
            f'<div style="display:grid;grid-template-columns:repeat({cols},1fr);column-gap:{round(30*k)}px;row-gap:{round(6*k)}px;width:100%">{cells}</div>'
            '</div>')


def brand_stack(x, y, w, big=92, mid=40, small=20):
    return f'''<div class="abs" style="left:{x}px;top:{y}px;width:{w}px">
  <div style="font-size:{big}px;font-weight:800;line-height:.88;letter-spacing:-.03em">{C['title1']}</div>
  <div style="font-size:{mid}px;font-weight:800;line-height:1.05;letter-spacing:-.015em;margin-top:6px;white-space:nowrap">{C['title2']}</div>
  <div style="font-size:{small}px;font-weight:500;line-height:1.35;color:var(--tan);margin-top:16px;text-wrap:balance">{C['theme']}</div>
  <div class="eyebrow" style="font-size:15px;margin-top:22px">{C['date']}</div>
</div>'''


ITER = []

# ---- A: tall presenter column + full-width brand/sponsor footer ----
SL, CAM = (40, 40, 1344, 756, 18), (1424, 40, 456, 756, 18)
ITER.append(("A-tall-presenter", f"""
<div class="mask" style="{b.mask([SL, CAM])}">
  <div class="hero deep"></div>
  <div class="glass" style="left:40px;top:820px;width:1840px;height:220px"></div>
</div>
{b.frame(*SL)}{b.frame(*CAM)}
{b.logo(84, 866, 128)}
<div class="abs" style="left:236px;top:862px;width:600px">
  <div style="font-size:39px;white-space:nowrap;font-weight:800;line-height:1.02;letter-spacing:-.02em">{C['title1']} {C['title2']}</div>
  <div style="font-size:21px;font-weight:500;color:var(--tan);margin-top:12px">{C['theme']}</div>
  <div class="eyebrow" style="font-size:14px;margin-top:16px">{C['date']}</div>
</div>
<div class="abs" style="left:846px;top:858px;width:1.5px;height:144px;background:rgba(249,239,209,.22)"></div>
<div class="abs" style="left:888px;top:852px;width:960px;display:flex;flex-direction:column;gap:22px">
  {row(b.HOSTS, 0.95, 30, "Hosted by")}
  {row(b.SPONSORS, 0.92, 32, "Sponsored by")}
</div>""", b.ph(*SL[:4], "Slides", 18) + b.ph(*CAM[:4], "Presenter cam", 18)))

# ---- B: maximum slides ----
SL, CAM = (24, 24, 1472, 828, 16), (1520, 24, 376, 282, 16)
ITER.append(("B-max-slides", f"""
<div class="mask" style="{b.mask([SL, CAM])}">
  <div class="hero deep"></div>
  <div class="glass" style="left:1520px;top:330px;width:376px;height:522px"></div>
  <div class="glass" style="left:24px;top:876px;width:1872px;height:180px"></div>
</div>
{b.frame(*SL)}{b.frame(*CAM)}
{b.logo(1552, 366, 112)}
{brand_stack(1546, 490, 330, big=82, mid=29, small=18)}
<div class="abs" style="left:24px;top:876px;width:1872px;height:180px;display:flex;align-items:center;justify-content:center">{b.sponsor_row(1.12)}</div>
""", b.ph(*SL[:4], "Slides", 16) + b.ph(*CAM[:4], "Presenter cam", 16)))

# ---- C: sponsor panel + website-style mountain footer ----
SL, CAM = (40, 40, 1344, 756, 18), (1424, 40, 456, 342, 18)
ITER.append(("C-mountain-footer", f"""
<div class="abs" style="left:0;right:0;top:900px;bottom:0;background:var(--color-canvas)"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1004px;--edge-size:66px">
  <div class="mask" style="{b.mask([SL, CAM])}">
    <div class="hero deep"></div>
    <div class="glass" style="left:1424px;top:406px;width:456px;height:390px"></div>
  </div>
</div>
{b.frame(*SL)}{b.frame(*CAM)}
<div class="abs" style="left:1448px;top:426px;width:408px">{sponsor_grid(0.86, cell_h=52)}</div>
{b.logo(40, 826, 100)}
<div class="abs" style="left:166px;top:822px;width:1200px">
  <div style="font-size:44px;font-weight:800;line-height:1.05;letter-spacing:-.02em">{C['title1']} {C['title2']}</div>
  <div style="font-size:21px;font-weight:500;color:var(--tan);margin-top:8px">{C['theme']}</div>
</div>
<div class="abs" style="left:0;right:0;bottom:0;height:76px;display:flex;align-items:center;justify-content:center;gap:40px;color:var(--brown);font-size:21px;font-weight:700;letter-spacing:.05em">
  <span>{C['site']}</span><span style="color:var(--copper)">◆</span><span>{C['date']}</span><span style="color:var(--copper)">◆</span><span>{C['venue']}</span>
</div>""", b.ph(*SL[:4], "Slides", 18) + b.ph(*CAM[:4], "Presenter cam", 18)))

# ---- D: light editorial, dark mountain band with sponsors ----
SL, CAM = (40, 40, 1344, 756, 18), (1424, 40, 456, 342, 18)
ITER.append(("D-cream-editorial", f"""
<div class="mask" style="{b.mask([SL, CAM])}">
  <div class="abs" style="inset:0;background:#FBF4E4"></div>
  <div class="abs" style="left:1424px;top:406px;width:456px;height:390px;border-radius:22px;background:#F2E3C4"></div>
  <div class="abs" style="left:0;top:822px;width:1920px;height:258px;transform:scaleY(-1)">
    <div class="abs edge-bottom" style="inset:0;--edge-size:74px;background:linear-gradient(0deg,#3B201A,#62281E)"></div>
  </div>
</div>
<div class="abs" style="left:{SL[0]}px;top:{SL[1]}px;width:{SL[2]}px;height:{SL[3]}px;border-radius:18px;border:3px solid #62281E;box-shadow:0 14px 34px rgba(59,32,26,.28)"></div>
<div class="abs" style="left:{CAM[0]}px;top:{CAM[1]}px;width:{CAM[2]}px;height:{CAM[3]}px;border-radius:18px;border:3px solid #62281E;box-shadow:0 14px 34px rgba(59,32,26,.28)"></div>
{b.logo(1460, 440, 120, "brown", "filter:none")}
<div class="abs" style="left:1460px;top:556px;width:390px;color:var(--ink)">
  <div style="font-size:84px;font-weight:800;line-height:.88;letter-spacing:-.03em">{C['title1']}</div>
  <div style="font-size:36px;font-weight:800;line-height:1.05;letter-spacing:-.015em;margin-top:6px">{C['title2']}</div>
  <div style="font-size:19px;font-weight:600;line-height:1.35;color:var(--copper);margin-top:14px">{C['theme']}</div>
  <div class="eyebrow" style="font-size:14px;margin-top:18px;color:var(--brown)">{C['date']}</div>
</div>
<div class="abs" style="left:0;top:900px;width:1920px;height:180px;display:flex;align-items:center;justify-content:center">{b.sponsor_row(1.08)}</div>
""", b.ph(*SL[:4], "Slides", 18) + b.ph(*CAM[:4], "Presenter cam", 18)))

# ---- E: B + C — max slides, brand under the camera, sponsors above the mountain edge ----
SL, CAM = (24, 24, 1472, 828, 16), (1520, 24, 376, 282, 16)
ITER.append(("E-max-slides-mountains", f"""
<div class="abs" style="left:0;right:0;top:1010px;bottom:0;background:var(--color-canvas)"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1080px;--edge-size:62px">
  <div class="mask" style="{b.mask([SL, CAM])}">
    <div class="hero deep"></div>
    <div class="glass" style="left:1520px;top:330px;width:376px;height:522px"></div>
  </div>
</div>
{b.frame(*SL)}{b.frame(*CAM)}
{b.logo(1552, 366, 112)}
{brand_stack(1546, 490, 330, big=82, mid=29, small=18)}
<div class="abs" style="left:0;top:902px;width:1920px;height:64px;display:flex;align-items:center;justify-content:center">{b.sponsor_row(1.0)}</div>
<div class="abs" style="left:1546px;top:728px;width:330px;border-top:1.5px solid rgba(249,239,209,.18);padding-top:16px;font-size:16px;font-weight:600;line-height:1.6;color:var(--cream)">
  <div>{C['site']}</div>
  <div style="color:var(--tan);font-weight:500">{C['venue']}</div>
</div>""", b.ph(*SL[:4], "Slides", 16) + b.ph(*CAM[:4], "Presenter cam", 16)))

# ---- F: like E, with a bigger presenter camera ----
SL, CAM = (24, 24, 1344, 756, 16), (1392, 24, 504, 378, 16)
ITER.append(("F-big-presenter-mountains", f"""
<div class="abs" style="left:0;right:0;top:970px;bottom:0;background:var(--color-canvas)"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1080px;--edge-size:106px">
  <div class="mask" style="{b.mask([SL, CAM])}">
    <div class="hero deep"></div>
    <div class="glass" style="left:1392px;top:426px;width:504px;height:354px"></div>
  </div>
</div>
{b.frame(*SL)}{b.frame(*CAM)}
{b.logo(1422, 452, 92)}
<div class="abs" style="left:1422px;top:530px;width:450px">
  <div style="font-size:64px;font-weight:800;line-height:.88;letter-spacing:-.03em">{C['title1']}</div>
  <div style="font-size:34px;font-weight:800;line-height:1.05;letter-spacing:-.015em;margin-top:6px;white-space:nowrap">{C['title2']}</div>
  <div style="font-size:18px;font-weight:500;color:var(--tan);margin-top:10px;white-space:nowrap">{C['theme']}</div>
  <div class="eyebrow" style="font-size:14px;margin-top:12px">{C['date']}</div>
</div>
<div class="abs" style="left:1422px;top:704px;width:444px;border-top:1.5px solid rgba(249,239,209,.18);padding-top:10px;font-size:15px;font-weight:600;line-height:1.55;color:var(--cream)">
  <div>{C['site']}</div>
  <div style="color:var(--tan);font-weight:500">{C['venue']}</div>
</div>
<div class="abs" style="left:0;top:852px;width:1920px;height:76px;display:flex;align-items:center;justify-content:center">{b.sponsor_row(1.22)}</div>
""", b.ph(*SL[:4], "Slides", 16) + b.ph(*CAM[:4], "Presenter cam", 16)))

# ---- H: like G, smaller mountains, sponsors low, videos centred ----
SL, CAM = (24, 92, 1344, 756, 16), (1392, 92, 504, 378, 16)
ITER.append(("H-low-sponsors", f"""
<div class="abs" style="left:0;right:0;top:1022px;bottom:0;background:var(--color-canvas)"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1080px;--edge-size:54px">
  <div class="mask" style="{b.mask([SL, CAM])}">
    <div class="hero deep"></div>
    <div class="glass" style="left:1392px;top:494px;width:504px;height:354px"></div>
  </div>
</div>
{b.frame(*SL)}{b.frame(*CAM)}
{b.logo(1422, 520, 92)}
<div class="abs" style="left:1422px;top:598px;width:450px">
  <div style="font-size:64px;font-weight:800;line-height:.88;letter-spacing:-.03em">{C['title1']}</div>
  <div style="font-size:34px;font-weight:800;line-height:1.05;letter-spacing:-.015em;margin-top:6px;white-space:nowrap">{C['title2']}</div>
  <div style="font-size:18px;font-weight:500;color:var(--tan);margin-top:10px;white-space:nowrap">{C['theme']}</div>
  <div class="eyebrow" style="font-size:14px;margin-top:12px">{C['date']}</div>
</div>
<div class="abs" style="left:1422px;top:772px;width:444px;border-top:1.5px solid rgba(249,239,209,.18);padding-top:10px;font-size:15px;font-weight:600;line-height:1.55;color:var(--cream)">
  <div>{C['site']}</div>
  <div style="color:var(--tan);font-weight:500">{C['venue']}</div>
</div>
<div class="abs" style="left:0;top:904px;width:1920px;height:66px;display:flex;align-items:center;justify-content:center">{b.sponsor_row(1.22)}</div>
""", b.ph(*SL[:4], "Slides", 16) + b.ph(*CAM[:4], "Presenter cam", 16)))

# ---- G: like F, video boxes lower, equal space above and below the sponsors ----
SL, CAM = (24, 60, 1344, 756, 16), (1392, 60, 504, 378, 16)
ITER.append(("G-centered-videos", f"""
<div class="abs" style="left:0;right:0;top:980px;bottom:0;background:var(--color-canvas)"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1080px;--edge-size:96px">
  <div class="mask" style="{b.mask([SL, CAM])}">
    <div class="hero deep"></div>
    <div class="glass" style="left:1392px;top:462px;width:504px;height:354px"></div>
  </div>
</div>
{b.frame(*SL)}{b.frame(*CAM)}
{b.logo(1422, 488, 92)}
<div class="abs" style="left:1422px;top:566px;width:450px">
  <div style="font-size:64px;font-weight:800;line-height:.88;letter-spacing:-.03em">{C['title1']}</div>
  <div style="font-size:34px;font-weight:800;line-height:1.05;letter-spacing:-.015em;margin-top:6px;white-space:nowrap">{C['title2']}</div>
  <div style="font-size:18px;font-weight:500;color:var(--tan);margin-top:10px;white-space:nowrap">{C['theme']}</div>
  <div class="eyebrow" style="font-size:14px;margin-top:12px">{C['date']}</div>
</div>
<div class="abs" style="left:1422px;top:740px;width:444px;border-top:1.5px solid rgba(249,239,209,.18);padding-top:10px;font-size:15px;font-weight:600;line-height:1.55;color:var(--cream)">
  <div>{C['site']}</div>
  <div style="color:var(--tan);font-weight:500">{C['venue']}</div>
</div>
<div class="abs" style="left:0;top:862px;width:1920px;height:76px;display:flex;align-items:center;justify-content:center">{b.sponsor_row(1.22)}</div>
""", b.ph(*SL[:4], "Slides", 16) + b.ph(*CAM[:4], "Presenter cam", 16)))


def main():
    sd = b.ROOT / "scenes"
    pd = b.ROOT / "png" / "no-fields" / "02-iterations"
    (pd / "preview").mkdir(parents=True, exist_ok=True)
    only = b.sys.argv[1:]
    for it in ITER:
        name, body, ph = it[0], it[1], it[2]
        if only and not any(name.startswith(o) for o in only):
            continue
        opaque = len(it) > 3
        base = f"02-presenter-slides.iter-{name}"
        (sd / f"{base}.html").write_text(b.page(body, opaque), encoding="utf-8")
        (sd / f"{base}.preview.html").write_text(b.page(ph + body, opaque), encoding="utf-8")
        b.render(sd / f"{base}.html", pd / f"02-{name}.png")
        b.render(sd / f"{base}.preview.html", pd / "preview" / f"02-{name}.png")
        print("rendered", name)


if __name__ == "__main__":
    main()
