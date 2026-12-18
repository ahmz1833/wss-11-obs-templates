#!/usr/bin/env python3
"""One importable OBS scene collection per online presenter (Fri, December 18).

    python3 make_obs_presenters.py                    # all 16, image paths point at this folder
    python3 make_obs_presenters.py --root /other/path  # if the templates live elsewhere on the OBS machine

Writes online-templates/<HHMM>-<name>/OBS-<HHMM>-<name>.json
In OBS: Scene Collection -> Import -> pick the file, then switch to that collection.

Scenes, in show order:
  1 Starting Soon · 2 WSS-11 + Sponsors · 3 Intro · 4 Host + Speaker · 5 Camera + Slides
  6 Slides Only · 7 Be Right Back · 8 Thank You, Sponsors · 9 Goodbye
Live inputs (pick the device/window once after import; every scene shares them):
  Slides (window) · Speaker camera (window) · Host camera (window) · Background music
English talks also get "Subtitles (browser)" (http://127.0.0.1:8765/en, 1800x150 page stretched to
1954x169 at -17,796, centred over the overlay's subtitle box) in scenes 4-6.
Persian talks have no subtitle box, so their camera and slide boxes are larger.
"""
import argparse, json, pathlib
import make_obs as mo
import online_templates as ot

HERE = pathlib.Path(__file__).resolve().parent


def collection(s, root):
    fa = ot.persian(s)
    folder = f"{ot.hhmm(s['time'])}-{ot.ws.slug(s['name'])}"
    sources, scenes = {}, []

    def add(x):
        sources.setdefault(x["name"], x)
        return x["name"]

    def img(label, rel):
        return add(mo.source(label, "image_source", {"file": str((root / rel).resolve()), "unload": False}))

    SLIDES = add(mo.source("Slides (window)", "pipewire-window-capture-source", {"ShowCursor": False}))
    SPEAKER = add(mo.source("Speaker camera (window)", "pipewire-window-capture-source", {"ShowCursor": False}))
    HOST = add(mo.source("Host camera (window)", "pipewire-window-capture-source", {"ShowCursor": False}))
    MUSIC = add(mo.source("Background music", "ffmpeg_source",
                          {"is_local_file": True, "local_file": "", "looping": True,
                           "restart_on_activate": False, "close_when_inactive": False}, volume=0.1))

    SUBS = add(mo.source("Subtitles (browser)", "browser_source", {
        "url": "http://127.0.0.1:8765/en", "width": 1800, "height": 150, "fps": 30,
        "css": "body { background-color: rgba(0, 0, 0, 0); margin: 0px auto; overflow: hidden; }",
        "reroute_audio": False, "shutdown": False, "restart_when_active": False}))
    sub = [] if fa else [(SUBS, -17, 796, 1954, 169, "stretch")]  # Persian talks have no subtitle box

    def scene(name, layers):
        items = [mo.item(src, i + 1, *geo) for i, (src, *geo) in enumerate(layers)]
        scenes.append(mo.source(name, "scene", {"id_counter": len(items), "custom_size": False, "items": items},
                                canvas_uuid=""))

    t = f"online-templates/{folder}"
    cam_h = 910 if fa else 750
    if fa:
        SL3, CAM3, SL4 = (24, 83, 1408, 792), (1456, 83, 440, 330), (160, 28, 1600, 900)
    else:
        SL3, CAM3, SL4 = (24, 24, 1344, 756), (1392, 24, 504, 378), (288, 24, 1344, 756)

    scene("1 Starting Soon", [(img("Overlay · Starting Soon", "png/01-starting-soon.png"),), (MUSIC,)])
    scene("2 WSS-11 + Sponsors", [(img("Overlay · WSS-11 + Sponsors", "png/01b-starting-soon-still.png"),), (MUSIC,)])
    scene("3 Intro", [(img("Overlay · Intro", f"{t}/1-intro.png"),), (MUSIC,)])
    scene("4 Host + Speaker", [
        (HOST, 24, 24, 924, cam_h, "fill"), (SPEAKER, 972, 24, 924, cam_h, "fill"),
        (img("Overlay · Host + Speaker", f"{t}/2-host-speaker.png"),)] + sub)
    scene("5 Camera + Slides", [
        (SLIDES, *SL3, "fit"), (SPEAKER, *CAM3, "fill"),
        (img("Overlay · Camera + Slides", f"{t}/3-camera-slides.png"),)] + sub)
    scene("6 Slides Only", [(SLIDES, *SL4, "fit"), (img("Overlay · Slides Only", f"{t}/4-slides.png"),)] + sub)
    scene("7 Be Right Back", [(img("Overlay · Be Right Back", "png/10a-be-right-back.png"),), (MUSIC,)])
    scene("8 Thank You, Sponsors", [(img("Overlay · Thank You, Sponsors", "png/sponsor-thanks/thank-sponsors.png"),),
                                    (MUSIC,)])
    scene("9 Goodbye", [(img("Overlay · Goodbye", "png/10b-thank-you.png"),), (MUSIC,)])

    first = scenes[0]["name"]
    audio = lambda name, sid: mo.source(name, sid, {"device_id": "default"})
    return folder, {
        "name": f"WSS-11 · {s['time']} · {s['name']}",
        "DesktopAudioDevice1": audio("Desktop Audio", "pulse_output_capture"),
        "AuxAudioDevice1": audio("Mic/Aux", "pulse_input_capture"),
        "current_scene": first, "current_program_scene": first,
        "scene_order": [{"name": x["name"]} for x in scenes],
        "sources": list(sources.values()) + scenes,
        "groups": [], "quick_transitions": [], "transitions": [], "saved_projectors": [], "canvases": [],
        "current_transition": "Fade", "transition_duration": 300, "preview_locked": False,
        "scaling_enabled": False, "scaling_level": 0, "scaling_off_x": 0.0, "scaling_off_y": 0.0,
        "resolution": {"x": mo.W, "y": mo.H}, "modules": {}, "version": 2,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(HERE), help="folder that holds png/ and online-templates/")
    a = ap.parse_args()
    root = pathlib.Path(a.root).expanduser().resolve()
    for s in sorted(ot.DATA, key=lambda s: (ot.hhmm(s["time"]), s["id"])):
        folder, data = collection(s, root)
        missing = [x["settings"]["file"] for x in data["sources"]
                   if x["id"] == "image_source" and not pathlib.Path(x["settings"]["file"]).exists()]
        if missing and root == HERE:
            raise SystemExit("missing images:\n  " + "\n  ".join(missing))
        out = HERE / "online-templates" / folder / f"OBS-{folder}.json"
        out.write_text(json.dumps(data, indent=4, ensure_ascii=False))
        print(f"wrote {out.relative_to(HERE)} ({len(data['scene_order'])} scenes)")


if __name__ == "__main__":
    main()
