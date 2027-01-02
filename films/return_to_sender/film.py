"""RETURN TO SENDER, the film from the video: 45 shots, 101 seconds. Read story.py first, then look at the shots you liked.

python render.py return_to_sender --test        one small picture of every shot, all on one sheet
python render.py return_to_sender s08 --draft   one shot as a quick draft
python render.py return_to_sender               the whole film
"""

from director import *

open_film(__file__)
PARTS.update(s11=4, s24=5)  # these two shots show several places one after the other


@shot
def s01(sh):
    """The sentence that cannot be true. Follow shot on the bridge, the moon behind the last stop."""
    y0 = -27.0
    nightline(sh, lamps=(-34, -8), span=(-36, -10), wind=1.3)
    a = Courier("rook")
    W = (1.5, -1.3, 0.25)
    drift(sh, 40, ((-7, 7), (-32, -6), (-2.4, 0.1)), dens=0.20)

    def go(t, k):
        P = walk(t, Head=(-3, 0, 7 * math.sin(t * 0.8)))
        P["_at"] = (0.02, y0 + VW * t, 0.035)
        return P

    sh.play(a, go, turn=180, wind=W)
    keyl(sh, (-1.9, y0 - 1.6, 2.5), (0, y0 + 0.8, 1.1), 1.0, "ffca94", 44)
    keyl(sh, (2.6, y0 - 0.4, 1.6), (0, y0 + 1, 1.1), 0.8, "8fdcf4", 60)
    sh.shot(
        lambda t, k: (
            (lerp(0.62, 0.34, ss(k)), y0 - 2.75 + VW * t + 0.25 * ss(k), lerp(0.55, 1.06, ss(k))),
            (lerp(-0.10, 0.02, k), y0 + 3.2 + VW * t, lerp(1.72, 1.66, k)),
        ),
        25,
        0.004,
        dof=lambda t: (0, y0 + VW * t, 1.2),
        fstop=3.2,
    )


@shot
def s02(sh):
    nightline(sh, moon_to=(-1.0, -0.55, 0.34), deg=15, lamps=(-22, 0), span=(-30, -3), sun_at=(205, 30), wind=1.2)
    a = Courier("rook")
    lips(sh, a, "f02")
    W = (1.2, 0.6, 0.1)
    a.face(0, "calm", "line")
    a.face(8, "left", None)
    sh.play(
        a,
        lambda t, k: stand(t, Chest=(9 + 3 * k, 0, 0), Head=(6, 0, 4 - 6 * ss(k)), R_Shoulder=(30, 4, 0), R_Elbow=(34, 0, 0)),
        (0.50, -1.20, 0.24),
        176,
        W,
    )
    keyl(sh, (1.1, -0.45, 2.1), (0.45, -1.3, 1.5), 0.6, "ffb066", 26)
    keyl(sh, (-1.6, -2.4, 2.6), (0.5, -1.2, 1.5), 0.6, "8fdcff", 130)
    sh.shot(lambda t, k: ((lerp(2.02, 1.86, k), lerp(-0.44, -0.50, k), 1.50), (0.40, -1.20, 1.55)), 36, 0.006, dof=(0.62, -1.10, 1.56), fstop=1.4)


@shot
def s03(sh):
    """The slot wakes up and a letter with a red seal slides out."""
    _, g = nightline(sh, moon_to=(0.3, -1, 0.4), lamps=(-10, 0), span=(-12, -4), sun_at=(200, 42), slot=1.0)
    S_ = g.slot()
    D = sh.n / FPS
    u = lambda t: ss(t, 0.20, 1.35) * 0.78 + 0.22 * out(t, 1.35, 1.6)
    le = flap_letter()
    le.scale = (1.55,) * 3
    q0 = QX(90)
    follow(
        sh,
        le,
        lambda t: (
            S_ + V((0, 0.20 - 0.47 * u(t), -0.020 - 0.012 * u(t))),
            q0 @ QX(-8 * ss(t, 0.9, 1.5)) @ QY(1.2 * math.sin(t * 31) * (1 - ss(t, 1.2, 1.5))),
        ),
    )
    g.move(lambda t: 0, flap=lambda t: 66 * ss(t, 0.05, 0.30) + 6 * jolt(t - 0.30, 6, 6))
    sh.value(g.sg.node_tree.nodes["POWER"].outputs[0], lambda t: 1 + 26 * ss(t, 0, 0.35) * (1 - 0.6 * ss(t, 1.3, 1.9)))
    L = lamp("sl", S_ + V((0, -0.14, -0.02)), "ffb454", 0, 0.05)
    for f in sh.frames():
        t = sh.t(f)
        sh.R.put(L.data, f, energy=5.5 * ss(t, 0, 0.4) * (1 + 0.12 * math.sin(t * 29)))
    a = Courier("rook", bag=False)
    h = lambda t: S_ + V((0.02, lerp(-0.95, -0.335, ss(t, 1.15, 1.65)), lerp(-0.45, -0.085, ss(t, 1.15, 1.65))))
    base = V((1.80, -1.22, 0.24))

    def go(t, k):
        P = stand(t, Chest=(8, 0, 0))
        w = h(t) - base
        loc = (-w.x, -w.y, w.z)
        return handto(P, "L", loc, rot(80, 0, 20), (0.5, 0.5, -1))

    sh.play(a, go, tuple(base), 180)
    keyl(sh, (-0.2, -1.5, 2.3), S_, 0.7, "9adcf4", 40)
    keyl(sh, (0.2, -1.0, 0.5), S_, 0.5, "ffa050", 7)
    flutter(
        sh,
        "sp",
        60,
        lambda t, K: np.array(S_)
        + np.stack(
            [
                (K["a"] - 0.5) * 0.9,
                -0.15 - 1.1 * K["b"] * np.clip(t - K["c"] * 1.2, 0, 9),
                (K["d"] - 0.5) * 0.5 + 0.25 * np.clip(t - K["c"] * 1.2, 0, 9),
            ],
            -1,
        ),
        (0.004, 0.010),
        3,
        light_mat("Spark", "ffc060", 9.0),
        fade=lambda t, K: (t > K["c"] * 1.2) * 1.0,
    )
    sh.shot(
        lambda t, k: (S_ + V((lerp(-0.40, -0.30, k), lerp(-0.92, -0.76, ss(k)), lerp(0.36, 0.27, k))), S_ + V((0.0, -0.06, -0.02 - 0.02 * k))),
        46,
        0.006,
        dof=lambda t: S_ + V((0, -0.10 - 0.15 * u(t), 0)),
        fstop=2.0,
    )


@shot
def s04(sh):
    """Into the eye."""
    nightline(sh, moon_to=(-0.8, -1, 0.3), lamps=(-14, 0), span=(-14, -4), sun_at=(200, 30), gate=False)
    a = Courier("rook")
    a.face(0, "calm", "small")
    a.face(5, "wide", "o")
    sh.play(a, lambda t, k: stand(t, Head=(3, 0, 0)), (0, -2, 0), 180, (1.0, 0.5, 0.1))
    E = V((-0.118, -2 + 0.30, 1.36))
    E = V((0.118, -1.70, 1.352))
    for x in (-0.118, 0.118):
        r = mesh(
            "refl",
            [(-0.030, 0, -0.021), (0.030, 0, -0.021), (0.030, 0, 0.021), (-0.030, 0, 0.021)],
            [(0, 1, 2, 3)],
            light_mat("ReflM" + str(x), "ffb060", 3.2),
            uv=[(0, 0), (1, 0), (1, 1), (0, 1)],
        )
        r.parent = a.j["Head"]
        r.location = (x - 0.012, -0.2705, 0.270)
        r.visible_diffuse = r.visible_shadow = False
        r2 = mesh("refl2", *blob((0.0085, 0.002, 0.0085), (1, 1), 8, 16), light_mat("ReflR" + str(x), "d01010", 2.6))
        r2.parent = a.j["Head"]
        r2.location = (x - 0.012, -0.2725, 0.266)
        for f in sh.frames():
            k = ss(sh.t(f), 0.0, 0.22)
            sh.R.put(r, f, None, None, max(0.001, k))
            sh.R.put(r2, f, None, None, max(0.001, k))
    keyl(sh, (-0.3, -0.7, 1.1), (0, -1.7, 1.3), 0.5, "ffb25a", 9)
    keyl(sh, (1.2, -1.2, 2.0), (0, -1.8, 1.3), 0.5, "8fdcff", 26)
    sh.shot(
        lambda t, k: ((lerp(-0.20, -0.118, k), lerp(-0.62, -1.50, inn(t, 0, sh.n / FPS, 2.6)), 1.36), (-0.118, -1.72, 1.354)),
        58,
        0.003,
        dof=(-0.118, -1.72, 1.35),
        fstop=3.2,
    )


@shot
def s05(sh):
    """Crane over the roofs, down to the worst courier on the line."""
    Y = town(sh)
    D = sh.n / FPS
    tt = D - 1.05
    sp = 3.9
    yt = 0.9
    a = Courier("rook")
    a.face(0, "wide", "wobble")
    f = int(tt * FPS)
    a.face(f, "squeeze", "shout")

    def go(t, k):
        if t < tt:
            P = run(
                t,
                2.3,
                L_Shoulder=(52, -6, 0),
                R_Shoulder=(52, 6, 0),
                L_Elbow=(58, 0, 16),
                R_Elbow=(58, 0, -16),
                Chest=(2, 3 * math.sin(t * 14), 5 * math.sin(t * 9)),
                Head=(-4, 0, 6 * math.sin(t * 7)),
            )
            P["_at"] = (0.9 * math.sin(t * 1.9 + 1.2) * (1 - ss(t, tt - 1.2, tt)) - 0.25, yt + sp * (tt - t), 0)
            return P
        u = t - tt
        k = out(u, 0, 0.34, 2)
        z = 0.62 * math.sin(min(1, u / 0.36) * math.pi) * 0.8
        P = mixp(
            run(tt, 2.3),
            dict(
                L_Shoulder=(168, -14, 0),
                R_Shoulder=(168, 14, 0),
                L_Elbow=(10, 0, 0),
                R_Elbow=(10, 0, 0),
                L_Hip=(-16, 0, 0),
                R_Hip=(-6, 0, 0),
                L_Knee=(-46 + 20 * math.sin(u * 15) * math.exp(-2 * u), 0, 0),
                R_Knee=(-30 - 20 * math.sin(u * 15) * math.exp(-2 * u), 0, 0),
                Head=(-46, 0, 0),
                Chest=(-8, 0, 0),
            ),
            k,
        )
        P["_at"] = (-0.25, yt - 1.55 * out(u, 0, 0.7, 2), z - 0.30 * k)
        P["_tilt"] = QX(86 * k)
        return P

    sh.play(a, go, wind=(0, 1, 0))
    st = mesh(
        "stack",
        *join(
            [
                rbox((0.30, 0.21, 0.034), 0.004, (RNG.normal() * 0.018, RNG.normal() * 0.018, 0.02 + i * 0.036), 1, rz=RNG.uniform(-16, 16))
                for i in range(26)
            ]
        ),
        paint("StackP", "f2e6cc", 0.85, grime=0.15, vary=0.2),
        smooth=False,
    )

    def sk(t):
        M = a.now[max(0, min(sh.n + 1, int(round(t * FPS)) + 1))]["Chest"]
        w = 0.05 * math.sin(t * 15)
        return M @ V((0, -0.40, -0.16)), (M.to_quaternion() @ QY(3 * math.sin(t * 13))), 1.0 if t < tt else 0.0001

    follow(sh, st, sk)
    rain_letters(sh, 230, tt, (-0.25, yt - 0.5, 1.25), up=6.4, spread=2.6)
    rain_letters(sh, 90, tt, (-0.25, yt - 0.9, 0.9), 9, 3.4, 3.4, "burst2")
    (
        extras(
            sh,
            (1, lambda t, k: dict(walk(t, 0.8), _at=(3.0, -3.5 + 0.7 * t, 0)), None, 180),
            (2, lambda t, k: stand(t, Head=(0, 0, 24), R_Shoulder=(64, 8, 0), R_Elbow=(40, 0, 0)), (-3.1, 0.9, 0), -58),
            (3, lambda t, k: stand(t, Head=(0, 0, -16)), (-3.6, -0.1, 0), -96),
        )
        if not os.environ.get("FAST")
        else None
    )

    def cam(t, k):
        u = ss(t, 0, tt + 0.15)
        v = ss(t, tt - 0.5, D)
        p = V((lerp(2.6, 0.85, u), lerp(-12.0, -4.9, u) + 0.5 * v, lerp(10.4, 1.30, u**0.8 if u else 0)))
        return p, V((lerp(-0.5, -0.25, u), lerp(6.5, 0.3, ss(t, 0.2, tt)), lerp(0.2, 0.95 - 0.25 * v, u))), lerp(-7, 1.5, u), lerp(24, 30, u)

    sh.shot(cam, 24, 0.004)


@shot
def s06(sh):
    """Worm's eye view: Lark leans over the mess."""
    Y = town(sh, sun_at=(150, 50), crates=False)
    b = Courier("lark")
    lips(sh, b, "f04", "grin")
    b.face(0, "wide", "o")
    b.face(int(0.95 * FPS), "joy", None)
    blink(b, sh, 0.35, eyes="wide")

    def go(t, k):
        i = out(t, 0, 0.35, 3)
        P = stand(
            t,
            Hips=(10 * i, 0, 0),
            Chest=(20 * i + 2 * math.sin(t * 9), 0, 0),
            Head=(14, 5 * math.sin(t * 2.4), 6 * math.sin(t * 2)),
            L_Shoulder=(-26, -34, 0),
            R_Shoulder=(-26, 34, 0),
            L_Elbow=(74, 0, 60),
            R_Elbow=(74, 0, -60),
        )
        P["_at"] = (0, 0.95 - 0.25 * i, 0)
        return P

    sh.play(b, go, wind=(0.7, 0.4, 0.1))
    rain_letters(sh, 90, -1.3, (0.2, -0.1, 1.7), 5, 6.6, 1.5, grav=3.0)
    keyl(sh, (0.9, -1.1, 0.5), (0, 0.3, 1.4), 1.0, "fff0dc", 36)
    sh.shot(
        lambda t, k: ((lerp(0.34, 0.22, k), lerp(-0.84, -0.74, k), 0.30), (-0.02, 0.48, lerp(1.48, 1.40, k)), lerp(-9, -5, k)),
        26,
        0.008,
        dof=(0, 0.45, 1.45),
        fstop=3.5,
    )


@shot
def s07(sh):
    Y = town(sh, sun_at=(150, 50), crates=True)
    a = Courier("rook")
    lips(sh, a, "f05", "wobble")
    a.face(0, "down", "wobble")
    a.face(int(0.5 * FPS), "left", None)
    a.face(int(1.25 * FPS), "joy", None)
    le = letter("held", "front0.png", 0.25, 0.175)
    c2 = letter("oncap", "front2.png", 0.25, 0.175)
    up = lambda t: out(t, 0.95, 1.25, 3)

    def go(t, k):
        u = up(t)
        P = sitg(t, Head=(-20 - 4 * u, 4 * math.sin(t * 2), -6 + 6 * u))
        return mixp(P, handto(dict(P), "R", (-0.38, -0.46, 1.10), QZ(20) @ rot(150, 0, 0), (-0.6, 0.4, -1)), u)

    sh.play(a, go, (0, 0, 0), 12)
    sh.hold(a, "R", le, (0, -0.02, -0.085), rot(0, 0, 0) @ QX(180))
    c2.parent = a.j["Cap"]
    c2.location = (0.08, -0.02, 0.19)
    c2.rotation_mode = "QUATERNION"
    c2.rotation_quaternion = QZ(28) @ QX(82)
    rain_letters(sh, 150, -1.7, (0.1, 0, 1.0), 11, 5.4, 1.7, grav=4.4)
    r = np.random.default_rng(3)
    n = 90
    G = Sheets("lie", n, paper_mat(), seed=6)
    th, d = r.uniform(0, 6.28, n), 0.55 + 2.2 * r.random(n)
    G.at(
        np.stack([d * np.cos(th), d * np.sin(th), 0.012 + 0.02 * r.random(n)], -1),
        np.stack([np.full(n, 0.27), np.full(n, 0.27), np.full(n, 0.19)], -1),
        quat_mul(axq((0, 0, 1), r.uniform(0, 360, n)), axq((1, 0, 0), 90 + r.normal(0, 9, n))),
    )
    keyl(sh, (-1.2, -1.5, 1.4), (0, 0, 0.9), 1.0, "fff0dc", 30)
    sh.shot(
        lambda t, k: ((lerp(0.55, 0.42, k), lerp(-1.95, -1.72, ss(k)), lerp(1.95, 1.80, k)), (-0.04, -0.06, lerp(0.74, 0.82, k)), 3),
        34,
        0.006,
        dof=(0, -0.25, 0.95),
        fstop=3.2,
    )


@shot
def s08(sh):
    """Lark delivers a whole line of letters while running on the wall. Whip pan. The last one lands on a face."""
    Y = town(sh, sun_at=(160, 42), line=True, crates=False)
    D = sh.n / FPS
    tw = D * 0.60
    b, a = Courier("lark"), Courier("rook")
    b.face(0, "joy", "laugh")
    a.face(0, "calm", "line")
    sp = 3.3
    X = lambda t: -4.6 + sp * t
    yy = 5.3

    def go(t, k):
        P = run(t, 2.0, Hips=(4, 0, 0), Chest=(8, 0, 12 * math.sin(t * 12)), Head=(-8, 0, -34))
        w = 0.5 + 0.5 * math.sin(t * 12.5)
        P["L_Shoulder"] = (lerp(20, 128, w), -20, 0)
        P["L_Elbow"] = (lerp(96, 6, w), 0, 0)
        P["_at"] = (X(t), yy, 0.58 + 0.16 * abs(math.sin(t * 6.3)))
        return P

    sh.play(b, go, turn=90, wind=(-1, 0, 0))
    th = Strings(sh, [((-6, 4.2, 2.5), (5.6, 4.2, 2.3))], 22, (0.25, 0.32), 0.3, 0.8, name="catch", seed=8)
    mesh(
        "wall",
        *join([rbox((12, 0.5, 0.55), 0.04, (0, yy, 0.28), 2), rbox((12.2, 0.62, 0.10), 0.03, (0, yy, 0.56), 2)]),
        paint("WallS", "d8cab2", 0.85, bump=0.7, bscale=4, grime=0.4),
    )
    ax, ay = 2.9, 1.9
    tl = tw + 0.78
    sh.play(
        a,
        lambda t, k: stand(
            t,
            Head=(0 - 16 * jolt(t - tl, 7, 3) * (t > tl), 0, 0),
            L_Shoulder=(44, -6, 0),
            R_Shoulder=(44, 6, 0),
            L_Elbow=(62, 0, 14),
            R_Elbow=(62, 0, -14),
        ),
        (ax, ay, 0),
        0,
    )
    st = mesh(
        "pile",
        *join(
            [
                rbox((0.30, 0.21, 0.034), 0.004, (RNG.normal() * 0.012, RNG.normal() * 0.012, 0.02 + i * 0.036), 1, rz=RNG.uniform(-14, 14))
                for i in range(7)
            ]
        ),
        paint("StackP", "f2e6cc", 0.85, grime=0.15),
        smooth=False,
    )
    st.location = (ax, ay - 0.46, 0.74)

    def fly(t, K):  # every letter leaves her hand, bends and ends on the string
        i = np.arange(len(K["a"]))
        t0 = -0.5 + i * 0.11
        u = np.clip((t - t0) / 0.55, 0, 1)[:, None]
        p0 = np.stack([X(t0) + 0.25, np.full(len(i), yy - 0.35), np.full(len(i), 1.75)], -1)
        p1 = np.stack([X(t0) + 0.9 + K["a"], np.full(len(i), 4.2), np.full(len(i), 2.16)], -1)
        m = (p0 + p1) / 2 + np.array([0.4, -1.0, 0.55])
        return (1 - u) ** 2 * p0 + 2 * u * (1 - u) * m + u * u * p1

    flutter(sh, "thrown", 26, fly, (0.24, 0.30), 5, paper_mat("HotL", glow="ffd080", power=0.9), (700, 1300))
    le = letter("face", "front1.png", 0.27, 0.19)
    hx = V((ax, ay - 0.285, 1.34))
    follow(
        sh,
        le,
        lambda t: (
            (V((X(tw - 0.1), yy - 0.3, 1.8)).lerp(hx, ss(t, tl - 0.30, tl)) if t < tl else hx + V((0, 0, -0.16 * ss(t, tl + 0.55, tl + 1.1)))),
            (QX(900 * (tl - t)) if t < tl else QZ(0) @ QX(7 * jolt(t - tl, 9, 8))) @ QY(-6),
            1.0 if t > tl - 0.30 else 0.0001,
        ),
    )
    f = int(tl * FPS) + 1
    a.face(f, "squeeze", "line")
    a.face(f + 12, "calm", "line")
    w = lambda t: ss(t, tw, tw + 0.24)
    keyl(sh, (ax + 0.6, ay - 1.8, 2.0), (ax, ay, 1.3), 1.0, "fff0dc", 40)
    sh.shot(
        lambda t, k: (
            V((X(t) + 0.35, 2.05, 1.05)).lerp(V((ax + 0.10, ay - 2.05 + 0.25 * ss(t, tl, D), 1.38)), w(t)),
            V((X(t) + 0.18, yy, 1.66)).lerp(V((ax, ay, 1.22)), w(t)),
            lerp(-4, 0, w(t)) + 2 * jolt(t - tl, 9, 9) * (t > tl),
            lerp(26, 38, w(t)),
        ),
        30,
        0.006,
    )


@shot
def s09(sh):
    Y = town(sh, sun_at=(215, 40), crates=True)
    b = Courier("lark")
    lips(sh, b, "f07", "smile")
    b.face(0, "open", "smile")
    blink(b, sh, 0.9, eyes="open")
    b.face(int(1.55 * FPS), "fierce", None)
    le = letter("held", "front3.png", 0.25, 0.175)

    def go(t, k):
        u = out(t, 0.02, 0.32, 3)
        P = stand(t, Chest=(2, 0, -6), Head=(-4, 5 - 8 * ss(k), 8 * ss(t, 0.6, 1.2)), L_Shoulder=(-22, -30, 0), L_Elbow=(70, 0, 60))
        return mixp(P, handto(dict(P), "R", (-0.34, -0.40, 1.44 + 0.012 * math.sin(t * 9)), QZ(10) @ rot(172, 0, 0), (-1, 0.3, -0.6)), u)

    sh.play(b, go, (0, 0, 0), 6, (1.2, 0.5, 0.1))
    sh.hold(b, "R", le, (0, 0.0, -0.10), QX(180) @ QY(6))
    rain_letters(sh, 24, -1.2, (0, 1.8, 2.0), 7, 6.0, 2.0, grav=2.5)
    keyl(sh, (-1.3, -1.6, 1.5), (0, 0, 1.3), 1.0, "fff0dc", 34)
    keyl(sh, (1.6, 1.2, 2.2), (0, 0, 1.4), 0.8, "ffe0a8", 90)
    sh.shot(
        lambda t, k: ((lerp(0.26, 0.06, ss(k)), lerp(-2.45, -1.95, ss(k)), lerp(1.02, 1.14, k)), (-0.07, 0, lerp(1.34, 1.38, k)), lerp(5, 1, k)),
        38,
        0.005,
        dof=(-0.02, -0.28, 1.36),
        fstop=2.2,
    )


@shot
def s10(sh):
    Y = town(sh, sun_at=(210, 38), crates=True)
    a, b = Courier("rook"), Courier("lark")
    lips(sh, a, "f08", "small")
    lips(sh, b, "f09", "smirk")
    a.face(0, "open", "small")
    b.face(0, "soft", "smirk")
    c = dict(sh.cues)["f09"]
    e = c + LINES["f09"]["len"]
    tf = e - 0.08
    a.face(int(tf * FPS) + 1, "squeeze", "wobble")
    b.face(int(tf * FPS) + 2, "joy", "laugh")
    blink(a, sh, 0.5, eyes="open")
    mesh(
        "wall",
        *join([rbox((3.4, 0.8, 0.52), 0.04, (0, 0.25, 0.26), 2), rbox((3.5, 0.9, 0.10), 0.03, (0, 0.25, 0.50), 2)]),
        paint("WallS", "d8cab2", 0.85, bump=0.7, bscale=4, grime=0.4),
    )
    sw = lambda t, p: 9 * math.sin(t * 3.4 + p)

    def seat(t, p, **k):
        P = dict(
            drop=(0, 0, 0.135),
            Chest=(4 + math.sin(t * 2 + p), 0, 0),
            L_Hip=(84, -5, 0),
            R_Hip=(84, 5, 0),
            L_Knee=(-80 + sw(t, p), 0, 0),
            R_Knee=(-80 - sw(t, p), 0, 0),
            L_Shoulder=(-14, -14, 0),
            R_Shoulder=(-14, 14, 0),
            L_Elbow=(10, 0, 0),
            R_Elbow=(10, 0, 0),
        )
        P.update(k)
        return P

    def ga(t, k):
        d = ss(t, tf, tf + 0.10)
        P = seat(t, 0, Head=(2 + 12 * d + 5 * jolt(t - tf, 7, 4) * (t > tf), 0, 26 * (1 - d)))
        P["Cap"] = (26 * d, 0, 0)
        P["loc_Cap"] = (0, -0.075 * d, -0.125 * d)
        return P

    def gb(t, k):
        u = ss(t, tf - 0.28, tf) * (1 - ss(t, tf + 0.30, tf + 0.6))
        P = seat(t, 2, Chest=(3, 4 * u, 14 * u), Head=(0, 6, -24))
        return mixp(P, handto(dict(P), "R", (-0.68, -0.16, lerp(1.95, 1.72, ss(t, tf - 0.06, tf + 0.06))), None, (-0.3, 0.6, 0.4)), u)

    sh.play(a, ga, (-0.46, 0.1, 0), 3, (0.8, 0.5, 0))
    sh.play(b, gb, (0.46, 0.1, 0), -3, (0.8, 0.5, 0))
    keyl(sh, (-1.4, -2.0, 1.7), (0, 0, 1.3), 1.2, "fff0dc", 44)
    keyl(sh, (1.9, 1.6, 2.4), (0, 0, 1.3), 0.9, "ffe0a8", 110)
    rain_letters(sh, 16, -1.6, (0, 2.2, 2.0), 7, 6.0, 2.0, grav=2.0)
    sh.shot(
        lambda t, k: ((lerp(-0.10, 0.06, k), lerp(-3.55, -3.25, ss(k)), 1.32), (0.0, 0, 1.22), 1.5 * jolt(t - tf, 8, 7) * (t > tf)),
        35,
        0.004,
        dof=(0, -0.2, 1.3),
        fstop=3.2,
    )


@shot
def s11(sh):
    """Same walk, same framing, four weathers."""
    i = sh.part
    mood, kw = MOODS4[i]
    y0 = -34.0
    nightline(
        sh,
        mood,
        moon_to=(0.05, -1, 0.26) if mood == "night" else None,
        deg=22,
        gate=False,
        lamps=(-46, -28),
        span=(-52, -24),
        y0=-76,
        sun_at={"rain": (160, 50), "sunset": (196, 14), "snow": (150, 50), "night": (192, 24)}[mood],
        glowc={"sunset": "ffd088", "night": "8fe0f0"}.get(mood),
        gpow=0.9,
        power=30 if mood != "sunset" else 8,
        **kw,
    )
    a, b = Courier("rook"), Courier("lark")
    W = {"rain": (1.5, 0.6, 0), "sunset": (0.9, -0.3, 0.1), "snow": (1.4, -0.5, 0), "night": (0.8, -0.6, 0.1)}[mood]
    fa, fb = (
        (("squeeze", "wobble"), ("mad", "pout")),
        (("left", "smile"), ("joy", "laugh")),
        (("shut", "wobble"), ("joy", "grin")),
        (("soft", "small"), ("open", "smile")),
    )[i]
    a.face(0, *fa)
    b.face(0, *fb)

    def go(x, p, **k):
        def f(t, _):
            P = walk(t + p, **WALK)
            P["_at"] = (x, y0 + VW * t, 0.035)
            P.update({q: v(t) if callable(v) else v for q, v in k.items()})
            return P

        return f

    hug = dict(L_Shoulder=(38, 10, 0), R_Shoulder=(38, -10, 0), L_Elbow=(88, 0, 24), R_Elbow=(88, 0, -24))
    ka = (
        (dict(Head=(12, 0, 0), L_Shoulder=(160, -18, 0), R_Shoulder=(160, 18, 0), L_Elbow=(60, 0, 30), R_Elbow=(60, 0, -30)), dict(Head=(-2, 0, 20))),
        (dict(Head=(0, 0, -16)), dict(Head=(-4, 5, 12), R_Shoulder=lambda t: (70 + 14 * math.sin(t * 9), 20, 0), R_Elbow=(50, 0, 0))),
        (dict(hug, Head=(14, 0, 0)), dict(Head=(-16, 6, 0), L_Shoulder=(40, -70, 0), R_Shoulder=(40, 70, 0))),
        (dict(Head=(-22, 0, -8)), dict(Head=(-24, 0, 10))),
    )[i]
    sh.play(a, go(0.44, 0, **ka[0]), turn=180, wind=W)
    sh.play(b, go(-0.44, 0.5, **ka[1]), turn=180, wind=W)
    kc = {"rain": ("cfe8f4", 120), "sunset": ("ffb870", 70), "snow": ("e8f2ff", 44), "night": ("ffc890", 50)}[mood]
    keyl(sh, (1.6, y0 + 3.2, 2.5), (0, y0 + 0.5, 1.2), 1.3, *kc)
    if mood == "rain":
        rainfall(sh, 1100, ((-4, 4), (y0 - 7, y0 + 4.2), (-1, 5)))
    if mood == "snow":
        flakes(sh, 1000, ((-4, 4), (y0 - 6, y0 + 4.0), (-1, 5)))
    if mood == "sunset":
        Birds(
            sh,
            "b",
            16,
            lambda t, K: np.stack(
                [-5 + 10 * K["a"] + 1.2 * t, y0 - 9 - 9 * K["b"] + 0.6 * t, 2.2 + 4 * K["c"] + 0.3 * np.sin(2 * t + 6 * K["d"])], -1
            ),
            (0.3, 0.5),
            1.2,
        )
    sh.shot(
        lambda t, k: ((lerp(0.16, -0.10, k), y0 + VW * t + 3.35, 1.12), (0, y0 + VW * t, 1.16)),
        31,
        0.005,
        dof=lambda t: (0, y0 + VW * t + 0.2, 1.3),
        fstop=3.2,
    )


@shot
def s12(sh):
    """A letter without an address becomes a bird."""
    y0 = -20.0
    a, b = heroes(sh, y0, "night", moon_to=(-0.5, 1, 0.42), deg=17, gate=False, lamps=(-26, -12), span=(-30, -6), sun_at=(-26, 30))
    D = sh.n / FPS
    t1, t2, t3 = 0.62, 1.02, 1.46
    bx = 0.24
    C = V((bx, y0 - 0.47, 1.02))
    a.face(0, "down", "small")
    a.face(int(t3 * FPS) + 3, "wide", "o")
    b.face(0, "down", "smile")
    b.face(int(t3 * FPS) + 4, "joy", "smile")

    def gb(t, k):
        P = stand(t, Chest=(5, 0, 0), Head=(13 - 15 * ss(t, t3, t3 + 0.5), 4, -4))
        w = 0.07 + 0.10 * (1 - ss(t, t1 - 0.1, t1)) * 1.0 - 0.03 * ss(t, t2 - 0.1, t2) + 0.10 * out(t, t3, t3 + 0.4)
        z = 1.00 + 0.012 * math.sin(t * 16) * (t < t3) - 0.03 * ss(t, t3, t3 + 0.3)
        handto(P, "L", (w + 0.055, -0.46, z), rot(66, 0, 62), (1, 0.4, -0.8))
        return handto(P, "R", (-w - 0.055, -0.46, z), rot(66, 0, -62), (-1, 0.4, -0.8))

    sh.play(b, gb, (bx, y0, 0.035), 0, (0.5, -0.5, 0.1))
    sh.play(
        a,
        lambda t, k: stand(t, Chest=(10, 6, 0), Head=(8 - 22 * ss(t, t3 + 0.3, t3 + 1.1), 8, 20 - 10 * ss(t, t3 + 0.2, t3 + 0.8))),
        (-0.60, y0 + 0.10, 0.035),
        24,
        (0.5, -0.5, 0.1),
    )
    le = letter("fold0", "front2.png", 0.25, 0.175, wax=False)
    h1 = letter("fold1", "back.png", 0.25, 0.09, wax=False)
    tr = mesh("fold2", *prism([(-0.11, -0.03), (0.11, -0.03), (0, 0.09)], 0.012), paper_mat("L_back", "back.png", None, 0.22, "ffb060", 0.0))
    on = lambda x, lo, hi: lambda t: 1.0 if lo <= t < hi else 0.0001
    for o, lo, hi in ((le, -9, t1), (h1, t1, t2), (tr, t2, t3)):
        follow(
            sh,
            o,
            lambda t, lo=lo, hi=hi, o=o: (
                C + V((0, 0, 0.03 + 0.01 * math.sin(t * 16))),
                QX(-26) @ QY(5 * math.sin(t * 13)),
                (1 + 0.25 * jolt(t - max(lo, 0), 9, 6) * (lo > 0)) * on(0, lo, hi)(t),
            ),
        )
    Birds(
        sh,
        "b1",
        1,
        lambda t, K: np.array(
            [
                C
                + V(
                    (
                        -0.26 * ss(t, t3 + 0.3, t3 + 1.5) - 0.05 * math.sin(3 * max(0, t - t3 - 0.35)),
                        -0.06 * max(0, t - t3 - 0.3) - 0.03,
                        0.07 + 0.33 * max(0, t - t3 - 0.30) ** 1.15,
                    )
                )
            ]
        ),
        (0.34, 0.35),
        1.5,
        hz=(3.2, 3.3),
        fade=lambda t, K: np.array([(t > t3) * (1 + 0.6 * jolt(t - t3, 8, 5))]),
    )
    Birds(
        sh,
        "b2",
        14,
        lambda t, K: np.stack(
            [-3 + 6 * K["a"] + 0.5 * t, y0 + 1.5 + 5 * K["b"] + 0.3 * t, 1.6 + 2.6 * K["c"] + 0.2 * np.sin(2 * t + 6 * K["d"])], -1
        ),
        (0.22, 0.34),
        1.6,
    )
    L = lamp("bl", C + V((0, -0.12, 0.16)), "ffb850", 0, 0.08)
    [sh.R.put(L.data, f, energy=(16 * math.exp(-5 * max(0, sh.t(f) - t3)) + 7.0) * (sh.t(f) >= t3)) for f in sh.frames()]
    keyl(sh, (1.5, y0 - 1.7, 2.3), (0, y0, 1.2), 0.9, "ffbe80", 40)
    keyl(sh, (-1.8, y0 + 1.2, 2.4), (0, y0, 1.3), 0.7, "8fdcff", 90)
    flutter(
        sh,
        "sp",
        50,
        lambda t, K: np.array(C)
        + np.stack(
            [
                (K["a"] - 0.5) * (0.2 + 1.5 * np.clip(t - t3, 0, 9)),
                (K["b"] - 0.5) * 1.2 * np.clip(t - t3, 0, 9),
                0.1 + (K["c"] * 1.1 - 0.2) * np.clip(t - t3, 0, 9),
            ],
            -1,
        ),
        (0.006, 0.014),
        3,
        light_mat("Spark", "ffc060", 9.0),
        fade=lambda t, K: (t > t3) * np.clip(1.6 - (t - t3) * (0.8 + K["d"]), 0, 1),
    )
    sh.shot(
        lambda t, k: (
            (lerp(0.34, 0.10, ss(k)), y0 - lerp(2.75, 2.40, ss(k)), lerp(1.42, 1.34, k)),
            (-0.14, y0 - 0.2, lerp(1.14, 1.26, ss(t, t3, D))),
        ),
        33,
        0.005,
        dof=(0, y0 - 0.42, 1.1),
        fstop=2.2,
    )


@shot
def s13(sh):
    """Sunset. Let it choose."""
    y0 = -22.0
    a, b = heroes(sh, y0, "sunset", moon_to=None, gate=False, lamps=None, span=(-34, -10), sun_at=(82, 11), glowc="ffe0a0", gpow=1.3)
    sundisc((1, 0.13, 0.105))
    lips(sh, b, "f12", "smile")
    b.face(0, "soft", "smile")
    a.face(0, "open", "small")
    a.face(int(1.3 * FPS), "soft", "smile")
    D = sh.n / FPS

    def gb(t, k):
        u = ss(t, 0.0, 0.7)
        P = stand(t, Chest=(-7 * u, 0, 0), Head=(-16 * u, 0, -6))
        up = lerp(60, 128, u)
        P.update(L_Shoulder=(up, -34, 0), R_Shoulder=(up, 34, 0), L_Elbow=(16, 0, 0), R_Elbow=(16, 0, 0))
        return P

    sh.play(b, gb, (0.62, y0 + 0.42, 0.035), 90, (0.2, 1.1, 0.2))
    sh.play(a, lambda t, k: stand(t, Head=(-12 * ss(t, 0.2, 1.2), 0, 26 - 20 * ss(t, 0.2, 1.0))), (0.58, y0 - 0.50, 0.035), 96, (0.2, 1.1, 0.2))
    stream(sh, y0 + 0.42)
    Birds(
        sh,
        "near",
        9,
        lambda t, K: np.stack(
            [
                -2.2 + 3.4 * t * (0.6 + 0.5 * K["a"]) - 1.5 * K["b"],
                y0 - 1.6 + 2.8 * K["c"] + 0.2 * np.sin(4 * t + 6 * K["d"]),
                1.5 + 1.3 * K["d"] + 0.2 * t,
            ],
            -1,
        ),
        (0.26, 0.36),
        1.6,
        seed=5,
    )
    keyl(sh, (2.6, y0 + 1.6, 1.2), (0.6, y0, 1.2), 1.2, "ffc078", 70)
    keyl(sh, (-2.2, y0 - 2.0, 2.4), (0.6, y0, 1.2), 1.4, "c080c0", 28)

    def cam(t, k):
        a_ = math.radians(lerp(188, 106, ss(k, 0, 1) * 0.5 + 0.5 * k))
        r = lerp(3.3, 2.9, k)
        return (
            (0.62 + r * math.cos(a_), y0 + r * math.sin(a_), lerp(1.00, 1.36, k)),
            (lerp(1.2, 0.80, k), y0 + lerp(0.0, 0.10, k), lerp(1.70, 1.50, k)),
            lerp(-3, 2, k),
        )

    sh.shot(cam, 27, 0.005, dof=(0.62, y0, 1.3), fstop=4.0)


@shot
def s14(sh):
    """The one he never sent."""
    y0 = -22.0
    a, b = heroes(sh, y0, "sunset", moon_to=None, gate=False, lamps=None, span=(-34, -10), sun_at=(84, 12), glowc="ffe0a0", gpow=1.3)
    le = letter("mine", "tolark.png", 0.30, 0.205, wax_front=False)
    mesh("sealf", *seal(0.030, (0.100, -0.008, -0.066), 0.010), wax_mat(), parent=le)
    b.face(0, "joy", "smile")

    def ga(t, k):
        P = stand(t, Chest=(4, 0, 0), Head=(8 + 4 * math.sin(t * 2), 0, 10))
        j = 0.010 * math.sin(t * 17)
        handto(P, "L", (0.175, 0.335, 0.735 + j), rot(-20, 0, 60), (1, 0.6, 0))
        return handto(P, "R", (-0.175, 0.335, 0.735 + j), rot(-20, 0, -60), (-1, 0.6, 0))

    sh.play(a, ga, (-0.25, y0, 0.035), 90, (0.1, 0.8, 0.1))
    sh.play(
        b,
        lambda t, k: stand(t, L_Shoulder=(120, -30, 0), L_Elbow=(20 + 14 * math.sin(t * 10), 0, 0), Head=(-14, 0, 0)),
        (1.02, y0 + 0.55, 0.035),
        78,
        (0.1, 0.8, 0.1),
    )
    M0 = V((-0.25, y0, 0.035))
    q = QZ(90)
    follow(sh, le, lambda t: (M0 + q @ V((0, 0.385, 0.775 + 0.010 * math.sin(t * 17))), q @ QZ(180) @ QX(-6) @ QY(4 + 2 * math.sin(t * 7))))
    stream(sh, y0 + 0.55, 50, -1.2)
    keyl(sh, (-1.9, y0 - 1.1, 1.7), (-0.5, y0, 0.8), 0.9, "ffc890", 34)
    sh.shot(
        lambda t, k: (
            (lerp(-2.15, -1.72, ss(k)), y0 - lerp(0.30, 0.10, k), lerp(1.12, 0.98, k)),
            (-0.2, y0 + lerp(0.10, 0.03, k), lerp(0.98, 0.86, k)),
        ),
        35,
        0.005,
        dof=(-0.66, y0, 0.8),
        fstop=1.8,
    )


@shot
def s15(sh):
    y0 = -22.0
    a, b = heroes(sh, y0, "sunset", moon_to=None, gate=False, lamps=(-30, -14), power=12, span=(-34, -10), sun_at=(70, 20))
    lips(sh, b, "f14", "smirk")
    lips(sh, a, "f15", "wobble")
    C_ = dict(sh.cues)
    tp = C_["f15"]
    b.face(0, "left", "smirk")
    a.face(0, "soft", "small")
    a.face(4, "wide", "o")
    a.face(int(tp * FPS), "right", None)
    a.face(int((tp + 0.5) * FPS), "open", None)
    blink(a, sh, tp + 0.2, tp + 1.3, eyes="open")

    def ga(t, k):
        h = 0.03 * jolt(t - 0.12, 6, 5)
        P = stand(
            t,
            drop=(0, 0, 0.05 * math.exp(-8 * max(0, t - 0.1)) * (t > 0.1)),
            Chest=(-6 * ss(t, 0.05, 0.2), 0, 0),
            Head=(-4, 0, 12 * math.sin(t * 7) * ss(t, tp - 0.1, tp + 0.3)),
        )
        handto(P, "L", (0.17, 0.33, 0.74), rot(-20, 0, 60), (1, 0.6, 0))
        return handto(P, "R", (-0.17, 0.33, 0.74), rot(-20, 0, -60), (-1, 0.6, 0))

    def gb(t, k):
        u = out(t, -0.1, 0.28, 3)
        P = stand(
            t,
            Hips=(0, 15 * u, 0),
            Chest=(8, 11 * u, -18),
            Head=(4, 9 * u, -20 + 8 * math.sin(t * 3)),
            L_Shoulder=(-30, -20, 0),
            R_Shoulder=(-30, 20, 0),
            L_Elbow=(40, 0, 0),
            R_Elbow=(40, 0, 0),
        )
        return P

    sh.play(a, ga, (0.42, y0 - 0.20, 0.035), 92, (-0.3, 0.9, 0.1))
    sh.play(b, gb, (0.16, y0 + 0.62, 0.035), 88, (-0.3, 0.9, 0.1))
    keyl(sh, (2.9, y0 + 1.1, 1.9), (0.4, y0, 1.3), 1.1, "ffb060", 80)
    m = light_mat("Sweat", "bfe8ff", 1.2)
    for i, (x, z) in enumerate(((-0.335, 1.60), (-0.36, 1.46), (0.345, 1.58))):
        d = mesh("sweat", *blob((0.014, 0.008, 0.024), (1, 1), 8, 12), m, parent=a.j["Head"])
        [
            sh.R.put(
                d,
                f,
                (x + (-0.05 if x < 0 else 0.05) * ((sh.t(f) * 1.6 + i * 0.33) % 1), -0.20, z - 1.08 + 0.12 * ((sh.t(f) * 1.6 + i * 0.33) % 1)),
                None,
                max(0.001, (sh.t(f) > tp) * math.sin(((sh.t(f) * 1.6 + i * 0.33) % 1) * 3.14)),
            )
            for f in sh.frames()
        ]
    sh.shot(
        lambda t, k: ((lerp(3.95, 3.65, ss(k)), y0 + lerp(0.05, 0.28, k), 1.40), (0.25, y0 + 0.27, 1.22), lerp(-2, 1, k)),
        37,
        0.005,
        dof=(0.62, y0 + 0.1, 1.35),
        fstop=2.8,
    )


@shot
def s16(sh):
    y0 = -22.0
    a, b = heroes(sh, y0, "sunset", moon_to=None, gate=False, lamps=(-30, -14), power=12, span=(-34, -10), sun_at=(60, 14), glowc="ffe0a0", gpow=1.1)
    lips(sh, b, "f16", "small")
    b.face(0, "soft", "small")
    c = dict(sh.cues)["f16"]
    e = c + LINES["f16"]["len"]
    b.face(int(0.15 * FPS), "down", None)
    b.face(int(e * FPS), "soft", "smile")
    a.face(0, "soft", "line")
    sh.play(
        b,
        lambda t, k: stand(t, Head=(6 - 9 * ss(t, c, e), -5 * ss(k), 22 - 30 * ss(t, e - 0.3, e + 0.5)), Chest=(2, 0, 0)),
        (0.60, y0 + 0.05, 0.035),
        60,
        (-0.5, 1.5, 0.25),
    )
    sh.play(a, lambda t, k: stand(t, Head=(8, 0, 0)), (-0.55, y0 + 0.95, 0.035), 90, (-0.5, 1.5, 0.25))
    stream(sh, y0 - 3.5, 26, -2.0, (1.5, 0, 1.0), 7)
    keyl(sh, (2.4, y0 + 1.5, 1.7), (0.6, y0, 1.35), 1.0, "ffc078", 54)
    keyl(sh, (2.3, y0 - 1.9, 1.9), (0.6, y0, 1.35), 1.2, "ffd8a8", 34)
    flutter(
        sh,
        "dust",
        60,
        lambda t, K: np.stack(
            [-0.5 + 2.6 * K["a"] - 0.25 * t, y0 - 1.4 + 2.6 * K["b"] + 0.35 * t, 0.7 + 1.5 * K["c"] + 0.08 * np.sin(2 * t + 9 * K["d"])], -1
        ),
        (0.005, 0.011),
        3,
        light_mat("Spark", "ffd890", 4.0),
    )
    sh.shot(
        lambda t, k: ((lerp(2.30, 2.02, ss(k)), y0 + lerp(-1.32, -1.16, ss(k)), 1.40), (0.52, y0 + 0.04, 1.36)),
        42,
        0.005,
        dof=(0.80, y0 - 0.10, 1.36),
        fstop=1.6,
    )


@shot
def s17(sh):
    L, g = nightline(sh, "deep", moon_to=None, lamps=(-22, 0), span=(-26, -4), sun_at=(200, 34), red=0.0, wind=1.6, light="ff3a1c", glowc=None)
    D = sh.n / FPS
    op = lambda t: 84 * ss(t, 0.55, D - 0.1) ** 1.15 + 1.5 * math.sin(t * 40) * ss(t, 0.2, 0.5) * (1 - ss(t, 0.7, 1.0))
    g.move(op, lambda t: 5200 * ss(t, 0.6, 1.9))
    sh.value(g.pm.node_tree.nodes["POWER"].outputs[0], lambda t: 7.5 * ss(t, 0.35, 1.3))
    L.flick(lambda t, y: (1 - ss(t, 0.25 + (-y) * 0.075, 0.33 + (-y) * 0.075)) * (0.75 + 0.25 * math.sin(t * 47 + y)))
    [sh.R.put(l.data, f, energy=42.0 * (1 - ss(sh.t(f), 0.15, 0.25))) for l in g.lm for f in sh.frames()]
    sh.value(L.glow.node_tree.nodes["POWER"].outputs[0], lambda t: 7 * (1 - ss(t, 0.5, 1.5)))
    sh.value(bpy.data.materials["GateLamp"].node_tree.nodes["POWER"].outputs[0], lambda t: 6 * (1 - ss(t, 0.15, 0.25)))
    a, b = Courier("rook"), Courier("lark")
    y = -7.6
    lean = lambda t: ss(t, 0.8, 1.8)
    sh.play(
        a,
        lambda t, k: stand(
            t,
            Chest=(-4 - 6 * lean(t), 0, 0),
            Head=(-10, 0, -8 * (1 - lean(t))),
            L_Shoulder=(70 * lean(t), -24, 0),
            R_Shoulder=(20 * lean(t), 20, 0),
            L_Elbow=(50, 0, 0),
        ),
        (0.52, y, 0.035),
        180,
        (0, 3.2, 0.3),
    )
    sh.play(
        b,
        lambda t, k: stand(t, Chest=(-4, 0, 0), Head=(-10, 0, 8), L_Shoulder=(10, -26, 0), R_Shoulder=(10, 26, 0)),
        (-0.52, y + 0.2, 0.035),
        180,
        (0, 3.2, 0.3),
    )
    flutter(
        sh,
        "suck",
        170,
        lambda t, K: (
            lambda u: np.stack(
                [
                    (K["a"] - 0.5) * lerp(7, 1.6, u),
                    lerp(-17, 0.8, u),
                    lerp(0.3 + 4.5 * K["b"], 1.4 + 2.6 * K["b"], u) + 0.2 * np.sin(5 * t + 9 * K["d"]),
                ],
                -1,
            )
        )(np.mod(K["c"] + np.maximum(0, t - 0.6) ** 1.6 * (0.30 + 0.3 * K["e"]), 1.0)),
        (0.16, 0.28),
        5,
        paper_mat(trans=0.45),
        (200, 700),
        fade=lambda t, K: np.full(170, ss(t, 0.45, 0.9)),
    )
    dr = ringdust_(sh, (0, -1.5, 0.1), 0.6, 90, "ff7a50")
    keyl(sh, (2.4, y - 2.2, 3.0), (0, y, 1.2), 1.4, "7fc4e8", 90)
    keyl(sh, (-5, -8, 7), (0, -1, 3), 3.0, "6fb4e0", 320)
    sh.shot(
        lambda t, k: (
            (lerp(0.55, 0.25, k), y - lerp(3.9, 4.6, ss(k)), lerp(0.70, 0.95, k)),
            (0, 0, lerp(2.0, 2.45, k)),
            1.3 * math.sin(t * 31) * ss(t, 0.3, 0.9) * 0.25,
        ),
        25,
        0.006,
        dof=(0, y, 1.3),
        fstop=5.0,
    )


@shot
def s18(sh):
    L, g = redgate(sh, moon_to=None, lamps=None, span=(-26, -4), glowc=None)
    g.move(lambda t: 84, lambda t: 5200)
    a, b = Courier("rook"), Courier("lark")
    lips(sh, b, "f18", "shout", shout=True)
    b.face(0, "wide", "shout")
    a.face(0, "wide", "o")
    y = -6.2
    u = lambda t: out(t, 0.45, 0.75, 3)

    def gb(t, k):
        P = stand(t, Chest=(10 + 4 * u(t), 0, -10), Head=(-6, 0, 10 + 3 * math.sin(t * 19)), L_Elbow=(40, 0, 0))
        P = mixp(P, handto(dict(P), "R", (-0.30, -0.62 - 0.12 * u(t), 1.06), rot(80, 0, 0), (-1, 0.2, -0.6)), ss(t, 0.1, 0.4))
        return P

    sh.play(b, gb, (0.10, y, 0.035), 8, (0, 4.2, 0.6))
    sh.play(
        a,
        lambda t, k: stand(t, Chest=(-4 - 9 * u(t), 0, 0), Head=(-4, 0, 0), _at=(-0.42, y - 1.02 - 0.30 * u(t), 0.035)),
        turn=196,
        wind=(0, 4.2, 0.6),
    )
    keyl(sh, (1.3, y - 1.9, 1.9), (0.1, y, 1.3), 0.8, "ff9a70", 30)
    keyl(sh, (-1.6, y - 1.2, 2.2), (0.1, y, 1.3), 0.7, "7fb8e8", 26)
    flutter(
        sh,
        "suck",
        70,
        lambda t, K: (lambda u: np.stack([(K["a"] - 0.5) * 4.5, y - 3.2 + 7.5 * u, 0.4 + 2.4 * K["b"] + 0.2 * np.sin(6 * t + 9 * K["d"])], -1))(
            np.mod(K["c"] + t * (0.9 + 0.5 * K["e"]), 1.0)
        ),
        (0.16, 0.26),
        5,
        paper_mat(trans=0.45),
        (300, 900),
    )
    sh.shot(
        lambda t, k: ((lerp(0.62, 0.50, k), y - lerp(2.55, 2.20, out(t, 0, 0.5)), 1.34), (0.02, y, 1.34), 3 * math.sin(t * 23) * 0.5),
        37,
        0.016,
        dof=(0.1, y - 0.25, 1.35),
        fstop=2.0,
        speed=3.0,
    )


@shot
def s19(sh):
    """Two run, one stops."""
    L, g = redgate(sh, moon_to=None, lamps=None, span=(-40, -4), glowc=None, wind=2.0)
    g.move(lambda t: 84, lambda t: 6200)
    D = sh.n / FPS
    ts = 0.95
    sp = 4.3
    a, b = Courier("rook"), Courier("lark")
    a.face(0, "mad", "grit")
    b.face(0, "mad", "grit")
    b.face(int(ts * FPS), "wide", "small")
    b.face(int((ts + 0.75) * FPS), "soft", "small")
    ya = lambda t: -7.0 - sp * t
    yb = lambda t: -6.4 - sp * (t if t < ts - 0.3 else ts - 0.3 + 0.32 * out(t, ts - 0.3, ts + 0.35, 2))
    sh.play(a, lambda t, k: dict(run(t, 2.35), _at=(-0.55, ya(t), 0.035)), wind=(0, 3.5, 0.3))

    def gb(t, k):
        u = ss(t, ts - 0.3, ts + 0.2)
        P = mixp(
            run(min(t, ts + 0.1) + 0.2, 2.35),
            stand(
                t,
                Chest=(0, 0, 30 * ss(t, ts + 0.1, ts + 0.5) * (1 - ss(t, ts + 1.0, ts + 1.4))),
                Head=(0, 0, 70 * ss(t, ts + 0.1, ts + 0.5) * (1 - ss(t, ts + 0.95, ts + 1.35))),
            ),
            u,
        )
        P["_at"] = (0.42, yb(t), 0.035)
        return P

    sh.play(b, gb, wind=(0, 3.5, 0.3))
    keyl(sh, (0.9, -15.5, 2.0), (0.2, -10, 1.2), 1.3, "ff9a78", 90)
    keyl(sh, (-2.4, -12.0, 2.6), (0.2, -10, 1.2), 1.0, "86bcec", 60)
    flutter(
        sh,
        "suck",
        110,
        lambda t, K: (lambda u: np.stack([(K["a"] - 0.5) * 5.5, -17 + 16 * u, 0.3 + 3.2 * K["b"] + 0.2 * np.sin(6 * t + 9 * K["d"])], -1))(
            np.mod(K["c"] + t * (0.5 + 0.4 * K["e"]), 1.0)
        ),
        (0.16, 0.26),
        5,
        paper_mat(trans=0.45),
        (300, 900),
    )
    cy = lambda t: -7.0 - sp * min(t, ts + 0.15) - 3.3 - 0.55 * ss(t, ts, D) * -1.0
    sh.shot(
        lambda t, k: (
            (lerp(-0.05, 0.20, ss(t, ts - 0.2, ts + 0.6)), cy(t), lerp(0.85, 1.12, ss(t, ts, D))),
            (lerp(-0.10, 0.38, ss(t, ts - 0.3, ts + 0.4)), cy(t) + 4, lerp(1.10, 1.22, ss(t, ts, D))),
            2 * math.sin(t * 17) * (1 - ss(t, ts - 0.2, ts + 0.3)),
        ),
        30,
        0.010,
        dof=lambda t: (0.2, lerp(ya(min(t, ts)), yb(t), ss(t, ts - 0.25, ts + 0.25)) - 0.2, 1.3),
        fstop=2.2,
        speed=2.0,
    )


@shot
def s20(sh):
    L, g = redgate(sh, moon_to=None, lamps=None, span=(-26, -4), glowc=None)
    g.move(lambda t: 84, lambda t: 5200)
    b = Courier("lark")
    lips(sh, b, "f20", "smile")
    b.face(0, "soft", "small")
    y = -9.0
    sh.play(b, lambda t, k: stand(t, Head=(2, 5 * ss(k), -6), Chest=(1, 0, 0)), (0.1, y, 0.035), 4, (0, 2.6, 0.4))
    keyl(sh, (-1.2, y - 2.2, 1.9), (0.1, y, 1.2), 1.0, "ffb8a0", 44)
    keyl(sh, (1.8, y - 1.0, 2.1), (0.1, y, 1.3), 0.7, "86bcec", 36)
    embers(sh, y)
    sh.shot(lambda t, k: ((lerp(-0.18, -0.10, k), y - lerp(3.0, 2.7, ss(k)), 1.02), (0.06, y, 1.16)), 36, 0.008, dof=(0.1, y - 0.2, 1.3), fstop=2.2)


@shot
def s21(sh):
    """Don't wait for me."""
    L, g = redgate(sh, moon_to=None, lamps=None, span=(-26, -4), glowc=None)
    D = sh.n / FPS
    g.move(lambda t: 84 - 16 * ss(t, D - 0.5, D), lambda t: 5200)
    b = Courier("lark")
    lips(sh, b, "f20", "smile")
    b.face(0, "tear", "small")
    b.face(int((D - 0.62) * FPS), "joy", "smile")
    y = -9.0
    bk = lambda t: 1.5 * inn(t, D - 0.55, D + 0.1, 2)

    def gb(t, k):
        P = stand(t, Head=(-2, -4, 5), Chest=(0, 0, 0))
        w = ss(t, D - 0.55, D - 0.35)
        return mixp(
            dict(P, _at=(0.06, y + bk(t), 0.035 + 0.10 * math.sin(3.14 * clamp((t - D + 0.55) / 0.6)))),
            dict(walk(-t * 1.3, 1.5), _at=(0.06, y + bk(t), 0.035)),
            w * 0.6,
        )

    sh.play(b, gb, turn=2, wind=(0, 2.8, 0.4))
    keyl(sh, (-1.0, y - 1.9, 1.8), (0.06, y, 1.35), 0.8, "ffb8a0", 32)
    keyl(sh, (1.6, y - 0.8, 2.0), (0.06, y, 1.35), 0.6, "86bcec", 30)
    embers(sh, y)
    sh.shot(
        lambda t, k: ((-0.06, y - lerp(2.02, 1.84, k), 1.33), (0.05, y + 0.1, 1.33)),
        42,
        0.008,
        dof=lambda t: (0.06, y - 0.26 + bk(t), 1.33),
        fstop=1.8,
    )


@shot
def s22(sh):
    """Slam. Then nothing."""
    L, g = (
        nightline(sh, "deep", moon_to=None, lamps=None, span=(-14, -4), sun_at=(168, 50), red=7.0, light="ff3a1c", lit=0.0, lamps_=0)
        if False
        else nightline(sh, "deep", moon_to=None, lamps=None, span=(-14, -4), sun_at=(168, 52), red=7.0, light="ff3a1c", lit=0.02, glowc=None)
    )
    D = sh.n / FPS
    tc = 0.24
    g.move(lambda t: 66 * (1 - inn(t, 0, tc, 2)) + (2.2 * abs(jolt(t - tc, 9, 6)) if t > tc else 0), lambda t: 5200 * (1 - inn(t, 0, tc, 2)))
    sh.value(g.pm.node_tree.nodes["POWER"].outputs[0], lambda t: 7 * (t < tc))
    [setattr(l.data, "energy", 0.0) for l in g.lm]
    sh.value(L.glow.node_tree.nodes["POWER"].outputs[0], lambda t: 0.03)
    a = Courier("rook")
    a.face(0, "wide", "o")
    y = -4.6

    def ga(t, k):
        u = ss(t, 0.75, 1.35)
        P = mixp(
            stand(t, L_Shoulder=(64, -8, 0), L_Elbow=(20, 0, 0), Chest=(8, 0, 0), _at=(0, y, 0.035)),
            dict(
                drop=(0, 0, -0.29),
                Hips=(4, 0, 0),
                Chest=(22, 0, 0),
                Head=(30, 0, 0),
                L_Hip=(14, -5, 0),
                R_Hip=(14, 5, 0),
                L_Knee=(-98, 0, 0),
                R_Knee=(-98, 0, 0),
                L_Ankle=(-60, 0, 0),
                R_Ankle=(-60, 0, 0),
                L_Shoulder=(-6, -6, 0),
                R_Shoulder=(-6, 6, 0),
                _at=(0, y, 0.035),
            ),
            u,
        )
        return P

    sh.play(a, ga, turn=180, wind=(0, -1.2, 0))
    ringdust_(sh, (0, -0.6, 0.1), tc, 80, "9ab4c4", 9.0, 1.1, (0.5, 1.3), dens=0.15, half=True, up=0.5)
    rain_letters(sh, 130, tc, (0, -1.0, 1.6), 9, 4.2, 4.6, grav=3.4)
    keyl(sh, (0, -11, 6.5), (0, -1, 1.5), 2.5, "9ad4f0", 430)
    spot(sh, (1.5, -7.5, 5.5), (0, -4.6, 0.5), "bfe8ff", 420, 22)
    sh.shot(lambda t, k: ((0, -lerp(10.6, 12.2, ss(t, 0, D)), lerp(1.25, 1.55, k)), (0, 0, 2.62), 2.4 * jolt(t - tc, 6, 11) * (t > tc)), 25, 0.003)


@shot
def s23(sh):
    """He put his desk in front of the door. The sky runs, the letters grow."""
    nightline(sh, "night", moon_to=(-0.55, 1, 0.52), deg=13, lamps=(-14, 0), span=(-16, -4), sun_at=(150, 46), lit=3.0)
    D = sh.n / FPS
    at = (0, -3.3, 0.03)
    desk(sh, at)
    a = Courier("rook", cap=True)
    a.face(0, "down", "line")
    blink(a, sh, 1.0, 1.9, eyes="down")
    sh.value(wnode("TIME"), lambda t: t * 26)

    def ga(t, k):
        P = dict(
            drop=(0, 0, -0.03),
            Hips=(4, 0, 0),
            Chest=(15 + math.sin(t * 2), 0, 0),
            Head=(16, 3, 5 * math.sin(t * 1.3)),
            L_Hip=(84, -4, 0),
            R_Hip=(84, 4, 0),
            L_Knee=(-82, 0, 0),
            R_Knee=(-82, 0, 0),
        )
        handto(P, "L", (0.26, -0.43, 0.775), rot(80, 0, 30), (1, 0.4, -0.4))
        return handto(P, "R", writing(t), rot(62, 0, -24), (-1, 0.4, -0.4))

    sh.play(a, ga, (0, -2.68, 0.03), 0, (0.5, 0, 0.1))
    q = mesh(
        "quill",
        *join(
            [
                tube([(0, 0, 0), (0.02, 0.03, 0.12), (0.07, 0.09, 0.30)], [0.003, 0.005, 0.002], 6),
                (np.array([(0.022, 0.03, 0.12), (0.05, 0.03, 0.20), (0.11, 0.09, 0.33), (0.05, 0.10, 0.24), (0.012, 0.05, 0.17)]), [(0, 1, 2, 3, 4)]),
            ]
        ),
        paint("Quill", "f4f0e8", 0.6, sheen=0.3),
    )
    follow(sh, q, lambda t: (V((0, -2.68, 0.03)) + writing(t) + V((0.0, -0.03, -0.02)), QZ(0)))
    pg = letter("sheetA", "page0.png", 0.22, 0.29, wax=False, bend=0.002)
    pg.location = (0, -3.16, 0.748)
    pg.rotation_mode = "QUATERNION"
    pg.rotation_quaternion = QX(-90)
    for i, (x, y, z, n) in enumerate(
        (
            (-0.50, -3.38, 0.74, 9),
            (-0.50, -3.38, 1.03, 10),
            (-0.20, -3.50, 0.74, 6),
            (-1.0, -3.0, 0.03, 20),
            (-1.35, -3.3, 0.03, 15),
            (1.05, -3.1, 0.03, 24),
            (1.42, -2.9, 0.03, 17),
            (-1.02, -3.02, 0.68, 14),
            (1.06, -3.08, 0.80, 13),
            (1.45, -3.45, 0.03, 11),
            (-1.55, -2.7, 0.03, 26),
            (1.75, -3.2, 0.03, 21),
        )
    ):
        p = pile(f"pile{i}", n, 10 + i)
        t0 = -1.0 if i < 3 else 0.12 + (i - 3) * 0.24
        follow(
            sh, p, lambda t, x=x, y=y, z=z, t0=t0: (V((x, y, z + 0.10 * abs(jolt(t - t0, 7, 3)) * (t > t0))), QZ(x * 50), 1.0 if t > t0 else 0.0001)
        )
    mo = keyl(sh, (-2.4, -5.4, 2.8), (0, -3, 0.9), 1.4, "8fd4f0", 70)
    sw = spot(sh, (-7, -6, 7), (0, -2.4, 0.6), "a8dcff", 2600, 40)
    [
        (
            setattr(sw, "location", V((-7 + 14 * ((sh.t(f_) / D * 2.6) % 1), -6.5, 7))),
            setattr(sw, "rotation_mode", "QUATERNION"),
            setattr(sw, "rotation_quaternion", (V((0, -2.4, 0.6)) - sw.location).to_track_quat("-Z", "Y")),
            sw.keyframe_insert("location", frame=f_),
            sw.keyframe_insert("rotation_quaternion", frame=f_),
            sh.R.put(sw.data, f_, energy=3600 * math.sin(math.pi * ((sh.t(f_) / D * 2.6) % 1)) ** 0.7),
        )
        for f_ in sh.frames()
    ]
    sh.shot(
        lambda t, k: ((lerp(1.10, 0.55, ss(k)), lerp(-6.5, -5.95, k), lerp(1.50, 1.36, k)), (0.02, -3.0, lerp(1.10, 1.16, k))),
        33,
        0.004,
        dof=(0, -2.95, 1.2),
        fstop=2.8,
    )


@shot
def s24(sh):
    """The same move in five nights."""
    i = sh.part
    mood, sn, kw, kc, kp = POST[i]
    _, g = (
        nightline(sh, mood, moon_to=None, lamps=(-10, 0), span=(-14, -4), sun_at=sn, glowc=None, power=26 if i < 3 else 6, lamps_=None)
        if False
        else nightline(sh, mood, moon_to=None, lamps=(-10, 0), span=(-14, -4), sun_at=sn, glowc=None, **kw)
    )
    S_ = g.slot()
    dt = (sh.p1 - sh.p0 + 1) / FPS
    lt = lambda t: t - (sh.p0 - 1) / FPS
    u = lambda t: ss(lt(t), -0.05, dt * 0.72)
    base = V((1.86, -1.18, 0.22))
    a = Courier("rook", wear=0.2 * i)
    a.face(0, ("calm", "squeeze", "shut", "down", "soft")[i], ("line", "wobble", "wobble", "sad", "small")[i])
    w = lambda t: S_ + V((0.0, lerp(-0.52, -0.17, u(t)), -0.02))
    tu = 240
    base = V((S_.x + 0.50, -0.98, 0.22))

    def ga(t, k):
        P = stand(t, Chest=(10, 0, 0), Head=(3, 0, -12))
        q = w(t) + V((0.05, -0.10, -0.045)) - base
        r = QZ(-tu) @ q
        return handto(P, "R", tuple(r), rot(80, 0, 10), (-0.5, 0.5, -1))

    sh.play(a, ga, tuple(base), tu, (0.9, 0.2, 0.1))
    le = letter("post", f"front{i % 4}.png", 0.27, 0.19)
    follow(sh, le, lambda t: (w(t) + V((0, 0.03, 0)), QX(90) @ QY(3)))
    g.move(lambda t: 0, flap=lambda t: 70 * ss(t, -1, -0.9))
    keyl(sh, (-0.7, -3.2, 2.4), S_ + V((0.3, -0.6, 0.1)), 0.9, kc, kp * 1.5)
    keyl(sh, (3.0, -2.4, 2.6), (S_.x + 0.4, -1.3, 1.4), 0.7, ("7fc8ff", "a8dcf0", "e8f2ff", "ffa8c0", "ff8838")[i], 120)
    if mood == "rain":
        rainfall(sh, 700, ((-2, 4), (-4, -0.2), (0, 4)))
    if mood == "snow":
        flakes(sh, 700, ((-2, 4), (-4, -0.2), (0, 4)))
    sh.shot(lambda t, k: (S_ + V((-1.95, -1.30, 0.36)), S_ + V((0.16, -0.66, 0.13))), 33, 0.004, dof=S_ + V((0.1, -0.5, 0)), fstop=3.0)


@shot
def s25(sh):
    """Snow. No answer."""
    L, g = (
        nightline(sh, "snow", moon_to=None, lamps=(-10, 0), span=(-14, -4), sun_at=(160, 50), glowc=None, snow=1.0, snow_y=(-16, -4), stars=0.0)
        if False
        else nightline(sh, "snow", moon_to=None, lamps=(-10, 0), span=(-14, -4), sun_at=(160, 50), glowc=None, snow=1.0, snow_y=(-16, -4))
    )
    w = bpy.context.scene.world.node_tree.nodes
    w["SKY"].outputs[0].default_value = 0.42
    w["FILL"].outputs[0].default_value = 0.34
    haze("5c7390", 14, 120, 0.85)
    a = Courier("rook", wear=0.8)
    a.face(0, "shut", "sad")
    r = np.linspace(0, 5.7, 50)
    th = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    A, B = np.meshgrid(r, th, indexing="ij")
    X, Y = A * np.cos(B), A * np.sin(B) * 0.9 + 0.6
    Z = 0.215 + 0.05 * fbm(X, Y, 1.1, 4, 3) - 0.16 * np.clip((A - 3.1) / 1.2, 0, 1) + 0.10 * np.exp(-((Y + 0.6) ** 2) * 2)
    q = np.stack([X, Y, Z], -1).reshape(-1, 3)
    q[:, 1] = np.minimum(q[:, 1], -0.45 + 0.0 * q[:, 0]) if False else q[:, 1]
    mesh("plsnow", q, grid(50, 120, True), paint("Snow", "eef4ff", 0.8, bump=0.4, bscale=14, grime=0.05, sheen=0.3))
    sh.play(
        a,
        lambda t, k: (
            lambda P: handto(
                handto(P, "L", (0.13, -0.50, 0.50), rot(60, 0, 62), (1, 0.2, -0.2)), "R", (-0.13, -0.50, 0.44), rot(60, 0, -62), (-1, 0.2, -0.2)
            )
        )(sitg(t * 0.6, Head=(34, 4, 6), Chest=(16, 0, 0), L_Hip=(112, -4, 0), R_Hip=(112, 4, 0), L_Knee=(-104, 0, 0), R_Knee=(-104, 0, 0))),
        (0, -1.02, 0.20),
        0,
        (0.5, 0, 0),
    )
    sn = bpy.data.materials["Snow"]
    m = mesh("capsnow", *blob((0.33, 0.31, 0.06), (0.6, 1), 10, 30, lat=(0, 90), c=(0, 0.01, 0.205)), sn, parent=a.j["Cap"])
    m.location = (0, 0, 0)
    [
        mesh("shs", *blob((0.13, 0.13, 0.05), (0.8, 0.8), 8, 16, lat=(0, 90), c=(x * 0.02, 0, 0.085)), sn, parent=a.j[d + "_Shoulder"])
        for d, x in (("L", 1), ("R", -1))
    ]
    for i, (x, y, n) in enumerate(((-0.95, -1.0, 16), (-1.28, -1.25, 11), (1.0, -1.1, 19), (1.36, -0.95, 12), (0.78, -1.62, 6))):
        p = pile(f"pile{i}", n, 30 + i)
        p.location = (x, y, 0.20)
        c = mesh("ps", *blob((0.19, 0.14, 0.05), (0.6, 0.6), 8, 20, lat=(0, 90)), sn)
        c.location = (x, y, 0.20 + n * 0.032)
    flakes(sh, 1500, ((-4, 4), (-7, 0), (0, 6)), (0.012, 0.034), (0.45, -0.15, -0.9))
    L2 = lamp("warm", (1.5, -1.5, 1.5), "ffa850", 46, 0.1)
    keyl(sh, (-2.5, -5, 3.4), (0, -1, 0.8), 1.5, "c8e0ff", 110)
    sh.shot(
        lambda t, k: ((lerp(0.55, 0.36, k), lerp(-6.4, -5.2, ss(k)), lerp(1.05, 0.98, k)), (0, -1, lerp(1.42, 1.12, ss(k)))),
        32,
        0.003,
        dof=(0, -1.2, 0.9),
        fstop=3.5,
    )


@shot
def s26(sh):
    """Until tonight."""
    L, g = nightline(sh, moon_to=(0.55, -1, 0.46), deg=14, lamps=(-22, 0), span=(-26, -4), sun_at=(150, 40), glowc="8fe0f0", gpow=0.5)
    D = sh.n / FPS
    a = Courier("rook")
    a.face(0, "down", "small")
    a.face(int(1.05 * FPS), "wide", "small")
    y = -2.7
    le = flap_letter()
    le.scale = (1.15,) * 3
    B_ = V((0.5, y, 0.03))
    z = lambda t: 1.06 + 0.008 * math.sin(t * 17)

    def ga(t, k):
        P = stand(t, Chest=(5, 0, 0), Head=(15 - 5 * ss(t, 1.0, 1.3), 0, 0))
        handto(P, "L", (0.17, -0.43, z(t)), rot(70, 0, 62), (1, 0.3, -0.8))
        return handto(P, "R", (-0.17, -0.43, z(t)), rot(70, 0, -62), (-1, 0.3, -0.8))

    sh.play(a, ga, tuple(B_), 180, (0.8, 0.3, 0.1))
    follow(sh, le, lambda t: (B_ + V((0, 0.475, z(t) + 0.03)), QX(28) @ QY(0)))
    L2 = lamp("gl", B_ + V((0, 0.46, 1.20)), "ffb454", 0, 0.1)
    [sh.R.put(L2.data, f, energy=2.5 + 9 * ss(sh.t(f), 0.9, 1.25)) for f in sh.frames()]
    keyl(sh, (-0.7, -1.2, 2.2), (0.5, y, 1.3), 0.7, "ffc890", 22)
    keyl(sh, (2.3, y - 0.8, 2.3), (0.5, y, 1.3), 0.6, "8fdcff", 70)
    sh.shot(lambda t, k: ((lerp(0.20, 0.34, k), y + lerp(2.15, 1.72, ss(k)), 1.20), (0.50, y, 1.27)), 33, 0.005, dof=(0.5, y + 0.30, 1.28), fstop=2.0)


@shot
def s27(sh):
    """DO NOT COME."""
    L, g = nightline(sh, moon_to=None, lamps=(-22, 0), span=(-26, -4), sun_at=(200, 50), glowc=None, red=3.0)
    D = sh.n / FPS
    a = Courier("rook")
    B_ = V((0, -2.9, 0.03))
    n = letter("note", "note.png", 0.33, 0.44, wax=False, bend=0.012)
    pov(sh, a, B_, 180, n, 44)
    g.move(lambda t: 11 * ss(t, 0.75, D) + 0.6 * math.sin(t * 41) * ss(t, 0.7, 0.9), lambda t: 2600 * ss(t, 0.75, D))
    rl = keyl(sh, (0.1, -1.0, 1.9), (0, -2.45, 1.0), 0.6, "ff2a14", 0)
    [sh.R.put(rl.data, f_, energy=150 * ss(sh.t(f_), 0.75, 1.5) * (1 + 0.25 * math.sin(sh.t(f_) * 27))) for f_ in sh.frames()]
    keyl(sh, (-0.9, -3.4, 2.5), (0, -2.4, 1.0), 0.5, "ffe0b8", 24)
    keyl(sh, (0.9, -1.4, 2.0), (0, -2.4, 1.0), 0.5, "8fdcff", 20)
    sh.shot(
        lambda t, k: (B_ + V((0.0, lerp(0.02, 0.12, ss(k)), lerp(1.62, 1.54, ss(k)))), B_ + V((0, 0.50, 1.045)), lerp(-3, 2, k)),
        33,
        0.010,
        dof=B_ + V((0, 0.48, 1.05)),
        fstop=3.5,
    )


@shot
def s28a(sh):
    L, g = nightline(sh, moon_to=(0.55, -1, 0.46), deg=14, lamps=(-22, 0), span=(-26, -4), sun_at=(150, 40), glowc="8fe0f0", gpow=0.5)
    g.move(lambda t: 0)
    a = Courier("rook")
    y = -3.0
    D = sh.n / FPS
    lips(sh, a, "f26", "smirk")
    a.face(0, "down", "smirk")
    a.face(int(0.34 * FPS), "fierce", "smirk")
    rl = keyl(sh, (0.9, -0.7, 1.2), (0.3, y, 1.35), 0.9, "ff3418", 0)
    [sh.R.put(rl.data, f_, energy=210 * ss(sh.t(f_), 0.25, 0.85) * (1 + 0.15 * math.sin(sh.t(f_) * 31))) for f_ in sh.frames()]

    def ga(t, k):
        u = ss(t, 0.14, 0.52)
        return stand(t, Head=(28 - 30 * u, 5 * u, -8 * u), Chest=(8 - 6 * u, 0, 0), L_Shoulder=(0, -10, 0), R_Shoulder=(0, 10, 0))

    sh.play(a, ga, (0.3, y, 0.03), 180, (0.3, -3.6, 0.6))
    keyl(sh, (-0.9, y + 1.5, 2.2), (0.3, y, 1.3), 0.7, "9ad4f0", 26)
    flutter(
        sh,
        "sp",
        90,
        lambda t, K: np.stack(
            [
                0.3 + (K["a"] - 0.5) * 2.6,
                y + 1.3 - 5 * np.mod(K["c"] + t * (0.5 + 0.4 * K["e"]), 1.0),
                0.5 + 1.7 * K["b"] + 0.1 * np.sin(9 * t + 9 * K["d"]),
            ],
            -1,
        ),
        (0.005, 0.012),
        3,
        light_mat("Ember", "ff6a30", 9.0),
        fade=lambda t, K: np.full(90, ss(t, 0.2, 0.5)),
    )
    sh.shot(
        lambda t, k: ((lerp(0.62, 0.46, ss(k)), y + lerp(2.05, 1.62, ss(k)), lerp(1.02, 1.12, k)), (0.28, y, lerp(1.34, 1.38, k)), lerp(4, -2, k)),
        35,
        0.007,
        dof=(0.3, y + 0.28, 1.36),
        fstop=2.0,
    )


@shot
def s28b(sh):
    """He runs, he jumps, time stops."""
    L, g = nightline(sh, moon_to=None, lamps=(-22, 0), span=(-26, -4), sun_at=(200, 36), glowc=None, red=7.0, light="ff3a1c", wind=2.0)
    g.move(lambda t: 86, lambda t: 6500)
    D = sh.n / FPS
    tj = 0.98
    tz = 1.42
    sp = 5.2
    a = Courier("rook")
    tt = lambda t: t if t < tz else tz + (t - tz) * 0.04
    y = lambda t: -7.1 + sp * tt(t)

    def ga(t, k):
        s = tt(t)
        R_ = run(t, 2.5)
        if t < tj:
            P = R_
        else:
            u = s - tj
            P = mixp(
                run(tj, 2.5),
                dict(
                    Hips=(10, 0, 0),
                    Chest=(8, 0, -12),
                    Head=(-16, 0, 6),
                    L_Hip=(74, -30, 0),
                    L_Knee=(-84, 0, 0),
                    R_Hip=(-38, 20, 0),
                    R_Knee=(-26, 0, 0),
                    L_Shoulder=(-40, -62, 0),
                    R_Shoulder=(104, 44, 0),
                    L_Elbow=(22, 0, 0),
                    R_Elbow=(16, 0, 0),
                ),
                ss(u, 0, 0.18),
            )
        z = 0.03 if t < tj else 0.03 + 3.7 * (s - tj) - 4.2 * (s - tj) ** 2
        P["_at"] = (0.0, y(t), z)
        return P

    sh.play(a, ga, turn=180, wind=(0, 3.0, 0.5))
    flutter(
        sh,
        "suck",
        150,
        lambda t, K: (lambda u: np.stack([(K["a"] - 0.5) * lerp(7, 2.4, u), lerp(-11, 0.8, u), lerp(0.3 + 4.5 * K["b"], 1.4 + 2.6 * K["b"], u)], -1))(
            np.mod(K["c"] + tt(t) * (0.55 + 0.4 * K["e"]), 1.0)
        ),
        (0.16, 0.28),
        5,
        paper_mat(trans=0.45),
        (200, 700),
    )
    keyl(sh, (-2.5, -6.5, 2.6), (0, -3, 1.3), 1.2, "86d0f0", 130)
    sh.shot(
        lambda t, k: (
            (lerp(-1.0, 1.25, ss(t, 0.1, tz)) + 0.55 * ss(t, tz, D), y(t) - lerp(2.5, 2.75, ss(t, 0, tj)), lerp(0.85, 0.36, ss(t, 0.2, tj))),
            (0, y(t) + lerp(1.4, 1.2, k), lerp(1.15, 1.95, ss(t, tj - 0.25, tz))),
            2.5 * math.sin(t * 21) * (t < tz) - 5 * ss(t, tz, D),
        ),
        24,
        0.010,
        dof=lambda t: (0, y(t), 1.4),
        fstop=5.6,
        speed=2.0,
    )


@shot
def s29(sh):
    """Landing."""
    s, B = grey(sh, (200, 46))
    g = Gate(sh, (0, 6.5, -0.2), sign=False, floor=False, red=5.0, light="ff3a1c", lit=0.05, lamps=0.0)
    g.move(lambda t: 86 - 86 * ss(t, 0.7, 1.2), lambda t: 2600 * (1 - ss(t, 0.7, 1.15)))
    tl = 0.30
    a = Courier("rook")
    a.face(0, "mad", "grit")
    a.face(int(0.95 * FPS), "fierce", "line")
    D = sh.n / FPS
    LAND = dict(
        drop=(0, 0, -0.27),
        Hips=(20, 0, 0),
        Chest=(16, 0, 10),
        Head=(4, 0, 0),
        L_Hip=(96, -14, 0),
        L_Knee=(-104, 0, 0),
        L_Ankle=(-8, 0, 0),
        R_Hip=(6, 26, 0),
        R_Knee=(-88, 0, 0),
        R_Ankle=(-20, 0, 0),
        L_Shoulder=(-70, -40, 0),
        L_Elbow=(20, 0, 0),
        R_Shoulder=(58, 8, 0),
        R_Elbow=(10, 0, 0),
    )

    def ga(t, k):
        u = ss(t, tl - 0.07, tl + 0.06)
        P = mixp(
            dict(
                Hips=(4, 0, 0),
                Chest=(6, 0, 0),
                L_Hip=(60, 0, 0),
                L_Knee=(-70, 0, 0),
                R_Hip=(-16, 0, 0),
                R_Knee=(-40, 0, 0),
                L_Shoulder=(100, -60, 0),
                R_Shoulder=(100, 60, 0),
                Head=(10, 0, 0),
            ),
            LAND,
            u,
        )
        P = mixp(P, dict(LAND, Head=(-16, 0, 0), Chest=(8, 0, 8)), ss(t, 0.8, 1.15))
        z = max(0, 3.2 * (tl - t) / tl) if t < tl else -0.02 * math.sin(3.14 * clamp((t - tl) / 0.2))
        P["_at"] = (0, 0, z + 0.03)
        return P

    sh.play(a, ga, turn=0, wind=(0.6, 0.6, 0.8))
    rain_letters(sh, 190, tl, (0, 0, 0.15), 5, 6.5, 4.4, grav=3.6, mat=paper_mat("GreyLetters"))
    (
        ringdust_(sh, (0, 0, 0.1), tl, 110, "d0d0d2", 7.5, 1.3, (0.5, 1.3), dens=0.26)
        if os.environ.get("DUST") == "old"
        else ringdust_(sh, (0, 0, 0.05), tl, 80, "d0d0d2", 8.5, 0.9, (0.3, 0.8), dens=0.13, up=0.5)
    )
    keyl(sh, (-1.8, -2.4, 2.2), (0, 0, 0.9), 1.2, "f0f4ff", 110)
    sh.shot(
        lambda t, k: (
            (lerp(0.75, 0.55, k), lerp(-3.1, -2.75, out(t, tl, D)), lerp(0.42, 0.50, k)),
            (0, 0, lerp(1.5, 0.92, ss(t, 0, tl))),
            2.5 * jolt(t - tl, 6, 11) * (t > tl) - 4,
        ),
        27,
        0.006,
        dof=(0, 0, 0.9),
        fstop=3.5,
    )


@shot
def s30(sh):
    """It stands up."""
    s, B = grey(sh, (150, 52))
    c = dict(sh.cues)["f27"]
    env = LINES["f27"]["env"]
    D = sh.n / FPS
    mouth = lambda t: float(np.interp((t - c) * FPS, np.arange(len(env)), env)) if 0 <= (t - c) * FPS < len(env) else 0.0

    def kp(t):
        u = ss(t, -0.5, 1.9)
        sh_ = 0.05 * math.sin(t * 38) * (1 - ss(t, 1.4, 2.0))
        w = 0.7 * math.sin(t * 1.3)
        return dict(
            rise=lerp(-8.5, 0, u) + sh_,
            lean=lerp(40, 19, ss(t, 0.2, 2.1)),
            side=2.5 * w,
            turn=4 * w,
            nod=lerp(28, 15, ss(t, 0.6, 2.0)),
            look=-3 * w,
            open=min(1.0, 1.15 * mouth(t)),
            eye=14 * ss(t, 0.35, 0.9) + 1.5 * math.sin(t * 30) * ss(t, 0.9, 1.0),
            L=((4.9, -1.5 - 0.6 * u, 6.6), (lerp(3.0, 4.6, u), lerp(-3.0, -6.2, u), lerp(8.6, 1.7, ss(t, 0.4, 2.0))), (-30 - 20 * (1 - u), 0, 0)),
            R=((-4.9, -1.5, 6.6 + 0.3 * w), (-4.9 - 0.3 * u, lerp(-3.0, -5.2, u), lerp(9.0, 5.8 + 0.4 * w, ss(t, 0.5, 2.2))), (-55, 0, 0)),
            curl=dict(L=14, R=34 + 10 * math.sin(t * 2.3)),
        )

    giant(sh, kp)
    a = Courier("rook")
    sh.play(
        a,
        lambda t, k: stand(
            t, Chest=(-3 - 3 * ss(t, 0.3, 1.5), 0, 0), Head=(-10 - 16 * ss(t, 0.2, 1.6), 0, 0), L_Shoulder=(-4, -18, 0), R_Shoulder=(-4, 18, 0)
        ),
        (0.15, 0, 0.03),
        180,
        (1.9, -1.9, 0.4),
    )
    rain_letters(sh, 260, -0.3, (0, 11.5, 0.5), 5, 9.0, 6.5, grav=3.2, mat=paper_mat("GreyLetters"), size=(0.3, 0.55))
    ringdust_(sh, (0, 11, 0.2), 0.1, 60, "d4d4d8", 6.0, 2.4, (1.5, 3.2), dens=0.20, r0=3.0)
    keyl(sh, (2.4, -2.0, 2.6), (0, 0, 1.1), 1.2, "dce8ff", 80)
    sh.shot(
        lambda t, k: (
            (lerp(0.95, 0.72, k), lerp(-3.9, -4.7, ss(k)), lerp(0.55, 0.48, k)),
            (-0.05, 6, lerp(2.6, 5.15, ss(t, 0.1, 1.9))),
            0.6 * math.sin(t * 33) * (1 - ss(t, 1.3, 1.9)),
        ),
        25,
        0.008,
        dof=lambda t: (0, lerp(0, 9, ss(t, 0.3, 1.1)), 2),
        fstop=4.0,
        speed=2.0,
    )


@shot
def s31(sh):
    """The hand comes down."""
    s, B = grey(sh, (165, 48))
    th = 0.62
    D = sh.n / FPS
    hx = lambda t: V((-0.5, 1.7, 0))

    def kp(t):
        u = inn(t, 0.08, th, 2.4)
        pr = ss(t, -0.3, 0.12)
        z = lerp(lerp(7.5, 9.6, pr), 2.35, u) + 0.25 * jolt(t - th, 7, 5) * (t > th)
        return dict(
            lean=lerp(20, 33, u),
            nod=lerp(16, 26, u),
            turn=lerp(5, -6, u),
            eye=18,
            open=0.5,
            L=REST["L"],
            R=(
                lerp_(np.array((-5.2, -3.0, 9.2)), np.array((-4.0, -6.4, 7.4)), u),
                (lerp(-3.4, -0.55, u), lerp(-5.5, -12.0, u), z),
                (lerp(-40, 14, u), 0, 0),
            ),
            curl=dict(L=20, R=lerp(-4, -30, u)),
        )

    giant(sh, kp, n=2600)
    a = Courier("rook")
    a.face(0, "wide", "grit")
    tr = 0.30
    sl = lambda t: out(t, tr, tr + 0.62, 2)

    def ga(t, k):
        u = ss(t, tr - 0.08, tr + 0.08)
        P = mixp(
            stand(
                t, Hips=(8, 0, 0), L_Hip=(30, -12, 0), R_Hip=(10, 14, 0), L_Knee=(-44, 0, 0), R_Knee=(-40, 0, 0), drop=(0, 0, -0.07), Head=(-26, 0, 0)
            ),
            dict(
                Hips=(30, 0, 0),
                Chest=(18, 0, 0),
                Head=(-22, 0, 30),
                L_Hip=(70, -10, 0),
                L_Knee=(-80, 0, 0),
                R_Hip=(-26, 24, 0),
                R_Knee=(-20, 0, 0),
                L_Shoulder=(-60, -30, 0),
                R_Shoulder=(40, 60, 0),
                drop=(0, 0, -0.16),
            ),
            u,
        )
        P["_at"] = (-0.35 + 1.75 * sl(t), 1.0 - 1.0 * sl(t), 0.03 + 0.30 * math.sin(3.14 * clamp((t - tr) / 0.42)))
        P["_turn"] = lerp(180, 236, ss(t, tr - 0.05, tr + 0.3))
        return P

    sh.play(a, ga, wind=(0.8, -1.2, 0.2))
    ringdust_(sh, (-0.55, 1.5, 0.05), th, 90, "d8d8dc", 11.0, 0.9, (0.4, 1.1), dens=0.12, up=0.5, r0=1.0)
    rain_letters(sh, 240, th, (-0.55, 1.5, 0.2), 5, 7.5, 5.2, grav=3.8, mat=paper_mat("GreyLetters"), size=(0.2, 0.36))
    keyl(sh, (2.6, -2.4, 2.4), (0.6, 0.4, 1.0), 1.2, "dce8ff", 90)
    sh.shot(
        lambda t, k: (
            (lerp(1.9, 2.25, ss(t, tr, D)), lerp(-4.3, -4.9, ss(t, th, D)), lerp(0.62, 0.75, k)),
            (lerp(-0.15, 0.55, ss(t, tr, th + 0.3)), 1.0, lerp(2.5, 1.45, ss(t, 0.1, th))),
            3.2 * jolt(t - th, 5, 12) * (t > th) + 2,
        ),
        26,
        0.009,
        dof=lambda t: (lerp(-0.3, 1.3, sl(t)), 0.5, 1.0),
        fstop=4.5,
        speed=2.0,
    )


@shot
def s32(sh):
    """Then read mine."""
    s, B = grey(sh, (200, 40))
    c = dict(sh.cues)["f28"]
    a = Courier("rook")
    lips(sh, a, "f28", "smirk")
    a.face(0, "shut", "line")
    a.face(int((c - 0.18) * FPS), "fierce", "line")
    D = sh.n / FPS
    sh.play(
        a,
        lambda t, k: handto(
            stand(t, Chest=(10 - 9 * ss(t, 0.1, 0.5), 0, 0), Head=(18 - 20 * ss(t, 0.15, 0.5), 0, 4)),
            "R",
            (-0.42, -0.22, lerp(0.86, 0.98, ss(t, 0.1, 0.45))),
            rot(40, 0, 20),
            (-1, 0.3, -0.3),
        ),
        (0, 0, 0.03),
        6,
        (0.2, 0.5, 2.4),
    )
    L2 = lamp("bagl", (-0.34, -0.30, 0.88), "ffb040", 0, 0.07)
    [sh.R.put(L2.data, f, energy=46 * ss(sh.t(f), 0.28, 0.7) * (1 + 0.15 * math.sin(sh.t(f) * 33))) for f in sh.frames()]
    L3 = lamp("bagl2", (0.1, -0.75, 0.70), "ffb040", 0, 0.2)
    [sh.R.put(L3.data, f, energy=26 * ss(sh.t(f), 0.35, 0.8)) for f in sh.frames()]
    Birds(
        sh,
        "first",
        26,
        lambda t, K: (
            lambda s: np.stack(
                [
                    -0.33 - 0.1 * K["a"] + (K["b"] - 0.5) * 1.9 * s + 0.2 * np.sin(5 * s + 9 * K["c"]),
                    -0.10 - 0.55 * K["d"] * s,
                    0.80 + 1.55 * s + 0.5 * s * K["a"],
                ],
                -1,
            )
        )(np.maximum(0, t - 0.35 - K["i"] * 1.5)),
        (0.10, 0.17),
        1.7,
        fade=lambda t, K: np.clip((t - 0.35 - K["i"] * 1.5) * 6, 0, 1),
    )
    flutter(
        sh,
        "sp",
        120,
        lambda t, K: (lambda s: np.stack([-0.33 + (K["a"] - 0.5) * (0.2 + 1.2 * s), -0.05 - 0.6 * K["b"] * s, 0.72 + (0.5 + 1.1 * K["c"]) * s], -1))(
            np.mod(t * 0.9 + K["d"], 1.0) * 1.3
        ),
        (0.006, 0.013),
        3,
        light_mat("Spark", "ffc060", 9.0),
        fade=lambda t, K: np.full(120, ss(t, 0.3, 0.6)),
    )
    keyl(sh, (1.6, -1.9, 2.2), (0, 0, 1.3), 0.9, "e4ecff", 50)
    sh.shot(
        lambda t, k: (
            (lerp(-0.48, -0.20, ss(k)), lerp(-2.45, -1.95, ss(k)), lerp(0.82, 0.92, k)),
            (-0.04, 0, lerp(1.10, 1.30, ss(t, 0.2, 0.9))),
            lerp(-7, -2, k),
        ),
        34,
        0.007,
        dof=(0, -0.28, 1.3),
        fstop=2.4,
    )


@shot
def s33(sh):
    """Seven hundred letters arrive at once. The world gets its colors back."""
    s, B = grey(sh, (165, 44), mix=True)
    D = sh.n / FPS
    th = 1.55
    mixk = lambda t: ss(t, th - 0.25, th + 1.0)
    sh.value(wnode("MIX"), mixk)
    H = air().nodes
    hc = H["HAZE_C"].outputs[0]
    c0, c1 = np.array(lin(SKY["grey"]["haze"])), np.array(lin(SKY["gold"]["haze"]))
    [(setattr(hc, "default_value", (*(c0 + (c1 - c0) * mixk(sh.t(f))), 1)), hc.keyframe_insert("default_value", frame=f)) for f in sh.frames()]
    [sh.R.put(s.data, f, energy=lerp(1.5, 4.2, mixk(sh.t(f)))) for f in sh.frames()]
    s.data.color = lin("ffe6c0")
    giant(
        sh,
        lambda t: dict(
            REST,
            lean=20 - 14 * ss(t, th - 0.3, th + 0.2),
            nod=14 - 26 * ss(t, th - 0.25, th + 0.1),
            eye=16,
            open=0.9 * ss(t, 0.9, 1.3),
            burst=max(0.0, t - th),
            L=((4.6, -1.5, 6.6), (4.4, -6.0, lerp(2.4, 6.5, ss(t, 0.6, th))), (-60, 0, 0)),
            R=((-4.6, -1.5, 6.6), (-4.4, -6.0, lerp(3.0, 7.5, ss(t, 0.5, th))), (-60, 0, 0)),
            curl=12,
        ),
    )

    def sw(t, K):
        i = K["i"]
        s = np.maximum(0, t - 0.02 - i * 1.25)
        v = np.clip(s / 1.15, 0, 1)
        e = 1 - (1 - v) ** 1.5
        a = 6.28 * (1.6 * v + 0.10 * K["a"] + 0.5 * (K["i"] * 700 % 2 > 1)) - 1.2
        r = (0.15 + 2.9 * np.sin(np.pi * np.clip(v * 0.92, 0, 1)) ** 0.8) * (0.72 + 0.45 * K["b"])
        z = 0.85 + 8.2 * e + (K["c"] - 0.5) * 1.6 * v
        y = -0.1 + 12.4 * e**1.15
        x = -0.2 * (1 - e) + r * np.cos(a)
        o = np.maximum(0, s - 1.25)
        k = K["d"] * 6.28
        return np.stack([x + o * 6 * np.cos(k), y + r * 0.55 * np.sin(a) + o * 2.4 * np.sin(k), z + o * (1.6 + 2.5 * K["e"])], -1)

    Birds(sh, "seven", 700, sw, (0.20, 0.36), 1.5, fade=lambda t, K: np.clip((t - 0.02 - K["i"] * 1.25) * 7, 0, 1))
    a = Courier("rook")
    sh.play(
        a,
        lambda t, k: stand(
            t, Chest=(-6, 0, 0), Head=(-20, 0, 0), L_Shoulder=(10, -40, 0), R_Shoulder=(lerp(40, 128, ss(t, 0, 0.5)), 30, 0), R_Elbow=(10, 0, 0)
        ),
        (0, 0, 0.03),
        180,
        (0.3, -2.0, 1.0),
    )
    L2 = lamp("bagl", (0, 0.9, 2.2), "ffb040", 260, 0.4)
    keyl(sh, (2.2, -2.2, 2.6), (0, 0, 1.1), 1.2, "ffe0b0", 80)
    L3 = lamp("boom", (0, 9, 6.0), "ffd080", 0, 2.0)
    [sh.R.put(L3.data, f, energy=30000 * math.exp(-3.5 * max(0, sh.t(f) - th)) * (sh.t(f) >= th)) for f in sh.frames()]
    flutter(
        sh,
        "sp",
        200,
        lambda t, K: np.stack([(K["a"] - 0.5) * 9, -2 + 9 * K["b"], np.mod(0.3 + 5 * K["c"] + 0.6 * t, 6)], -1),
        (0.012, 0.03),
        3,
        light_mat("Spark", "ffc060", 7.0),
        fade=lambda t, K: np.full(200, mixk(t)),
    )
    sh.shot(
        lambda t, k: (
            (lerp(0.95, 0.35, ss(k)), lerp(-3.3, -6.6, ss(t, 0.1, D)), lerp(0.62, 1.5, ss(k))),
            (0, 6, lerp(2.2, 5.0, ss(t, 0.05, 1.1)) - 0.8 * ss(t, th + 0.6, D)),
            2.2 * jolt(t - th, 4, 9) * (t > th) + lerp(-5, 0, k),
        ),
        24,
        0.006,
        dof=(0, 2, 2),
        fstop=8.0,
    )


@shot
def s34(sh):
    """Inside the giant: Lark."""
    golden(sh, (196, 40))
    D = sh.n / FPS
    b = Courier("lark", wear=0.8)
    b.face(0, "shut", "small")
    b.face(int(0.80 * FPS), "soft", "small")
    b.face(int(1.05 * FPS), "wide", "o")
    o_ = lambda t: ss(t, 0.75, 1.3)
    sh.play(
        b,
        lambda t, k: handto(
            handto(
                dict(KNEEL, Chest=(26 - 20 * ss(t, 0.6, 1.1), 0, 0), Head=(30 - 36 * ss(t, 0.7, 1.15), 0, 0)),
                "L",
                (lerp(0.07, 0.17, o_(t)), -0.37, lerp(0.98, 0.90, o_(t))),
                rot(90, 0, 70),
                (1, 0.2, -0.8),
            ),
            "R",
            (lerp(-0.07, -0.17, o_(t)), -0.38, lerp(0.93, 0.88, o_(t))),
            rot(90, 0, -70),
            (-1, 0.2, -0.8),
        ),
        (0, 0, 0.03),
        0,
        (0.2, 0.1, -0.5),
    )
    fall(sh, (0, 0), 170, 2.6)
    keyl(sh, (-1.6, -2.4, 2.8), (0, 0, 0.9), 1.2, "ffe6c0", 70)
    spot(sh, (0, 0.6, 7), (0, 0, 0), "fff0c8", 2600, 34)
    sh.shot(
        lambda t, k: ((lerp(0.35, 0.12, ss(k)), lerp(-3.5, -2.6, ss(k)), lerp(1.55, 1.25, ss(k))), (0, 0, lerp(0.98, 0.96, k))),
        32,
        0.004,
        dof=(0, -0.2, 0.95),
        fstop=2.6,
    )


@shot
def s35(sh):
    golden(sh, (150, 32))
    b = Courier("lark", wear=0.8)
    lips(sh, b, "f29", "wobble", shout=True)
    b.face(0, "tear", "wobble")
    b.face(6, "cry", None)
    b.face(int(1.45 * FPS), "squeeze", None)
    b.face(int(1.95 * FPS), "cry", "wobble")

    def gb(t, k):
        w = math.sin(t * 15) * ss(t, 0.1, 0.3)
        P = stand(t, Chest=(10 + 3 * w, 0, 5 * math.sin(t * 7)), Head=(-6 + 3 * w, 0, 6 * math.sin(t * 9)))
        P.update(L_Shoulder=(30 + 14 * w, -14, 0), R_Shoulder=(30 - 14 * w, 14, 0), L_Elbow=(84, 0, 10), R_Elbow=(84, 0, -10))
        return P

    sh.play(b, gb, (0, 0, 0.03), 5, (0.5, 0.6, 0.2))
    fall(sh, (0, 0.8), 90, 2.6)
    keyl(sh, (-1.5, -2.0, 2.0), (0, 0, 1.3), 1.0, "ffe6c0", 60)
    sh.shot(
        lambda t, k: ((lerp(-0.22, -0.06, k), lerp(-2.25, -1.90, ss(k)), 1.24), (0.0, 0, 1.34), 1.5 * math.sin(t * 11)),
        36,
        0.011,
        dof=(0, -0.27, 1.34),
        fstop=2.0,
        speed=2.0,
    )


@shot
def s36(sh):
    golden(sh, (190, 26))
    a, b = Courier("rook", wear=0.5), Courier("lark", wear=0.8)
    lips(sh, a, "f30", "grin")
    a.face(0, "joy", "smile")
    a.face(int(0.5 * FPS), "soft", None)
    e = dict(sh.cues)["f30"] + LINES["f30"]["len"]
    b.face(0, "tear", "wobble")
    b.face(int((e - 0.25) * FPS), "squeeze", "wobble")
    b.face(int((e + 0.12) * FPS), "joy", "laugh")
    sh.play(
        a,
        lambda t, k: mixp(
            stand(t, Chest=(8 + 3 * math.sin(t * 9) * (1 - ss(t, 0.5, 1.6)), 0, 0), Head=(-2, 4, 0)),
            handto(stand(t, Chest=(8, 0, 0), Head=(-2, 4, 0)), "L", (0.12, -0.50, 0.84), rot(62, 0, 0), (1, 0.3, -0.8)),
            ss(t, 0.7, 1.3),
        ),
        (-0.56, 0, 0.03),
        62,
        (0.4, 0.5, 0.1),
    )
    sh.play(
        b,
        lambda t, k: (lambda P: mixp(P, handto(dict(P), "R", (-0.14, -0.48, 0.86), rot(66, 0, 0), (-1, 0.3, -0.8)), ss(t, e - 0.55, e - 0.05)))(
            stand(
                t,
                Head=(-2 + 10 * ss(t, e - 0.3, e), 0, 0),
                Chest=(4, 0, 0),
                L_Shoulder=(14, -8, 0),
                R_Shoulder=(14, 8, 0),
                L_Elbow=(40, 0, 10),
                R_Elbow=(40, 0, 0),
            )
        ),
        (0.56, 0, 0.03),
        -62,
        (0.4, 0.5, 0.1),
    )
    fall(sh, (0, 1.0), 120, 3.0)
    keyl(sh, (-0.2, -2.8, 2.2), (0, 0, 1.2), 1.4, "ffe6c0", 80)
    sh.shot(lambda t, k: ((lerp(-0.28, 0.22, ss(k)), lerp(-3.85, -3.55, k), 1.22), (0.0, 0, 1.18)), 36, 0.004, dof=(0, -0.15, 1.3), fstop=3.0)


@shot
def s37(sh):
    """Running home. The door is closing."""
    heaven("gold", toward=(0.2, 1, 0.4), glow="ffe8b0", gpow=0.6, sun_at=(200, 26), hz=(12, 90, 0.7, 200))
    Beyond(sh)
    D = sh.n / FPS
    homegate(sh, (0, 11.5, -0.1), close=lambda t: lerp(84, 52, ss(t, 0, D)), power=5200.0)
    a, b = Courier("rook", wear=0.5), Courier("lark", wear=0.8)
    sp = 4.0
    y = lambda t: -2.6 + sp * t

    def gr(x, ph, sd):
        def f(t, k):
            P = run(t + ph, 2.2)
            P["_at"] = (x, y(t) + (0.35 if sd == "L" else 0), 0.03)
            H = (-x * 0.0 + (x * 1.0), 0, 0)
            return handto(P, sd, (-0.40 if sd == "R" else 0.40, 0.06 if sd == "R" else -0.28, 0.80), None, (0, 0.6, -1))

        return f

    sh.play(a, gr(0.40, 0.0, "R"), turn=180, wind=(0, -2.5, 0.2))
    sh.play(b, gr(-0.40, 0.2, "L"), turn=180, wind=(0, -2.5, 0.2)) if False else sh.play(b, gr(-0.40, 0.21, "L"), turn=180, wind=(0, -2.5, 0.2))
    fall(sh, (0, 3), 170, 5.0)
    keyl(sh, (-2.5, 0, 2.6), (0, 3, 1.2), 1.3, "ffe6c0", 90)
    ringdust_(sh, (0, 0, 0.05), -0.4, 40, "ffe0b0", 1.5, 3.0, (0.4, 1.0), dens=0.07, r0=2.5)
    sh.shot(
        lambda t, k: ((lerp(0.9, -0.35, ss(k)), y(t) - lerp(2.9, 3.4, k), lerp(0.70, 1.05, k)), (0, y(t) + 3, lerp(1.35, 1.75, k))),
        26,
        0.010,
        dof=lambda t: (0, y(t), 1.2),
        fstop=5.0,
        speed=2.0,
    )


@shot
def s38(sh):
    """Rule three."""
    heaven("gold", toward=(0.2, 1, 0.4), glow="ffe8b0", gpow=0.6, sun_at=(150, 30), hz=(12, 90, 0.7, 200))
    Beyond(sh)
    D = sh.n / FPS
    homegate(sh, (0, 2.1, -0.1), close=lambda t: lerp(50, 42, ss(t, 0, D)), power=1500.0)
    a, b = Courier("rook", wear=0.5, bag=False), Courier("lark", wear=0.8, bag=False)
    lips(sh, a, "f32", "smile")
    a.face(0, "soft", "small")
    b.face(0, "open", "small")
    b.face(int(0.8 * FPS), "wide", "o")
    sa = satchel()
    u = lambda t: ss(t, 0.0, 0.55)
    pa, pb = V((-0.60, 0, 0.03)), V((0.60, 0.06, 0.03))
    qa = QZ(66)
    sh.play(
        a,
        lambda t, k: handto(
            handto(stand(t, Chest=(6, 0, 0), Head=(4, 5, 0)), "L", (0.15, -0.36 - 0.16 * u(t), 0.98), rot(70, 0, 40), (1, 0.3, -0.8)),
            "R",
            (-0.15, -0.36 - 0.16 * u(t), 0.98),
            rot(70, 0, -40),
            (-1, 0.3, -0.8),
        ),
        tuple(pa),
        66,
        (0.3, -0.8, 0.1),
    )
    sh.play(
        b,
        lambda t, k: stand(
            t,
            Head=(6 - 8 * ss(t, 0.7, 1.0), 0, -10),
            Chest=(2, 0, 0),
            L_Shoulder=(34, -8, 0),
            R_Shoulder=(34, 8, 0),
            L_Elbow=(50, 0, 0),
            R_Elbow=(50, 0, 0),
        ),
        tuple(pb),
        -46,
        (0.5, -0.3, 0.1),
    )
    follow(sh, sa, lambda t: (pa + qa @ V((0, -0.42 - 0.16 * u(t), 0.97)), qa))
    fall(sh, (0, 0.5), 80, 3.0)
    keyl(sh, (-0.3, -2.6, 2.1), (0, 0, 1.2), 1.3, "ffe6c0", 70)
    sh.shot(lambda t, k: ((lerp(0.22, 0.02, ss(k)), lerp(-3.7, -3.35, ss(k)), 1.24), (0.0, 0, 1.20)), 36, 0.005, dof=(-0.3, -0.1, 1.3), fstop=2.8)


@shot
def s39(sh):
    """Pushed through the door."""
    L, g = nightline(
        sh, "dawn", moon_to=None, lamps=None, span=(-14, -4), sun_at=(160, 24), glowc=None, red=1.15, light="ffb860", inner="ffe2a8", lit=0.05
    )
    dead(L, g)
    D = sh.n / FPS
    g.portal.location = V((0, 5.0, g.Z))
    g.portal.scale = (2.4,) * 3
    g.move(lambda t: lerp(60, 44, ss(t, 0, D)), lambda t: 1900)
    a, b = Courier("rook", wear=0.5, bag=False), Courier("lark", wear=0.8, bag=False)
    lips(sh, b, "f33", "shout", shout=True)
    b.face(0, "wide", "o")
    a.face(0, "soft", "smile")
    tp = 0.12
    fl = lambda t: out(t, tp, D, 1.7)

    def gb(t, k):
        P = mixp(
            stand(t),
            dict(
                Hips=(-22, 0, 0),
                Chest=(18, 0, 0),
                Head=(2, 0, 0),
                L_Hip=(52, -10, 0),
                R_Hip=(30, 10, 0),
                L_Knee=(-30, 0, 0),
                R_Knee=(-44, 0, 0),
                L_Shoulder=(88, -14, 0),
                R_Shoulder=(96, 14, 0),
                L_Elbow=(12, 0, 0),
                R_Elbow=(8, 0, 0),
            ),
            ss(t, tp, tp + 0.18),
        )
        P["_at"] = (lerp(0.15, 0.52, fl(t)), lerp(0.55, -3.1, fl(t)), 0.22 + 0.50 * math.sin(3.14 * clamp((t - tp) / (D - tp) * 0.86)) * (t > tp))
        return P

    sh.play(b, gb, turn=180, wind=(0, 2.6, 0.6))
    sh.play(
        a,
        lambda t, k: stand(
            t,
            Chest=(16 - 8 * ss(t, 0.4, 0.9), 0, 0),
            Head=(-8, 0, 0),
            L_Shoulder=(lerp(92, 60, ss(t, 0.4, 1.0)), -6, 0),
            R_Shoulder=(lerp(92, 60, ss(t, 0.4, 1.0)), 6, 0),
            L_Elbow=(4, 0, 0),
            R_Elbow=(4, 0, 0),
        ),
        (-0.16, 1.15, 0.22),
        0,
        (0, 1.5, 0.2),
    )
    sa = satchel()
    follow(sh, sa, lambda t: (V((0.42, lerp(0.5, -2.9, fl(t)), 1.0 + 0.3 * math.sin(3 * t))), QZ(160) @ QY(40 * t)))
    keyl(sh, (1.8, -3.5, 2.4), (0, -0.5, 1.2), 1.2, "ffe0c0", 60)
    flutter(
        sh,
        "out",
        60,
        lambda t, K: np.stack(
            [np.where(K["a"] < 0.5, -2.3 + 3.0 * K["a"], 0.55 + 3.0 * (K["a"] - 0.5)), 1.0 - 6 * np.mod(K["c"] + t * 0.8, 1.0), 0.4 + 3.2 * K["b"]],
            -1,
        ),
        (0.16, 0.24),
        5,
        paper_mat(trans=0.45),
        (300, 800),
    )
    sh.shot(
        lambda t, k: ((lerp(-0.75, -0.20, k), lerp(-5.1, -6.1, fl(t)), 0.92), (0.06, -0.3, lerp(1.35, 1.32, k)), lerp(-5, 3, k)),
        28,
        0.012,
        dof=lambda t: (0, lerp(0.5, -3.0, fl(t)), 1.3),
        fstop=3.0,
        speed=2.5,
    )


@shot
def s40(sh):
    """Write back."""
    L, g = nightline(
        sh, "dawn", moon_to=None, lamps=None, span=(-14, -4), sun_at=(160, 24), glowc=None, red=1.0, light="ffb860", inner="ffe2a8", lit=0.05
    )
    dead(L, g)
    D = sh.n / FPS
    g.portal.location = V((0, 6.5, g.Z))
    g.portal.scale = (3.0,) * 3
    c = dict(sh.cues)["f34"]
    e = c + LINES["f34"]["len"]
    ts = e + 0.42
    op = lambda t: lerp(44, 15, ss(t, 0, e + 0.10)) * (1 - inn(t, e + 0.08, ts, 2.2)) + (1.4 * abs(jolt(t - ts, 9, 6)) if t > ts else 0)
    g.move(op, lambda t: 1700 * (t < ts) * clamp(op(t) / 24))
    sh.value(g.pm.node_tree.nodes["POWER"].outputs[0], lambda t: 1.0 * (t < ts))
    a = Courier("rook", wear=0.5, bag=False)
    lips(sh, a, "f34", "smile")
    a.face(0, "soft", "smile")
    a.face(int((e - 0.05) * FPS), "tear", "smile")

    def ga(t, k):
        u = ss(t, 0.0, 0.30) * (1 - ss(t, e + 0.1, e + 0.5))
        P = stand(t, Head=(-1, 5 * ss(k), 0))
        return mixp(P, handto(dict(P), "R", (-0.33, -0.30, 1.47), rot(150, 0, 24), (-1, -0.35, -0.25)), u)

    sh.play(a, ga, (0, 1.02, 0.22), 0, (0, 1.4, 0.2))
    keyl(sh, (0.0, -2.8, 1.9), (0, 1, 1.5), 0.9, "ffe0c0", 40)
    ringdust_(sh, (0, -0.6, 0.1), ts, 50, "ffe0c8", 5.0, 1.2, (0.4, 0.9), dens=0.14, half=True, up=0.4)
    fall(sh, (0, 3.4), 60, 2.4)
    sh.shot(
        lambda t, k: (
            (lerp(-0.06, 0.0, k), lerp(-1.95, -1.55, ss(t, 0, ts)) - 0.25 * out(t, ts, D), 1.50),
            (0, 1, lerp(1.56, 1.52, k)),
            1.8 * jolt(t - ts, 7, 11) * (t > ts),
        ),
        38,
        0.006,
        dof=lambda t: (0, 0.74 if t < ts else -0.2, 1.55),
        fstop=2.6,
    )


@shot
def s41(sh):
    """The same picture as two years ago. Only the other one is left."""
    L, g = nightline(sh, "dawn", moon_to=None, lamps=None, span=(-14, -4), sun_at=(160, 20), glowc=None, lit=0.05)
    dead(L, g)
    D = sh.n / FPS
    b = Courier("lark", wear=0.8, bag=False)
    sa = satchel()
    sa.location = (-0.48, -4.45, 0.17)
    sa.rotation_quaternion = QZ(200)
    sh.play(
        b,
        lambda t, k: dict(
            KNEEL,
            Chest=(20 + math.sin(t * 2), 0, 0),
            Head=(28, 0, 0),
            L_Shoulder=(10, -5, 0),
            R_Shoulder=(10, 5, 0),
            L_Elbow=(20, 0, 0),
            R_Elbow=(20, 0, 0),
        ),
        (0, -4.6, 0.035),
        180,
        (0.9, -0.2, 0.05),
    )
    Birds(
        sh,
        "b",
        9,
        lambda t, K: np.stack([-6 + 12 * K["a"] + 0.9 * t, 2 + 9 * K["b"], 5.2 + 3 * K["c"] + 0.2 * np.sin(2 * t + 9 * K["d"])], -1),
        (0.3, 0.5),
        0.7,
    )
    flutter(
        sh,
        "last",
        16,
        lambda t, K: np.stack([(K["a"] - 0.5) * 5 + 0.3 * np.sin(t + 9 * K["d"]), -5 + 3.6 * K["b"], np.maximum(0.03, 2.6 * K["c"] - 0.45 * t)], -1),
        (0.18, 0.24),
        5,
        None,
        (20, 90),
    )
    sh.shot(lambda t, k: ((0, -lerp(10.4, 11.6, k), lerp(1.25, 1.45, k)), (0, 0, 2.62)), 25, 0.002)


@shot
def s42(sh):
    """One letter is left in the bag."""
    L, g = nightline(sh, "dawn", moon_to=None, lamps=None, span=(-14, -4), sun_at=(150, 30), glowc=None, lit=0.05)
    dead(L, g)
    D = sh.n / FPS
    b = Courier("lark", wear=0.5, bag=False)
    B_ = V((0, -4.6, -0.26))
    le = letter("mine", "tolark.png", 0.34, 0.232)
    mesh("sealf", *seal(0.034, (0.115, -0.010, -0.074), 0.011), wax_mat(), parent=le)
    pov(sh, b, B_, 180, le, 40, z0=1.00, shakeit=0.8)
    sa = satchel()
    sa.location = (-0.10, -3.72, 0.12)
    sa.rotation_quaternion = QZ(24) @ QX(70)
    dr = mesh("drop", *blob((0.007, 0.007, 0.010), (1, 1), 8, 12), light_mat("Drop", "e8f6ff", 1.5))
    follow(sh, dr, lambda t: (B_ + V((-0.06, 0.44, 1.45 - 1.5 * max(0, t - 1.25) ** 1.4)), QZ(0), 1.0 if 1.25 < t < 1.62 else 0.0001))
    wet = mesh("wet", *blob((0.014, 0.0015, 0.012), (1, 1), 6, 18), paint("WetP", "9a8f78", 0.15, coat=1.0), parent=le)
    [sh.R.put(wet, f, (-0.055, -0.013, 0.005), None, max(0.0001, ss(sh.t(f), 1.60, 1.75))) for f in sh.frames()]
    keyl(sh, (-1.0, -5.0, 2.2), (0, -4.1, 0.8), 0.6, "fff0d8", 22)
    sh.shot(
        lambda t, k: (
            B_ + V((lerp(0.05, 0, k), lerp(0.0, 0.12, ss(k)), lerp(1.68, 1.55, ss(k)))),
            B_ + V((0, lerp(0.58, 0.49, ss(k)), lerp(0.94, 1.03, ss(k)))),
            lerp(4, -1, k),
        ),
        33,
        0.007,
        dof=B_ + V((0, 0.48, 1.04)),
        fstop=3.0,
    )


@shot
def s43(sh):
    """First sentence, other voice."""
    y0 = -27.0
    nightline(sh, lamps=(-34, -8), span=(-36, -10), wind=1.3)
    b = Courier("lark", scarf="d8982a")
    W = (1.5, -1.3, 0.25)
    drift(sh, 40, ((-7, 7), (-32, -6), (-2.4, 0.1)), dens=0.20)

    def go(t, k):
        P = walk(t, Head=(-3, 0, 7 * math.sin(t * 0.8)))
        P["_at"] = (0.02, y0 + VW * t, 0.035)
        return P

    sh.play(b, go, turn=180, wind=W)
    keyl(sh, (-1.9, y0 - 1.6, 2.5), (0, y0 + 0.8, 1.1), 1.0, "ffca94", 44)
    keyl(sh, (2.6, y0 - 0.4, 1.6), (0, y0 + 1, 1.1), 0.8, "8fdcf4", 60)
    sh.shot(
        lambda t, k: (
            (lerp(0.62, 0.34, ss(k)), y0 - 2.75 + VW * t + 0.25 * ss(k), lerp(0.55, 1.06, ss(k))),
            (lerp(-0.10, 0.02, k), y0 + 3.2 + VW * t, lerp(1.72, 1.66, k)),
        ),
        25,
        0.004,
        dof=lambda t: (0, y0 + VW * t, 1.2),
        fstop=3.2,
    )


@shot
def s44(sh):
    """The slot lights up. Cut."""
    _, g = nightline(sh, moon_to=(0.3, -1, 0.4), lamps=(-10, 0), span=(-12, -4), sun_at=(200, 42), slot=1.0)
    S_ = g.slot()
    D = sh.n / FPS
    u = lambda t: 0.30 * ss(t, 0.35, D + 0.25)
    le = letter("blue", "back.png")
    le.scale = (1.55,) * 3
    follow(sh, le, lambda t: (S_ + V((0, 0.20 - 0.47 * u(t) * 1.9, -0.020)), QX(90) @ QY(1.2 * math.sin(t * 31))))
    g.move(lambda t: 0, flap=lambda t: 66 * ss(t, 0.10, 0.36))
    sh.value(g.sg.node_tree.nodes["POWER"].outputs[0], lambda t: 1 + 30 * ss(t, 0.02, 0.40))
    L = lamp("sl", S_ + V((0, -0.14, -0.02)), "ffb454", 0, 0.05)
    [sh.R.put(L.data, f, energy=6.5 * ss(sh.t(f), 0.02, 0.45)) for f in sh.frames()]
    keyl(sh, (-0.2, -1.5, 2.3), S_, 0.7, "9adcf4", 40)
    keyl(sh, (0.2, -1.0, 0.5), S_, 0.5, "ffa050", 7)
    flutter(
        sh,
        "sp",
        60,
        lambda t, K: np.array(S_)
        + np.stack(
            [
                (K["a"] - 0.5) * 0.9,
                -0.15 - 1.1 * K["b"] * np.clip(t - K["c"] * 0.9, 0, 9),
                (K["d"] - 0.5) * 0.5 + 0.25 * np.clip(t - K["c"] * 0.9, 0, 9),
            ],
            -1,
        ),
        (0.004, 0.010),
        3,
        light_mat("Spark", "ffc060", 9.0),
        fade=lambda t, K: (t > K["c"] * 0.9) * 1.0,
    )
    sh.shot(
        lambda t, k: (S_ + V((lerp(-0.34, -0.30, k), lerp(-1.06, -0.90, k), lerp(0.34, 0.30, k))), S_ + V((0.0, -0.06, -0.01))),
        42,
        0.005,
        dof=S_ + V((0, -0.10, 0)),
        fstop=2.0,
    )


if __name__ == "__main__":
    main()
