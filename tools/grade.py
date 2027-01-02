"""grade.py: what a colorist and a lens would do. Color looks, glow, vignette, grain, and the black and white pictures on the big hits. cut.py uses it."""

import cv2, numpy as np

cv2.setNumThreads(1)
LUMA = np.array([0.0722, 0.7152, 0.2126], "f4")  # pictures are blue, green, red


def color(s):
    return np.array([int(s[i : i + 2], 16) / 255 for i in (4, 2, 0)], "f4")


#             exposure contrast pivot saturation shadows  lights   amount bloom halation vignette grain  middle top
LOOKS = dict(
    night=(1.06, 1.14, 0.30, 1.10, "0a4a5c", "ffdca8", 0.10, 0.26, 0.16, 0.30, 0.014, 1.00, 0.00),
    day=(1.13, 1.12, 0.40, 1.16, "2e3a68", "ffe6b0", 0.10, 0.15, 0.08, 0.24, 0.009, 1.78, 0.26),
    rain=(1.04, 1.12, 0.34, 1.00, "123c50", "d8ecf4", 0.09, 0.20, 0.06, 0.28, 0.013, 1.10, 0.06),
    sunset=(1.12, 1.14, 0.38, 1.14, "4a1e5a", "ffcf8a", 0.09, 0.24, 0.16, 0.28, 0.010, 1.60, 0.22),
    snow=(1.08, 1.12, 0.40, 1.04, "2a4a78", "f4f8ff", 0.08, 0.18, 0.06, 0.24, 0.012, 1.42, 0.16),
    red=(1.04, 1.16, 0.30, 1.10, "08384e", "ffb090", 0.09, 0.30, 0.24, 0.34, 0.016, 1.00, 0.00),
    gate=(0.90, 1.08, 0.34, 1.06, "08384e", "ff9a80", 0.10, 0.10, 0.10, 0.30, 0.014, 1.00, 0.00),
    slam=(1.30, 1.12, 0.28, 1.08, "0a4a5c", "dff0ff", 0.10, 0.24, 0.10, 0.28, 0.013, 1.00, 0.00),
    grey=(1.05, 1.18, 0.38, 0.88, "1c2430", "f4f0e8", 0.08, 0.18, 0.10, 0.32, 0.017, 1.28, 0.14),
    gold=(1.12, 1.12, 0.40, 1.14, "5a2c30", "ffe2a0", 0.10, 0.24, 0.14, 0.26, 0.010, 1.72, 0.20),
    dawn=(1.10, 1.12, 0.40, 1.12, "3a3468", "ffdcae", 0.09, 0.21, 0.12, 0.27, 0.010, 1.62, 0.18),
)
# middle: 1 leaves the middle tones alone, more makes them deeper while white stays white. This is what makes daylight look like film.
# top:    how much darker the picture gets towards the top, like a graduated filter in front of the lens.


def one_look(name):
    """ "sunset", or "sunset~0.4": only 0.4 of the deep middle tones. For shots with the light behind the hero, where the face is in shade already."""
    name, _, part = name.partition("~")
    k = LOOKS[name]
    return k if not part else k[:11] + (1 + (k[11] - 1) * float(part), k[12])


def look_at(look, i, n):
    """look = a name, several names (equal parts of the shot), or ("blend", from, to, second, seconds)."""
    if isinstance(look, str):
        return one_look(look)
    if look[0] == "blend":
        k = float(np.clip((i / 24 - look[3]) / look[4], 0, 1))
        return tuple((x if k < 0.5 else y) if isinstance(x, str) else x * (1 - k) + y * k for x, y in zip(one_look(look[1]), one_look(look[2])))
    return one_look(look[min(len(look) - 1, i * len(look) // n)])


def deep(x, middle, top):
    """Pull the middle tones down by their brightness, so the colors stay the same. Then darken the picture towards the top."""
    if middle != 1:
        l = np.maximum((np.maximum(x, 0) * LUMA).sum(2, keepdims=True), 1e-4)
        x = x * np.minimum(l, 1) ** (middle - 1)
    if top:
        k = np.clip(1 - np.arange(x.shape[0], dtype="f4") / x.shape[0] / 0.55, 0, 1) ** 1.3
        x = x * (1 - top * k)[:, None, None]
    return x


_grain, _vignette = {}, {}


def grain(h, w, i):
    if (h, w) not in _grain:
        g = cv2.GaussianBlur(np.random.default_rng(5).standard_normal((h + 256, w + 256)).astype("f4"), (0, 0), max(0.5, h / 1920 * 1.15))
        _grain[h, w] = g / g.std()
    y, x = np.random.default_rng(i * 7919 + 13).integers(0, 256, 2)
    g = _grain[h, w][y : y + h, x : x + w]
    return g[:, ::-1] if i % 2 else g


def vignette(h, w, a):
    if (h, w) not in _vignette:
        y, x = np.mgrid[0:h, 0:w].astype("f4")
        _vignette[h, w] = np.clip((np.sqrt(((x / w - 0.5) * 1.05) ** 2 + ((y / h - 0.5) * 0.98) ** 2) / 0.70 - 0.42) / 0.62, 0, 1) ** 2
    return 1 - a * _vignette[h, w]


def contrast(x, c, pivot):
    y = pivot * (np.maximum(x, 0) / pivot) ** c
    return np.where(y > 0.8, 0.8 + 0.2 * (1 - np.exp(-(y - 0.8) / 0.2)), y)


def lens(im, zoom=0.0, fringe=0.0, blur=0.0):
    """Small lens moves for a blow: zoom, color fringes, zoom blur."""
    h, w = im.shape[:2]
    m = lambda z: cv2.getRotationMatrix2D((w / 2, h / 2), 0, z)
    warp = lambda p, z: cv2.warpAffine(p, m(z), (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if blur:
        im = sum(warp(im, 1 + zoom + blur * k / 7) for k in range(8)) / 8
    elif zoom:
        im = warp(im, 1 + zoom)
    if fringe:
        im = np.dstack([warp(im[..., 0], 1 + fringe), im[..., 1], warp(im[..., 2], 1 + fringe * 2)])
    return im


def ink(im, invert=False, red=0.9):
    """One picture in hard black and white, like a drawing in a manga. Strong red stays red."""
    h = im.shape[0]
    g = cv2.GaussianBlur((im * LUMA).sum(2), (0, 0), h / 1920 * 1.6)
    lo, hi = np.quantile(g, 0.32), np.quantile(g, 0.84)
    k = np.clip((g - lo) / max(0.02, hi - lo), 0, 1)
    k = k * k * (3 - 2 * k)
    o = np.dstack([1 - k if invert else k] * 3)
    q = np.clip((im[..., 2] - np.maximum(im[..., 0], im[..., 1]) - 0.36) * 6, 0, 1) * (im[..., 2] > 0.5)
    q = cv2.GaussianBlur(q.astype("f4"), (0, 0), h / 1920 * 2)[..., None] * red
    return (o * (1 - q) + q * np.array([0.08, 0.06, 0.92], "f4")).astype("f4")


def grade(im, look, i, n, hit=None, seed=0):
    """im = picture as numbers 0..1, i = its place in the shot (0 first), n = length of the shot,
    hit = (second, black and white pictures, white flash 0..1)."""
    h, w = im.shape[:2]
    z = h / 1920
    exposure, cont, pivot, sat, shadows, lights, amount, bloom, halation, vig, gr, middle, top = look_at(look, i, n)
    x = contrast(deep(im * exposure, middle, top), cont, pivot)
    l = (x * LUMA).sum(2, keepdims=True)
    x = l + (x - l) * sat
    l = np.clip(l, 0, 1)
    x = x * (1 - amount * (1 - l) ** 2) + color(shadows) * amount * (1 - l) ** 2 * 0.55
    x = x * (1 - amount * l * l * 0.5) + x * color(lights) * amount * l * l * 0.5 * 1.15
    q = cv2.resize(x, (w // 4, h // 4), interpolation=cv2.INTER_AREA)  # glow around everything bright
    b = q * np.clip((q.max(2, keepdims=True) - 0.62) / 0.38, 0, 1.4) ** 1.5
    g1, g2, g3 = [cv2.GaussianBlur(b, (0, 0), s * z / 4) for s in (14, 46, 130)]
    up = lambda p: cv2.resize(p, (w, h), interpolation=cv2.INTER_LINEAR)
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(up(g1 * 0.5 + g2 * 0.32 + g3 * 0.30) * bloom * 2.0, 0, 1))
    x = x + up((g1 * 0.6 + g2 * 0.5).max(2))[..., None] * halation * np.array([0.05, 0.16, 0.62], "f4") * (
        1 - np.clip(x, 0, 1)
    )  # the red rim of old film
    if hit:
        at, pictures, flash = (tuple(hit) + (0, 0))[:3]
        f = i - int(round(at * 24))
        u = (f - pictures) / 24
        if 0 <= f < pictures:
            x = ink(x, invert=f % 2 == 1)
        elif 0 <= u < 0.6:
            k = float(np.exp(-7 * u))
            x = lens(x, 0.014 * k, 0.0038 * k, 0.045 * k if f - pictures < 2 else 0.0)
            if flash:
                x = np.clip(x * (1 + 1.1 * flash * k), 0, 1) + 0.55 * flash * float(np.exp(-19 * u))
    x = x * vignette(h, w, vig)[..., None]
    y = (np.clip(x, 0, 1) * LUMA).sum(2)
    return np.clip(x + (grain(h, w, seed + i) * gr * (0.45 + 0.55 * np.sqrt(np.clip(1 - abs(2 * y - 0.8), 0, 1))))[..., None], 0, 1)
