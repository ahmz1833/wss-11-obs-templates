#!/usr/bin/env python3
"""Intro slides for the round tables, in the Starting Soon style.

    python3 roundtables.py          # every round table in data/round_tables.json
    python3 roundtables.py 316      # one round table

Data from wss-sharif.com/round-tables/<id>; panelist photos in assets/speakers/rt<id>-<n>.webp.
Output: png/intros/roundtable-<id>.png (+ preview/ copy for the gallery), plus one file per
"variants" entry (a panel without some panelists): roundtable-<id><suffix>.png
"""
import json, sys
import build as b
import intros

C = b.C
DATA = json.loads((b.ROOT / "data" / "round_tables.json").read_text(encoding="utf-8"))


def card(r, i, p, w):
    return f"""<div style="width:{w}px;display:flex;flex-direction:column;align-items:center;text-align:center">
  <div style="width:{w - 56}px;height:{w - 36}px;border-radius:22px;overflow:hidden;border:3px solid rgba(249,239,209,.85);box-shadow:0 18px 50px rgba(20,8,5,.55)">
    <img src="../assets/speakers/rt{r['id']}-{i}.webp" style="width:100%;height:100%;object-fit:cover;object-position:50% 25%;display:block">
  </div>
  <div style="font-size:24px;font-weight:800;line-height:1.1;margin-top:16px;white-space:nowrap;letter-spacing:-.01em">{p['name']}</div>
  <div style="font-size:19px;font-weight:500;color:var(--tan);margin-top:6px;line-height:1.25">{p['role']}</div>
  <div style="font-size:19px;font-weight:700;color:var(--cream);line-height:1.25">{p['affiliation']}</div>
</div>"""


def centre(r, resume, tag=""):
    """Title and resume pill only, centred in the space above the sponsor row (no panelists)."""
    return f"""<div class="abs" style="left:240px;right:240px;top:150px;height:660px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
  <div class="eyebrow" style="font-size:24px;letter-spacing:.24em;color:var(--tan)">We’ll be back shortly · Next: {r['kind']} · {tag or f"Held in {r['language']}"}</div>
  <div style="font-size:74px;font-weight:800;line-height:1.06;letter-spacing:-.02em;margin-top:22px;text-wrap:balance;
       text-shadow:0 6px 40px rgba(20,8,5,.45)">{r['title']}</div>
  <div style="margin-top:64px"><span class="pill" style="font-size:54px;padding:18px 72px">Resuming at {resume}</span></div>
</div>"""


def body(r, skip=(), no_time=False, order=(), resume="", no_panel=False, tag=""):
    chip = lambda t: f'<span class="chip in">{t}</span>'
    w = 306
    ps = [(i, p) for i, p in enumerate(r["panelists"], 1) if p["name"] not in skip]
    if order:  # panelists named in "order" go first, in that order; photo numbers stay with each person
        ps.sort(key=lambda x: order.index(x[1]["name"]) if x[1]["name"] in order else len(order) + x[0])
    cards = "".join(card(r, i, p, w) for i, p in ps)
    eyebrow = (f"We’ll be back shortly · Next: {r['kind']} · Held in {r['language']}" if resume
               else f"Up next · {r['kind']} · Held in {r['language']}")
    bottom = (f'''<div class="abs" style="left:0;right:0;top:734px;display:flex;justify-content:center">
  <span class="pill" style="font-size:40px;padding:14px 56px">Resuming at {resume}</span>
</div>''' if resume else f'''<div class="abs" style="left:0;right:0;top:752px;display:flex;justify-content:center;gap:14px">
  {chip(r['day'])}{'' if no_time else chip(r['time'] + ' (Tehran)')}{chip(r['minutes'] + ' minutes')}
</div>''')
    panel = centre(r, resume, tag) if no_panel else f"""<div class="abs" style="left:300px;right:300px;top:136px;text-align:center">
  <div class="eyebrow" style="font-size:22px;letter-spacing:.22em;color:var(--tan)">{eyebrow}</div>
  <div style="font-size:54px;font-weight:800;line-height:1.06;letter-spacing:-.02em;margin-top:14px;text-wrap:balance;
       text-shadow:0 6px 40px rgba(20,8,5,.45)">{r['title']}</div>
</div>
<div class="abs" style="left:0;right:0;top:340px;display:flex;justify-content:center;gap:20px">{cards}</div>
{bottom}
"""
    return f"""
<div class="canvas"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1023px;--edge-size:84px">
<div class="hero dim"></div>
<div class="shade-t"></div>
{b.logo(72, 62, 170)}
<div class="abs" style="right:72px;top:74px;display:flex;gap:14px">
  {chip(C['date'])}{chip(intros.mode_label(r['mode']))}
</div>
{panel}
<div class="abs" style="left:0;right:0;top:836px">{b.sponsor_row(1.0)}</div>
</div>
<div class="abs" style="left:0;right:0;bottom:0;height:57px;background:var(--color-canvas);color:var(--brown);display:flex;align-items:center;justify-content:center;gap:44px;font-size:21px;font-weight:700;letter-spacing:.06em">
  <span>{C['site']}</span><span style="color:var(--copper)">◆</span><span>{C['social']}</span><span style="color:var(--copper)">◆</span><span>{C['email']}</span>
</div>"""


def main():
    ids = [int(a) for a in sys.argv[1:]] or [r["id"] for r in DATA]
    out = b.ROOT / "png" / "intros"
    (out / "preview").mkdir(parents=True, exist_ok=True)
    for r in (r for r in DATA if r["id"] in ids):
        for v in [{"suffix": ""}] + r.get("variants", []):
            suffix = v["suffix"]
            opts = dict(skip=tuple(v.get("without", [])), no_time=v.get("no_time", False),
                        order=tuple(v.get("order", [])), resume=v.get("resume", ""), no_panel=v.get("no_panel", False), tag=v.get("tag", ""))
            stem = f"roundtable-{r['id']}{suffix}"
            html = b.ROOT / "scenes" / f"{stem}.html"
            html.write_text(b.page(body(r, **opts), True), encoding="utf-8")
            b.render(html, out / f"{stem}.png")
            (out / "preview" / f"{stem}.png").write_bytes((out / f"{stem}.png").read_bytes())
            print("rendered", stem)


if __name__ == "__main__":
    main()
