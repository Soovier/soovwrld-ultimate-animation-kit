"""Paints every paper in the film: envelopes, the red seal, hand-written pages, the note. Needs pillow and numpy."""

from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, math, os

R = np.random.default_rng(4)
F = lambda n, s, w=None: _f(n, s, w)


def _f(n, s, w):
    f = ImageFont.truetype(f"fonts/{n}", s)
    if w:
        f.set_variation_by_axes([w])
    return f


def sheet(w, h, col=(243, 231, 205), dirt=0.5, seed=0):
    r = np.random.default_rng(seed)
    a = np.zeros((h, w))
    for k, s in ((6, 1.0), (16, 0.6), (50, 0.35), (160, 0.22)):
        a += s * np.asarray(Image.fromarray((r.random((max(2, h * k // w), k)) * 255).astype("uint8")).resize((w, h), 3), float) / 255
    a = (a - a.min()) / np.ptp(a)
    g = r.normal(0, 1, (h, w)) * 0.012
    y, x = np.mgrid[0:h, 0:w]
    e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)) / (0.10 * w)
    e = np.clip(e, 0, 1) ** 0.6
    v = 1 - dirt * 0.30 * (1 - a) - 0.20 * dirt * (1 - e) + g
    o = np.array(col)[None, None] * v[..., None]
    o[..., 2] *= 1 - 0.06 * dirt * (1 - a)
    return Image.fromarray(np.clip(o, 0, 255).astype("uint8"))


def hand(d, xy, text, f, fill, slant=0.0):
    d.text(xy, text, font=f, fill=fill)


def scribble(d, x0, y0, x1, size, fill, seed=0, lw=2):
    """A line of handwriting nobody can read."""
    r = np.random.default_rng(seed)
    x = x0
    while x < x1 - size * 2.2:
        n = r.integers(2, 8)
        P = []
        for i in range(n * 5):
            if x > x1:
                break
            P.append((x, y0 + size * (0.34 * math.sin(i * 1.9 + r.random()) + (0.5 if r.random() < 0.10 else 0) * r.choice([-1, 1]))))
            x += size * 0.17 + r.random() * size * 0.08
        d.line(P, fill=fill, width=lw, joint="curve")
        x += size * 0.55


def stamp(im, x, y, s, col=(178, 58, 48), ang=4):
    t = Image.new("RGBA", (s, int(s * 1.2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rectangle([0, 0, s, s * 1.2], fill=(250, 244, 230, 255))
    for k in range(9):
        for q in ((k * s / 8, 0), (k * s / 8, s * 1.2 - 1)):
            d.ellipse([q[0] - s * 0.035, q[1] - s * 0.035, q[0] + s * 0.035, q[1] + s * 0.035], fill=(0, 0, 0, 0))
    for k in range(11):
        for q in ((0, k * s * 0.12), (s - 1, k * s * 0.12)):
            d.ellipse([q[0] - s * 0.035, q[1] - s * 0.035, q[0] + s * 0.035, q[1] + s * 0.035], fill=(0, 0, 0, 0))
    d.rectangle([s * 0.1, s * 0.1, s * 0.9, s * 1.1], fill=(*col, 255))
    d.ellipse([s * 0.28, s * 0.25, s * 0.72, s * 0.69], fill=(250, 226, 170, 255))
    d.polygon([(s * 0.1, s * 0.95), (s * 0.5, s * 0.62), (s * 0.9, s * 0.95), (s * 0.9, s * 1.1), (s * 0.1, s * 1.1)], fill=(250, 244, 230, 255))
    d.arc([s * 0.25, s * 0.62, s * 0.75, s * 1.0], 200, 340, fill=(*col, 255), width=max(2, s // 30))
    t = t.rotate(ang, expand=True, resample=3)
    im.paste(t, (x, y), t)


def postmark(im, x, y, r, col=(52, 62, 92), a=150):
    L = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    w = max(2, r // 22)
    d.ellipse([x - r, y - r, x + r, y + r], outline=(*col, a), width=w)
    d.ellipse([x - r * 0.68, y - r * 0.68, x + r * 0.68, y + r * 0.68], outline=(*col, a), width=w)
    for k in range(4):
        d.line([(x + r + i * r * 0.1, y - r * 0.45 + k * r * 0.3 + math.sin(i * 0.9) * r * 0.07) for i in range(20)], fill=(*col, a), width=w)
    f = F("SpecialElite-Regular.ttf", int(r * 0.34))
    d.text((x, y), "LAST", font=f, fill=(*col, a), anchor="mb")
    d.text((x, y), "STOP", font=f, fill=(*col, a), anchor="mt")
    n = np.asarray(Image.fromarray((R.random((80, 120)) * 255).astype("uint8")).resize(im.size, 3), float) / 255
    A = np.array(L)
    A[..., 3] = (A[..., 3] * np.clip(n * 2.2 - 0.25, 0.15, 1)).astype("uint8")
    L = Image.fromarray(A)
    im.paste(L, (0, 0), L)


def front(to=None, sub=None, seed=0, name="front", W=1024, H=720, col=(243, 231, 205)):
    im = sheet(W, H, col, 0.55, seed)
    d = ImageDraw.Draw(im)
    ink = (38, 42, 74)
    if to:
        hand(d, (W * 0.16, H * 0.36), to, F("Caveat-wght.ttf", int(H * 0.30), 700), ink)
        d.line([(W * 0.17, H * 0.70), (W * 0.40, H * 0.715), (W * 0.72, H * 0.695)], fill=ink, width=7)
    else:
        for k in range(3):
            scribble(d, W * 0.30 + k * 26, H * (0.50 + 0.13 * k), W * (0.84 - 0.05 * k), 50, ink, seed * 7 + k, 5)
    if sub:
        hand(d, (W * 0.18, H * 0.74), sub, F("Caveat-wght.ttf", int(H * 0.11), 500), ink)
    stamp(
        im, int(W * 0.78), int(H * 0.07), int(W * 0.14), ((178, 58, 48), (46, 110, 120), (196, 130, 40), (96, 70, 140))[seed % 4], 3 - 2 * (seed % 4)
    )
    postmark(im, W * 0.70, H * 0.20, int(H * 0.135))
    im.save(f"tex/{name}.png")


def back(name="back", seed=9, W=1024, H=720, col=(243, 231, 205)):
    im = sheet(W, H, col, 0.6, seed)
    sh = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(sh)
    m = (W * 0.5, H * 0.60)
    for p in ((0, 0), (W, 0), (0, H), (W, H)):
        d.line([p, m], fill=150, width=10)
    sh = sh.filter(ImageFilter.GaussianBlur(7))
    im = Image.composite(Image.new("RGB", (W, H), tuple(int(c * 0.52) for c in col)), im, sh)
    d = ImageDraw.Draw(im)
    for a, b in (((0, 0), m), ((W, 0), m)):
        d.line([a, b], fill=tuple(int(c * 0.70) for c in col), width=4)
    im.save(f"tex/{name}.png")


def page(name, seed=1, W=768, H=1024, lines=17, col=(240, 232, 214), ink=(52, 52, 74)):
    im = sheet(W, H, col, 0.7, seed)
    d = ImageDraw.Draw(im)
    for k in range(lines):
        scribble(d, W * 0.11, H * (0.10 + 0.80 * k / lines), W * (0.90 if k % 5 != 4 else 0.5), 30, ink, seed * 50 + k, 3)
    im.save(f"tex/{name}.png")


def note():
    W, H = 900, 1200
    im = sheet(W, H, (236, 222, 192), 1.0, 31)
    sh = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(sh)
    d.line([(0, H * 0.5), (W, H * 0.505)], fill=130, width=8)
    d.line([(W * 0.5, 0), (W * 0.495, H)], fill=90, width=7)
    im = Image.composite(Image.new("RGB", (W, H), (150, 132, 104)), im, sh.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(im)
    f = F("Caveat-wght.ttf", 330, 700)
    ink = (104, 14, 22)
    for i, w in enumerate(("DO", "NOT", "COME")):
        d.text((W * 0.5 + (-20, 14, -6)[i], H * (0.20 + 0.285 * i)), w, font=f, fill=ink, anchor="mm", stroke_width=5, stroke_fill=ink)
    for x, y, r in ((700, 250, 9), (190, 640, 7), (735, 905, 13), (745, 950, 6), (150, 300, 5)):
        d.ellipse([x - r, y - r, x + r, y + r], fill=ink)
    im.save("tex/note.png")


def sign():
    W, H = 1400, 380
    im = Image.new("RGB", (W, H), (26, 40, 52))
    a = np.array(im).astype(float)
    n = np.asarray(Image.fromarray((R.random((6, 200)) * 255).astype("uint8")).resize((W, H), 3), float) / 255
    a *= (0.75 + 0.5 * n)[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    g = (232, 184, 92)
    d.rounded_rectangle([22, 22, W - 22, H - 22], 40, outline=g, width=9)
    d.rounded_rectangle([42, 42, W - 42, H - 42], 28, outline=g, width=3)
    d.text((W / 2, H / 2 + 6), "LAST STOP", font=F("Cinzel-wght.ttf", 190, 900), fill=g, anchor="mm")
    im.save("tex/sign.png")
    W, H = 1400, 340
    im = Image.new("RGB", (W, H), (150, 48, 30))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([18, 18, W - 18, H - 18], 30, outline=(250, 232, 196), width=8)
    d.text((W / 2, H / 2 + 4), "THE LINE  ·  POST", font=F("Cinzel-wght.ttf", 128, 900), fill=(250, 232, 196), anchor="mm")
    im.save("tex/postsign.png")


if __name__ == "__main__":
    os.makedirs("tex", exist_ok=True)
    for i in range(4):
        front(seed=i, name=f"front{i}", col=((243, 231, 205), (232, 214, 184), (238, 226, 214), (226, 216, 196))[i])
    front("To: Lark", seed=8, name="tolark")
    front("To: Rook", seed=5, name="torook")
    back()
    page("page0", 1)
    page("page1", 2, col=(232, 226, 212))
    note()
    sign()
    T = Image.new("RGB", (1560, 1130), (40, 40, 40))
    for i, n in enumerate(("front0", "front1", "tolark", "back", "page0", "note", "sign", "postsign")):
        q = Image.open(f"tex/{n}.png")
        q.thumbnail((380, 550))
        T.paste(q, (i % 4 * 388 + 6, i // 4 * 560 + 6))
    T.save("test/paper.jpg", quality=88)
