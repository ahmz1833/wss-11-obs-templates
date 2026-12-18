# WSS-11 OBS scene templates

Canvas: **1920×1080**. The brand assets come from wss-sharif.com: the Raleway font, the vector logo, the hero image and the brown/cream/copper palette.

## Files
- `png/NN-*.png`: the files you add to OBS. Scenes 01, 10a, 10b and 09 are full, opaque images. Every other PNG is a **transparent overlay**.
- `png/preview/`: the same scenes with labelled placeholder boxes, for review only.
- `scenes/*.html`: the source pages. Scenes 01 and 10a can also be added as a **Browser Source** to get a live countdown (see below).
- `build.py`: change the names, start time and talk title in `CFG` at the top, then run `python3 build.py`. To re-render only some scenes, pass their numbers, for example `python3 build.py 02 04`.

## Requirements
The generators run on Linux, macOS and Windows with **Python 3.9 or newer** and no extra packages. To render PNGs they need **Chrome, Chromium or Edge**. They look for it on the PATH and in the usual install folders. If yours is somewhere else, set `CHROME` to its executable, for example `CHROME="/path/to/chrome" python3 build.py`. On Windows, run `py` or `python` instead of `python3`.

## Regenerate everything
`python3 generate_all.py` runs every generator in order: it renders all the PNGs, then builds the OBS scene collections. Use `--obs-only` to rebuild only the OBS collections, which is fast and needs no browser. It also passes `--root` and `--platform` to the OBS step.

## Import into OBS (all scenes at once)
`make_obs.py` builds an OBS scene collection with all 11 scenes already laid out. Presenter + Slides uses layout F, and Presenter Full and Q&A use the no-fields overlays.

1. Run `python3 make_obs.py`. It writes `obs/WSS-11.json`, with image paths pointing at this folder. If you move the folder, run it again. To point it at another folder, use `python3 make_obs.py --root /path/to/templates`.
   The capture, camera and audio sources match the system it runs on: Linux (Wayland or X11), Windows or macOS. To build the collection for another laptop, add `--platform linux|linux-x11|windows|mac` and that laptop's `--root`, for example `--platform windows --root "C:/WSS/templates"`.
2. In OBS, go to **Scene Collection → Import**, choose `obs/WSS-11.json`, then switch to the **WSS-11** collection.
3. Set up the shared inputs once. Each is a single source used in every scene that needs it:
   - **Slides (screen capture)**: double-click it and pick the screen or window with the slides.
   - **Presenter camera**, **Stage camera**, **Room camera**: pick each device.
   - **Background music**: choose an audio file. It plays in Starting Soon, Be Right Back and Thank You at about −20 dB, looping.
   - **Video**: choose the video file. It's already set to restart when the scene opens and to **Monitor and Output**.
4. Set the canvas to 1920×1080 in Settings → Video.

Every camera is set to fill its box and crop the overflow, and slides and video fit inside their box, so nothing needs resizing. The generated JSON contains absolute paths on your machine, so it's ignored by git: every clone builds its own. The same applies to the per-presenter collections from `make_obs_presenters.py` (`online-templates/*/OBS-*.json`), which take the same `--root` and `--platform` options.

## Sponsors
Every scene shows the hosts (Sharif University and SSC) and the sponsors (Nobitex, Sotoon, Tapsi, Jabama, Mofid, APK, Quera).
- Starting Soon, Be Right Back and Thank You have the sponsors in a row above the mountain edge.
- Presenter + Slides has them in the "Now presenting" bar.
- Every other scene has a 64 px sponsor bar along the bottom.
- Slides (scene 3) and video (scene 9) are scaled to 1806×1016 so the bar never covers them.

The logos are in `assets/sponsors/`. The Nobitex and Sotoon wordmarks are recoloured white so they read on the dark brown. To add or remove a sponsor, edit `SPONSORS` in `build.py`. Quera was redrawn as a vector from the PNG. Tapsi uses a stacked layout with the Persian wordmark: `tapsi-stacked.svg` has navy text for light backgrounds and `tapsi-stacked-white.svg` has white text for these scenes.

## Versions without name fields
Three scenes carry a presenter name or talk title: 02 Presenter + Slides, 04 Presenter Full and 08 Q&A. Each has two extra versions. Use the same OBS positions as the main version.

| Folder | What's different | Use it when |
|---|---|---|
| `png/` | Name, role and talk title filled in from `build.py` | You render a PNG per speaker |
| `png/empty-fields/` | The cream name bars and the "Now presenting" heading stay, but there's no text in them | You type names live with OBS Text sources |
| `png/no-fields/` | Name bars and talk title removed. In scene 02 the sponsors are centred in the bottom panel | No names on screen |

Where to put OBS Text sources on the `empty-fields` versions (font Raleway ExtraBold for names, SemiBold for roles):

| Scene | Name bar (x, y, w×h) | Name / role size and colour |
|---|---|---|
| 02 | 1436, 304, 432×66 (text starts at x 1472) | 23 px `#3B201A` / 15 px `#A2614A` |
| 02 talk title | text at x 84, y 880, max width 1256 | 58 px `#F9EFD1` |
| 04 | 80, 820, 640×120 (text starts at x 116) | 46 px `#3B201A` / 25 px `#A2614A` |
| 08 | 1318, 896, 260×62 (text starts at x 1354) | 22 px `#3B201A` / 15 px `#A2614A` |

To rebuild them: `WSS_VARIANT=empty python3 build.py` or `WSS_VARIANT=none python3 build.py`.

## How to build each scene in OBS
Sources are listed **bottom to top**. In OBS the last source in the list is the bottom layer, so add them in this order and keep the overlay PNG as the top layer. Set each camera with Right-click → Transform → Edit Transform: position, then **Bounding Box Type "Scale to outer bounds"** and the box size, plus **Crop to Bounding Box**.

| # | Scene | Bottom → top | Positions (x, y, w×h) |
|---|---|---|---|
| 1 | Starting Soon | `01-starting-soon.png` (or the HTML, see below), music (Media Source, about −20 dB, loop) | full screen |
| 2 | Presenter + Slides | Slides capture, presenter cam, then `02-presenter-slides.png` | Slides 40, 40, 1344×756 · Cam 1424, 40, 456×342 |
| 3 | Slides Full | Slides capture, presenter cam, then `03-slides-full.png` | Slides 57, 0, 1806×1016 · Cam 1455, 776, 384×216 |
| 4 | Presenter Full | Presenter cam, then `04-presenter-full.png` | Cam 0, 0, 1920×1080 |
| 5 | Stage Full | Stage cam, then `05-stage-full.png` | Cam 0, 0, 1920×1080 |
| 6 | Audience / Room | Wide cam, then `06-audience-room.png` | Cam 0, 0, 1920×1080 |
| 7 | Stage + Presenter | Stage cam, presenter cam, then `07-stage-presenter-split.png` | Stage 0, 0, 960×1080 · Presenter 960, 0, 960×1080 (crop to the centre) |
| 8 | Q&A | Wide cam, presenter cam, then `08-qa-presenter-room.png` | Wide 0, 0, 1920×1080 · Cam 1300, 650, 580×326 |
| 9 | Video Playback | `09-video-playback.png` (black), then a Media Source | Video 57, 0, 1806×1016 |
| 10 | BRB / Thank You | `10a-be-right-back.png` / `10b-thank-you.png`, music | full screen |

Tip: in OBS, add each camera **once** and reuse it in other scenes with *Add → Existing source*. Do the same for the overlay text if you build it in OBS.

**Video playback (scene 9):** in Media Source properties, enable **Restart playback when source becomes active**. Then go to Edit → Advanced Audio Properties and set the source to **Monitor and Output**.

## Live countdown (Browser Source)
In scenes 1 and 10a, add a **Browser Source** instead of the PNG. Tick **Local file** and choose `scenes/01-starting-soon.html`. Set the size to 1920×1080. To pass options, turn off Local file and use a URL instead:

```
file:///<full path>/scenes/01-starting-soon.html?countdown=18:00
```

- `countdown=18:00` counts down to 18:00 today, in the computer's local time. A full date/time such as `2026-12-17T18:00` also works.
- `line=Starting%20at%2019:30` changes the text in the pill.
- `done=We're%20live` changes the text shown when the countdown reaches zero. The default is "Starting now".

## Presenter names
OBS can't change text inside a PNG. You can handle the lower thirds in either of two ways:
1. Set `presenter` / `role` / `talk` in `build.py` and re-render. This takes about 3 seconds per scene and suits a known speaker list.
2. Render a version with the name left blank, then place an OBS **Text (FreeType 2 / GDI+)** source on the cream bar. Use Raleway ExtraBold at 46 px in `#3B201A` for scene 4.
