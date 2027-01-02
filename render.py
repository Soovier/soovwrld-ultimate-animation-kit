"""render.py: turns the shots of a film into pictures and clips.

    python render.py FILM [SHOT ...] [--test | --draft] [--workers N] [--percent P] [--samples S] [--frame F]

    python render.py starter --test                  one small picture of every shot, all on one sheet
    python render.py starter s02 --draft             one shot as a small moving draft
    python render.py return_to_sender s08            one shot in full quality
    python render.py return_to_sender                the whole film, 1080 x 1920

Finished pictures are kept. Stop whenever you like and start the same command again: only the missing ones are rendered.
Changed a shot? Delete its folder in out/FILM/... or add --again.
"""

import argparse, concurrent.futures as cf, glob, importlib.util, json, os, shutil, subprocess as sp, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
QUALITY = {"test": (30, 12), "draft": (34, 10), "final": (100, 20)}  # percent of 1080 x 1920, samples per pixel


def graphics_memory():
    """Memory of the graphics card in GB, 0 if there is none that nvidia-smi knows."""
    try:
        o = sp.run(["nvidia-smi", "--query-gpu=memory.total", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20).stdout
        return max(int(x) for x in o.split()) / 1024
    except Exception:
        return 0


def check():
    if importlib.util.find_spec("bpy") is None:
        sys.exit(
            "Blender's Python module is missing.\n"
            "  1. You need Python 3.13 (you have %d.%d).\n  2. pip install -r requirements.txt\nOr use colab/Render_on_Colab.ipynb, nothing to install there."
            % sys.version_info[:2]
        )
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg is missing. Windows: winget install ffmpeg   Mac: brew install ffmpeg   Linux: sudo apt install ffmpeg")


def done(folder, name):
    return len([f for f in os.listdir(folder) if f.startswith(name + "_") and f.endswith(".png")]) if os.path.isdir(folder) else 0


def one(job):
    film, name, n, pct, spp, out, env, want = job
    folder = os.path.join(out, "pictures", name)
    os.makedirs(folder, exist_ok=True)
    log = os.path.join(out, "logs", name + ".txt")
    os.makedirs(os.path.dirname(log), exist_ok=True)
    e = dict(os.environ, PYTHONPATH=os.path.join(HERE, "studio"), PYTHONUTF8="1", **env)
    for _ in range(2):  # a second try if a graphics driver had a hiccup
        if done(folder, name) >= want and not env.get("AGAIN"):
            break
        with open(log, "w") as f:
            sp.run(
                [sys.executable, os.path.join(film, "film.py"), name, str(pct), str(spp), "1", "9999", "1", folder], env=e, stdout=f, stderr=sp.STDOUT
            )
        env.pop("AGAIN", None)
        e.pop("AGAIN", None)
    k = done(folder, name)
    if k < want:
        tail = open(log, errors="replace").read().strip().splitlines()[-12:]
        print(f"{name:5} {k}/{want}  PROBLEM, the end of {os.path.relpath(log)}:\n      " + "\n      ".join(tail), flush=True)
    return name, k, want


def clip(out, name):
    """PNG pictures of one shot -> a nearly lossless clip that cut.py works with."""
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-framerate",
            "24",
            "-i",
            os.path.join(out, "pictures", name, name + "_%04d.png"),
            "-c:v",
            "libx264",
            "-crf",
            "10",
            "-pix_fmt",
            "yuv444p",
            os.path.join(out, name + ".mp4"),
        ],
        check=True,
    )


def sheet(out, names, path):
    from PIL import Image, ImageDraw, ImageFont

    w, cols = 270, min(8, max(4, int(len(names) ** 0.5 * 1.35 + 0.5)))
    h = w * 16 // 9
    rows = (len(names) + cols - 1) // cols
    S = Image.new("RGB", (cols * (w + 8) + 8, rows * (h + 8) + 8), "#14101f")
    font = ImageFont.truetype(os.path.join(HERE, "studio", "fonts", "Oswald-wght.ttf"), 26)
    for i, n in enumerate(names):
        d = os.path.join(out, "pictures", n)
        f = sorted(os.listdir(d)) if os.path.isdir(d) else []
        if not f:
            continue
        x, y = 8 + i % cols * (w + 8), 8 + i // cols * (h + 8)
        S.paste(Image.open(os.path.join(d, f[0])).convert("RGB").resize((w, h), Image.LANCZOS), (x, y))
        ImageDraw.Draw(S).text((x + 9, y + 3), n, font=font, fill="#ffd54a", stroke_width=3, stroke_fill="#14101f")
    S.save(path, quality=90)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film")
    p.add_argument("shots", nargs="*")
    p.add_argument("--test", action="store_true")
    p.add_argument("--draft", action="store_true")
    p.add_argument("--again", action="store_true", help="render pictures that exist already once more")
    p.add_argument("--workers", type=int, default=0, help="shots rendered side by side, default fits your graphics card")
    p.add_argument("--percent", type=int)
    p.add_argument("--samples", type=int)
    p.add_argument("--frame", type=float, default=0.55, help="which moment --test shows, 0 = start of the shot, 1 = end")
    a = p.parse_args()
    check()
    film = os.path.join(HERE, "films", a.film)
    if not os.path.exists(os.path.join(film, "film.py")):
        sys.exit(
            f"There is no film called {a.film}. You have: "
            + ", ".join(sorted(d for d in os.listdir(os.path.join(HERE, "films")) if os.path.exists(os.path.join(HERE, "films", d, "film.py"))))
        )
    if not os.path.exists(os.path.join(film, "timeline.json")):
        sys.exit(f"{a.film} has no timeline yet. Run: python tools/timeline.py {a.film}")
    T = {s["name"]: s["n"] for s in json.load(open(os.path.join(film, "timeline.json"), encoding="utf-8"))["shots"]}
    bad = [s for s in a.shots if s not in T]
    if bad:
        sys.exit(f"These shots are not in the timeline: {', '.join(bad)}. It has: {' '.join(T)}")
    names = a.shots or list(T)
    mode = "test" if a.test else "draft" if a.draft else "final"
    pct, spp = a.percent or QUALITY[mode][0], a.samples or QUALITY[mode][1]
    out = os.path.join(HERE, "out", a.film, mode)
    mem = graphics_memory()
    par = a.workers or max(1, min(5, int(mem // 4.5)))
    env = {}
    if a.test:
        env["AT"] = str(a.frame)
        for n in names:  # a test sheet is always new
            shutil.rmtree(os.path.join(out, "pictures", n), ignore_errors=True)
    if a.again:
        env["AGAIN"] = "1"
    total = len(names) if a.test else sum(T[n] for n in names)
    print(f"{a.film}: {len(names)} shots, {total} pictures, {1080 * pct // 100} x {1920 * pct // 100}, {spp} samples, {par} side by side", flush=True)
    files = lambda: [f for n in names for f in glob.glob(os.path.join(out, "pictures", n, "*.png"))]
    kept = 0 if a.again else len(files())  # pictures from an earlier run are not made again
    t0 = time.time()
    ok = True
    got = 0
    jobs = [(film, n, T[n], pct, spp, out, dict(env), 1 if a.test else T[n]) for n in sorted(names, key=lambda n: -T[n])]
    with cf.ThreadPoolExecutor(par) as ex:
        for name, k, want in ex.map(one, jobs) if par == 1 else (f.result() for f in cf.as_completed([ex.submit(one, j) for j in jobs])):
            got += k
            new = sum(os.path.getmtime(f) >= t0 for f in files())  # also counts the shots that are still running
            left = (time.time() - t0) / max(new, 1) * max(0, total - kept - new)
            if k >= want:
                if not a.test:
                    clip(out, name)
                print(
                    (
                        f"{name:5} {k}/{want}  done   {got}/{total} pictures, about {left / 60:.0f} min left"
                        if got < total
                        else f"{name:5} {k}/{want}  done"
                    ),
                    flush=True,
                )
            ok &= k >= want
    if a.test:
        os.makedirs(out, exist_ok=True)
        f = os.path.join(out, "storyboard.jpg")
        sheet(out, names, f)
        print("sheet:", os.path.relpath(f))
    else:
        print("clips:", os.path.relpath(out), f"({(time.time() - t0) / 60:.1f} min)")
        if ok and not a.shots:
            print(f"next: python cut.py {a.film}" + (" --draft" if a.draft else ""))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
