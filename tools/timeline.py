"""timeline.py: the voices decide how long every shot is. Reads films/FILM/story.py and films/FILM/voices/, writes timeline.json and words.json.

    python tools/timeline.py FILM            use the recorded voices
    python tools/timeline.py FILM --guess    no voices yet: guess the length of every line from its words, so you can already render tests

Run it again whenever a line or a voice changes. Shots that became longer or shorter are listed, render those again.
Word times for the captions are exact if faster-whisper is installed (pip install faster-whisper), otherwise they are estimated.
"""

import json, os, re, sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "tools"))
from voices import story

FPS = 24


def load(path, rate=48000):
    """Any sound file as one channel of numbers."""
    import subprocess as sp

    r = sp.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(rate), "-f", "f32le", "-"], capture_output=True)
    if r.returncode:
        sys.exit(f"ffmpeg could not read {path}: {r.stderr.decode()[:200]}")
    return np.frombuffer(r.stdout, "f4").astype("f8")


def find(folder, name):
    for e in (".wav", ".ogg", ".flac", ".mp3", ".m4a"):
        if os.path.exists(os.path.join(folder, name + e)):
            return os.path.join(folder, name + e)


def trim(x, rate=48000):
    """Cuts the silence at both ends. Every file is used from its first sound on."""
    n = rate // 100
    e = np.sqrt((x[: len(x) // n * n].reshape(-1, n) ** 2).mean(1))
    on = np.flatnonzero(e > max(0.004, e.max() * 0.045))
    return max(0, on[0] * n - int(0.03 * rate)), min(len(x), (on[-1] + 1) * n + int(0.09 * rate))


def guess_words(text, length):
    w = text.split()
    k = np.array([len(re.sub(r"\W", "", q)) + 2.2 + (3.5 if q[-1] in ".!?" else 1.5 if q[-1] in ",;:" else 0) for q in w], float)
    t = np.concatenate([[0], np.cumsum(k)]) / k.sum() * length
    return [[q, round(float(a), 3), round(float(b), 3)] for q, a, b in zip(w, t, t[1:])]


def heard_words(model, x, text, length):
    """Word times from whisper, as long as it heard as many words as there are."""
    y = np.interp(np.arange(0, len(x), 3), np.arange(len(x)), x).astype("f4")
    seg, _ = model.transcribe(y, language="en", word_timestamps=True, condition_on_previous_text=False)
    h = [w for s in seg for w in s.words]
    w = text.split()
    return [[q, round(float(a.start), 3), round(float(a.end), 3)] for q, a in zip(w, h)] if len(h) == len(w) else guess_words(text, length)


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if not a:
        sys.exit(__doc__)
    film = a[0]
    S = story(film)
    d = os.path.join(HERE, "films", film)
    whisper = None
    if "--guess" not in sys.argv:
        try:
            from faster_whisper import WhisperModel

            whisper = WhisperModel("small.en", device="cpu", compute_type="int8")
        except Exception:
            print("faster-whisper is not installed: the caption times are estimated")
    L, W = {}, {}
    for line, who, text, how in S.LINES:
        f = find(os.path.join(d, "voices"), line)
        if "--guess" in sys.argv or not f:
            if "--guess" not in sys.argv:
                print(f"no voice for {line} yet, its length is a guess")
            n = len(text.split()) * 0.30 + 0.30
            x = np.sin(np.arange(int(n * 48000)) / 48000 * 21) ** 2 * 0.3
            a, b = 0, len(x)
        else:
            x = load(f)
            a, b = trim(x)
        y = x[a:b]
        k = 48000 // FPS
        env = np.sqrt((np.pad(y, (0, k - len(y) % k)).reshape(-1, k) ** 2).mean(1))
        L[line] = {"from": round(a / 48000, 4), "to": round(b / 48000, 4)}  # the part of the file that is used
        L[line].update(len=round(len(y) / 48000, 3), env=[round(float(v), 3) for v in env / env.max()], who=who, text=text)
        W[line] = heard_words(whisper, y, text, L[line]["len"]) if whisper else guess_words(text, L[line]["len"])
    old = {}
    p = os.path.join(d, "timeline.json")
    if os.path.exists(p):
        old = {s["name"]: s["n"] for s in json.load(open(p, encoding="utf-8"))["shots"]}
    shots, t0, carry = [], 0.0, None
    for name, shortest, cues, tail, look in S.SHOTS:
        c, end = [], 0.0
        if carry:  # a line that began in the shot before goes on over the cut
            c.append([carry[0], round(-carry[1], 3)])
            end = L[carry[0]]["len"] - carry[1] + 0.25
            carry = None
        for line, at in cues:
            at = end + float(at[1:]) if isinstance(at, str) else at  # "+.12" = .12 seconds after the line before
            c.append([line, round(at, 3)])
            end = at + L[line]["len"]
        if tail is None:  # cut in the middle of the line
            length = max(shortest * 0.6, cues[-1][1] + L[cues[-1][0]]["len"] * 0.45)
            carry = (cues[-1][0], length - cues[-1][1])
        else:
            length = max(shortest, end + tail)
        n = int(round(length * FPS))
        shots.append(dict(name=name, n=n, t0=round(t0, 4), cues=c))
        t0 += n / FPS
    json.dump(dict(fps=FPS, lines=L, shots=shots, total=round(t0, 3)), open(p, "w", encoding="utf-8"))
    json.dump(W, open(os.path.join(d, "words.json"), "w", encoding="utf-8"))
    words = sum(len(t.split()) for _, _, t, _ in S.LINES)
    print(f"{film}: {t0:.1f} seconds, {len(shots)} shots, {sum(s['n'] for s in shots)} pictures, {words / t0 * 60:.0f} words a minute")
    print("  ".join(f"{s['name']} {s['n'] / FPS:.1f}s" for s in shots))
    changed = [s["name"] for s in shots if s["name"] in old and old[s["name"]] != s["n"]]
    if changed:
        print("length changed, render again:", " ".join(changed))
    print(f"next: python render.py {film} --test")


if __name__ == "__main__":
    main()
