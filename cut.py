"""cut.py: color, captions and sound. Makes one finished video out of the rendered shots.

    python cut.py FILM                     out/FILM/FILM.mp4, 1080 x 1920, ready to post
    python cut.py FILM --draft             the same with the small drafts from  render.py FILM --draft
    python cut.py FILM --sheet             two graded pictures of every shot on one sheet, to check the colors
    python cut.py FILM --no-captions       without the words
    python cut.py FILM --sound             only the sound, out/FILM/sound.wav

What it reads in films/FILM/:
    story.py        color look of every shot, caption color of every hero, the black and white hits
    timeline.json   and words.json, written by tools/timeline.py
    voices/         one file for every line
    sound.py        the sounds: shot, second, sound, loudness     (or finished files: sound/effects.ogg)
    sound/music.ogg your music, if you have some. Only use music you are allowed to use.
"""

import argparse, importlib.util, json, math, os, re, subprocess as sp, sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools"))

import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import grade, sounds
from timeline import find, load
from voices import story

SR = 48000
CAPTION = dict(font="Anton-Regular.ttf", size=128, height=0.655, width=900, stroke=0.055, spacing=2)  # for a picture 1080 wide


# ------------------------------------------------------------------ captions: one word at a time, every hero in their own color
def words(S, T, W):
    """[word, start, end, who, height] in seconds of the film."""
    seen, o = set(getattr(S, "NO_CAPTION", ())), []  # lines that are written in the picture already
    for s in T["shots"]:
        for line, at in s["cues"]:
            if line in seen:
                continue
            seen.add(line)
            w, high = W[line], getattr(S, "CAPTION_HEIGHT", {}).get(line, CAPTION["height"])
            for i, (q, a, b) in enumerate(w):
                q = re.sub(r"[.,]+$", "", q).replace("...", "").upper()
                o.append([q, s["t0"] + at + a, s["t0"] + at + b + (0.28 if i == len(w) - 1 else 0.55), T["lines"][line]["who"], high])
    for a, b in zip(o, o[1:]):
        a[2] = min(a[2], b[1])
    return [w for w in o if w[0]]


class Captions:
    def __init__(self, S, T, W, w, h):
        self.words, self.cast, self.w, self.h, self.z, self.made = words(S, T, W), S.CAST, w, h, w / 1080, {}

    def picture(self, text, who):
        """A word drawn once: glow, dark edge, color. Later it is only made larger and smaller."""
        if (text, who) in self.made:
            return self.made[text, who]
        c = self.cast[who]
        size = c.get("size", CAPTION["size"]) * self.z
        path = os.path.join(HERE, "studio", "fonts", CAPTION["font"])
        gap = CAPTION["spacing"] * self.z
        f = ImageFont.truetype(path, max(8, int(size)))
        length = f.getlength(text) + gap * len(text)
        if length > CAPTION["width"] * self.z:
            size *= CAPTION["width"] * self.z / length
            f = ImageFont.truetype(path, max(8, int(size)))
            length = f.getlength(text) + gap * len(text)
        edge = max(1, round(size * CAPTION["stroke"]))
        m = int(60 * self.z) + edge
        W_, H_ = int(length) + 2 * m, int(size * 1.25) + 2 * m

        def draw(layer, fill, **k):
            d, x = ImageDraw.Draw(layer), m
            for i, q in enumerate(text):
                d.text((x, H_ / 2), q, font=f, fill=fill, anchor="lm", **k)
                x = m + f.getlength(text[: i + 1]) + gap * (i + 1)

        glow = Image.new("RGBA", (W_, H_), c["glow"] + "00")
        draw(glow, c["glow"] + "ff", stroke_width=edge, stroke_fill=c["glow"] + "ff")
        glow = glow.filter(ImageFilter.GaussianBlur(17 * self.z))
        edges = Image.new("RGBA", (W_, H_), (6, 6, 16, 0))
        draw(edges, (6, 6, 16, 235), stroke_width=edge, stroke_fill=(6, 6, 16, 235))
        face = Image.new("RGBA", (W_, H_), c["color"] + "00")
        draw(face, c["color"] + "ff")
        o = Image.alpha_composite(Image.alpha_composite(glow, edges), face)
        self.made[text, who] = o
        return o

    def put(self, im, t):
        """im = picture (blue, green, red, 0..1), t = second of the film"""
        w = next((w for w in self.words if w[1] - 0.02 <= t < w[2]), None)
        if not w:
            return im
        u = t - w[1] + 0.02
        p = 1 - (1 - min(1, u / 0.13)) ** 3  # it pops up
        s = (0.78 + 0.22 * p) * (1 + 0.05 * math.exp(-u * 9))
        a = min(1, u / 0.05 + 0.35)
        q = self.picture(w[0], w[3])
        q = np.asarray(q.resize((max(2, int(q.width * s)), max(2, int(q.height * s))), Image.BICUBIC), "f4") / 255
        x, y = (self.w - q.shape[1]) // 2, int(self.h * w[4] - q.shape[0] / 2)
        if self.cast[w[3]].get("shake"):
            x, y = x + int(5 * self.z * math.sin(t * 91)), y + int(4 * self.z * math.cos(t * 77))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + q.shape[1]), min(self.h, y + q.shape[0])
        q = q[y0 - y : y1 - y, x0 - x : x1 - x]
        k = q[..., 3:] * a
        im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - k) + q[..., 2::-1] * k
        return im


# ------------------------------------------------------------------ picture
def size_of(path):
    o = (
        sp.run(
            ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
            capture_output=True,
            text=True,
        )
        .stdout.strip()
        .split(",")
    )
    return int(o[0]), int(o[1])


def pictures(path, w, h):
    p = sp.Popen(["ffmpeg", "-v", "error", "-i", path, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=sp.PIPE)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            break
        yield np.frombuffer(b, "u1").reshape(h, w, 3).astype("f4") / 255


def one(job):
    film, src, out, name, captions, only = job
    S = story(film)
    d = os.path.join(HERE, "films", film)
    T, W = (json.load(open(os.path.join(d, f), encoding="utf-8")) for f in ("timeline.json", "words.json"))
    s = next(s for s in T["shots"] if s["name"] == name)
    look = next(x[4] for x in S.SHOTS if x[0] == name)
    hit = getattr(S, "HITS", {}).get(name)
    clip = os.path.join(src, name + ".mp4")
    w, h = size_of(clip)
    C = Captions(S, T, W, w, h) if captions else None
    first = round(s["t0"] * 24)
    enc = None
    if not only:
        enc = sp.Popen(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "bgr24",
                "-s",
                f"{w}x{h}",
                "-r",
                "24",
                "-i",
                "-",
                "-vf",
                "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            ]
            + [
                "-c:v",
                "libx264",
                "-preset",
                "medium",
                "-crf",
                "15",
                "-g",
                "48",
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                os.path.join(out, name + ".mp4"),
            ],
            stdin=sp.PIPE,
        )
    k, kept = 0, []
    for i, im in enumerate(pictures(clip, w, h)):
        if i >= s["n"] or (only and i not in only):
            k += 1
            continue
        x = grade.grade(im, look, i, s["n"], hit, first)
        if C:
            x = C.put(x, (first + i) / 24)
        x = (np.clip(x, 0, 1) * 255 + 0.5).astype("u1")
        k += 1
        if enc:
            enc.stdin.write(x.tobytes())
        else:
            kept.append(cv2.resize(x, (270, 270 * h // w), interpolation=cv2.INTER_AREA))
    if enc:
        enc.stdin.close()
        enc.wait()
    return name, k, s["n"], kept


# ------------------------------------------------------------------ sound
def loudness(x):
    o = sp.run(
        ["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"],
        input=x.astype("<f4").tobytes(),
        capture_output=True,
    ).stderr.decode()
    o = o.split("Summary")[-1]
    return float(o.split("I:")[1].split()[0]), float(o.split("Peak:")[1].split()[0])


def limit(x, top=-2.2):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d

    c = 10 ** (top / 20)
    g = np.minimum(1, c / np.maximum(maximum_filter1d(np.abs(x).max(1), int(0.006 * SR)), 1e-9))
    return x * uniform_filter1d(g, int(0.005 * SR))[:, None]


def mix(film, path):
    from scipy.ndimage import gaussian_filter1d, uniform_filter1d
    from scipy.signal import butter, sosfilt

    S = story(film)
    d = os.path.join(HERE, "films", film)
    T = json.load(open(os.path.join(d, "timeline.json"), encoding="utf-8"))
    at = {s["name"]: s["t0"] for s in T["shots"]}
    n = int(round(T["total"] * SR))
    voice, effects, music, talk = np.zeros((n, 2)), np.zeros((n, 2)), np.zeros((n, 2)), np.zeros(n)
    seen = set()
    for s in T["shots"]:
        for line, a in s["cues"]:
            f = find(os.path.join(d, "voices"), line)
            if line in seen or not f:
                continue
            seen.add(line)
            L = T["lines"][line]
            c = S.CAST[L["who"]]
            x = load(f)
            x = x[int(L.get("from", 0) * SR) : int(L["to"] * SR) if "to" in L else None]
            x = sosfilt(butter(2, 45 if c.get("giant") else 78, "high", fs=SR, output="sos"), x)
            if c.get("giant"):  # a voice as big as a building: some distortion and a large hall
                x = np.tanh(x / np.abs(x).max() * 3.2) * 0.5 + 0.5 * x / np.abs(x).max()
            e = np.sqrt(np.maximum(uniform_filter1d(x * x, int(0.03 * SR)), 0))
            x = x * 0.13 / np.sqrt((x[e > e.max() * 0.12] ** 2).mean()) * 10 ** (c.get("db", 0) / 20)
            k = int(0.006 * SR)
            x[:k] *= np.linspace(0, 1, k)
            x[-k:] *= np.linspace(1, 0, k)
            y = sounds.room(x, 2.8, 0.30) if c.get("giant") else sounds.room(x, 0.35, 0.055, 250, 6000)
            i = int((s["t0"] + a) * SR)
            y = y[: n - i]
            voice[i : i + len(y)] += y
            talk[max(0, i - int(0.06 * SR)) : i + len(x)] = 1
    f = os.path.join(d, "sound.py")
    if os.path.exists(f):
        m = importlib.util.module_from_spec(q := importlib.util.spec_from_file_location("sound", f))
        q.loader.exec_module(m)
        for shot, sec, x, db, pan in m.EVENTS:
            x = sounds.stereo(np.asarray(x, "f8"), pan)
            i = int((at[shot] + sec) * SR)
            if i < 0:
                x, i = x[-i:], 0
            x = x[: max(0, n - i)]
            effects[i : i + len(x)] += x * 10 ** (db / 20)
        if getattr(m, "MUSIC", None) is not None:
            x, db = m.MUSIC
            music[: min(n, len(x))] += sounds.stereo(x)[:n] * 10 ** (db / 20)
    for name, b in (("effects", effects), ("music", music)):
        f = find(os.path.join(d, "sound"), name)
        if f:
            x = np.frombuffer(
                sp.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout,
                "<f4",
            ).reshape(-1, 2)
            x = x[:n] * 10 ** (getattr(S, "LEVELS", {}).get(name, 0) / 20)
            b[: len(x)] += x
    duck = gaussian_filter1d(uniform_filter1d(talk, int(0.22 * SR)), 0.05 * SR)[:, None]  # everything else steps back while somebody speaks
    x = voice + music * 10 ** (-6 * duck / 20) + effects * 10 ** (-4 * duck / 20)
    x *= 10 ** ((-14 - loudness(x)[0]) / 20)  # as loud as YouTube and Instagram play it
    for _ in range(3):
        x = limit(x)
        x *= 10 ** (min(0.9, -14 - loudness(x)[0]) / 20)
    x = limit(x)
    k = int(0.004 * SR)
    x[-k:] *= np.linspace(1, 0, k)[:, None]
    import wave

    with wave.open(path, "wb") as w:
        w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR), w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    i, p = loudness(x)
    missing = [line for line in T["lines"] if line not in seen]
    print(f"sound: {i:.1f} LUFS, loudest moment {p:.1f} dB" + (f", no voice file for {' '.join(missing)}" if missing else ""))


# ------------------------------------------------------------------
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("film")
    p.add_argument("--draft", action="store_true")
    p.add_argument("--sheet", action="store_true")
    p.add_argument("--sound", action="store_true")
    p.add_argument("--no-captions", action="store_true")
    p.add_argument("--workers", type=int, default=max(1, min(8, (os.cpu_count() or 4) - 1)))
    a = p.parse_args()
    base = os.path.join(HERE, "out", a.film)
    src = os.path.join(base, "draft" if a.draft else "final")
    tl = os.path.join(HERE, "films", a.film, "timeline.json")
    if not os.path.exists(tl):
        sys.exit(f"{os.path.relpath(tl)} is missing. Run: python tools/timeline.py {a.film}")
    T = json.load(open(tl, encoding="utf-8"))
    os.makedirs(base, exist_ok=True)
    wav = os.path.join(base, "sound.wav")
    if a.sound:
        return mix(a.film, wav)
    names = [s["name"] for s in T["shots"]]
    missing = [n for n in names if not os.path.exists(os.path.join(src, n + ".mp4"))]
    if missing:
        sys.exit(f"Not rendered yet: {' '.join(missing)}\nRun: python render.py {a.film}" + (" --draft" if a.draft else ""))
    out = os.path.join(src, "cut")
    os.makedirs(out, exist_ok=True)
    N = {s["name"]: s["n"] for s in T["shots"]}
    jobs = [(a.film, src, out, n, not a.no_captions, {N[n] // 4, N[n] * 3 // 4} if a.sheet else None) for n in names]
    made = {}
    with Pool(a.workers) as pool:
        for n, k, want, kept in pool.imap_unordered(one, jobs):
            made[n] = kept
            if k != want:
                print(f"{n}: {k} pictures instead of {want}, render it again")
            elif not a.sheet:
                print(f"{n} graded", flush=True)
    if a.sheet:
        L = [np.vstack(made[n]) for n in names]
        cols = 10
        L += [np.zeros_like(L[0])] * (-len(L) % cols)
        f = os.path.join(base, "colors.jpg")
        cv2.imwrite(f, np.vstack([np.hstack(L[i : i + cols]) for i in range(0, len(L), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 90])
        return print("sheet:", os.path.relpath(f))
    mix(a.film, wav)
    lst = os.path.join(out, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{n}.mp4'\n" for n in names)
    o = os.path.join(base, a.film + ("-draft" if a.draft else "") + ".mp4")
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            lst,
            "-i",
            wav,
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-movflags",
            "+faststart",
            o,
        ],
        check=True,
    )
    print("finished:", os.path.relpath(o))


if __name__ == "__main__":
    main()
