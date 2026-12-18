#!/usr/bin/env python3
"""Intro slides for the sponsors' own talks, in the Starting Soon style.

    python3 sponsor_talks.py            # every talk in data/sponsor_talks.json
    python3 sponsor_talks.py mofid      # one sponsor by key

Data from the "11th WSS Timeline" run sheet. Output: png/sponsor-talks/sponsor-<key>.png, and a logo-only set in
png/sponsor-logos/sponsor-logo-<key>.png (+ preview/)
"""
import json, sys
import build as b

C = b.C
_D = json.loads((b.ROOT / "data" / "sponsor_talks.json").read_text(encoding="utf-8"))
DATA = _D["talks"]
# logo-only set: every sponsor, in the order of the sponsor row
LOGO_ORDER = ["nobitex", "sotoon", "tapsi", "jabama", "mofid", "apk", "quera"]
LOGOS = sorted(DATA + _D["logo_only_extra"], key=lambda t: LOGO_ORDER.index(t["key"]))


def title_size(t):
    n = len(t)
    return 88 if n <= 32 else 72 if n <= 60 else 60


def body(t, logo_only=False):
    T = t["theme"]
    if logo_only:
        t = {"day": "", "time": "", "minutes": "", "title": "", "kind": "", "name": "", "role": "", "affiliation": "", **t}
    chip = lambda s: (f'<span style="display:inline-block;padding:10px 24px;border-radius:999px;font-size:24px;font-weight:600;'
                      f'color:#fff;background:rgba(255,255,255,.08);border:1.5px solid {T["accent"]}">{s}</span>')
    chips = [t["day"], t["time"] + " (Tehran)"] + ([t["minutes"] + " minutes"] if t["minutes"] else []) \
        + ([t["note"]] if t.get("note") else [])
    head = t["title"]
    grain = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'>"
             "<filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2' stitchTiles='stitch'/>"
             "<feColorMatrix values='0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0'/></filter>"
             "<rect width='100%' height='100%' filter='url(%23n)'/></svg>")
    return f"""
<div class="abs" style="inset:0;background:
  radial-gradient(ellipse 60% 55% at 50% {50 if logo_only else 30}%, {T['accent']}30 0%, {T['accent']}14 45%, transparent 100%),
  linear-gradient(160deg, {T['bg2']} 0%, {T['bg1']} 75%)"></div>
<div class="abs" style="inset:0;background:url(&quot;{grain}&quot;);opacity:.07;mix-blend-mode:overlay"></div>
<div class="abs" style="left:0;right:0;top:0;height:10px;background:{T['accent']}"></div>
{b.logo(64, 54, 150)}
{logo_only_block(t) if logo_only else ''}
<div class="abs" style="display:{'none' if logo_only else 'flex'};left:160px;right:160px;top:10px;bottom:0;flex-direction:column;align-items:center;justify-content:center;text-align:center;color:#fff">
  <img src="../assets/sponsors/{t['logo']}.svg" style="max-width:{T['logo_w']}px;max-height:{T['logo_h']}px;display:block">
  <div style="height:{86 if head else 96}px"></div>
  <div style="font-size:24px;font-weight:700;letter-spacing:.28em;text-transform:uppercase;color:{T['soft']}">{t['kind']}</div>
  {f'<div style="font-size:{title_size(head)}px;font-weight:800;line-height:1.04;letter-spacing:-.02em;margin-top:18px;text-wrap:balance">{head}</div>' if head else ''}
  <div style="width:110px;height:6px;border-radius:3px;background:{T['accent']};margin:{34 if head else 26}px 0 30px"></div>
  <div style="font-size:{60 if head else 76}px;font-weight:800;line-height:1;letter-spacing:-.015em">{t['name']}</div>
  <div style="font-size:32px;font-weight:500;color:{T['soft']};margin-top:16px">{t['role']} · <b style="color:#fff">{t['affiliation']}</b></div>
  <div style="display:flex;gap:14px;margin-top:38px;flex-wrap:wrap;justify-content:center">{''.join(chip(c) for c in chips)}</div>
</div>"""


def logo_only_block(t):
    T = t["theme"]
    return (f'<div class="abs" style="inset:10px 0 0 0;display:flex;align-items:center;justify-content:center">'
            f'<img src="../assets/sponsors/{t["logo"]}.svg" style="max-width:{round(T["logo_w"]*1.5)}px;'
            f'max-height:{round(T["logo_h"]*1.5)}px;display:block"></div>')


def main():
    keys = sys.argv[1:] or LOGO_ORDER
    for logo_only, d, pre in ((False, "sponsor-talks", "sponsor"), (True, "sponsor-logos", "sponsor-logo")):
        out = b.ROOT / "png" / d
        (out / "preview").mkdir(parents=True, exist_ok=True)
        for t in (t for t in (LOGOS if logo_only else DATA) if t["key"] in keys):
            stem = f"{pre}-{t['key']}"
            html = b.ROOT / "scenes" / f"{stem}.html"
            html.write_text(b.page(body(t, logo_only), True), encoding="utf-8")
            b.render(html, out / f"{stem}.png")
            (out / "preview" / f"{stem}.png").write_bytes((out / f"{stem}.png").read_bytes())
            print("rendered", stem)


if __name__ == "__main__":
    main()
