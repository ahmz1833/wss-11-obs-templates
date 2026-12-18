#!/usr/bin/env python3
""""Thank you to our sponsors" slide: every sponsor logo, large, on the WSS background.

    python3 sponsor_thanks.py      -> png/sponsor-thanks/thank-sponsors.png (+ preview/)
"""
import build as b

C = b.C
K = 2.3  # logo heights = the sponsor row's heights (build.SPONSORS) times K
ROWS = [b.SPONSORS[:4], b.SPONSORS[4:]]


def body():
    img = lambda n, h: f'<img src="../assets/sponsors/{n}.svg" style="height:{round(h * K)}px;display:block">'
    rows = "".join(
        f'<div style="display:flex;align-items:center;justify-content:center;gap:110px">{"".join(img(*x) for x in r)}</div>'
        for r in ROWS)
    return f"""
<div class="canvas"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1023px;--edge-size:84px">
<div class="hero dim"></div>
<div class="shade-t"></div>
{b.logo(72, 62, 170)}
<div class="abs" style="left:0;right:0;top:150px;text-align:center">
  <div class="eyebrow" style="font-size:24px;letter-spacing:.24em;color:var(--tan)">{C['title1']} {C['title2']} · With gratitude</div>
  <div style="font-size:96px;font-weight:800;line-height:1.02;letter-spacing:-.025em;margin-top:18px;
       text-shadow:0 6px 40px rgba(20,8,5,.45)">Thank you to our sponsors</div>
  <div style="width:120px;height:5px;border-radius:3px;background:var(--copper);margin:34px auto 0"></div>
</div>
<div class="abs" style="left:80px;right:80px;top:420px;height:470px;border-radius:32px;background:rgba(24,12,9,.42);
     border:1.5px solid rgba(249,239,209,.14);display:flex;flex-direction:column;justify-content:center;gap:90px">{rows}</div>
</div>
<div class="abs" style="left:0;right:0;bottom:0;height:57px;background:var(--color-canvas);color:var(--brown);display:flex;align-items:center;justify-content:center;gap:44px;font-size:21px;font-weight:700;letter-spacing:.06em">
  <span>{C['site']}</span><span style="color:var(--copper)">◆</span><span>{C['social']}</span><span style="color:var(--copper)">◆</span><span>{C['email']}</span>
</div>"""


def main():
    out = b.ROOT / "png" / "sponsor-thanks"
    (out / "preview").mkdir(parents=True, exist_ok=True)
    html = b.ROOT / "scenes" / "thank-sponsors.html"
    html.write_text(b.page(body(), True), encoding="utf-8")
    b.render(html, out / "thank-sponsors.png")
    (out / "preview" / "thank-sponsors.png").write_bytes((out / "thank-sponsors.png").read_bytes())
    print("rendered thank-sponsors")


if __name__ == "__main__":
    main()
