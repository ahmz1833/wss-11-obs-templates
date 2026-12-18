#!/usr/bin/env python3
"""One folder of OBS templates per online presenter (Fri, December 18).

    python3 online_templates.py          # all 16 online talks
    python3 online_templates.py 305      # chosen seminar ids

Output: online-templates/<HHMM>-<name>/
    1-intro.png           the speaker's intro slide (same as png/intros/intro-<id>-*.png)
    2-host-speaker.png    host + speaker cameras (layout I), labelled with both names
    3-camera-slides.png   speaker camera + slides + talk panel (per-speaker layout F)
    4-slides.png          slides only (layout K; layout L for Persian talks)
Talks given in Persian have no subtitle box: the cameras / slides grow into that space.
Previews with placeholder content go to online-templates/preview/<folder>/ for the gallery.
Hosts and languages come from data/online_hosts.json (the Guests Schedule spreadsheet).
"""
import json, shutil, sys
import build as b
import webinar as w
import webinar_speakers as ws
import intros

DATA = [s for s in json.loads((b.ROOT / "data" / "seminars.json").read_text(encoding="utf-8")) if s["mode"] == "Online"]
HOSTS = json.loads((b.ROOT / "data" / "online_hosts.json").read_text(encoding="utf-8"))["speakers"]
OUT = b.ROOT / "online-templates"
SUB = (24, 798, 1872, 136)
SPONSORS = dict(canvas_top=None, edge=None, sponsor_top=958, sponsor_h=76, k=1.22)


def hhmm(t):
    h, rest = t.split(":")
    m, ap = rest.split()
    h = int(h) % 12 + (12 if ap == "PM" else 0)
    return f"{h:02d}{m}"


def persian(s):
    return HOSTS[s["name"]]["language"] == "Persian"


def base(holes, glass=()):
    return w.base(holes, list(glass), SPONSORS["canvas_top"], SPONSORS["edge"], SPONSORS["sponsor_top"],
                  SPONSORS["sponsor_h"], SPONSORS["k"])


def subs(fa):
    return "" if fa else w.sub_box(*SUB, tag=False)


def sample_subs(fa):
    return "" if fa else w.sub_text(*SUB, size=30, lines=3, text=w.SAMPLE3)


# ---- 2: host + speaker (layout I); Persian: cameras run down to the sponsors ----
def host_speaker(s, fa):
    h = 910 if fa else 750
    HOST, SPK = (24, 24, 924, h, 16), (972, 24, 924, h, 16)
    host = HOSTS[s["name"]]["host"]
    body = (base([HOST, SPK]) + subs(fa)
            + w.cam_tag(48, 24 + h - 58, f"Host · {host}" if host else "Host")
            + w.cam_tag(996, 24 + h - 58, f"Speaker · {s['name']}"))
    return body, b.ph(*HOST[:4], "Host cam", 16) + b.ph(*SPK[:4], "Speaker cam", 16)


# ---- 3: camera + slides with the talk panel (per-speaker F); Persian: everything larger ----
def camera_slides(s, fa):
    if not fa:
        return ws.body(s), w.ph(ws.SL, ws.CAM)
    y = 83
    SL, CAM = (24, y, 1408, 792, 16), (1456, y, 440, 330, 16)
    P = (1456, y + 354, 440, 792 - 354)
    return base([SL, CAM], [P]) + panel(s, *P), w.ph(SL, CAM)


def panel(s, px, py, pw, ph):
    name = 30 if len(s["name"]) <= 18 else 27
    return f"""
<div class="abs" style="left:{px + 30}px;top:{py}px;width:{pw - 60}px;height:{ph}px;display:flex;flex-direction:column;justify-content:center">
  <div style="display:flex;align-items:center;gap:14px">
    <img src="../assets/logo-cream.svg" style="width:62px;display:block">
    <div class="eyebrow" style="font-size:14px;letter-spacing:.2em;color:var(--tan);line-height:1.4">Now presenting<br>
      <span style="color:var(--cream)">{b.C['title1']} {b.C['title2']}</span></div>
  </div>
  <div style="font-size:{ws.title_size(s['title']) + 2}px;font-weight:800;line-height:1.08;letter-spacing:-.015em;margin-top:22px;text-wrap:balance">{s['title']}</div>
  <div style="width:72px;height:4px;border-radius:2px;background:var(--copper);margin:22px 0 18px"></div>
  <div style="font-size:{name}px;font-weight:800;line-height:1.05;letter-spacing:-.01em;white-space:nowrap">{s['name']}</div>
  <div style="font-size:18px;font-weight:500;color:var(--tan);margin-top:8px;line-height:1.3">{s['role']}</div>
  <div style="font-size:18px;font-weight:700;color:var(--cream);margin-top:2px;line-height:1.3">{s['affiliation']}</div>
</div>"""


# ---- 4: slides only (K with subtitles, L without) ----
def slides(s, fa):
    SL = (160, 28, 1600, 900, 16) if fa else (288, 24, 1344, 756, 16)
    return base([SL]) + subs(fa), b.ph(*SL[:4], "Slides", 16)


def main():
    ids = [int(a) for a in sys.argv[1:]] or [s["id"] for s in DATA]
    sd = b.ROOT / "scenes"
    for s in sorted((s for s in DATA if s["id"] in ids), key=lambda s: (hhmm(s["time"]), s["id"])):
        fa = persian(s)
        folder = f"{hhmm(s['time'])}-{ws.slug(s['name'])}"
        out, prev = OUT / folder, OUT / "preview" / folder
        out.mkdir(parents=True, exist_ok=True)
        prev.mkdir(parents=True, exist_ok=True)
        # 1: intro slide, rendered fresh from the same code as png/intros
        stem = f"online-{s['id']}-1-intro"
        (sd / f"{stem}.html").write_text(b.page(intros.body(s), True), encoding="utf-8")
        b.render(sd / f"{stem}.html", out / "1-intro.png")
        shutil.copy(out / "1-intro.png", prev / "1-intro.png")
        for n, fn in ((2, host_speaker), (3, camera_slides), (4, slides)):
            name = {2: "2-host-speaker", 3: "3-camera-slides", 4: "4-slides"}[n]
            body, phs = fn(s, fa)
            stem = f"online-{s['id']}-{name}"
            (sd / f"{stem}.html").write_text(b.page(body, False), encoding="utf-8")
            (sd / f"{stem}.preview.html").write_text(b.page(phs + body + sample_subs(fa), False), encoding="utf-8")
            b.render(sd / f"{stem}.html", out / f"{name}.png")
            b.render(sd / f"{stem}.preview.html", prev / f"{name}.png")
        print("rendered", folder, "(Persian, no subtitles)" if fa else "(English, subtitles)")


if __name__ == "__main__":
    main()
