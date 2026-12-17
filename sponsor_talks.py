#!/usr/bin/env python3
"""Intro slides for the sponsors' own talks, in the Starting Soon style.

    python3 sponsor_talks.py            # every talk in data/sponsor_talks.json
    python3 sponsor_talks.py mofid      # one sponsor by key

Data from the "11th WSS Timeline" run sheet. Output: png/sponsor-talks/sponsor-<key>.png (+ preview/)
"""
import json, sys
import build as b

C = b.C
DATA = json.loads((b.ROOT / "data" / "sponsor_talks.json").read_text())["talks"]


def title_size(t):
    n = len(t)
    return 84 if n <= 32 else 70 if n <= 60 else 58


def body(t):
    chip = lambda s: f'<span class="chip in">{s}</span>'
    chips = [t["day"], t["time"] + " (Tehran)"] + ([t["minutes"] + " minutes"] if t["minutes"] else []) \
        + ([t["note"]] if t.get("note") else [])
    head = t["title"] or t["sponsor_full"]
    return f"""
<div class="canvas"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1023px;--edge-size:84px">
<div class="hero dim"></div>
<div class="shade-t"></div>
{b.logo(72, 62, 170)}
<div class="abs" style="right:72px;top:74px;display:flex;gap:14px">
  {chip(C['date'])}{chip('In Person + Online')}
</div>

<div class="abs" style="left:150px;top:232px;width:460px;height:560px;border-radius:28px;
     background:linear-gradient(160deg,rgba(40,18,14,.92),rgba(98,40,30,.82));border:3px solid rgba(249,239,209,.85);
     box-shadow:0 24px 70px rgba(20,8,5,.55);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px">
  <img src="../assets/sponsors/{t['logo']}.svg" style="width:{t['logo_w']}px;max-height:300px;display:block">
  <div class="eyebrow" style="font-size:16px;letter-spacing:.24em;color:var(--tan)">Sponsor of the 11th WSS</div>
</div>

<div class="abs" style="left:690px;top:232px;width:1080px;height:560px;display:flex;flex-direction:column;justify-content:center">
  <div class="eyebrow" style="font-size:22px;letter-spacing:.22em;color:var(--tan)">Up next · {t['kind']}{'' if t['title'] else ''}</div>
  <div style="font-size:{title_size(head)}px;font-weight:800;line-height:1.02;letter-spacing:-.025em;margin-top:18px;
       text-wrap:balance;text-shadow:0 6px 40px rgba(20,8,5,.45)">{head}</div>
  <div style="width:120px;height:5px;border-radius:3px;background:var(--copper);margin:34px 0 30px"></div>
  <div style="font-size:58px;font-weight:800;line-height:1;letter-spacing:-.015em">{t['name']}</div>
  <div style="font-size:30px;font-weight:500;color:var(--tan);margin-top:14px;line-height:1.3">{t['role']}</div>
  <div style="font-size:30px;font-weight:700;color:var(--cream);margin-top:4px;line-height:1.3">{t['affiliation']}</div>
  <div style="display:flex;gap:14px;margin-top:34px;flex-wrap:wrap">{''.join(chip(c) for c in chips)}</div>
</div>

<div class="abs" style="left:0;right:0;top:826px">{b.sponsor_row(1.08)}</div>
</div>
<div class="abs" style="left:0;right:0;bottom:0;height:57px;background:var(--color-canvas);color:var(--brown);display:flex;align-items:center;justify-content:center;gap:44px;font-size:21px;font-weight:700;letter-spacing:.06em">
  <span>{C['site']}</span><span style="color:var(--copper)">◆</span><span>{C['social']}</span><span style="color:var(--copper)">◆</span><span>{C['email']}</span>
</div>"""


def main():
    keys = sys.argv[1:] or [t["key"] for t in DATA]
    out = b.ROOT / "png" / "sponsor-talks"
    (out / "preview").mkdir(parents=True, exist_ok=True)
    for t in (t for t in DATA if t["key"] in keys):
        stem = f"sponsor-{t['key']}"
        html = b.ROOT / "scenes" / f"{stem}.html"
        html.write_text(b.page(body(t), True))
        b.render(html, out / f"{stem}.png")
        (out / "preview" / f"{stem}.png").write_bytes((out / f"{stem}.png").read_bytes())
        print("rendered", stem)


if __name__ == "__main__":
    main()
