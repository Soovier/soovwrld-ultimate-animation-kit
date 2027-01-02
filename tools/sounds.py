"""sounds.py: every sound effect of the kit, made from noise and sine waves. Nothing is downloaded, so nobody can claim it.

Each function returns a sound as numbers. films/FILM/sound.py puts them on the film, cut.py mixes them.

    python tools/sounds.py boom            writes boom.wav, so you can listen to one sound
    python tools/sounds.py all             writes all of them into out/sounds/
"""

import os, sys

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 48000
R = np.random.default_rng(11)
time = lambda d: np.arange(int(d * SR)) / SR
noise = lambda d: R.standard_normal(int(d * SR))
norm = lambda x: x / max(1e-9, np.abs(x).max())
TAU = 2 * np.pi


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, min(hi, 23000)], "band", fs=SR, output="sos"), x, axis=0)


def low(x, f):
    return sosfilt(butter(2, f, fs=SR, output="sos"), x, axis=0)


def high(x, f):
    return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0)


def stereo(x, pan=0.0):
    """pan: -1 left, 0 middle, 1 right"""
    if x.ndim == 2:
        return x
    a = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.3


def fade(x, a=0.02, b=0.1):
    n = len(x) / SR
    t = np.arange(len(x)) / SR
    e = np.minimum(1, np.minimum(t / max(a, 1e-4), (n - t) / max(b, 1e-4)))
    return x * (e[:, None] if x.ndim == 2 else e)


def room(x, length=1.6, amount=0.3, lo=200, hi=5000, seed=3):
    """Echo of a place. Small room: .35, street: .8, huge hall: 3."""
    r = np.random.default_rng(seed)
    n = int(length * SR)
    i = r.standard_normal((n, 2)) * np.exp(-6.9 * np.arange(n) / n)[:, None]
    i = low(high(i, lo), hi)
    i /= np.sqrt((i**2).sum(0)).mean()
    x = stereo(x)
    w = np.stack([fftconvolve(x[:, c], i[:, c]) for c in (0, 1)], 1)
    w[: len(x)] += 0
    o = w * amount
    o[: len(x)] += x
    return o


# ------------------------------------------------------------------ air
def whoosh(length=0.5, lo=250, hi=4200, peak=0.5):
    """Something fast passes by. The sound of every quick cut and whip."""
    t = time(length)
    x = noise(length)
    o = np.zeros(len(t))
    for k in range(7):
        c = lo * (hi / lo) ** ((k + 0.5) / 7)
        o += band(x, c * 0.68, c * 1.45) * np.exp(-(((t / length - (0.12 + 0.76 * k / 6 * peak * 1.5)) / 0.2) ** 2))
    return norm(o * np.sin(np.pi * t / length) ** 1.1)


def riser(length=1.0, lo=200, hi=5200, curve=2.6):
    """Air that is sucked in. Put its END on the blow."""
    t = time(length)
    return norm(band(noise(length), lo, hi) * (t / length) ** curve * np.minimum(1, (length - t) * 120))


def wind(length=3.0, lo=180, hi=900, depth=0.6, seed=0):
    r = np.random.default_rng(seed)
    n = int(length * SR)
    o = np.zeros((n, 2))
    q = max(8, int(length * 100))
    m = max(3, int(length) + 2)
    for c in (0, 1):
        x = r.standard_normal(n)
        for k in range(5):
            f = lo * (hi / lo) ** (k / 4)
            g = gaussian_filter1d(np.interp(np.arange(q), np.linspace(0, q, m), r.random(m)), 15)
            o[:, c] += band(x, f * 0.75, f * 1.35) * (1 - depth + 2 * depth * np.interp(np.linspace(0, q - 1, n), np.arange(q), g)) * (1 - 0.13 * k)
    return fade(o / np.abs(o).max(), 0.3, 0.3)


def rain(length=3.0):
    x = high(noise(length), 1400)
    o = np.stack([x, np.roll(x, 777)], 1) * 0.25
    for _ in range(int(length * 40)):
        d = flick(0.02, 1800, 6000) * R.random()
        i = R.integers(0, max(1, len(o) - len(d)))
        o[i : i + len(d)] += stereo(d, R.uniform(-1, 1)) * 0.5
    return fade(o / np.abs(o).max(), 0.1, 0.2)


# ------------------------------------------------------------------ blows
def boom(length=1.4, start=130, end=34, decay=3.4, click=0.35):
    """A deep hit: a tone that falls from `start` to `end`."""
    t = time(length)
    f = end + (start - end) * np.exp(-t * 13)
    s = np.sin(TAU * np.cumsum(f) / SR) * np.exp(-t * decay)
    return norm(np.tanh(1.8 * (s + click * low(noise(length), 1800) * np.exp(-t * 26)))) * np.minimum(1, (length - t) * 12)


def slam():
    """The biggest hit of a film: deep, metal, and a cloud of noise, in a large room. Use it three or four times, not more."""
    o = np.zeros(int(3.2 * SR))
    for x, g in (
        (boom(1.6, 120, 31, 2.6, 0.5), 0.9),
        (drum(), 0.55),
        (metal(2.6), 0.20),
        (low(noise(0.6), 3000) * np.exp(-time(0.6) * 9) * 0.5, 0.6),
    ):
        o[: len(x)] += x * g
    return room(norm(o), 2.6, 0.28)


def drum(length=2.2):
    """A large drum with a skin."""
    t = time(length)
    return norm(np.sin(TAU * (62 * t + 7 * (1 - np.exp(-t * 22)))) * np.exp(-t * 3.2) + 0.35 * band(noise(length), 120, 900) * np.exp(-t * 28))


def thump(length=0.4):
    """A body falls, a bag lands."""
    t = time(length)
    return norm(np.sin(TAU * (58 * t + 4 * (1 - np.exp(-t * 30)))) * np.exp(-t * 15) + 0.5 * band(noise(length), 200, 1400) * np.exp(-t * 32))


def rumble(length=2.0, lo=30, hi=300, speed=7):
    """The ground shakes, something huge moves."""
    t = time(length)
    q = max(8, int(length * 60))
    m = np.interp(t, np.linspace(0, length, q), gaussian_filter1d(np.random.default_rng(3).random(q), 1.2))
    return fade(norm(low(high(noise(length), lo), hi) * (1 + 1.4 * np.sin(TAU * speed * t) * m)), 0.15, 0.3)


# ------------------------------------------------------------------ small things
def flick(length=0.05, lo=1400, hi=8000):
    t = time(length)
    return norm(band(noise(length), lo, hi) * np.exp(-t * (4.5 / length)) * np.minimum(1, t * 2500))


def slap():
    return norm(flick(0.16, 700, 6500) + 0.5 * np.pad(thump(0.16), (0, 0))[: int(0.16 * SR)])


def pop():
    t = time(0.09)
    return np.sin(TAU * (420 * t + 2600 * t * t)) * np.exp(-t * 46) * np.minimum(1, t * 900)


def click():
    """A clock, a switch."""
    t = time(0.07)
    return norm(
        np.sin(TAU * 2350 * t) * np.exp(-t * 130)
        + 0.7 * np.sin(TAU * 940 * t) * np.exp(-t * 90)
        + 0.3 * band(noise(0.07), 2500, 9000) * np.exp(-t * 300)
    )


def clock(length=2.0, every=0.5):
    o = np.zeros(int(length * SR) + SR // 8)
    for k in range(int(length / every + 0.999)):
        c = click() * (1 if k % 2 == 0 else 0.7)
        i = int(k * every * SR)
        o[i : i + len(c)] += c[: len(o) - i]
    return o


def heart():
    """One heartbeat."""
    o = np.zeros(int(0.62 * SR))
    for at, g in ((0.0, 1.0), (0.20, 0.72)):
        b = boom(0.34, 88, 44, 11, 0.06) * g
        i = int(at * SR)
        o[i : i + len(b)] += b[: len(o) - i]
    return norm(low(o, 260))


def paper(length=1.0, rate=34, lo=900, hi=9000, shape=None):
    """Many sheets in the air. rate = rustles per second, shape = loudness over time, a function of 0..1"""
    n = int(length * SR)
    o = np.zeros((n + SR // 4, 2))
    for _ in range(R.poisson(rate * length)):
        u = R.random()
        g = (shape(u) if shape else 1) * R.uniform(0.25, 1) ** 1.6
        q = R.uniform(0.02, 0.11)
        x = flick(q, lo * R.uniform(0.7, 1.5), hi * R.uniform(0.5, 1.1))
        x = x * (1 + 0.8 * np.sin(TAU * R.uniform(22, 60) * time(q)))
        a = R.uniform(0.12, 1.45)
        i = int(u * (n - 1))
        o[i : i + len(x)] += np.stack([x * np.cos(a), x * np.sin(a)], 1) * g
    return norm(o[: n + SR // 8])


def step(floor="stone"):
    """One footstep on wood, stone, snow or paper."""
    d = 0.24
    t = time(d)
    f = R.uniform(0.92, 1.08)
    if floor == "wood":
        return 0.9 * np.sin(TAU * (96 * f * t - 60 * t * t)) * np.exp(-t * 34) + 0.55 * norm(band(noise(d), 300 * f, 1100 * f)) * np.exp(-t * 52)
    if floor == "snow":
        return 0.5 * norm(band(noise(d), 700, 4200)) * np.exp(-(((t - 0.06) / 0.05) ** 2)) * (1 + 0.6 * np.sin(TAU * 58 * t))
    if floor == "paper":
        return 0.45 * np.sin(TAU * (84 * f * t - 50 * t * t)) * np.exp(-t * 40) + 0.65 * norm(band(noise(d), 1100, 6500)) * np.exp(
            -(((t - 0.03) / 0.045) ** 2)
        )
    return 0.5 * np.sin(TAU * (120 * f * t - 90 * t * t)) * np.exp(-t * 46) + 0.6 * norm(band(noise(d), 900 * f, 3600 * f)) * np.exp(-t * 70)


def steps(length=2.0, per_second=1.9, floor="stone", first=0.1):
    """Walking: about 1.9 steps a second, running: 4 to 5."""
    o = np.zeros((int(length * SR) + SR // 2, 2))
    t, k = first, 0
    while t < length:
        x = stereo(step(floor) * R.uniform(0.8, 1.1), 0.12 if k % 2 else -0.12)
        i = int((t + R.normal() * 0.006) * SR)
        o[max(0, i) : max(0, i) + len(x)] += x
        t += 1 / per_second
        k += 1
    return o


def metal(length=1.8):
    t = time(length)
    return norm(
        sum(
            a * np.sin(TAU * f * t + R.uniform(0, 6)) * np.exp(-d * t)
            for f, d, a in zip((211, 339, 517, 811, 1263, 1890, 2610), (2.0, 2.4, 3.0, 3.8, 5.0, 7.0, 9.0), (1, 0.8, 0.7, 0.5, 0.35, 0.25, 0.15))
        )
    )


def jingle():
    """A key, a coin."""
    t = time(0.5)
    o = np.zeros(len(t))
    for at in (0.0, 0.07, 0.11, 0.19):
        u = np.maximum(0, t - at)
        o += (t >= at) * sum(np.sin(TAU * f * R.uniform(0.98, 1.02) * u) * np.exp(-u * 22) for f in (2950, 4210, 5630)) * R.uniform(0.5, 1)
    return norm(o)


def creak(length=1.0, slow=10, fast=24):
    """A heavy door."""
    n = int(length * SR)
    p = np.zeros(n)
    t = 0.0
    while t < length:
        p[int(t * SR)] = R.uniform(0.4, 1)
        t += 1 / max(9, slow + (fast - slow) * t / length + R.normal() * 3)
    o = np.zeros(n)
    for i, f in enumerate((140, 300, 640, 1180)):
        w = TAU * f * R.uniform(0.96, 1.04) / SR
        r = np.exp(-w / 22)
        o += lfilter([1 - r], [1, -2 * r * np.cos(w), r * r], p) * (1 - 0.16 * i)
    return fade(norm(o), 0.02, 0.1)


def wings(length=1.0, per_second=11):
    o = np.zeros((int(length * SR) + SR // 4, 2))
    n = int(length * per_second)
    for i in range(n):
        x = norm(band(noise(0.055), 500, 3800) * np.sin(np.pi * time(0.055) / 0.055) ** 2) * (1 - 0.6 * i / max(1, n))
        j = int(i / per_second * SR)
        o[j : j + len(x)] += stereo(x, 0.6 * i / max(1, n) - 0.3)
    return o


def birds(length=3.0):
    o = np.zeros((int(length * SR) + SR, 2))
    t = 0.3
    while t < length - 0.3:
        f = R.uniform(2700, 3700)
        pan = R.uniform(-0.8, 0.8)
        for i in range(R.integers(2, 5)):
            u = time(0.055)
            x = np.sin(TAU * (f * u + R.uniform(8000, 16000) * u * u)) * np.sin(np.pi * u / 0.055)
            j = int((t + i * 0.07) * SR)
            o[j : j + len(x)] += stereo(x, pan)
        t += R.uniform(0.9, 2.2)
    return o * 0.7


# ------------------------------------------------------------------ tones
NOTE = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
pitch = lambda n: 440.0 * 2 ** ((NOTE[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)  # "A4" -> 440


def bell(note="A5", length=1.6):
    f = pitch(note) if isinstance(note, str) else note
    t = time(length)
    return fade(
        sum(a * np.sin(TAU * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 3.2), (2.76, 0.32, 6.5), (5.4, 0.14, 12.0))) * np.minimum(1, t * 600),
        0.001,
        0.15,
    )


def shimmer(length=2.0):
    """Magic in the air: many tiny bells, high up."""
    o = np.zeros((int(length * SR) + SR, 2))
    for _ in range(int(26 * length)):
        b = bell(R.choice([2093, 2349, 2794, 3136, 3520, 4186, 4699]), 0.7) * R.uniform(0.15, 1)
        i = int(R.random() ** 1.3 * length * SR)
        o[i : i + len(b)] += stereo(b, R.uniform(-0.9, 0.9))
    return fade(o / np.abs(o).max(), 0.05, 0.8)


def drone(length=4.0, f=55.0):
    """A dark tone under a tense scene."""
    t = time(length)
    x = sum(
        a * np.sin(TAU * f * k * t * (1 + 0.0015 * np.sin(TAU * 0.7 * t + k)))
        for k, a in ((1, 1), (1.5, 0.45), (2.02, 0.5), (3.01, 0.25), (4.03, 0.16))
    )
    return fade(norm(x * (1 + 0.25 * np.sin(TAU * 5.1 * t))), 0.5, 0.5)


def music_box(song, bpm=92, length=None):
    """A small tune from notes: [(beat, "A4", loudness 0..1), ...]. Write your own, then it is yours."""
    end = max(b for b, _, _ in song) * 60 / bpm + 2.2
    o = np.zeros((int((length or end) * SR) + SR * 3, 2))
    for k, (beat, note, g) in enumerate(song):
        x = bell(note, 2.0) * g
        if pitch(note) < 200:  # low notes: a soft bass instead of a bell
            t = time(2.0)
            x = np.sin(TAU * pitch(note) * t) * np.exp(-t * 1.5) * np.minimum(1, t * 60) * g * 1.3
        i = int(beat * 60 / bpm * SR)
        if i + len(x) < len(o):
            o[i : i + len(x)] += stereo(x, 0.25 * np.sin(k * 1.7))
    o = room(o, 1.8, 0.35)
    o = o[: int(length * SR)] if length else o
    return o / np.abs(o).max()


ALL = "whoosh riser wind rain boom slam drum thump rumble flick slap pop click clock heart paper steps metal jingle creak wings birds bell shimmer drone".split()

if __name__ == "__main__":
    import wave

    want = ALL if "all" in sys.argv[1:] else [a for a in sys.argv[1:] if a in ALL]
    if not want:
        sys.exit(__doc__ + "\nSounds: " + " ".join(ALL))
    d = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "sounds")
    os.makedirs(d, exist_ok=True)
    for n in want:
        x = stereo(globals()[n]())
        x = (x / np.abs(x).max() * 0.7 * 32767).astype("<i2")
        with wave.open(os.path.join(d, n + ".wav"), "wb") as w:
            w.setnchannels(2), w.setsampwidth(2), w.setframerate(SR), w.writeframes(x.tobytes())
        print(os.path.relpath(os.path.join(d, n + ".wav")), f"{len(x) / SR:.1f} s")
