"""Draws the face stickers: 16 eye pictures per hero and 16 shared mouths, each sheet is 4 x 4 cells.
Run once: python3 faces.py OUTDIR. Change HEROES to make your own."""

import sys, math

try:
    import skia  # only needed to draw new stickers
except ImportError:
    skia = None
C = 512  # size of one cell in pixels
EYES = ["calm", "open", "wide", "shut", "joy", "sad", "tear", "mad", "fierce", "left", "right", "down", "cry", "squeeze", "blink", "soft"]
MOUTHS = ["line", "smile", "grin", "o", "talk1", "talk2", "talk3", "sad", "wobble", "grit", "smirk", "shout", "small", "pout", "laugh", "none"]
HEROES = {
    "rook": dict(
        iris=("12294a", "3b88d4", "b6ecff"),
        lash="1a2230",
        hot=("1450b8", "22a4ff", "bdf4ff"),
        brow="8f9db0",
        round=0.74,
        lashes=1,
        brow_w=13,
        blush=0.0,
        freckles=False,
        lid=0.20,
    ),
    "lark": dict(
        iris=("5a2408", "d07a1e", "ffe08a"),
        lash="2c1426",
        hot=("b84a08", "ffb020", "fff2b0"),
        brow="5c2c4e",
        round=1.0,
        lashes=3,
        brow_w=9,
        blush=0.55,
        freckles=True,
        lid=0.05,
    ),
}
col = lambda h, a=1.0: skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(255 * a))


def P(**k):
    p = skia.Paint(AntiAlias=True)
    [getattr(p, "set" + n)(v) for n, v in k.items()]
    return p


def stroke(cv, pts, w, c, a=1.0, taper=(0.0, 0.35)):
    """A brush line through the points that gets thinner at both ends."""
    n = 46
    T = [i / (n - 1) for i in range(n)]
    m = len(pts) - 1

    def at(t):  # Catmull-Rom through all points
        x = min(t * m, m - 1e-6)
        i = int(x)
        u = x - i
        g = lambda k: pts[max(0, min(m, k))]
        a_, b, c_, d = g(i - 1), g(i), g(i + 1), g(i + 2)
        return tuple(
            0.5 * (2 * b[j] + (c_[j] - a_[j]) * u + (2 * a_[j] - 5 * b[j] + 4 * c_[j] - d[j]) * u * u + (3 * b[j] - a_[j] - 3 * c_[j] + d[j]) * u**3)
            for j in (0, 1)
        )

    Q = [at(t) for t in T]
    L, R = [], []
    for i, (x, y) in enumerate(Q):
        x0, y0 = Q[max(0, i - 1)]
        x1, y1 = Q[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        l = math.hypot(dx, dy) + 1e-6
        t = T[i]
        k = min(1, taper[0] + (1 - taper[0]) * math.sin(min(1, t / 0.45) * math.pi / 2)) * min(
            1, taper[1] + (1 - taper[1]) * math.sin(min(1, (1 - t) / 0.35) * math.pi / 2)
        )
        h = w * k / 2
        L.append((x - dy / l * h, y + dx / l * h))
        R.append((x + dy / l * h, y - dx / l * h))
    p = skia.Path()
    p.moveTo(*L[0])
    [p.lineTo(*q) for q in L[1:] + R[::-1]]
    p.close()
    cv.drawPath(p, P(Color=col(c, a)))


def eye(cv, cx, s, H, op=1.0, look=(0, 0), brow=(0, 0), low=0.0, tear=False, glow=False):
    """One eye. s = +1 outer corner to the right. op = how far it is open, brow = (height, tilt), low = lower lid pushed up."""
    cy = 268
    w = 74
    h = 82 * H["round"] * op
    top = 82 * H["round"] * (1 - H["lid"])
    up = -min(h, top) if op <= 1.02 else -h * (1 - H["lid"] * 0.4)
    dn = 82 * H["round"] * 0.92 * (1 - low)
    X = lambda x: cx + s * x
    sh = skia.Path()
    sh.moveTo(X(-w), cy + 8)
    sh.cubicTo(X(-w * 0.8), cy + up * 0.95, X(-w * 0.1), cy + up * 1.12, X(w * 0.45), cy + up * 0.98)
    sh.cubicTo(X(w * 0.85), cy + up * 0.8, X(w * 1.05), cy - 4, X(w * 0.98), cy + 10)
    sh.cubicTo(X(w * 0.7), cy + dn * 0.95, X(-w * 0.55), cy + dn * 1.02, X(-w), cy + 8)
    sh.close()
    cv.save()
    cv.clipPath(sh, doAntiAlias=True)
    cv.drawPaint(P(Shader=skia.GradientShader.MakeLinear([(0, cy + up), (0, cy + dn)], [col("b9c3d6"), col("f6f8fc"), col("ffffff")], [0, 0.38, 1])))
    ix, iy = cx + look[0] * 24, cy + 4 + look[1] * 20
    rx, ry = 51, 67 * (0.55 + 0.45 * H["round"])
    a, b, c = H["iris"]
    if glow:
        a, b, c = H["hot"]
    cv.drawOval(skia.Rect.MakeLTRB(ix - rx - 4, iy - ry - 4, ix + rx + 4, iy + ry + 4), P(Color=col(H["lash"])))
    cv.drawOval(
        skia.Rect.MakeLTRB(ix - rx, iy - ry, ix + rx, iy + ry),
        P(Shader=skia.GradientShader.MakeLinear([(0, iy - ry), (0, iy + ry)], [col(a), col(a), col(b), col(c)], [0, 0.22, 0.62, 1])),
    )
    for k in range(18):  # fine rays in the iris
        t = k / 18 * 6.2832
        cv.drawLine(
            ix + rx * 0.5 * math.cos(t),
            iy + ry * 0.5 * math.sin(t),
            ix + rx * 0.93 * math.cos(t),
            iy + ry * 0.93 * math.sin(t),
            P(Color=col(c, 0.22 if k % 2 else 0.10), StrokeWidth=4, Style=skia.Paint.kStroke_Style),
        )
    cv.drawOval(skia.Rect.MakeLTRB(ix - 21, iy - 31, ix + 21, iy + 27), P(Color=col("0c0a12")))
    cv.drawOval(
        skia.Rect.MakeLTRB(cx - w * 1.2, cy + up * 1.35, cx + w * 1.2, cy + up * 0.42),
        P(Color=col("1a1830", 0.34), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9)),
    )
    cv.drawOval(skia.Rect.MakeLTRB(ix - 36, iy - 47, ix - 4, iy - 9), P(Color=col("ffffff")))
    cv.drawCircle(ix + 23, iy + 28, 10, P(Color=col("ffffff", 0.92)))
    cv.drawCircle(ix + 5, iy + 46, 5, P(Color=col("ffffff", 0.7)))
    if glow:
        cv.drawCircle(
            ix,
            iy + 12,
            62,
            P(
                Shader=skia.GradientShader.MakeRadial((ix, iy + 12), 62, [col(c, 0.0), col(b, 0.42), col(b, 0.0)], [0.3, 0.62, 1]),
                BlendMode=skia.BlendMode.kPlus,
            ),
        )
    if tear:
        cv.drawOval(skia.Rect.MakeLTRB(cx - w, cy + dn * 0.48, cx + w, cy + dn * 1.35), P(Color=col("dff2ff", 0.85)))
        cv.drawOval(skia.Rect.MakeLTRB(cx - 30, cy + dn * 0.62, cx + 6, cy + dn * 0.88), P(Color=col("ffffff")))
    cv.restore()
    stroke(
        cv,
        [
            (X(-w - 2), cy + 12),
            (X(-w * 0.72), cy + up * 0.72),
            (X(-w * 0.05), cy + up * 1.06),
            (X(w * 0.62), cy + up * 0.84),
            (X(w * 1.02), cy + up * 0.10),
            (X(w * 1.26), cy + up * 0.02 - 6),
        ],
        23,
        H["lash"],
        taper=(0.25, 0.05),
    )
    for k in range(H["lashes"]):
        x = w * (0.98 - 0.20 * k)
        y = cy + up * (0.16 + 0.26 * k)
        stroke(cv, [(X(x), y), (X(x + 22), y - 14), (X(x + 38 - 4 * k), y - 32)], 12, H["lash"], taper=(1, 0))
    stroke(cv, [(X(-w * 0.25), cy + dn * 0.98), (X(w * 0.35), cy + dn * 0.98), (X(w * 0.9), cy + dn * 0.42)], 7, H["lash"], 0.8, taper=(0.1, 0.2))
    stroke(
        cv,
        [(X(-w * 0.55), cy + up * 1.13 - 14), (X(w * 0.1), cy + up * 1.13 - 23), (X(w * 0.75), cy + up * 0.92 - 16)],
        5,
        H["lash"],
        0.55,
        taper=(0, 0),
    )
    brows(cv, cx, s, H, brow)
    if tear:
        q = skia.Path()
        x, y = X(w * 0.18), cy + dn * 0.95
        q.moveTo(x - 13, y)
        q.cubicTo(x - 16, y + 50, x - 20, y + 84, x, y + 92)
        q.cubicTo(x + 20, y + 84, x + 16, y + 50, x + 13, y)
        q.close()
        cv.drawPath(q, P(Shader=skia.GradientShader.MakeLinear([(0, y), (0, y + 92)], [col("dff2ff", 0.35), col("f4fbff", 0.95)])))
        cv.drawCircle(x - 6, y + 72, 6, P(Color=col("ffffff")))


def brows(cv, cx, s, H, b):
    X = lambda x: cx + s * x
    y = 268 - 82 * H["round"] - 48 - b[0]
    stroke(cv, [(X(-66), y + b[1] * 30), (X(-8), y - 15 + b[1] * 4), (X(74), y + 6 - b[1] * 22)], H["brow_w"] * 1.35, H["brow"], taper=(0.55, 0.1))


def arc(cv, cx, s, H, up, brow=(0, 0), w=78, tear=False):
    X = lambda x: cx + s * x
    cy = 288
    d = -46 if up else 30
    stroke(
        cv,
        [(X(-w), cy - d * 0.45), (X(-w * 0.5), cy + d * 0.55), (X(0), cy + d * 0.85), (X(w * 0.55), cy + d * 0.5), (X(w * 1.05), cy - d * 0.5)],
        22,
        H["lash"],
        taper=(0.2, 0.1),
    )
    for k in range(H["lashes"]):
        x = w * (0.98 - 0.28 * k)
        y = cy - d * (0.40 - 0.55 * k)
        z = -1 if up else 1
        stroke(cv, [(X(x), y), (X(x + 15), y + 11 * z), (X(x + 26), y + 26 * z)], 11, H["lash"], taper=(1, 0))
    brows(cv, cx, s, H, brow)
    if tear:
        x, y = X(w * 0.4), cy + 20
        cv.drawOval(skia.Rect.MakeLTRB(x - 12, y, x + 12, y + 60), P(Color=col("eaf7ff", 0.92)))
        cv.drawCircle(x - 3, y + 44, 5, P(Color=col("ffffff")))


def face(cv, name, H):
    K = dict(
        calm=dict(op=0.66, brow=(-8, -0.1)),
        open=dict(),
        wide=dict(op=1.28, brow=(30, 0)),
        sad=dict(op=0.82, brow=(4, -0.95), look=(0, 0.25)),
        tear=dict(op=0.86, brow=(6, -1.1), tear=True),
        mad=dict(op=0.74, brow=(-26, 1.15)),
        fierce=dict(op=0.60, brow=(-30, 1.25), glow=True),
        left=dict(op=0.85, look=(-1, 0)),
        right=dict(op=0.85, look=(1, 0)),
        down=dict(op=0.62, look=(0, 0.75), brow=(-4, -0.3)),
        cry=dict(op=0.80, brow=(-20, 0.95), tear=True),
        blink=dict(op=0.30, brow=(-10, 0), low=0.35),
        soft=dict(op=0.74, low=0.30, brow=(8, -0.35)),
    )
    for cx, s in ((150, -1), (362, 1)):
        if name == "shut":
            arc(cv, cx, s, H, False, (-10, -0.3))
        elif name == "joy":
            arc(cv, cx, s, H, True, (14, 0))
        elif name == "squeeze":
            X = lambda x: cx + s * x
            stroke(cv, [(X(62), 226), (X(-50), 284), (X(66), 330)], 23, H["lash"], taper=(0.3, 0.3))
            brows(cv, cx, s, H, (-22, 0.9))
        else:
            eye(cv, cx, s, H, **K[name])
    if H["blush"]:
        for cx, s in ((106, -1), (406, 1)):
            cv.drawOval(
                skia.Rect.MakeLTRB(cx - 62, 356, cx + 62, 414),
                P(Color=col("ff6f5a", H["blush"] * 0.62), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 17)),
            )
    if H["freckles"]:
        for cx, s in ((118, -1), (394, 1)):
            for dx, dy, r in ((-30, 0, 5), (-4, 12, 6), (24, -2, 5), (-16, 26, 4), (12, 30, 4)):
                cv.drawCircle(cx + s * dx, 374 + dy, r, P(Color=col("a8532e", 0.62)))


def mouth(cv, n):
    L = "3a1a1e"
    c = 256
    y = 250
    S = lambda p, w=13: stroke(cv, p, w, L, taper=(0.25, 0.25))

    def hole(w, h, teeth=True, tongue=True, flat=0.0):
        p = skia.Path()
        p.moveTo(c - w, y - h * 0.35 * (1 - flat))
        p.cubicTo(c - w * 0.5, y - h * 0.55, c + w * 0.5, y - h * 0.55, c + w, y - h * 0.35 * (1 - flat))
        p.cubicTo(c + w * 0.95, y + h * 0.8, c + w * 0.4, y + h, c, y + h)
        p.cubicTo(c - w * 0.4, y + h, c - w * 0.95, y + h * 0.8, c - w, y - h * 0.35 * (1 - flat))
        p.close()
        cv.save()
        cv.clipPath(p, doAntiAlias=True)
        cv.drawPaint(P(Color=col("4a1420")))
        if tongue:
            cv.drawOval(skia.Rect.MakeLTRB(c - w * 0.62, y + h * 0.42, c + w * 0.62, y + h * 1.5), P(Color=col("e0626a")))
        if teeth:
            cv.drawRect(skia.Rect.MakeLTRB(c - w, y - h, c + w, y - h * 0.12), P(Color=col("ffffff")))
        cv.restore()
        cv.drawPath(p, P(Color=col(L), Style=skia.Paint.kStroke_Style, StrokeWidth=9, StrokeJoin=skia.Paint.kRound_Join))

    if n == "line":
        S([(c - 40, y), (c, y + 2), (c + 40, y)])
    if n == "smile":
        S([(c - 58, y - 12), (c - 22, y + 12), (c + 22, y + 12), (c + 58, y - 12)])
    if n == "grin":
        hole(66, 52)
    if n == "o":
        hole(26, 34, False, False)
    if n == "talk1":
        hole(34, 16, False)
    if n == "talk2":
        hole(44, 32)
    if n == "talk3":
        hole(30, 40, False)
    if n == "sad":
        S([(c - 48, y + 18), (c - 16, y - 6), (c + 16, y - 6), (c + 48, y + 18)])
    if n == "wobble":
        S([(c - 62, y + 8), (c - 38, y - 10), (c - 12, y + 8), (c + 14, y - 10), (c + 40, y + 8), (c + 62, y - 6)])
    if n == "grit":
        cv.drawRoundRect(skia.Rect.MakeLTRB(c - 62, y - 22, c + 62, y + 24), 18, 18, P(Color=col("ffffff")))
        cv.drawRoundRect(skia.Rect.MakeLTRB(c - 62, y - 22, c + 62, y + 24), 18, 18, P(Color=col(L), Style=skia.Paint.kStroke_Style, StrokeWidth=9))
        cv.drawLine(c - 58, y, c + 58, y, P(Color=col(L), StrokeWidth=5))
        [cv.drawLine(x, y - 20, x, y + 22, P(Color=col(L, 0.75), StrokeWidth=4)) for x in (c - 31, c, c + 31)]
    if n == "smirk":
        S([(c - 46, y + 8), (c - 8, y + 10), (c + 28, y - 2), (c + 56, y - 24)])
    if n == "shout":
        hole(60, 84)
    if n == "small":
        S([(c - 20, y), (c, y + 3), (c + 20, y)], 12)
    if n == "pout":
        S([(c - 26, y + 10), (c, y - 8), (c + 26, y + 10)], 13)
    if n == "laugh":
        hole(78, 76)


def sheet(f, names, draw):
    s = skia.Surface(4 * C, 4 * C)
    with s as cv:
        cv.clear(skia.ColorTRANSPARENT)
        for i, n in enumerate(names):
            cv.save()
            cv.translate(i % 4 * C, i // 4 * C)
            cv.clipRect(skia.Rect.MakeWH(C, C))
            draw(cv, n)
            cv.restore()
    s.makeImageSnapshot().save(f, skia.kPNG)


if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else "."
    for h, H in HEROES.items():
        sheet(f"{d}/{h}_eyes.png", EYES, lambda cv, n: face(cv, n, H))
    sheet(f"{d}/mouths.png", MOUTHS, mouth)
