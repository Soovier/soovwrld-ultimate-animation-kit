"""The director's toolbox: everything a shot needs besides the heroes and the sets. Lip sync, blinking, lights, letters in the air, ready-made places.

A film is a file films/NAME/film.py that looks like this:

    from director import *
    open_film(__file__)

    @shot
    def s01(sh):
        nightline(sh)                                   # a place
        a = Courier('rook')                             # a hero
        sh.play(a, lambda t, k: walk(t), turn=180)      # what the hero does, t = seconds, k = 0..1 over the shot
        sh.shot(lambda t, k: ((0, -4, 1.2), (0, 0, 1.3)), 35)   # the camera: where it is, what it looks at, lens in mm

    if __name__ == '__main__':
        main()
"""

import json
from town import *
from beyond import *

TL, INFO, LINES, SHOTS, PARTS = (
    {},
    {},
    {},
    {},
    {},
)  # filled by open_film: timeline, shots by name, spoken lines, shot functions, shots made of several places


def open_film(file):
    """Call this once at the top of a film. Reads timeline.json next to the film and uses the film's own pictures first."""
    d = os.path.dirname(os.path.abspath(file))
    TL.update(json.load(open(os.path.join(d, "timeline.json"), encoding="utf-8")))
    INFO.update({s["name"]: s for s in TL["shots"]})
    LINES.update(TL["lines"])
    if os.path.isdir(os.path.join(d, "tex")):
        PICTURES.insert(0, os.path.join(d, "tex"))


def shot(fn):
    """Put @shot above a function and it becomes a shot of the film. The function has the shot's name."""
    SHOTS[fn.__name__] = fn
    return fn


def lips(sh, b, line, rest="line", eyes=None, shout=False):
    """Mouth follows the loudness of the recorded line, picture by picture."""
    t0 = dict(sh.cues).get(line)
    if t0 is None:
        return
    env = LINES[line]["env"]
    f0 = int(round(t0 * FPS)) + 1
    seq = ("talk1", "small", "talk2", "o", "talk1", "talk3") if not shout else ("shout", "talk3", "shout", "o", "shout")
    j = 0
    last = None
    for i in range(-1, len(env) + 2):
        f = f0 + i
        v = env[i] if 0 <= i < len(env) else 0.0
        if f < 0:
            continue
        if v < 0.10:
            m = rest
        elif i % 3 == 0 or last in (rest, None):
            j += 1
            m = seq[j % len(seq)] if v > 0.30 else "talk1" if v > 0.18 else "small"
        else:
            m = last
        if m != last:
            b.face(f, None, m)
            last = m
    b.face(f0 + len(env) + 1, None, rest)


def blink(b, sh, *ts, eyes="calm"):
    for t in ts:
        f = int(t * FPS) + 1
        b.face(f, "blink", None)
        b.face(f + 3, eyes, None)


def keyl(sh, at, to, size=1.0, color="ffd9b0", power=40.0):
    return area("Key", at, to, size, color, power)


def spot(sh, at, to, color, power, deg=30, blend=0.6, r=0.2):
    L = bpy.data.lights.new("Spot", "SPOT")
    L.energy = power
    L.color = lin(color)
    L.spot_size = math.radians(deg)
    L.spot_blend = blend
    L.shadow_soft_size = r
    o = bpy.data.objects.new("Spot", L)
    bpy.context.scene.collection.objects.link(o)
    o.location = at
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (V(to) - V(at)).to_track_quat("-Z", "Y")
    return o


def follow(sh, o, fn):
    """Move any object: fn(t) -> place, quaternion[, scale]."""
    for f in sh.frames():
        r = fn(sh.t(f))
        sh.R.put(o, f, r[0], r[1], r[2] if len(r) > 2 else None)


def ball(p, v, g=9.8):
    return lambda t: np.array(p) + np.array(v) * t + np.array([0, 0, -0.5 * g]) * t * t


def sitg(t, **k):
    P = dict(
        drop=(0, 0, -0.40),
        Hips=(-8, 0, 0),
        Chest=(6 + math.sin(t * 2), 0, 0),
        L_Hip=(80, -10, 0),
        R_Hip=(80, 10, 0),
        L_Knee=(-18, 0, 0),
        R_Knee=(-26, 0, 0),
        L_Shoulder=(-26, -16, 0),
        R_Shoulder=(-26, 16, 0),
        L_Elbow=(8, 0, 0),
        R_Elbow=(8, 0, 0),
    )
    P.update(k)
    return P


def nightline(
    sh,
    mood="night",
    moon_to=(0.02, 1, 0.30),
    deg=24,
    lamps=(-18, 0),
    span=(-16, 0),
    gate=True,
    y0=-44,
    wind=1.0,
    sun_at=(12, 24),
    glowc="8fe0f0",
    gpow=0.5,
    line=True,
    clouds=True,
    power=26.0,
    **g,
):
    """The Line at night with the gate at its end."""
    K = {k: g.pop(k) for k in ("wet", "snow", "snow_y") if k in g}
    heaven(mood, toward=moon_to if moon_to else (0, 1, 0.3), glow=glowc, gpow=gpow, sun_at=sun_at)
    M = moon(moon_to, deg) if moon_to else None
    if clouds:
        cloudsea(-6.5, mood, light="a8e4f0" if mood in ("night", "deep") else None, lift=0.16)
    return (Line(sh, y0, -4 if gate else 0, lamps=lamps, span=span, wind=wind, power=power, **K) if line else None), (Gate(sh, **g) if gate else None)


def toward(a, b):
    return (V(b) - V(a)).normalized()


WALK = dict(hz=0.95, big=1.0)
VW = stride()


def town(sh, sun_at=(140, 44), **k):
    heaven("day", toward=(-0.4, 1, 0.6), sun_at=sun_at)
    cloudsea(-7, "day", light="ffffff", dark="9ab8d8")
    return Yard(sh, **k)


def rain_letters(sh, n, t0, c, seed=3, up=5.4, spread=2.1, name="burst", size=(0.20, 0.30), grav=5.2, floor=0.02, mat=None):
    """Letters thrown into the air that come down slowly and lie still."""

    def path(t, K):
        a = K["a"] * 6.2832
        s = np.maximum(0, t - t0 - 0.05 * K["e"])
        vr = spread * (0.35 + K["b"])
        vz = up * (0.45 + 0.75 * K["c"])
        dr = (1 - np.exp(-1.5 * s)) / 1.5
        z = c[2] + vz * dr - 1.25 * np.maximum(0, s - 0.25) ** 1.35 * (0.7 + 0.6 * K["d"]) * grav / 5.2
        land = z < floor + 0.012 * K["e"]
        z = np.maximum(z, floor + 0.012 * K["e"])
        sw = np.where(land, 0, 0.22) * np.sin(4 * s + 9 * K["d"])
        return np.stack([c[0] + np.cos(a) * vr * dr * 1.5 + sw, c[1] + np.sin(a) * vr * dr * 1.5, z], -1)

    return flutter(sh, name, n, path, size, seed, mat, (120, 520), fade=lambda t, K: (t > t0) * 1.0)


def extras(sh, *L):
    """People of the town: same body, other colors."""
    C_ = [
        ("rook", dict(hair=("2a1a12", "5a3420", "8a5a34", "b88858"), coat="7a3a2a", accent="3e7f86")),
        ("lark", dict(hair=("2a2010", "8a6a20", "d8b048", "f0d880"), coat="2f8088", cap="24606c")),
        ("rook", dict(hair=("0a0a10", "1c1c28", "34344a", "5a5a7a"), coat="3c5a3a", accent="d9502e")),
        ("lark", dict(hair=("1a0a08", "5a2018", "a03c24", "d06a40"), coat="6a4a8a", cap="54387a")),
    ]
    for i, (c, fn, at, tn) in enumerate(L):
        b = Courier(C_[c][0], f"Npc{i}", **C_[c][1])
        b.face(0, "calm" if i % 2 else "joy", "smile")
        sh.play(b, fn, at, tn, pre=10)


MOODS4 = (("rain", dict(wet=1.0)), ("sunset", {}), ("snow", dict(snow=1.0, snow_y=(-42, -24))), ("night", {}))


def heroes(sh, y, mood="sunset", **k):
    nightline(sh, mood, **k)
    return Courier("rook"), Courier("lark")


def stream(sh, y0, n=70, t0=0.2, src=(1.15, 0, 1.75), seed=2, glow=2.4, name="birds", size=(0.24, 0.40), spread=1.0):
    """Birds that leave her hands one after another and climb into the evening."""

    def path(t, K):
        s = np.maximum(0, t - t0 - K["i"] * 1.7 + 0.9)
        sp = 2.2 + 1.9 * K["a"]
        a = (K["b"] - 0.5) * 1.5 * spread
        r = sp * s
        c = 0.55 * np.sin(2.4 * s + 6.28 * K["c"]) * np.clip(s, 0, 1.2)
        return np.stack(
            [
                src[0] + r * np.cos(a) + 0.0,
                y0 + src[1] + r * np.sin(a) + c,
                src[2] + (0.50 + 0.75 * K["d"]) * s + 0.35 * np.sin(1.8 * s + 6.28 * K["e"]) * np.clip(s, 0, 1),
            ],
            -1,
        )

    return Birds(sh, name, n, path, size, glow, seed=seed, fade=lambda t, K: np.clip((t - t0 - K["i"] * 1.7 + 0.9) * 5, 0, 1))


def dead(L, g):
    """All lanterns are out."""
    for l in g.lm:
        l.data.energy = 0.0
    for m in [L.glow] * bool(L) + [bpy.data.materials["GateLamp"]]:
        m.node_tree.nodes["POWER"].outputs[0].default_value = 0.03
    return L, g


def redgate(sh, y_sun=(190, 40), **k):
    return dead(*nightline(sh, "deep", sun_at=y_sun, red=6.0, light="ff3c1e", **k))


def ringdust_(sh, c, t0, n=90, color="c8d8e0", speed=5.0, life=1.6, size=(0.5, 1.3), seed=3, dens=0.35, lift=0.15, up=1.2, half=False, r0=0.4):
    r = np.random.default_rng(seed)
    a = r.uniform(np.pi, 2 * np.pi, n) if half else r.uniform(0, 2 * np.pi, n)
    v = speed * r.uniform(0.4, 1.2, n)
    D = Dust(
        "rd%d" % seed,
        np.stack([c[0] + r0 * np.cos(a), c[1] + r0 * np.sin(a), c[2] + r.uniform(0, 0.4, n)], -1),
        np.stack([v * np.cos(a), v * np.sin(a), up * r.uniform(0.1, 1.0, n)], -1),
        t0 + r.uniform(0, 0.08, n),
        life * r.uniform(0.6, 1.2, n),
        r.uniform(*size, n),
        mat=puff_mat("rdm%d" % seed, color, dens, lift),
        rise=0.15,
        seed=seed,
    )
    sh.tick(lambda t: D.at(t, sh.cam))
    return D


def embers(sh, y, n=90, seed=6):
    flutter(
        sh,
        "emb",
        n,
        lambda t, K: (lambda u: np.stack([(K["a"] - 0.5) * 4, y - 2.6 + 5.5 * u, 0.2 + 2.6 * K["b"] + 0.15 * np.sin(5 * t + 9 * K["d"])], -1))(
            np.mod(K["c"] + t * (0.35 + 0.4 * K["e"]), 1.0)
        ),
        (0.008, 0.018),
        seed,
        light_mat("Ember", "ff6a30", 9.0),
    )
    return flutter(
        sh,
        "suck2",
        26,
        lambda t, K: (lambda u: np.stack([(K["a"] - 0.5) * 4.5, y - 2.0 + 8 * u, 0.4 + 2.6 * K["b"] + 0.2 * np.sin(6 * t + 9 * K["d"])], -1))(
            np.mod(K["c"] + t * (0.5 + 0.4 * K["e"]), 1.0)
        ),
        (0.16, 0.24),
        seed + 1,
        paper_mat(trans=0.45),
        (300, 800),
    )


def pile(name, n, seed=1, w=0.30, d=0.21, j=0.014, col="f2e6cc"):
    r = np.random.default_rng(seed)
    return mesh(
        name,
        *join([rbox((w, d, 0.030), 0.004, (r.normal() * j, r.normal() * j, 0.016 + i * 0.032), 1, rz=r.uniform(-13, 13)) for i in range(n)]),
        paint("PileP", col, 0.85, grime=0.15, vary=0.25),
        smooth=False,
    )


def desk(sh, at):
    wood = paint("DeskW", "6a4630", 0.6, bump=0.5, bscale=8, grime=0.35, coat=0.2)
    br = paint("YBrass", "d0a040", 0.28, 1.0, grime=0.3)
    g = (
        [rbox((1.35, 0.66, 0.06), 0.015, (0, 0, 0.68), 2), rbox((1.25, 0.56, 0.10), 0.01, (0, 0, 0.60), 1)]
        + [rbox((0.08, 0.08, 0.62), 0.015, (x, y, 0.31), 1) for x in (-0.58, 0.58) for y in (-0.24, 0.24)]
        + [rbox((0.44, 0.40, 0.05), 0.02, (0, 0.62, 0.42), 2)]
        + [rbox((0.05, 0.05, 0.40), 0.01, (x, y, 0.20), 1) for x in (-0.17, 0.17) for y in (0.47, 0.77)]
    )
    o = mesh("desk", *join(g), wood)
    o.location = at
    I, E = lantern(0.30)
    P = V(at) + V((0.50, -0.06, 1.06))
    mesh("dl", *join([moved(q, P) for q in I]), paint("Iron2", "1e222c", 0.42, 0.8))
    mesh("dg", *join([moved(q, P) for q in E]), light_mat("DeskGlow", "ffb050", 9.0))
    lamp("deskl", P + V((-0.10, -0.14, -0.16)), "ffae58", 17, 0.06)
    return o


def writing(t, hz=3.2):
    return V(
        (
            -0.09 + 0.17 * ((t * 0.9) % 1) + 0.012 * math.sin(t * hz * 6.28),
            -0.47 + 0.014 * math.cos(t * hz * 7.1),
            0.755 + 0.006 * abs(math.sin(t * hz * 6.28)),
        )
    )


POST = (
    ("night", (200, 30), {}, "ffb066", 44),
    ("rain", (200, 50), dict(wet=1.0), "cfe8f4", 90),
    ("snow", (200, 50), {}, "f0f6ff", 44),
    ("dawn", (210, 20), {}, "ffe0b0", 40),
    ("sunset", (214, 14), {}, "ffb060", 50),
)


def hide_head(b):
    for o in b.col.objects:
        mt = o.active_material.name if o.type == "MESH" and o.active_material else ""
        if (
            "Scarf" in mt
            or "Cape" in mt
            or (o.parent == b.j["Chest"] and ("Trim" in mt or "Thread" in mt or "Brass" in mt or "Coat" in mt or "Cape" in mt))
        ):
            o.hide_render = True
            continue
        p = o
        while p:
            if p == b.j["Head"]:
                o.hide_render = True
                break
            p = p.parent


def pov(sh, b, B_, turn, note, flat=46, z0=1.02, shakeit=1.0):
    """Both hands hold a paper in front of the camera."""
    q = QZ(turn)
    zz = lambda t: z0 + 0.004 * shakeit * math.sin(t * 23) + 0.003 * shakeit * math.sin(t * 37)

    def ga(t, k):
        P = stand(t, Chest=(8, 0, 0), Head=(20, 0, 0))
        handto(P, "L", (0.235, -0.45, zz(t) - 0.03), rot(74, 0, 66), (1, 0.3, -0.8))
        return handto(P, "R", (-0.235, -0.45, zz(t) - 0.03), rot(74, 0, -66), (-1, 0.3, -0.8))

    sh.play(b, ga, tuple(B_), turn, (0.5, 0, 0.1))
    hide_head(b)
    follow(sh, note, lambda t: (B_ + q @ V((0, -0.48, zz(t) + 0.03)), q @ QZ(180) @ QX(-flat) @ QY(1.2 * shakeit * math.sin(t * 19))))


def grey(sh, sun_at=(150, 50), mix=False, hz=(10, 75, 0.72, 200), cover=0.44, **k):
    s = heaven("grey", toward=(0, 1, 0.5), glow="ffffff", gpow=0.25, sun_at=sun_at, soft=6, hz=hz, mood2="gold" if mix else None)
    return s, Beyond(sh, **k)


def giant(sh, fn, at=(0, 13.5, -1.0), **k):
    K = Keeper(sh, at, **k)
    K.act(fn)
    return K


REST = dict(lean=20, nod=12, L=((4.4, -2.0, 6.4), (4.4, -5.2, 2.0), (-30, 0, 0)), R=((-4.4, -2.0, 6.4), (-4.4, -5.2, 2.0), (-30, 0, 0)), curl=22)


def lerp_(a, b, t):
    return tuple(a + (b - a) * t)


def golden(sh, sun_at=(200, 30), **k):
    heaven("gold", toward=(0.2, 1, 0.4), glow="ffe8b0", gpow=0.8, sun_at=sun_at, hz=(12, 90, 0.7, 200))
    return Beyond(sh, **k)


def fall(sh, c=(0, 0), n=150, r=3.2, seed=8, name="soft", h=5.0):
    return flutter(
        sh,
        name,
        n,
        lambda t, K: np.stack(
            [
                c[0] + (K["a"] - 0.5) * 2 * r + 0.25 * np.sin(1.6 * t + 9 * K["d"]),
                c[1] + (K["b"] - 0.5) * 2 * r + 0.2 * np.cos(1.3 * t + 9 * K["e"]),
                np.mod(h * K["c"] - (0.55 + 0.3 * K["d"]) * t, h),
            ],
            -1,
        ),
        (0.18, 0.28),
        seed,
        paper_mat("WarmLetters", glow="ffd090", power=0.25, trans=0.5),
        (40, 190),
    )


KNEEL = dict(
    drop=(0, 0, -0.29),
    Hips=(6, 0, 0),
    L_Hip=(14, -7, 0),
    R_Hip=(14, 7, 0),
    L_Knee=(-98, 0, 0),
    R_Knee=(-98, 0, 0),
    L_Ankle=(-60, 0, 0),
    R_Ankle=(-60, 0, 0),
)


def homegate(sh, at, mood="dawn", power=3200.0, close=None, **k):
    """The gate seen from the grey side: morning light falls through it."""
    g = Gate(sh, at, sign=False, floor=False, red=1.35, light="ffc070", inner="ffe6b0", lit=0.05, lamps=0.0)
    if close:
        g.move(close, lambda t: power * clamp(close(t) / 60.0))
    return g


def satchel(name="satchel"):
    """His bag as a loose thing."""
    lea = paint("BagL", "8a3a22", 0.42, bump=0.45, bscale=10, grime=0.45, coat=0.2)
    br = paint("YBrass", "d0a040", 0.28, 1.0, grime=0.3)
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.rotation_mode = "QUATERNION"
    M = lambda g, m: mesh(name + "p", *g, m, parent=e)
    M(
        join(
            [
                rbox((0.36, 0.15, 0.26), 0.035, (0, 0, 0), 3),
                rbox((0.375, 0.035, 0.17), 0.014, (0, -0.075, 0.052), 3),
                rbox((0.375, 0.16, 0.03), 0.012, (0, 0, 0.132), 2),
            ]
        ),
        lea,
    )
    M(join([rbox((0.036, 0.014, 0.18), 0.005, (x, -0.096, 0.01), 1) for x in (-0.10, 0.10)]), paint("BagT", "ecdfc4", 0.7))
    M(
        join(
            [rbox((0.048, 0.016, 0.04), 0.006, (x, -0.102, -0.04), 1) for x in (-0.10, 0.10)]
            + [rbox((0.07, 0.014, 0.07), 0.006, (0, -0.096, 0.03), 1)]
        ),
        br,
    )
    u = np.linspace(0, np.pi, 30)
    M(band(np.stack([-0.18 * np.cos(u), 0 * u, 0.12 + 0.42 * np.sin(u)], -1), np.stack([-np.cos(u), 0 * u, np.sin(u)], -1), 0.05, 0.012), lea)
    M(
        join(
            [
                rbox((0.11, 0.012, 0.125), 0.003, (x, 0.01 - 0.012 * i, 0.17 + 0.02 * (i % 3)), 1, ry=r_)
                for i, (x, r_) in enumerate(((-0.10, 6), (-0.03, -5), (0.05, 9), (0.11, -8)))
            ]
        ),
        paint("BagP", "f6ecd6", 0.85),
    )
    return e


def main(a=None):
    """python film.py SHOT [percent] [samples] [first] [last] [step] [outdir]. Normally render.py calls this for you."""
    a = a or sys.argv[1:]
    name = a[0]
    pct = int(a[1]) if len(a) > 1 else 30
    spp = int(a[2]) if len(a) > 2 else 8
    i = INFO[name]
    n = i["n"]
    fn = SHOTS[name]
    first = int(a[3]) if len(a) > 3 else 1
    last = min(n, int(a[4])) if len(a) > 4 else n
    step = int(a[5]) if len(a) > 5 else 1
    out = a[6] if len(a) > 6 else "frames"
    W = (
        [max(1, min(n, int(round(float(x) * (n - 1))) + 1)) for x in os.environ["AT"].split(",")]
        if os.environ.get("AT")
        else list(range(first, last + 1, step))
    )
    m = PARTS.get(name, 1)
    for p in range(m):  # a shot may consist of several places with the same framing
        w = [
            f
            for f in W
            if p * n // m < f <= (p + 1) * n // m and (os.environ.get("AGAIN") or not os.path.exists(os.path.join(out, f"{name}_{f:04d}.png")))
        ]
        if not w:
            continue
        sh = Shot(name, n, pct, spp, float(os.environ.get("BLUR", ".5")))
        sh.cues = i["cues"]
        sh.part = p
        sh.p0, sh.p1 = p * n // m + 1, (p + 1) * n // m
        fn(sh)
        sh.render(w, out)
