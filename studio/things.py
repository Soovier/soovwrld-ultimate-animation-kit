"""Small things: letters, strings full of letters, folded paper birds, sheets in the wind, houses' building blocks."""

from stage import *

RNG = np.random.default_rng(5)


def collection(n):
    c = bpy.data.collections.new(n)
    bpy.context.scene.collection.children.link(c)
    return c


def obj(name, me, col=None, loc=(0, 0, 0), rz=0.0, s=1.0, tilt=(0, 0)):
    o = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(o)
    o.location = loc
    o.rotation_euler = (tilt[0], tilt[1], rz)
    o.scale = (s,) * 3 if isinstance(s, (int, float)) else s
    return o


def multi(name, groups, col=None, smooth=True):
    """groups: [(material, [parts])]: one object, several materials."""
    P, F, MI, c = [], [], [], 0
    for i, (m, L) in enumerate(groups):
        for v, f in L:
            P.append(np.asarray(v))
            F += [tuple(q + c for q in g) for g in f]
            MI += [i] * len(f)
            c += len(v)
    o = mesh(name, np.concatenate(P), F, [m for m, _ in groups], col=col, smooth=smooth)
    o.data.polygons.foreach_set("material_index", MI)
    o.data.update()
    return o


def proto(name, groups, smooth=True):
    o = multi(name, groups, smooth=smooth)
    me = o.data
    bpy.data.objects.remove(o)
    return me


def turnz(g, a, c=(0, 0, 0)):
    a = math.radians(a)
    R_ = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return np.asarray(g[0]) @ R_.T + np.array(c), g[1]


def turny(g, a, c=(0, 0, 0)):
    a = math.radians(a)
    R_ = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    return np.asarray(g[0]) @ R_.T + np.array(c), g[1]


def moved(g, c):
    return np.asarray(g[0]) + np.array(c), g[1]


def text(s, size=0.1, depth=0.004, font=None, align="CENTER"):
    """Letters standing up in x,z, readable from -Y."""
    t = bpy.data.curves.new("text", "FONT")
    t.body = s
    t.size = size
    t.extrude = depth
    t.align_x = align
    t.align_y = "CENTER"
    if font:
        t.font = bpy.data.fonts.load(os.path.join(HERE, "fonts", font), check_existing=True)
    o = bpy.data.objects.new("text", t)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o)
    G = np.array([v.co for v in me.vertices]) if len(me.vertices) else np.zeros((0, 3))
    return np.stack([G[:, 0], -G[:, 2], G[:, 1]], -1), [tuple(p.vertices) for p in me.polygons]


def fbm(x, y, s=1.0, o=4, seed=0):
    v = 0.0
    for k in range(o):
        f = s * 2**k
        a = seed * 1.7 + k * 2.3
        v = v + 0.5**k * np.sin(x * f + 1.7 * np.sin(y * f * 0.8 + a) + a) * np.cos(y * f * 1.1 + 1.3 * np.sin(x * f * 0.7 - a) - a)
    return v


# ------------------------------------------------------------------ paper
def img(n, png, uv=None, ext="CLIP"):
    im = n("ShaderNodeTexImage", {0: uv if uv is not None else n("ShaderNodeTexCoord").outputs["UV"]}, extension="EXTEND" if ext == "CLIP" else ext)
    im.image = bpy.data.images.load(pic(png), check_existing=True)
    return im.outputs[0]


def paper_mat(name="Letters", png="letters.png", back="back.png", trans=0.30, glow=None, power=0.0, tint=None, rough=0.85):
    """Paper with a picture on it. Light shines through a little. glow makes the edges of a letter burn from inside."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m, n = new(name)
    g = n("ShaderNodeNewGeometry")
    c = img(n, png)
    if back:
        uv = n("ShaderNodeTexCoord").outputs["UV"]
        c = n.mix(
            g.outputs["Backfacing"],
            c,
            img(
                n,
                back,
                n("ShaderNodeVectorMath", {0: n.vm("MULTIPLY", uv, (2, 2, 1))}, operation="FRACTION").outputs[0] if png == "letters.png" else uv,
            ),
        )
    if tint:
        c = n.mix(1.0, c, tint, blend="MULTIPLY")
    sh = n("ShaderNodeMixShader", {0: trans, 1: n("ShaderNodeBsdfDiffuse", {0: c, 1: 0.5}), 2: n("ShaderNodeBsdfTranslucent", {0: c})})
    e = n("ShaderNodeEmission", {0: n.mix(0.55, c, glow or "ffffff", blend="MULTIPLY"), 1: n.m("MULTIPLY", n.val("POWER", power), 1.0)})
    finish(n, n("ShaderNodeAddShader", {0: sh, 1: e}))
    return m


def wax_mat(name="Wax", glow=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    return paint(name, "a80d18", 0.22, grime=0.15, coat=0.8, bump=0.15, bscale=8, glow=("ff2a1a", glow) if glow else None)


def seal(r=0.032, c=(0, 0, 0), d=0.010, seed=0):
    """A blob of wax with a stamped ring. Lies in x,z and bulges to -Y."""
    a = np.linspace(0, 2 * np.pi, 44, endpoint=False)
    g = np.random.default_rng(seed)
    w = 1 + 0.05 * np.sin(3 * a + g.random() * 6) + 0.035 * np.sin(5 * a + g.random() * 6) + 0.02 * np.sin(9 * a)
    P = []
    for q, h in ((1.0, 0), (1.02, 0.45), (0.93, 0.95), (0.80, 1.0), (0.72, 0.62), (0.68, 0.55), (0.30, 0.60), (0, 0.62)):
        P.append(np.stack([q * r * np.cos(a) * (w if q > 0.75 else 1), np.full(44, -h * d), q * r * np.sin(a) * (w if q > 0.75 else 1)], -1))
    e = 0.34 * r
    V_ = [(-e * 1.25, e * 0.85), (e * 1.25, e * 0.85), (e * 1.25, -e * 0.85), (-e * 1.25, -e * 0.85)]
    L = [
        tube([(a_[0], -d * 0.68, a_[1]), (b_[0], -d * 0.68, b_[1])], r * 0.055, 6)
        for a_, b_ in ((V_[0], V_[1]), (V_[1], V_[2]), (V_[2], V_[3]), (V_[3], V_[0]), (V_[0], (0, -e * 0.1)), (V_[1], (0, -e * 0.1)))
    ]
    P_, F_ = join([(np.concatenate(P), grid(8, 44, True))] + L)
    return P_ + np.array(c), F_


def envelope(w=0.24, h=0.168, bend=0.006, d=0.003, k=9):
    """Thin curved envelope in x,z. Front looks to -Y. Returns points, faces, uv and which faces are the back."""
    x, z = np.meshgrid(np.linspace(-0.5, 0.5, k), np.linspace(-0.5, 0.5, k), indexing="ij")
    y = bend * (1 - (2 * x) ** 2) * -1 + bend * 0.5 * np.sin(z * 3)
    f = np.stack([x * w, y - d, z * h], -1).reshape(-1, 3)
    b = np.stack([x * w, y + d, z * h], -1).reshape(-1, 3)
    G = grid(k, k)
    u = np.stack([x + 0.5, z + 0.5], -1).reshape(-1, 2)
    ub = np.stack([0.5 - x, z + 0.5], -1).reshape(-1, 2)
    n = k * k
    F_ = [q[::-1] for q in G] + [tuple(i + n for i in q) for q in G]
    rim = (
        [i * k for i in range(k)]
        + [(k - 1) * k + j for j in range(1, k)]
        + [i * k + k - 1 for i in range(k - 2, -1, -1)]
        + [j for j in range(k - 2, 0, -1)]
    )
    F_ += [(rim[i], rim[(i + 1) % len(rim)], rim[(i + 1) % len(rim)] + n, rim[i] + n) for i in range(len(rim))]
    return np.concatenate([f, b]), F_, np.concatenate([u, ub]), len(G)


def letter(name="letter", png="front0.png", w=0.24, h=0.168, wax=True, glow=0.0, col=None, bend=0.006, wax_front=False):
    """One letter for close shots: picture in front, flap and red wax seal on the back. Origin in the middle, front to -Y."""
    P, F_, uv, k = envelope(w, h, bend)
    mf = paper_mat("L_" + png, png, None, 0.22, "ffb060", glow)
    mb = paper_mat("L_back", "back.png", None, 0.22, "ffb060", glow)
    o = mesh(name, P, F_, [mf, mb], uv=uv, col=col)
    mi = [0] * k + [1] * (len(F_) - k)
    o.data.polygons.foreach_set("material_index", mi)
    if wax:
        Ps, Fs = seal(h * 0.15, (0, 0, 0), h * 0.05)
        Ps = Ps * [1, -1 if not wax_front else 1, 1]
        mesh(
            name + "_seal",
            Ps
            + np.array(
                [
                    0 if not wax_front else -w * 0.33,
                    (0.004 + bend * 0.4) * (1 if not wax_front else -1) - bend,
                    -h * 0.10 if not wax_front else -h * 0.27,
                ]
            ),
            Fs if wax_front else [q[::-1] for q in Fs],
            wax_mat(),
            col=col,
            parent=o,
        )
    return o


def flap_letter():
    return letter("redletter", "back.png", wax=True)


SHEET = (
    (
        np.stack([g_[0].ravel(), 0.10 * (g_[0].ravel() * 2) ** 2 - 0.05 + 0.05 * np.sin(g_[1].ravel() * 5), g_[1].ravel()], -1)
        if (g_ := np.meshgrid(np.linspace(-0.5, 0.5, 4), np.linspace(-0.5, 0.5, 3), indexing="ij"))
        else None
    ),
    [q[::-1] for q in grid(4, 3)],
)


class Sheets(Swarm):
    """N flying or lying papers, each with its own piece of the picture."""

    def __init__(s, name, n, mat, cells=(2, 2), seed=1, col=None, shape=SHEET, **a):
        super().__init__(name, n, shape, mat, col, **a)
        r = np.random.default_rng(seed)
        u = shape[0][:, [0, 2]] + 0.5
        u[:, 1] -= u[:, 1].min()
        u[:, 1] /= u[:, 1].max()
        c = np.stack([r.integers(0, cells[0], n), r.integers(0, cells[1], n)], -1)
        U = ((u[None] * 0.98 + 0.01 + c[:, None]) / np.array(cells)).reshape(-1, 2)
        lay = s.o.data.uv_layers.new(name="UVMap")
        ix = np.zeros(len(s.o.data.loops), int)
        s.o.data.loops.foreach_get("vertex_index", ix)
        lay.data.foreach_set("uv", U[ix].ravel())
        s.o.data.polygons.foreach_set("use_smooth", [True] * len(s.o.data.polygons))


def quat_mul(a, b):
    w1, x1, y1, z1 = a.T
    w2, x2, y2, z2 = b.T
    return np.stack(
        [
            w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
            w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
            w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2,
        ],
        -1,
    )


def axq(ax, deg):
    a = np.radians(np.asarray(deg, float)) / 2
    ax = np.asarray(ax, float)
    return np.concatenate([np.cos(a)[:, None], np.broadcast_to(ax, (len(a), 3)) * np.sin(a)[:, None]], 1)


def facing(d, up=(0, 0, 1)):
    """Quaternions that turn -Y to the directions d (N,3)."""
    y = -d / (np.linalg.norm(d, axis=1)[:, None] + 1e-9)
    x = np.cross(y, np.broadcast_to(up, y.shape))
    x /= np.linalg.norm(x, axis=1)[:, None] + 1e-6
    z = np.cross(x, y)
    m = np.stack([x, y, z], -1)
    w = np.sqrt(np.maximum(0, 1 + m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2])) / 2
    xq = np.copysign(np.sqrt(np.maximum(0, 1 + m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2])) / 2, m[:, 2, 1] - m[:, 1, 2])
    yq = np.copysign(np.sqrt(np.maximum(0, 1 - m[:, 0, 0] + m[:, 1, 1] - m[:, 2, 2])) / 2, m[:, 0, 2] - m[:, 2, 0])
    zq = np.copysign(np.sqrt(np.maximum(0, 1 - m[:, 0, 0] - m[:, 1, 1] + m[:, 2, 2])) / 2, m[:, 1, 0] - m[:, 0, 1])
    return np.stack([w, xq, yq, zq], -1)


HUNG = (SHEET[0] * [1, 1, 1] + [0, 0, -0.5], SHEET[1])


class Strings:
    """Strings from pole to pole with letters pegged on them. The wind moves every letter on its own."""

    def __init__(s, sh, spans, per=6, size=(0.20, 0.28), sag=0.45, wind=1.0, seed=3, col=None, glow=0.0, name="str"):
        r = np.random.default_rng(seed)
        P, D, T_ = [], [], []
        rope = paint(name + "Rope", "5a4634", 0.9, grime=0.3)
        for a, b in spans:
            a, b = np.array(a, float), np.array(b, float)
            u = np.linspace(0, 1, 22)
            c = a + (b - a) * u[:, None]
            c[:, 2] -= sag * 4 * u * (1 - u)
            T_.append(tube(c, 0.011, 5))
            for k in range(per):
                v = (k + 0.5 + r.uniform(-0.28, 0.28)) / per
                q = a + (b - a) * v
                q[2] -= sag * 4 * v * (1 - v)
                P.append(q)
                D.append(math.degrees(math.atan2((b - a)[1], (b - a)[0])))
        mesh(name + "_rope", *join(T_), rope, col=col)
        s.p = np.array(P)
        s.d = np.array(D) + r.uniform(-12, 12, len(P))
        s.z = r.uniform(*size, len(P))
        s.ph = r.uniform(0, 6.28, len(P))
        s.w = wind
        s.sw = Sheets(name + "_letters", len(P), paper_mat(name + "L", glow="ffb060", power=glow, trans=0.45), seed=seed, col=col, shape=HUNG)
        s.pegs = mesh(
            name + "_pegs",
            *join([turnz(rbox((0.022, 0.030, 0.055), 0.004, (0, 0, 0), 1), d_, p_) for p_, d_ in zip(s.p, s.d)]),
            paint(name + "Peg", "b98a52", 0.6),
            col=col,
        )
        sh.tick(s.at)

    def at(s, t, gust=1.0):
        g = s.w * gust
        f = lambda t: (16 * g * np.sin(t * 3.1 + s.ph) + 9 * g * np.sin(t * 6.7 + s.ph * 2.3) + 10 * g, 10 * g * np.sin(t * 4.3 + s.ph * 1.7))
        a, b = f(t)
        q = quat_mul(quat_mul(axq((0, 0, 1), s.d), axq((1, 0, 0), a)), axq((0, 1, 0), b))
        a2, _ = f(t + 0.02)
        v = np.zeros((len(a), 3))
        v[:, 1] = np.radians(a2 - a) / 0.02 * s.z * 0.35
        s.sw.at(s.p, np.stack([s.z, s.z, s.z * 0.7], -1), q, vel=v)


def flutter(sh, name, n, path, size=(0.16, 0.26), seed=1, mat=None, spin_=(60, 260), col=None, fade=None, cells=(2, 2), shape=SHEET):
    """Loose papers. path(t, r) -> positions (n,3); r holds random numbers. They tumble and blur on their own."""
    r = np.random.default_rng(seed)
    K = dict(a=r.random(n), b=r.random(n), c=r.random(n), d=r.random(n), e=r.random(n))
    S_ = Sheets(name, n, mat or paper_mat(), cells, seed, col, shape)
    z = r.uniform(*size, n)
    ax = r.normal(size=(n, 3))
    ax /= np.linalg.norm(ax, axis=1)[:, None]
    w = np.radians(r.uniform(*spin_, n))
    ph = r.uniform(0, 6.28, n)

    def go(t):
        p = path(t, K)
        v = (path(t + 0.004, K) - path(t - 0.004, K)) / 0.008
        v[np.abs(v).max(1) > 70] = 0
        k = np.ones(n) if fade is None else fade(t, K)
        S_.at(p, np.stack([z * k, z * k, z * 0.7 * k], -1), quats(ax, w * t + ph), vel=v)

    sh.tick(go)
    return S_


# ------------------------------------------------------------------ folded birds
BIRD_P = np.array(
    [
        (0, -0.62, 0.10),
        (0, -0.44, 0.20),
        (0, -0.16, -0.02),
        (0, 0.02, -0.15),
        (0, 0.02, 0.07),
        (0, 0.62, 0.26),
        (0.075, 0.02, 0.0),
        (-0.075, 0.02, 0.0),
    ]
    + [(s * x, y, 0.04 if x < 0.1 else 0) for s in (1, -1) for x, y in ((0.05, -0.17), (0.05, 0.20), (0.40, -0.16), (0.40, 0.17), (0.80, 0.12))]
)
BIRD_F = [
    (0, 2, 1),
    (1, 2, 4),
    (2, 3, 6),
    (3, 5, 6),
    (5, 4, 6),
    (4, 2, 6),
    (3, 2, 7),
    (5, 3, 7),
    (4, 5, 7),
    (2, 4, 7),
    (8, 10, 11, 9),
    (10, 12, 11, 11),
    (13, 14, 16, 15),
    (15, 16, 17, 17),
]
BIRD_F = [tuple(dict.fromkeys(q)) for q in BIRD_F]


class Birds:
    """Letters folded into birds. Every one flaps by itself. path(t, K) -> positions."""

    def __init__(s, sh, name, n, path, size=(0.22, 0.34), glow=3.0, color="ffb648", seed=2, hz=(2.6, 4.2), col=None, fade=None, mat=None, gate=None):
        r = np.random.default_rng(seed)
        s.n, s.path, s.fade = n, path, fade
        s.K = dict(a=r.random(n), b=r.random(n), c=r.random(n), d=r.random(n), e=r.random(n), i=np.arange(n) / max(1, n))
        s.z = r.uniform(*size, n)
        s.ph = r.uniform(0, 6.28, n)
        s.hz = r.uniform(*hz, n)
        k = len(BIRD_P)
        F_ = [tuple(i * k + v for v in f) for i in range(n) for f in BIRD_F]
        if mat is None:
            mat, nn = new(name + "M")
            tc = nn("ShaderNodeTexCoord").outputs["UV"]
            c = nn.mix(0.35, "fff0d2", img(nn, "pages.png", tc, "REPEAT"))
            sh_ = nn("ShaderNodeMixShader", {0: 0.45, 1: nn("ShaderNodeBsdfDiffuse", {0: c}), 2: nn("ShaderNodeBsdfTranslucent", {0: c})})
            fr = nn("ShaderNodeLayerWeight", {"Blend": 0.35}).outputs["Facing"]
            finish(
                nn,
                nn(
                    "ShaderNodeAddShader",
                    {
                        0: sh_,
                        1: nn(
                            "ShaderNodeEmission",
                            {
                                0: nn.mix(fr, color, "fff2c8"),
                                1: nn.m("MULTIPLY", nn.val("POWER", glow), nn("ShaderNodeAttribute", attribute_name="heat").outputs["Fac"]),
                            },
                        ),
                    },
                ),
            )
        uv = np.tile(np.stack([BIRD_P[:, 0] * 0.45 + 0.3, BIRD_P[:, 1] * 0.45 + 0.5], -1), (n, 1)) + np.repeat(r.random((n, 2)), k, 0)
        s.o = mesh(name, np.zeros((n * k, 3)), F_, mat, smooth=False, uv=uv, col=col, heat=np.repeat(r.uniform(0.5, 1.5, n), k))
        s.v = s.o.data.attributes.new("velocity", "FLOAT_VECTOR", "POINT")
        s.up = None
        s.m = mat
        sh.tick(s.at)

    def at(s, t):
        p = s.path(t, s.K)
        d = (s.path(t + 0.02, s.K) - s.path(t - 0.02, s.K)) / 0.04
        d[np.abs(d).max(1) > 90] = 0
        q = facing(d + np.array([1e-4, -1e-3, 0]))
        a = s.ph + 6.2832 * s.hz * t
        f1, f2 = np.radians(12 + 46 * np.sin(a)), np.radians(4 + 62 * np.sin(a - 0.9))
        X = np.broadcast_to(BIRD_P, (s.n, len(BIRD_P), 3)).copy()
        for sg, i0 in ((1, 8), (-1, 13)):
            X[:, i0 + 2, 0] = X[:, i0 + 3, 0] = sg * (0.05 + 0.35 * np.cos(f1))
            X[:, i0 + 2, 2] = X[:, i0 + 3, 2] = 0.04 + 0.35 * np.sin(f1)
            X[:, i0 + 4, 0] = sg * (0.05 + 0.35 * np.cos(f1) + 0.40 * np.cos(f2))
            X[:, i0 + 4, 2] = 0.04 + 0.35 * np.sin(f1) + 0.40 * np.sin(f2)
        k = np.ones(s.n) if s.fade is None else s.fade(t, s.K)
        X = spin(q, X * (s.z * k)[:, None, None]) + p[:, None]
        me = s.o.data
        me.vertices.foreach_set("co", X.ravel())
        me.attributes["velocity"].data.foreach_set("vector", np.repeat(d, len(BIRD_P), 0).ravel())
        me.update()
