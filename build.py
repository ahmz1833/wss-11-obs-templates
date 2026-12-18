#!/usr/bin/env python3
"""WSS-11 OBS scene builder.

Edit CFG below, then run:  python3 build.py
Writes scenes/*.html (real overlays) + scenes/*.preview.html (with placeholder
boxes), and renders png/*.png (transparent overlays) + png/preview/*.png.

Field-free versions of the scenes that carry a name or talk title (02, 04, 08):
  WSS_VARIANT=empty python3 build.py  -> png/empty-fields/  (cream bars kept, no text: add OBS Text on top)
  WSS_VARIANT=none  python3 build.py  -> png/no-fields/     (name bars and talk title removed)
"""
import base64, functools, html, os, pathlib, shutil, subprocess, sys

VARIANT = os.environ.get("WSS_VARIANT", "full")
assert VARIANT in ("full", "empty", "none"), "WSS_VARIANT must be full, empty or none"
FIELD_SCENES = ("02", "04", "08-")

ROOT = pathlib.Path(__file__).resolve().parent
CFG = dict(
    title1="11th",
    title2="Winter Seminar Series",
    theme="On the Horizon of the Super-Agentic Era",
    date="December 17–18, 2026",
    venue="Sharif University of Technology, Tehran",
    start="Starting Soon",  # pill text, e.g. "Starting at 18:00"; empty = no pill
    presenter="Presenter Name",
    role="Title · Affiliation",
    talk="Talk Title Goes Here",
    site="wss-sharif.com",
    email="wss.sharif@gmail.com",
    social="@wss_sut",
)
W, H = 1920, 1080
E = lambda s: html.escape(str(s))
C = {k: E(v) for k, v in CFG.items()}


# ---------- helpers ----------
def b64svg(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def rr(x, y, w, h, r):
    return (f"M{x+r} {y}H{x+w-r}A{r} {r} 0 0 1 {x+w} {y+r}V{y+h-r}A{r} {r} 0 0 1 {x+w-r} {y+h}"
            f"H{x+r}A{r} {r} 0 0 1 {x} {y+h-r}V{y+r}A{r} {r} 0 0 1 {x+r} {y}Z")


def mask(holes):
    d = f"M0 0H{W}V{H}H0Z" + "".join(rr(*h) for h in holes)
    u = b64svg(f"<svg xmlns='http://www.w3.org/2000/svg' width='{W}' height='{H}'>"
               f"<path fill='#000' fill-rule='evenodd' d='{d}'/></svg>")
    return f"-webkit-mask-image:url({u});mask-image:url({u});"


def mountains(style, fill="#F9EFD1", stroke="#A2614A", tw=160, th=64):
    tile = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{tw}' height='{th}'>"
            f"<polygon points='0,{th} {tw/2},4 {tw},{th}' fill='{fill}'/>"
            f"<path d='M{tw/2} {th*.42}L{tw/2+14} {th*.69}L{tw/2} {th*.96}L{tw/2-14} {th*.69}Z' "
            f"fill='none' stroke='{stroke}' stroke-opacity='.55' stroke-width='2'/></svg>")
    return (f'<div class="mtn" style="{style};height:{th}px;background-image:url({b64svg(tile)});'
            f'background-size:{tw}px {th}px"></div>')


def logo(x, y, w, color="cream", extra=""):
    return f'<img class="logo" src="../assets/logo-{color}.svg" style="left:{x}px;top:{y}px;width:{w}px;{extra}">'


def lower_third(x, y, h, ns, rs, minw=0):
    if VARIANT == "none":
        return ""
    inner = ("" if VARIANT == "empty" else
             f'<div class="n" style="font-size:{ns}px">{C["presenter"]}</div>'
             f'<div class="r" style="font-size:{rs}px">{C["role"]}</div>')
    return (f'<div class="lt" style="left:{x}px;top:{y}px;height:{h}px;min-width:{minw}px">'
            f'<div class="t">{inner}</div></div>')


def talk_block():
    if VARIANT == "none":
        return ('<div class="abs" style="left:84px;top:820px;width:1256px;height:220px;display:flex;'
                f'align-items:center;justify-content:center">{sponsor_row(0.9)}</div>')
    title = "" if VARIANT == "empty" else C["talk"]
    return f'''<div class="abs" style="left:84px;top:852px;width:1256px">
  <div class="eyebrow">Now presenting</div>
  <div style="font-size:58px;font-weight:800;line-height:1.12;height:65px;letter-spacing:-.015em;margin-top:8px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{title}</div>
  <div style="margin-top:22px;display:flex;justify-content:flex-start">{sponsor_row(0.86)}</div>
</div>'''


def frame(x, y, w, h, r, cls="frame"):
    return f'<div class="{cls}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r}px"></div>'


def ph(x, y, w, h, label, r=0):
    return (f'<div class="ph" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{r}px">'
            f'{label}<small>{w}×{h} · x {x}, y {y}</small></div>')


SCENES = []  # (name, body, placeholders, opaque)


# ---------- sponsors ----------
HOSTS = [("sharif", 42), ("ssc", 40)]
SPONSORS = [("nobitex", 36), ("sotoon", 40), ("tapsi-stacked-white", 52), ("jabama", 30), ("mofid", 50), ("apk", 28), ("quera", 36)]
BAR_H = 64


def sponsor_row(k=1.0, labels=True):
    img = lambda n, h: f'<img src="../assets/sponsors/{n}.svg" style="height:{round(h*k)}px;display:block">'
    lab = lambda t: (f'<span class="eyebrow" style="font-size:{round(13*k)}px;letter-spacing:.18em;white-space:nowrap">{t}</span>'
                     if labels else "")
    sep = f'<span style="width:1.5px;height:{round(36*k)}px;background:rgba(249,239,209,.3)"></span>'
    return (f'<div style="display:flex;align-items:center;justify-content:center;gap:{round(32*k)}px">'
            + lab("Hosted by") + "".join(img(*x) for x in HOSTS) + sep
            + lab("Sponsored by") + "".join(img(*x) for x in SPONSORS) + "</div>")


def sponsor_bar():
    return (f'<div class="abs" style="left:0;right:0;top:{H-BAR_H}px;height:{BAR_H}px;'
            'background:linear-gradient(180deg,rgba(40,18,14,.95),rgba(28,12,9,.98));'
            'border-top:2px solid var(--copper);display:flex;align-items:center;justify-content:center">'
            f'{sponsor_row(0.9)}</div>')


def scene(name, body, placeholders="", opaque=False, bar=False):
    if bar:
        body += sponsor_bar()
    SCENES.append((name, body, placeholders, opaque))


# ---------- 1 / 10: full-screen branded scenes ----------
COUNTDOWN_JS = """
<script>
(function(){
  const q=new URLSearchParams(location.search), line=document.getElementById('line');
  if(!line) return;
  if(q.get('line')){line.textContent=q.get('line');const w=document.getElementById('linewrap');if(w)w.style.display='flex';}
  let t=q.get('countdown'); if(!t) return;
  let target;
  if(/^\\d{1,2}:\\d{2}$/.test(t)){const [h,m]=t.split(':').map(Number);target=new Date();target.setHours(h,m,0,0);}
  else target=new Date(t);
  if(isNaN(target)) return;
  const cd=document.getElementById('cd'); cd.style.display='flex'; line.style.display='none';
  const wrap=document.getElementById('linewrap'); if(wrap) wrap.style.display='flex';
  const box=(v,l)=>`<div>${String(v).padStart(2,'0')}<span>${l}</span></div>`;
  function tick(){
    const s=Math.max(0,Math.floor((target-new Date())/1000));
    if(s===0){cd.style.display='none';line.style.display='inline-block';line.textContent=q.get('done')||'Starting now';return;}
    const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;
    cd.innerHTML=(h?box(h,'Hours'):'')+box(m,'Minutes')+box(x,'Seconds');
  }
  tick(); setInterval(tick,1000);
})();
</script>"""


def branded(name, center):
    body = f"""
<div class="canvas"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1023px;--edge-size:84px">
<div class="hero dim"></div>
<div class="shade-t"></div>
{logo(72, 62, 170)}
<div class="abs" style="right:72px;top:74px;display:flex;gap:14px">
  <span class="chip in">{C['date']}</span><span class="chip in">{C['venue']}</span>
</div>
<div class="abs" style="left:0;right:0;top:110px;bottom:230px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center">
{center}
</div>
<div class="abs" style="left:0;right:0;top:826px">{sponsor_row(1.08)}</div>
</div>
<div class="abs" style="left:0;right:0;bottom:0;height:57px;background:var(--color-canvas);color:var(--brown);display:flex;align-items:center;justify-content:center;gap:44px;font-size:21px;font-weight:700;letter-spacing:.06em">
  <span>{C['site']}</span><span style="color:var(--copper)">◆</span><span>{C['social']}</span><span style="color:var(--copper)">◆</span><span>{C['email']}</span>
</div>"""
    scene(name, body, opaque=True)


branded("01-starting-soon", f"""
  <div style="font-size:176px;font-weight:800;line-height:.86;letter-spacing:-.03em;text-shadow:0 6px 40px rgba(20,8,5,.45)">{C['title1']}</div>
  <div style="font-size:98px;font-weight:800;line-height:1.02;letter-spacing:-.025em;text-shadow:0 6px 40px rgba(20,8,5,.45)">{C['title2']}</div>
  <div style="font-size:40px;font-weight:500;color:var(--tan);margin-top:20px">{C['theme']}</div>
  <div id="linewrap" style="margin-top:34px;height:124px;align-items:center;display:{'flex' if CFG['start'] else 'none'}">
    <span class="pill" id="line" style="font-size:46px">{C['start']}</span>
    <div class="cd" id="cd" style="display:none"></div>
  </div>""" + COUNTDOWN_JS)

# ---------- 1b: Starting Soon, still, on the photo with the big logo ----------
scene("01b-starting-soon-still", f"""
<div class="canvas"></div>
<div class="abs edge-bottom" style="left:0;top:0;width:1920px;height:1023px;--edge-size:84px">
<div class="abs" style="inset:0;background:url(../assets/hero-logo.webp) center 0/cover no-repeat"></div>
<div class="abs" style="left:0;right:0;top:520px;bottom:0;background:linear-gradient(180deg,rgba(40,18,14,0) 0%,rgba(40,18,14,.62) 34%,rgba(40,18,14,.86) 100%)"></div>
<div class="abs" style="right:72px;top:62px;display:flex;gap:14px">
  <span class="chip in" style="background:rgba(40,18,14,.62);backdrop-filter:blur(6px)">{C['date']}</span><span class="chip in" style="background:rgba(40,18,14,.62);backdrop-filter:blur(6px)">{C['venue']}</span>
</div>
<div class="abs" style="left:0;right:0;top:640px;display:flex;flex-direction:column;align-items:center;text-align:center">
  <div style="display:flex;align-items:baseline;gap:22px;white-space:nowrap;text-shadow:0 6px 34px rgba(20,8,5,.6)">
    <span style="font-size:84px;font-weight:800;line-height:1;letter-spacing:-.03em">{C['title1']}</span>
    <span style="font-size:66px;font-weight:800;line-height:1;letter-spacing:-.02em">{C['title2']}</span>
  </div>
  <div style="font-size:30px;font-weight:500;color:var(--cream);opacity:.88;margin-top:12px;text-shadow:0 4px 24px rgba(20,8,5,.6)">{C['theme']}</div>
</div>
<div class="abs" style="left:0;right:0;top:850px">{sponsor_row(1.0)}</div>
</div>
<div class="abs" style="left:0;right:0;bottom:0;height:57px;background:var(--color-canvas);color:var(--brown);display:flex;align-items:center;justify-content:center;gap:44px;font-size:21px;font-weight:700;letter-spacing:.06em">
  <span>{C['site']}</span><span style="color:var(--copper)">◆</span><span>{C['social']}</span><span style="color:var(--copper)">◆</span><span>{C['email']}</span>
</div>""", opaque=True)

branded("10a-be-right-back", f"""
  <div class="eyebrow" style="font-size:24px;margin-bottom:22px">{C['title1']} {C['title2']}</div>
  <div style="font-size:156px;font-weight:800;line-height:.95;letter-spacing:-.03em;text-shadow:0 6px 40px rgba(20,8,5,.45)">Be Right Back</div>
  <div style="font-size:42px;font-weight:500;color:var(--tan);margin-top:26px">The session will continue in a few minutes</div>
  <div style="margin-top:34px;height:124px;display:flex;align-items:center">
    <span class="pill" id="line" style="font-size:42px">Stay tuned</span>
    <div class="cd" id="cd" style="display:none"></div>
  </div>""" + COUNTDOWN_JS)

branded("10c-lunch-break", f"""
  <div class="eyebrow" style="font-size:24px;margin-bottom:22px">{C['title1']} {C['title2']}</div>
  <div style="font-size:156px;font-weight:800;line-height:.95;letter-spacing:-.03em;text-shadow:0 6px 40px rgba(20,8,5,.45)">Lunch Break</div>
  <div style="font-size:42px;font-weight:500;color:var(--tan);margin-top:24px">Enjoy your meal — we'll be back at 1:30 PM</div>
  <div style="margin-top:34px;display:flex;gap:18px;justify-content:center;align-items:center">
    <span class="pill" style="font-size:38px">12:45 – 1:30 PM</span>
  </div>
  <div style="margin-top:30px;display:flex;gap:14px;justify-content:center">
    <span class="chip in" style="font-size:22px;padding:10px 22px">Next · 1:30 PM · Poster Session Competition &amp; Lab Lounge</span>
    <span class="chip in" style="font-size:22px;padding:10px 22px">3:30 PM · Round Table</span>
  </div>""")

branded("10b-thank-you", f"""
  <div class="eyebrow" style="font-size:24px;margin-bottom:22px">{C['title1']} {C['title2']}</div>
  <div style="font-size:164px;font-weight:800;line-height:.95;letter-spacing:-.03em;text-shadow:0 6px 40px rgba(20,8,5,.45)">Thank You</div>
  <div style="font-size:42px;font-weight:500;color:var(--tan);margin-top:26px">for joining us — see you at the next edition</div>
  <div style="margin-top:36px;display:flex;gap:18px;justify-content:center">
    <span class="pill" style="font-size:36px;padding:16px 44px">{C['site']}</span>
  </div>
  <div style="margin-top:26px;display:flex;gap:14px;justify-content:center">
    <span class="chip in" style="font-size:24px">✉ {C['email']}</span>
    <span class="chip in" style="font-size:24px">Instagram · Telegram · X · YouTube — {C['social']}</span>
  </div>""")

# ---------- 2: presenter + slides ----------
SL = (40, 40, 1344, 756, 18)
CAM = (1424, 40, 456, 342, 18)
scene("02-presenter-slides", f"""
<div class="mask" style="{mask([SL, CAM])}">
  <div class="hero deep"></div>
  <div class="abs" style="left:1424px;top:406px;width:456px;height:634px;border-radius:22px;overflow:hidden;background:var(--color-canvas)">
    <div class="abs edge-bottom" style="inset:0;--edge-size:44px">
      <div class="hero deep" style="left:-1424px;top:-406px;width:1920px;height:1080px;right:auto;bottom:auto"></div>
      <div class="abs" style="inset:0;background:rgba(249,239,209,.07)"></div>
    </div>
  </div>
  <div class="abs" style="left:1424px;top:406px;width:456px;height:634px;border-radius:22px;border:1.5px solid rgba(249,239,209,.16)"></div>
  <div class="glass" style="left:40px;top:820px;width:1344px;height:220px"></div>
</div>
{frame(*SL)}{frame(*CAM)}
{lower_third(1436, 304, 66, 23, 15, 0).replace('min-width:0px', 'width:432px')}
{logo(1464, 448, 132)}
<div class="abs" style="left:1464px;top:572px;width:396px">
  <div style="font-size:92px;font-weight:800;line-height:.88;letter-spacing:-.03em">{C['title1']}</div>
  <div style="font-size:40px;font-weight:800;line-height:1.05;letter-spacing:-.015em;margin-top:6px">{C['title2']}</div>
  <div style="font-size:20px;font-weight:500;line-height:1.35;color:var(--tan);margin-top:18px">{C['theme']}</div>
  <div class="eyebrow" style="font-size:15px;margin-top:26px">{C['date']}</div>
</div>
{talk_block()}""", ph(*SL[:4], "Slides", 18) + ph(*CAM[:4], "Presenter cam", 18))

# ---------- 3: slides full + PiP ----------
SLF = (57, 0, 1806, 1016, 0)
PIP = (1455, 776, 384, 216, 16)
scene("03-slides-full", f'''<div class="mask" style="{mask([SLF])}"><div class="hero deep"></div></div>
{frame(*PIP, cls="ring")}''', ph(*SLF[:4], "Slides") + ph(*PIP[:4], "Cam", 16), bar=True)

# ---------- 4: presenter full ----------
scene("04-presenter-full", f"""
<div class="shade-t" style="opacity:.8"></div><div class="shade-b"></div>
{logo(64, 54, 128)}
{lower_third(80, 820, 120, 46, 25, 640)}""", ph(0, 0, W, H, "Presenter camera"), bar=True)

# ---------- 5 / 6: stage full, room ----------
SMALL = f"""<div class="abs" style="left:0;top:0;width:520px;height:260px;background:radial-gradient(ellipse at 0 0,rgba(40,18,14,.55),rgba(40,18,14,0) 70%)"></div>
{logo(56, 48, 112)}"""
scene("05-stage-full", SMALL, ph(0, 0, W, H, "Stage camera"), bar=True)
scene("06-audience-room", SMALL, ph(0, 0, W, H, "Wide / audience camera"), bar=True)

# ---------- 7: split ----------
scene("07-stage-presenter-split", f"""
<div class="abs" style="left:957px;top:0;width:6px;height:1080px;background:var(--cream);box-shadow:0 0 0 1px var(--copper),0 0 26px rgba(20,8,5,.6)"></div>
<div class="abs" style="left:0;right:0;bottom:0;height:260px;background:linear-gradient(0deg,rgba(40,18,14,.55),rgba(40,18,14,0))"></div>
<div class="abs" style="left:858px;top:850px;width:204px;height:116px;border-radius:24px;background:linear-gradient(135deg,#3B201A,#62281E);border:3px solid var(--cream);box-shadow:0 0 0 2px var(--copper),0 14px 40px rgba(20,8,5,.6)"></div>
{logo(895, 869, 130)}""", ph(0, 0, 960, H, "Stage camera") + ph(960, 0, 960, H, "Presenter camera"), bar=True)

# ---------- 8: presenter + room (Q&A) ----------
INS = (1300, 650, 580, 326, 18)
scene("08-qa-presenter-room", f"""
<div class="shade-t"></div>
{logo(56, 48, 112)}
<div class="abs" style="left:0;right:0;top:44px;text-align:center">
  <div style="display:inline-flex;align-items:center;gap:26px;padding:14px 40px 14px 34px;border-radius:999px;background:linear-gradient(135deg,#3B201A,#62281E);border:3px solid var(--cream);box-shadow:0 0 0 2px var(--copper),0 14px 40px rgba(20,8,5,.55)">
    <span style="font-size:60px;font-weight:800;line-height:1;letter-spacing:-.02em">Q&amp;A</span>
    <span style="width:2px;height:46px;background:rgba(249,239,209,.35)"></span>
    <span class="eyebrow" style="font-size:20px">Questions &amp; Answers</span>
  </div>
</div>
{frame(*INS, cls="ring")}
{lower_third(1318, 896, 62, 22, 15, 260)}""", ph(0, 0, W, H, "Wide / audience camera") + ph(*INS[:4], "Presenter cam", 18), bar=True)

# ---------- 8b: picture-in-picture (Q&A without the label, name bar or top shade) ----------
scene("08b-pip-presenter-room", f"""
{logo(56, 48, 112)}
{frame(*INS, cls="ring")}""", ph(0, 0, W, H, "Wide / main camera") + ph(*INS[:4], "PiP camera", 18), bar=True)

# ---------- 9: video playback ----------
scene("09-video-playback", "", ph(57, 0, 1806, 1016, "Media source"), opaque=True, bar=True)


# ---------- write + render ----------
def page(body, opaque):
    cls = ' class="opaque"' if opaque else ""
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>WSS-11 OBS</title>'
            f'<link rel="stylesheet" href="../assets/wss.css"></head><body{cls}>'
            f'<div class="stage">{body}</div></body></html>')


@functools.lru_cache(None)
def chromium():
    """Chrome, Chromium or Edge: $CHROME if set, else PATH, else the usual install folders (macOS, Windows)."""
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    for c in ("chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome",
              "microsoft-edge", "msedge"):
        if shutil.which(c):
            return shutil.which(c)
    apps = ("Google Chrome.app/Contents/MacOS/Google Chrome", "Chromium.app/Contents/MacOS/Chromium",
            "Microsoft Edge.app/Contents/MacOS/Microsoft Edge")
    places = [pathlib.Path(d) / a for d in ("/Applications", pathlib.Path.home() / "Applications") for a in apps]
    exes = ("Google/Chrome/Application/chrome.exe", "Chromium/Application/chrome.exe",
            "Microsoft/Edge/Application/msedge.exe")
    for var in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"):
        if os.environ.get(var):
            places += [pathlib.Path(os.environ[var]) / e for e in exes]
    for p in places:
        if p.is_file():
            return str(p)
    sys.exit("Chrome, Chromium or Edge not found: install one, or set CHROME to its executable")


def render(src, out):
    subprocess.run([chromium(), "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--force-device-scale-factor=1", f"--window-size={W},{H}",
                    "--default-background-color=00000000", "--virtual-time-budget=4000",
                    f"--screenshot={out}", src.as_uri()],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    sd = ROOT / "scenes"
    pd = ROOT / "png" / {"full": "", "empty": "empty-fields", "none": "no-fields"}[VARIANT]
    pvd = pd / "preview"
    tag = "" if VARIANT == "full" else f".{VARIANT}"
    for d in (sd, pd, pvd):
        d.mkdir(parents=True, exist_ok=True)
    only = set(sys.argv[1:]) or (set(FIELD_SCENES) if VARIANT != "full" else set())
    for name, body, placeholders, opaque in SCENES:
        if only and not any(name.startswith(o) for o in only):
            continue
        (sd / f"{name}{tag}.html").write_text(page(body, opaque), encoding="utf-8")
        (sd / f"{name}{tag}.preview.html").write_text(page(placeholders + body, opaque), encoding="utf-8")
        render(sd / f"{name}{tag}.html", pd / f"{name}.png")
        render(sd / f"{name}{tag}.preview.html", pvd / f"{name}.png")
        print("rendered", name)


if __name__ == "__main__":
    main()
