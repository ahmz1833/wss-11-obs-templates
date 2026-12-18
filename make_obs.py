#!/usr/bin/env python3
"""Build an OBS scene collection (JSON) for the WSS-11 templates.

    python3 make_obs.py                 # image paths point at this folder
    python3 make_obs.py --root /other/path/to/templates
    python3 make_obs.py --platform windows --root "C:/WSS/templates"   # for another laptop

Writes obs/WSS-11.json. In OBS: Scene Collection -> Import -> pick the file.
Made for OBS 30+. Capture, camera and audio sources match the platform the script runs on
(Linux Wayland or X11, Windows, macOS); --platform picks another one.
"""
import argparse, json, os, pathlib, re, sys, uuid

HERE = pathlib.Path(__file__).resolve().parent
W, H = 1920, 1080
NS = uuid.UUID("6f1b3c1e-0b5e-4a4a-9d0e-57a5511c0b11")  # stable uuids between runs


# OBS source ids (and their "hide the cursor" setting) per platform
PLATFORMS = {
    "linux": dict(screen=("pipewire-screen-capture-source", {"ShowCursor": False}),
                  window=("pipewire-window-capture-source", {"ShowCursor": False}),
                  camera=("v4l2_input", {"device_id": ""}), desktop="pulse_output_capture", mic="pulse_input_capture"),
    "linux-x11": dict(screen=("xshm_input", {"show_cursor": False}),
                      window=("xcomposite_input", {"show_cursor": False}),
                      camera=("v4l2_input", {"device_id": ""}), desktop="pulse_output_capture", mic="pulse_input_capture"),
    "windows": dict(screen=("monitor_capture", {"capture_cursor": False}),
                    window=("window_capture", {"cursor": False}),
                    camera=("dshow_input", {}), desktop="wasapi_output_capture", mic="wasapi_input_capture"),
    # macOS has no system-wide desktop audio device: add "macOS Audio Capture" by hand if needed
    "mac": dict(screen=("screen_capture", {"type": 0, "show_cursor": False}),
                window=("screen_capture", {"type": 1, "show_cursor": False}),
                camera=("macos-avcapture", {}), desktop=None, mic="coreaudio_input_capture"),
}


def this_platform():
    if sys.platform == "win32":
        return "windows"
    if sys.platform == "darwin":
        return "mac"
    return "linux-x11" if os.environ.get("XDG_SESSION_TYPE") == "x11" else "linux"


def add_args(ap, root_help):
    ap.add_argument("--root", default=str(HERE), help=root_help)
    ap.add_argument("--platform", choices=sorted(PLATFORMS), default=this_platform(),
                    help="OS of the laptop that runs OBS (default: this one, %(default)s)")


def root_path(root):
    """The templates folder as OBS wants it: absolute, with forward slashes (also on Windows)."""
    if re.match(r"^[A-Za-z]:[\\/]", root):  # a Windows path, maybe given on another OS
        return root.replace("\\", "/").rstrip("/")
    return pathlib.Path(root).expanduser().resolve().as_posix()


def check_images(data, root):
    """When the templates folder is on this machine, every overlay must exist."""
    if not pathlib.Path(root).is_dir():
        print(f"note: {root} is not on this machine, so image paths are not checked")
        return
    missing = [x["settings"]["file"] for x in data["sources"]
               if x["id"] == "image_source" and not pathlib.Path(x["settings"]["file"]).is_file()]
    if missing:
        raise SystemExit("missing images:\n  " + "\n  ".join(missing))


def capture(name, kind, platform):
    sid, settings = PLATFORMS[platform][kind]
    return source(name, sid, dict(settings))


def global_audio(platform):
    P = PLATFORMS[platform]
    audio = {"AuxAudioDevice1": source("Mic/Aux", P["mic"], {"device_id": "default"})}
    if P["desktop"]:
        audio["DesktopAudioDevice1"] = source("Desktop Audio", P["desktop"], {"device_id": "default"})
    return audio


def uid(name):
    return str(uuid.uuid5(NS, name))


def source(name, sid, settings, versioned=None, **extra):
    s = {
        "name": name, "uuid": uid("src:" + name), "id": sid, "versioned_id": versioned or sid,
        "settings": settings, "mixers": 255, "sync": 0, "flags": 0, "volume": 1.0, "balance": 0.5,
        "enabled": True, "muted": False, "push-to-mute": False, "push-to-mute-delay": 0,
        "push-to-talk": False, "push-to-talk-delay": 0, "hotkeys": {}, "deinterlace_mode": 0,
        "deinterlace_field_order": 0, "monitoring_type": 0, "private_settings": {},
    }
    s.update(extra)
    return s


def item(src, iid, x=0, y=0, bw=0, bh=0, fit=None):
    """fit: None = native size; 'stretch' = fill the box exactly; 'fill' = cover the box and crop;
    'fit' = fit inside the box."""
    bounds_type = {None: 0, "stretch": 1, "fit": 2, "fill": 3}[fit]
    return {
        "name": src, "source_uuid": uid("src:" + src), "visible": True, "locked": False, "rot": 0.0,
        "align": 5, "bounds_type": bounds_type, "bounds_align": 0, "bounds_crop": fit == "fill",
        "crop_left": 0, "crop_top": 0, "crop_right": 0, "crop_bottom": 0, "id": iid,
        "group_item_backup": False, "pos": {"x": float(x), "y": float(y)}, "scale": {"x": 1.0, "y": 1.0},
        "bounds": {"x": float(bw), "y": float(bh)}, "scale_filter": "disable",
        "blend_method": "default", "blend_type": "normal",
        "show_transition": {"duration": 300}, "hide_transition": {"duration": 300}, "private_settings": {},
    }


def build(root, platform):
    png = lambda p: f"{root}/png/{p}"
    sources, scenes = {}, []

    def add(s):
        sources.setdefault(s["name"], s)
        return s["name"]

    def img(label, path):
        return add(source(label, "image_source", {"file": png(path), "unload": False}))

    # live inputs, shared by every scene that uses them
    SLIDES = add(capture("Slides (screen capture)", "screen", platform))
    PRES = add(capture("Presenter camera", "camera", platform))
    STAGE = add(capture("Stage camera", "camera", platform))
    ROOM = add(capture("Room camera", "camera", platform))
    MUSIC = add(source("Background music", "ffmpeg_source",
                       {"is_local_file": True, "local_file": "", "looping": True,
                        "restart_on_activate": False, "close_when_inactive": False},
                       volume=0.1))  # about -20 dB
    VIDEO = add(source("Video", "ffmpeg_source",
                       {"is_local_file": True, "local_file": "", "looping": False,
                        "restart_on_activate": True, "close_when_inactive": True},
                       monitoring_type=2))  # Monitor and Output

    def scene(name, layers):
        items = [item(src, i + 1, *geo) for i, (src, *geo) in enumerate(layers)]
        scenes.append(source(name, "scene", {"id_counter": len(items), "custom_size": False, "items": items},
                             canvas_uuid=""))

    full = (0, 0, W, H, "fill")
    scene("01 Starting Soon", [(img("Overlay · Starting Soon", "01-starting-soon.png"),), (MUSIC,)])
    scene("01b Title (still)", [(img("Overlay · Title (still)", "01b-starting-soon-still.png"),), (MUSIC,)])
    scene("02 Presenter + Slides", [
        (SLIDES, 24, 24, 1344, 756, "fit"),
        (PRES, 1392, 24, 504, 378, "fill"),
        (img("Overlay · Presenter + Slides (F)", "no-fields/02-iterations/02-F-big-presenter-mountains.png"),)])
    scene("03 Slides Full", [
        (SLIDES, 57, 0, 1806, 1016, "fit"),
        (PRES, 1455, 776, 384, 216, "fill"),
        (img("Overlay · Slides Full", "03-slides-full.png"),)])
    scene("04 Presenter Full", [(PRES, *full), (img("Overlay · Presenter Full", "no-fields/04-presenter-full.png"),)])
    scene("05 Stage Full", [(STAGE, *full), (img("Overlay · Stage Full", "05-stage-full.png"),)])
    scene("06 Audience / Room", [(ROOM, *full), (img("Overlay · Audience / Room", "06-audience-room.png"),)])
    scene("07 Stage + Presenter", [
        (STAGE, 0, 0, 960, H, "fill"), (PRES, 960, 0, 960, H, "fill"),
        (img("Overlay · Stage + Presenter", "07-stage-presenter-split.png"),)])
    scene("08 Q&A", [
        (ROOM, *full), (PRES, 1300, 650, 580, 326, "fill"),
        (img("Overlay · Q&A", "no-fields/08-qa-presenter-room.png"),)])
    scene("08b Picture-in-Picture", [
        (ROOM, *full), (PRES, 1300, 650, 580, 326, "fill"),
        (img("Overlay · Picture-in-Picture", "08b-pip-presenter-room.png"),)])
    scene("09 Video Playback", [
        (img("Background · Video Playback", "09-video-playback.png"),), (VIDEO, 57, 0, 1806, 1016, "fit")])
    scene("10a Be Right Back", [(img("Overlay · Be Right Back", "10a-be-right-back.png"),), (MUSIC,)])
    scene("10c Lunch Break", [(img("Overlay · Lunch Break", "10c-lunch-break.png"),), (MUSIC,)])
    scene("10b Thank You", [(img("Overlay · Thank You", "10b-thank-you.png"),), (MUSIC,)])

    first = scenes[0]["name"]
    return {
        "name": "WSS-11", **global_audio(platform),
        "current_scene": first, "current_program_scene": first,
        "scene_order": [{"name": s["name"]} for s in scenes],
        "sources": list(sources.values()) + scenes,
        "groups": [], "quick_transitions": [], "transitions": [], "saved_projectors": [], "canvases": [],
        "current_transition": "Fade", "transition_duration": 300, "preview_locked": False,
        "scaling_enabled": False, "scaling_level": 0, "scaling_off_x": 0.0, "scaling_off_y": 0.0,
        "resolution": {"x": W, "y": H}, "modules": {}, "version": 2,
    }


def main():
    ap = argparse.ArgumentParser()
    add_args(ap, "folder that holds png/ on the OBS laptop (default: this folder)")
    ap.add_argument("--out", default=str(HERE / "obs" / "WSS-11.json"))
    a = ap.parse_args()
    root = root_path(a.root)
    data = build(root, a.platform)
    check_images(data, root)
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {out} ({len(data['scene_order'])} scenes, {a.platform})")


if __name__ == "__main__":
    main()
