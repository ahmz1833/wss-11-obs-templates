#!/usr/bin/env python3
"""Speaker intro slides for the online seminars, in the Starting Soon style.

    python3 intros.py            # the sample speaker (305, Karl Friston)
    python3 intros.py 305 306    # chosen seminar ids
    python3 intros.py all        # every seminar in data/seminars.json
    python3 intros.py day1       # the in-person day (Thu, December 17); day2 = Fri

Data comes from data/seminars.json (gathered from wss-sharif.com/seminars/<id>),
photos from assets/speakers/<id>.<ext>. Output: png/intros/intro-<id>-<name>.png
"""
import json, re, sys
import build as b

C = b.C
DATA = json.loads((b.ROOT / "data" / "seminars.json").read_text(encoding="utf-8"))
SAMPLE = [305]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def photo(sid):
    for ext in ("jpg", "webp", "png"):
        if (b.ROOT / "assets" / "speakers" / f"{sid}.{ext}").exists():
            return f"../assets/speakers/{sid}.{ext}"
    raise SystemExit(f"no photo for seminar {sid} in assets/speakers/")


def mode_label(m):
    m = m.lower()
    return "In Person · Sharif University" if m == "in person" else "In Person + Online" if "hybrid" in m else "Online Seminar"


def title_size(t):
    n = len(t)
    return 84 if n <= 32 else 70 if n <= 60 else 58 if n <= 90 else 50


def body(s):
    chip = lambda t: f'<span class="chip in">{t}</span>'
    return f"""
<div class="canvas"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1023px;--edge-size:84px">
<div class="hero dim"></div>
<div class="shade-t"></div>
{b.logo(72, 62, 170)}
<div class="abs" style="right:72px;top:74px;display:flex;gap:14px">
  {chip(C['date'])}{chip(mode_label(s['mode']))}
</div>

<div class="abs" style="left:150px;top:232px;width:460px;height:560px;border-radius:28px;overflow:hidden;
     border:3px solid rgba(249,239,209,.85);box-shadow:0 24px 70px rgba(20,8,5,.55)">
  <img src="{photo(s['id'])}" style="width:100%;height:100%;object-fit:cover;object-position:50% 28%;display:block">
</div>

<div class="abs" style="left:690px;top:232px;width:1080px;height:560px;display:flex;flex-direction:column;justify-content:center">
  <div class="eyebrow" style="font-size:22px;letter-spacing:.22em;color:var(--tan)">Up next · Seminar</div>
  <div style="font-size:{title_size(s['title'])}px;font-weight:800;line-height:1.02;letter-spacing:-.025em;margin-top:18px;
       text-wrap:balance;text-shadow:0 6px 40px rgba(20,8,5,.45)">{s['title']}</div>
  <div style="width:120px;height:5px;border-radius:3px;background:var(--copper);margin:34px 0 30px"></div>
  <div style="font-size:58px;font-weight:800;line-height:1;letter-spacing:-.015em">{s['name']}</div>
  {f'<div style="font-size:30px;font-weight:500;color:var(--tan);margin-top:14px;line-height:1.3">{s["role"]}</div>' if s['role'] else ''}
  <div style="font-size:30px;font-weight:700;color:var(--cream);margin-top:{4 if s['role'] else 14}px;line-height:1.3">{s['affiliation']}</div>
  <div style="display:flex;gap:14px;margin-top:34px">
    {chip(s['day'])}{chip(s['time'] + ' (Tehran)')}{chip(s['minutes'] + ' minutes')}
  </div>
</div>

<div class="abs" style="left:0;right:0;top:826px">{b.sponsor_row(1.08)}</div>
</div>
<div class="abs" style="left:0;right:0;bottom:0;height:57px;background:var(--color-canvas);color:var(--brown);display:flex;align-items:center;justify-content:center;gap:44px;font-size:21px;font-weight:700;letter-spacing:.06em">
  <span>{C['site']}</span><span style="color:var(--copper)">◆</span><span>{C['social']}</span><span style="color:var(--copper)">◆</span><span>{C['email']}</span>
</div>"""


def main():
    args = sys.argv[1:]
    if args == ["all"]:
        ids = [s["id"] for s in DATA]
    elif args in (["day1"], ["day2"]):
        ids = [s["id"] for s in DATA if s["day"].startswith("Thu" if args == ["day1"] else "Fri")]
    else:
        ids = [int(a) for a in args] or SAMPLE
    out = b.ROOT / "png" / "intros"
    (out / "preview").mkdir(parents=True, exist_ok=True)
    for s in (s for s in DATA if s["id"] in ids):
        stem = f"intro-{s['id']}-{slug(s['name'])}"
        html = b.ROOT / "scenes" / f"{stem}.html"
        html.write_text(b.page(body(s), True), encoding="utf-8")
        b.render(html, out / f"{stem}.png")
        (out / "preview" / f"{stem}.png").write_bytes((out / f"{stem}.png").read_bytes())  # same image for the gallery
        print("rendered", stem)


if __name__ == "__main__":
    main()
