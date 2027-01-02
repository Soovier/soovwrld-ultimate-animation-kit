"""The post yard by day: houses with real tiles, sorting shelves, crates, flags, and the start of the Line."""

from sets import *


def tiles(w, d, rise, over=0.35, tw=0.30, tl=0.40, seed=1, lift=0.0):
    """Both slopes of a gable roof (ridge along y), every tile a small half pipe. Returns points, faces, random value per point."""
    r = np.random.default_rng(seed)
    L = math.hypot(w / 2 + over, rise * (1 + over / (w / 2)))
    a = math.atan2(rise, w / 2)
    nr, nc = int(L / (tl * 0.80)) + 1, int((d + 2 * over) / tw)
    th = np.linspace(0, np.pi, 6)
    P, F, A = [], [], []
    for sx in (-1, 1):
        for i in range(nr):
            for j in range(nc):
                s0 = (i + 0.5) * L / nr
                y = (j + 0.5) * (d + 2 * over) / nc - d / 2 - over
                R_ = tw * 0.56
                c = len(P)
                q = r.random()
                dz = r.normal() * 0.008
                for e, rr in ((-0.5, 0.92), (0.5, 1.08)):
                    for t in th:
                        s = s0 + e * tl
                        u, v = y + R_ * rr * np.cos(t), R_ * rr * np.sin(t) * 0.62 + 0.05 * (e + 0.5) + 0.03 + dz + lift
                        P.append((sx * (s * math.cos(a) + v * math.sin(a)), u, rise - s * math.sin(a) + v * math.cos(a)))
                F += [(c + k, c + k + 1, c + 7 + k, c + 6 + k) if sx > 0 else (c + k + 1, c + k, c + 6 + k, c + 7 + k) for k in range(5)]
                A += [q] * 12
    k = int((d + 2 * over) / 0.34)
    for j in range(k):
        y = (j + 0.5) * (d + 2 * over) / k - d / 2 - over
        c = len(P)
        q = r.random()
        P += [
            (0.17 * np.cos(t) * rr, y + e * 0.40, rise + 0.05 + lift + 0.15 * rr * np.sin(t) + 0.02 * (e + 0.5))
            for e, rr in ((-0.5, 0.94), (0.5, 1.06))
            for t in th
        ]
        F += [(c + i, c + i + 1, c + 7 + i, c + 6 + i) for i in range(5)]
        A += [q] * 12
    return np.array(P), F, np.array(A)


def roof_mat(name, cols):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m, n = new(name)
    P = n("ShaderNodeTexCoord").outputs["Object"]
    c = n.ramp(n("ShaderNodeAttribute", attribute_name="r").outputs["Fac"], tuple((i / (len(cols) - 1), c) for i, c in enumerate(cols)), "LINEAR")
    g = n.noise(P, 1.4, 6.0, 0.62)
    c = n.mix(n.m("MULTIPLY", n.step(g, 0.48, 0.70), 0.45), c, "5c6a52")
    finish(
        n,
        n(
            "ShaderNodeBsdfPrincipled",
            {
                "Base Color": c,
                "Roughness": 0.62,
                "Normal": n("ShaderNodeBump", {"Strength": 0.4, "Distance": 0.02, "Height": n.noise(P, 12.0, 4.0)}).outputs[0],
            },
        ),
    )
    return m


def house(kind, w, d, h, wall, roofc, seed=1, shop=False):
    """A tall narrow house. Front looks to -y. Returns (body mesh, roof mesh)."""
    r = np.random.default_rng(seed)
    pl = paint("Wall" + wall, wall, 0.88, bump=0.5, bscale=4, grime=0.28, vary=0.10)
    wood = paint("Beam", "5a3a28", 0.7, bump=0.5, bscale=8, grime=0.4)
    stone = paint("Stone", "a59a90", 0.85, bump=0.7, bscale=4, grime=0.45)
    win = paint("Glass", "20364a", 0.08, grime=0.0, coat=1.0, glow=("ffc878", 0.25))
    tr = paint("Trim" + roofc[0], "f4ead6", 0.7, grime=0.2, bump=0.2)
    sh_ = paint("Shut%d" % (seed % 3), ("3e7f86", "9a4632", "48668e")[seed % 3], 0.6, bump=0.3, grime=0.25)
    leaf = paint("Leaf", "4f8a3a", 0.7, grime=0.3, vary=0.3)
    flo = [paint(f"Flow{i}", c, 0.6, grime=0, sheen=0.3) for i, c in enumerate(("ff6a7a", "ffd25a", "ff9ac8"))]
    rise = w * 0.62
    W_, B_, S_, G_, T_, H_, L_ = [], [], [], [], [], [], []
    W_ += [rbox((w, d, h), 0.03, (0, 0, h / 2), 1), prism([(-w / 2, h), (w / 2, h), (0, h + rise)], d)]
    S_ += [rbox((w + 0.16, d + 0.16, 0.55), 0.05, (0, 0, 0.27), 2)] + [
        rbox((0.34, 0.30, 0.24), 0.04, (sx * (w / 2 - 0.06), -d / 2 - 0.01, 0.7 + 0.48 * k), 1)
        for sx in (-1, 1)
        for k in range(int((h - 0.9) / 0.48))
    ]
    B_ += [rbox((w + 0.30, 0.24, 0.20), 0.03, (0, -d / 2 - 0.03, h), 1)] + [
        rbox((0.16, 0.5, 0.16), 0.03, (x, -d / 2 - 0.14, h - 0.16), 1) for x in np.linspace(-w / 2 + 0.1, w / 2 - 0.1, 6)
    ]
    fl = []

    def window(x, z, ww=0.72, hh=1.0, arch=True, y=None, shut=True, box=True):
        y = -d / 2 if y is None else y
        G_.append(rbox((ww, 0.04, hh), 0.01, (x, y - 0.01, z), 1))
        T_.extend(
            [
                rbox((ww + 0.22, 0.14, 0.11), 0.02, (x, y - 0.05, z - hh / 2 - 0.03), 1),
                rbox((ww + 0.26, 0.16, 0.13), 0.02, (x, y - 0.05, z + hh / 2 + 0.04), 1),
            ]
            + [rbox((0.07, 0.10, hh), 0.01, (x + k * ww / 2, y - 0.04, z), 1) for k in (-1, 0, 1)]
            + [rbox((ww, 0.08, 0.055), 0.01, (x, y - 0.04, z + 0.12), 1)]
        )
        if shut:
            H_.extend(
                [rbox((ww * 0.5, 0.05, hh), 0.012, (x + k * (ww * 0.78), y - 0.05, z), 1) for k in (-1, 1)]
                + [rbox((ww * 0.42, 0.07, 0.03), 0.005, (x + k * ww * 0.78, y - 0.055, z + q * hh * 0.12), 1) for k in (-1, 1) for q in range(-3, 4)]
            )
        if box:
            B_.append(rbox((ww + 0.2, 0.26, 0.18), 0.03, (x, y - 0.18, z - hh / 2 - 0.12), 1))
            for k in range(9):
                q = (x + r.uniform(-ww / 2, ww / 2), y - 0.18 + r.uniform(-0.09, 0.09), z - hh / 2 + 0.03 + r.uniform(0, 0.10))
                L_.append(blob((0.09, 0.09, 0.07), (1, 1), 5, 7, c=q))
                fl.append(
                    (int(r.integers(0, 3)), blob((0.038, 0.038, 0.034), (1, 1), 5, 7, c=(q[0] + r.uniform(-0.05, 0.05), q[1] - 0.06, q[2] + 0.07)))
                )

    for f in range(int((h - 2.3) / 1.75) + 1):
        z = 3.1 + 1.75 * f
        if z > h - 0.4:
            break
        for x in ((-w * 0.26, w * 0.26) if w > 2.9 else (0,)):
            window(x, z, box=(seed + f) % 2 == 0)
    window(0, h + rise * 0.36, 0.52, 0.62, shut=False, box=False)
    if shop:
        G_.append(rbox((w * 0.50, 0.05, 1.25), 0.02, (-w * 0.16, -d / 2 - 0.01, 1.5), 1))
        T_ += [rbox((w * 0.55, 0.16, 0.12), 0.02, (-w * 0.16, -d / 2 - 0.07, z), 1) for z in (0.83, 2.17)]
        B_.append(rbox((w * 0.56, 0.5, 0.10), 0.02, (-w * 0.16, -d / 2 - 0.22, 0.80), 1))
        DX = w * 0.30
    else:
        DX = -w * 0.18
        window(w * 0.24, 1.55, 0.66, 0.9)
    H_.append(rbox((0.86, 0.12, 1.9), 0.05, (DX, -d / 2 - 0.03, 1.05), 2))
    T_ += [rbox((1.10, 0.20, 0.16), 0.03, (DX, -d / 2 - 0.06, 2.08), 1)] + [
        rbox((0.12, 0.18, 1.98), 0.02, (DX + k * 0.5, -d / 2 - 0.05, 1.05), 1) for k in (-1, 1)
    ]
    S_.append(rbox((1.3, 0.55, 0.20), 0.04, (DX, -d / 2 - 0.28, 0.10), 1))
    S_ += [
        rbox((0.55, 0.62, 1.5), 0.04, (w * 0.28, d * 0.15, h + rise * 0.75), 1),
        rbox((0.68, 0.75, 0.14), 0.03, (w * 0.28, d * 0.15, h + rise * 0.75 + 0.78), 1),
    ]
    P, F, A = tiles(w, d, rise, seed=seed)
    P = P + [0, 0, h]
    o = mesh("roof", P, F, roof_mat("Roof" + roofc[0], roofc), smooth=True, r=A)
    rm = o.data
    bpy.data.objects.remove(o)
    und = prism([(-w / 2 - 0.33, h - rise * 0.66 / w + 0.02), (w / 2 + 0.33, h - rise * 0.66 / w + 0.02), (0, h + rise + 0.03)], d + 0.62)
    B_.append(und)
    return (
        proto(
            "house",
            [(pl, W_), (wood, B_), (stone, S_), (win, G_), (tr, T_), (sh_, H_), (leaf, L_ or [blob((0.01,) * 3)])]
            + [(flo[k], [g for i, g in fl if i == k] or [blob((0.001,) * 3, c=(0, 0, 1))]) for k in range(3)],
        ),
        rm,
    )


TERRA = ("a84a2c", "cc6a3c", "d98a58", "b85632")
TEAL = ("1f5f6c", "2f8088", "4a9a9c", "24707a")
SLATE = ("3a4a6c", "52658c", "6c80a4", "44567c")


def crate(sz, m, mk):
    w, d, h = sz
    return [
        (m, [rbox(sz, 0.02, (0, 0, h / 2), 1)]),
        (
            mk,
            [rbox((w + 0.05, 0.09, 0.08), 0.012, (0, y * (d / 2), z), 1) for y in (-1, 1) for z in (0.07, h - 0.07)]
            + [rbox((0.09, d + 0.05, 0.08), 0.012, (x * (w / 2), 0, z), 1) for x in (-1, 1) for z in (0.07, h - 0.07)]
            + [rbox((0.09, 0.09, h), 0.012, (x * (w / 2), y * (d / 2), h / 2), 1) for x in (-1, 1) for y in (-1, 1)],
        ),
    ]


class Yard:
    def __init__(s, sh, mood="day", wind=1.0, line=True, strings=True, crates=True):
        s.sh = sh
        col = s.col = collection("Yard")
        r = np.random.default_rng(11)
        hs = [
            house("a", 3.3, 3.6, 4.6, "f3e2c4", TERRA, 1),
            house("b", 2.7, 3.4, 6.2, "e9c9b2", TEAL, 2),
            house("c", 3.9, 3.8, 5.0, "f6eede", TERRA, 3, True),
            house("d", 3.1, 3.6, 5.6, "dfe6e4", SLATE, 4, True),
        ]
        put = lambda k, x, y, a, sc=1.0: [obj("h", me, col, (x, y, 0), math.radians(a), sc) for me in hs[k]]
        for k, x, y, a, sc in (
            (2, -6.9, 3.0, 78, 1.0),
            (0, -7.3, -0.9, 86, 1.0),
            (1, -7.2, -4.3, 92, 1.0),
            (3, -7.4, -7.9, 88, 1.05),
            (3, 6.9, 3.2, -80, 1.0),
            (1, 7.2, -0.4, -88, 1.05),
            (2, 7.4, -4.3, -90, 1.0),
            (0, 7.3, -8.3, -92, 1.05),
            (1, -3.5, -12.6, 176, 1.0),
            (3, 0.1, -13.4, 181, 1.1),
            (0, 3.6, -12.9, 184, 1.0),
            (0, -8.6, 7.2, 60, 1.1),
            (1, 9.0, 7.6, -58, 1.05),
            (2, -12.5, 1, 88, 1.25),
            (0, 12.6, 1.5, -88, 1.25),
            (3, -12.4, -6, 90, 1.2),
            (1, 12.6, -5.5, -90, 1.25),
        ):
            put(k, x, y, a, sc)
        m, nn = new("YardFloor")
        P = nn("ShaderNodeNewGeometry").outputs["Position"]
        ve = nn("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 2.1, "Randomness": 0.62}, feature="DISTANCE_TO_EDGE", voronoi_dimensions="2D").outputs[
            "Distance"
        ]
        vc = nn("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 2.1, "Randomness": 0.62}, voronoi_dimensions="2D").outputs["Color"]
        ce = nn("ShaderNodeSeparateColor", {0: vc}).outputs[0]
        gp = nn.step(ve, 0.012, 0.06)
        fi = nn.noise(P, 8.0, 6.0)
        big = nn.noise(P, 0.5, 3.0)
        c = nn.mix(gp, "6c5c50", nn.mix(nn.m("MULTIPLY", fi, 0.5), nn.mix(ce, "e6d2b2", "b8a48c"), "8a7868"))
        c = nn.mix(nn.m("MULTIPLY", nn.step(big, 0.5, 0.7), 0.35), c, "7c8a5a")
        finish(
            nn,
            nn(
                "ShaderNodeBsdfPrincipled",
                {
                    "Base Color": c,
                    "Roughness": nn.m("SUBTRACT", 0.80, nn.m("MULTIPLY", ce, 0.25)),
                    "Normal": nn(
                        "ShaderNodeBump", {"Strength": 0.8, "Distance": 0.03, "Height": nn.m("ADD", gp, nn.m("MULTIPLY", fi, 0.35))}
                    ).outputs[0],
                },
            ),
        )
        mesh("yard", [(-16, -18, 0), (16, -18, 0), (16, 9, 0), (-16, 9, 0)], [(0, 1, 2, 3)], m, col=col)
        st = paint("YStone", "cabda8", 0.85, bump=0.7, bscale=4, grime=0.4)
        wood = paint("YWood", "9a6a40", 0.7, bump=0.55, bscale=8, grime=0.4)
        dark = paint("YDark", "5a3a26", 0.7, bump=0.5, grime=0.4)
        br = paint("YBrass", "d0a040", 0.28, 1.0, grime=0.3)
        for x in list(np.arange(-14, -1.9, 0.62)) + list(np.arange(2.3, 14, 0.62)):
            obj(
                "bal",
                s.keep(
                    "bal",
                    lambda: proto(
                        "bal", [(st, [blob((0.11, 0.11, 0.30), (0.9, 1), 10, 12, c=(0, 0, 0.42)), rbox((0.26, 0.26, 0.12), 0.02, (0, 0, 0.06), 1)])]
                    ),
                ),
                col,
                (x, 8.8, 0),
            )
        for x0, x1 in ((-14.5, -1.8), (1.8, 14.5)):
            mesh("rail", *rbox((x1 - x0, 0.36, 0.16), 0.03, ((x0 + x1) / 2, 8.8, 0.80), 1), st, col=col)
        for x in (-1.9, 1.9):
            mesh(
                "gp",
                *join(
                    [
                        rbox((0.6, 0.6, 3.4), 0.05, (x, 8.9, 1.7), 2),
                        rbox((0.85, 0.85, 0.22), 0.04, (x, 8.9, 3.5), 2),
                        blob((0.26, 0.26, 0.26), (1, 1), 12, 18, c=(x, 8.9, 3.86)),
                    ]
                ),
                st,
                col=col,
            )
        mesh("beam", *join([rbox((4.6, 0.30, 0.34), 0.04, (0, 8.9, 3.15), 2)]), dark, col=col)
        q = mesh(
            "psign",
            [(-1.5, 8.70, 2.35), (1.5, 8.70, 2.35), (1.5, 8.70, 3.05), (-1.5, 8.70, 3.05)],
            [(0, 1, 2, 3)],
            None,
            uv=[(0, 0), (1, 0), (1, 1), (0, 1)],
            col=col,
        )
        mm, n = new("PostSign")
        finish(n, n("ShaderNodeBsdfPrincipled", {"Base Color": img(n, "postsign.png"), "Roughness": 0.5}))
        q.data.materials.append(mm)
        mesh("psb", *rbox((3.1, 0.08, 0.80), 0.02, (0, 8.76, 2.70), 1), dark, col=col)
        # sorting shelves full of letters
        for x, y, a in ((-4.6, 5.9, 32), (4.7, 6.1, -32)):
            G = (
                [rbox((2.6, 0.45, 0.06), 0.01, (0, 0, 0.35 + 0.36 * k), 1) for k in range(6)]
                + [rbox((0.05, 0.45, 1.9), 0.01, (-1.3 + 0.371 * k, 0, 1.25), 1) for k in range(8)]
                + [rbox((2.66, 0.04, 1.9), 0.01, (0, 0.22, 1.25), 1), rbox((2.8, 0.55, 0.12), 0.03, (0, 0, 2.24), 1)]
            )
            o = mesh("shelf", *join(G), wood, col=col)
            o.location = (x, y, 0)
            o.rotation_euler = (0, 0, math.radians(a))
            E = []
            for i in range(7):
                for k in range(5):
                    for j in range(int(r.integers(1, 6))):
                        E.append(
                            rbox(
                                (0.010, 0.26, 0.19),
                                0.002,
                                (-1.14 + 0.371 * i + (j - 2) * 0.05, -0.06 + r.uniform(-0.05, 0.02), 0.48 + 0.36 * k),
                                1,
                                ry=r.uniform(-14, 14),
                            )
                        )
            o = mesh("sh_l", *join(E), paint("ShPaper", "f2e6cc", 0.85, grime=0.15), col=col, smooth=False)
            o.location = (x, y, 0)
            o.rotation_euler = (0, 0, math.radians(a))
        if crates:
            cr = [
                proto("crate%d" % i, crate(z, wood if i % 2 else dark, dark if i % 2 else wood))
                for i, z in enumerate(((0.9, 0.7, 0.6), (0.7, 0.7, 0.7), (1.1, 0.8, 0.5)))
            ]
            for k, x, y, z, a in (
                (0, -3.9, 2.6, 0, 20),
                (1, -4.1, 2.7, 0.6, 45),
                (2, -4.9, 1.6, 0, 80),
                (1, 4.3, 2.3, 0, -15),
                (0, 4.5, 2.2, 0.7, 10),
                (2, 5.1, 0.9, 0, 75),
                (1, 4.9, -2.6, 0, 30),
                (0, -5.1, -2.4, 0, 65),
                (1, -5.0, -3.4, 0, 20),
                (0, 2.9, 7.4, 0, 5),
                (1, -3.1, 7.5, 0, 12),
            ):
                obj("crate", cr[k], col, (x, y, z), math.radians(a))
            sack = paint("Sack", "c9ae82", 0.95, cloth=0.8, weave=1.0, grime=0.35)
            for x, y, sc in ((-3.2, 3.3, 1.0), (3.5, 3.3, 1.1), (4.0, 3.6, 0.9), (-4.9, 0.6, 1.0), (5.0, -0.6, 1.05)):
                o = mesh(
                    "sack",
                    *join([blob((0.34, 0.30, 0.36), (0.8, 0.9), 14, 20, c=(0, 0, 0.34)), blob((0.14, 0.13, 0.12), (0.8, 1), 8, 14, c=(0, 0, 0.74))]),
                    sack,
                    col=col,
                )
                o.location = (x, y, 0)
                o.scale = (sc,) * 3
                [
                    mesh(
                        "sl",
                        *rbox(
                            (0.20, 0.010, 0.14),
                            0.002,
                            (x + r.uniform(-0.1, 0.1), y + r.uniform(-0.08, 0.08), 0.80 * sc + 0.05),
                            1,
                            rz=r.uniform(0, 90),
                            ry=r.uniform(-30, 30),
                        ),
                        paint("ShPaper", "f2e6cc", 0.85) if "ShPaper" not in bpy.data.materials else bpy.data.materials["ShPaper"],
                        col=col,
                    )
                    for _ in range(4)
                ]
        if strings:
            z = 4.3
            s.str = Strings(
                sh,
                [
                    ((-5.3, 5.2, z), (5.3, 4.4, z + 0.3)),
                    ((5.3, 2.0, z + 0.3), (-5.3, 1.4, z)),
                    ((-5.4, -1.8, z + 0.2), (5.4, -2.6, z)),
                    ((5.4, -5.2, z + 0.4), (-5.4, -5.8, z + 0.2)),
                    ((-1.9, 8.8, 3.7), (-5.2, 5.4, 4.4)),
                    ((1.9, 8.8, 3.7), (5.2, 4.6, 4.6)),
                ],
                15,
                (0.24, 0.34),
                0.55,
                wind,
                col=col,
                name="ystr",
            )
            fl = [paint(f"Flag{i}", c, 0.8, cloth=0.3, weave=0.4) for i, c in enumerate(("d9502e", "2f8088", "f0b040", "f4e8d0"))]
            L = [[], [], [], []]
            for a, b, sg in (
                ((-5.6, 3.6, 5.2), (5.6, 3.0, 5.4), 0.9),
                ((-5.6, -3.9, 5.5), (5.6, -4.2, 5.3), 0.9),
                ((-5.6, -8, 5.6), (5.6, -7.6, 5.6), 0.9),
            ):
                a, b = np.array(a), np.array(b)
                for k in range(26):
                    v = (k + 0.5) / 26
                    q = a + (b - a) * v
                    q[2] -= sg * 4 * v * (1 - v)
                    L[k % 4].append((np.array([q + [-0.15, 0, 0], q + [0.15, 0, 0], q + [0, 0.03, -0.34]]), [(0, 1, 2)]))
                u = np.linspace(0, 1, 30)
                c = a + (b - a) * u[:, None]
                c[:, 2] -= sg * 4 * u * (1 - u)
                mesh("fr", *tube(c, 0.012, 5), dark, col=col)
            [mesh("flags", *join(q), fl[i], col=col, smooth=False) for i, q in enumerate(L)]
        if line:
            s.line = Line(sh, 9, 61, lamps=(), span=(9, 45), wood="8a7460", lit=1.5, col=collection("YLine"))
        leaf = [paint(f"Pot{i}", c, 0.7, grime=0.3, vary=0.4) for i, c in enumerate(("4f8a3a", "7aa84a"))]
        pot = paint("PotC", "b8603a", 0.7, bump=0.3, grime=0.3)
        for x, y, sc in ((-5.5, 4.0, 1.2), (5.6, 4.6, 1.3), (-5.5, -5.4, 1.0), (5.6, -5.2, 1.1), (-2.5, 8.2, 0.9), (2.5, 8.2, 0.9)):
            G = [blob((0.24, 0.24, 0.26), (0.7, 1), 8, 14, c=(0, 0, 0.22))]
            o = mesh("pot", *join(G), pot, col=col)
            L1 = []
            for k in range(60):
                d = r.normal(size=3)
                d /= np.linalg.norm(d)
                q = np.array([0, 0, 0.95]) + d * [0.38, 0.38, 0.50] * r.uniform(0.7, 1.05)
                u = np.cross(d, r.normal(size=3))
                u /= np.linalg.norm(u)
                v = np.cross(d, u)
                w = r.uniform(0.07, 0.12)
                L1.append((np.array([q - u * w, q - v * w * 0.6 + d * 0.02, q + u * w, q + v * w * 0.6 + d * 0.02]), [(0, 1, 2, 3)]))
            p2 = mesh("bush", *join(L1 + [tube([(0, 0, 0.3), (0, 0, 0.8)], 0.03, 6)]), leaf[int(sc * 10) % 2], col=col, smooth=False)
            for q in (o, p2):
                q.location = (x, y, 0)
                q.scale = (sc,) * 3

    def keep(s, k, fn):
        s.__dict__.setdefault("_k", {})
        return s._k.setdefault(k, None) or s._k.__setitem__(k, fn()) or s._k[k]
