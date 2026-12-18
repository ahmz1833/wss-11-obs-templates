#!/usr/bin/env python3
"""Per-speaker version of webinar layout F: the WSS-11 panel under the camera
shows the speaker's name and talk instead.

    python3 webinar_speakers.py            # the sample speaker (305, Karl Friston)
    python3 webinar_speakers.py 305 306    # chosen seminar ids
    python3 webinar_speakers.py all        # every seminar in data/seminars.json

Output: png/webinar-speakers/webinar-02-F-<id>-<name>.png (+ preview/)
The general version stays in png/webinar/webinar-02-F-three-lines.png.
"""
import json, re, sys
import build as b
import webinar as w

DATA = json.loads((b.ROOT / "data" / "seminars.json").read_text(encoding="utf-8"))
SAMPLE = [305]
SL, CAM, SUB = (24, 24, 1344, 756, 16), (1392, 24, 504, 378, 16), (24, 798, 1872, 136)
PX, PY, PW, PH = 1392, 426, 504, 354  # the panel under the camera


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def title_size(t):
    n = len(t)
    return 36 if n <= 28 else 30 if n <= 50 else 25 if n <= 80 else 22


def panel(s):
    return f"""
<div class="abs" style="left:{PX + 30}px;top:{PY}px;width:{PW - 60}px;height:{PH}px;display:flex;flex-direction:column;justify-content:center">
  <div style="display:flex;align-items:center;gap:14px">
    <img src="../assets/logo-cream.svg" style="width:58px;display:block">
    <div class="eyebrow" style="font-size:13px;letter-spacing:.2em;color:var(--tan);line-height:1.4">Now presenting<br>
      <span style="color:var(--cream)">{b.C['title1']} {b.C['title2']}</span></div>
  </div>
  <div style="font-size:{title_size(s['title'])}px;font-weight:800;line-height:1.08;letter-spacing:-.015em;margin-top:18px;text-wrap:balance">{s['title']}</div>
  <div style="width:72px;height:4px;border-radius:2px;background:var(--copper);margin:18px 0 16px"></div>
  <div style="font-size:30px;font-weight:800;line-height:1.05;letter-spacing:-.01em">{s['name']}</div>
  <div style="font-size:17px;font-weight:500;color:var(--tan);margin-top:8px;line-height:1.3">{s['role']}</div>
  <div style="font-size:17px;font-weight:700;color:var(--cream);margin-top:2px;line-height:1.3">{s['affiliation']}</div>
</div>"""


def body(s):
    return (w.base([SL, CAM], [(PX, PY, PW, PH)], None, None, 958, 76, 1.22)
            + w.sub_box(*SUB, tag=False) + panel(s))


def main():
    args = sys.argv[1:]
    ids = [s["id"] for s in DATA] if args == ["all"] else [int(a) for a in args] or SAMPLE
    out = b.ROOT / "png" / "webinar-speakers"
    (out / "preview").mkdir(parents=True, exist_ok=True)
    for s in (s for s in DATA if s["id"] in ids):
        stem = f"webinar-02-F-{s['id']}-{slug(s['name'])}"
        sd = b.ROOT / "scenes"
        (sd / f"{stem}.html").write_text(b.page(body(s), False), encoding="utf-8")
        (sd / f"{stem}.preview.html").write_text(
            b.page(w.ph(SL, CAM) + body(s) + w.sub_text(*SUB, size=30, lines=3, text=w.SAMPLE3), False), encoding="utf-8")
        b.render(sd / f"{stem}.html", out / f"{stem}.png")
        b.render(sd / f"{stem}.preview.html", out / "preview" / f"{stem}.png")
        print("rendered", stem)


if __name__ == "__main__":
    main()
