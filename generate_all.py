#!/usr/bin/env python3
"""Run every generator, in order, so all generated files are up to date.

    python3 generate_all.py                  # render every PNG, then build the OBS scene collections
    python3 generate_all.py --obs-only       # only the OBS scene collections (fast, no browser needed)
    python3 generate_all.py --platform windows --root "C:/WSS/templates"   # collections for another laptop

--root and --platform go to make_obs.py and make_obs_presenters.py (see those files).
Not generated here: png/overview.png, png/intros-overview.png, png/field-versions.png and
png/no-fields/02-iterations/compare.png, which were put together by hand.
"""
import argparse, json, os, pathlib, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parent


def online_ids():
    data = json.loads((HERE / "data" / "seminars.json").read_text(encoding="utf-8"))
    return [str(s["id"]) for s in data if s["mode"] == "Online"]


def steps(obs_args, obs_only):
    render = [
        ("scenes (png/)", ["build.py"], {}),
        ("scenes, empty name fields", ["build.py"], {"WSS_VARIANT": "empty"}),
        ("scenes, no name fields", ["build.py"], {"WSS_VARIANT": "none"}),
        ("layout iterations for scene 02", ["iterations_02.py"], {}),
        ("speaker intros", ["intros.py", "all"], {}),
        ("round tables", ["roundtables.py"], {}),
        ("sponsor talks and logos", ["sponsor_talks.py"], {}),
        ("sponsor thank-you slide", ["sponsor_thanks.py"], {}),
        ("webinar layouts", ["webinar.py"], {}),
        ("webinar layout F per online speaker", ["webinar_speakers.py", *online_ids()], {}),
        ("online-templates/ per presenter", ["online_templates.py"], {}),
        ("online round table", ["online_roundtable.py"], {}),
    ]
    obs = [
        ("OBS collection obs/WSS-11.json", ["make_obs.py", *obs_args], {}),
        ("OBS collections per presenter", ["make_obs_presenters.py", *obs_args], {}),
    ]
    return obs if obs_only else render + obs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--obs-only", action="store_true", help="skip rendering, only build the OBS collections")
    ap.add_argument("--root", help="templates folder on the OBS laptop (default: this folder)")
    ap.add_argument("--platform", help="OS of the OBS laptop: linux, linux-x11, windows or mac (default: this one)")
    a = ap.parse_args()
    obs_args = [x for k in ("root", "platform") if getattr(a, k) for x in (f"--{k}", getattr(a, k))]
    start = time.time()
    todo = steps(obs_args, a.obs_only)
    for n, (label, argv, env) in enumerate(todo, 1):
        print(f"[{n}/{len(todo)}] {label}", flush=True)
        r = subprocess.run([sys.executable, argv[0], *argv[1:]], cwd=HERE, env={**os.environ, **env},
                           stdout=subprocess.DEVNULL)
        if r.returncode:
            sys.exit(f"failed: python {' '.join(argv)} (exit {r.returncode})")
    print(f"done in {time.time() - start:.0f}s")


if __name__ == "__main__":
    main()
