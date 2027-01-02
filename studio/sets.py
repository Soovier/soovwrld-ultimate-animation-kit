"""The places: the Line (a bridge over a sea of clouds), the Last Stop (a round brass gate), the post yard by day, and the grey land behind the gate."""

from things import *

# ------------------------------------------------------------------ sky
SKY = {  # low, mid, high, cloud dark, cloud light, haze, light color, light power, fill, cover, stars
    "night": dict(
        low="2f8a96", mid="124a68", high="051228", cd="0c2c44", cl="4f9fae", haze="1d5a70", sun="a6dcff", power=1.5, fill=0.62, cover=0.52, stars=1.0
    ),
    "deep": dict(
        low="1c6478", mid="0c3350", high="030a1a", cd="081e32", cl="327888", haze="123f54", sun="9cd4ff", power=1.1, fill=0.42, cover=0.50, stars=1.0
    ),
    "sunset": dict(
        low="ffcc70", mid="ff9a58", high="4c55a8", cd="b0607a", cl="ffe2b0", haze="f8b070", sun="ffbe78", power=4.6, fill=0.90, cover=0.51, stars=0.1
    ),
    "day": dict(
        low="d8f0fa", mid="78bcf2", high="2a6cd0", cd="b4cbe6", cl="ffffff", haze="c2ddf2", sun="fff0d2", power=4.6, fill=0.85, cover=0.53, stars=0.0
    ),
    "snow": dict(
        low="c4d4e4", mid="8098b4", high="465a7c", cd="8ba0ba", cl="dce8f4", haze="b4c6da", sun="d8e8ff", power=1.0, fill=0.80, cover=0.40, stars=0.0
    ),
    "rain": dict(
        low="4c6a76", mid="2a4250", high="101c28", cd="16262f", cl="557480", haze="385460", sun="b8d8e8", power=0.7, fill=0.55, cover=0.34, stars=0.0
    ),
    "dawn": dict(
        low="ffe0b4", mid="ffb49c", high="6c8cd4", cd="d890a0", cl="fff0d8", haze="fbcfb0", sun="ffdcae", power=3.6, fill=0.95, cover=0.52, stars=0.15
    ),
    "red": dict(
        low="c8341e", mid="5a1420", high="12060e", cd="2a0a12", cl="c03a24", haze="5c1a1a", sun="ff7050", power=0.8, fill=0.40, cover=0.42, stars=0.3
    ),
    "grey": dict(
        low="c9c9cc", mid="9a9a9e", high="5c5c62", cd="74747a", cl="d8d8da", haze="b2b2b6", sun="ecf0f6", power=1.5, fill=0.70, cover=0.44, stars=0.0
    ),
    "gold": dict(
        low="ffe2a0", mid="7cc8c8", high="1f78a8", cd="e0a068", cl="fff4d0", haze="f4d8a0", sun="ffd896", power=3.6, fill=0.95, cover=0.50, stars=0.0
    ),
}


def heaven(mood="night", clouds=2.2, hz=(26, 240, 0.88, 90.0), toward=(0, 1, 0.25), glow=None, gpow=0.0, sun_at=None, soft=1.5, mood2=None, **over):
    """Sky, haze and one big light. mood2 + the value MIX let the whole world change color in one shot."""
    p = dict(SKY[mood])
    p.update(over)
    W = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = W
    W.use_nodes = True
    n = NT(W.node_tree)
    d = n("ShaderNodeVectorMath", {0: n("ShaderNodeTexCoord").outputs["Generated"]}, operation="NORMALIZE").outputs[0]
    T = n.val("TIME")
    MX = n.val("MIX", 0.0)
    z = n.m("MAXIMUM", n("ShaderNodeSeparateXYZ", {0: d}).outputs[2], 0.0)
    q = n("ShaderNodeMapping", {0: d, "Scale": (1, 1, 3.0)}).outputs[0]
    q = n.vm("ADD", q, n("ShaderNodeCombineXYZ", {0: n.m("MULTIPLY", T, 0.012), 1: n.m("MULTIPLY", T, 0.006)}).outputs[0])
    to = V(toward).normalized()
    nz = n.noise(q, clouds, 8.0, 0.55, 0.45)
    shade = n.noise(n.vm("ADD", q, tuple(to * 0.09)), clouds, 8.0, 0.55, 0.45)
    k = n.step(nz, p["cover"], p["cover"] + 0.13)
    lit = n.step(n.m("SUBTRACT", nz, shade), -0.03, 0.055)
    st = n("ShaderNodeTexVoronoi", {"Vector": d, "Scale": 130.0})
    tw = n.m("POWER", n("ShaderNodeSeparateColor", {0: st.outputs["Color"]}).outputs[0], 7.0)
    star = n.m(
        "MULTIPLY", n.m("MULTIPLY", n.step(st.outputs["Distance"], 0.16, 0.02), tw), n.m("MULTIPLY", n.m("SUBTRACT", 1.0, k), n.step(z, 0.02, 0.25))
    )

    def paintsky(p):
        c = n.ramp(z, ((0, p["low"]), (0.17, p["mid"]), (0.66, p["high"])))
        c = n.mix(n.m("MULTIPLY", k, 0.90), c, n.mix(lit, p["cd"], p["cl"]))
        return n(
            "ShaderNodeVectorMath",
            {0: c, 1: n("ShaderNodeVectorMath", {0: (1.0, 1.1, 1.3), 3: n.m("MULTIPLY", star, 9.0 * p["stars"])}, operation="SCALE").outputs[0]},
            operation="ADD",
        ).outputs[0]

    flat = lambda p: n.ramp(z, ((0, p["low"]), (0.25, p["mid"]), (0.8, p["high"])))
    c, f = paintsky(p), flat(p)
    if mood2:
        p2 = SKY[mood2]
        c = n.mix(MX, c, paintsky(p2))
        f = n.mix(MX, f, flat(p2))
    if glow:
        r = n.m("ARCCOSINE", n.m("MINIMUM", n("ShaderNodeVectorMath", {0: d, 1: tuple(to)}, operation="DOT_PRODUCT").outputs["Value"], 0.99999))
        g = n.m("ADD", n.m("EXPONENT", n.m("MULTIPLY", r, -4.5)), n.m("MULTIPLY", n.m("EXPONENT", n.m("MULTIPLY", r, -16.0)), 1.6))
        c = n(
            "ShaderNodeVectorMath",
            {0: c, 1: n("ShaderNodeVectorMath", {0: lin(glow), 3: n.m("MULTIPLY", g, n.val("GLOW", gpow))}, operation="SCALE").outputs[0]},
            operation="ADD",
        ).outputs[0]
    b1 = n("ShaderNodeBackground", {0: c, 1: n.val("SKY", 1.0)})
    b2 = n("ShaderNodeBackground", {0: f, 1: n.val("FILL", p["fill"])})
    n.put(n("ShaderNodeOutputWorld").inputs[0], n("ShaderNodeMixShader", {0: n("ShaderNodeLightPath").outputs["Is Camera Ray"], 1: b2, 2: b1}))
    W.cycles.sampling_method = "NONE"
    haze(p["haze"], *hz)
    s = sun(*(sun_at or (0, 22)), p["sun"], p["power"], soft)
    return s


def wnode(k):
    return bpy.context.scene.world.node_tree.nodes[k].outputs[0]


def moon(to=(0, 1, 0.30), deg=20.0, dist=1500.0, color="e8f8ff", power=1.7, halo=0.55, col=None):
    """A very big moon with seas and craters, and a soft ring of light around it."""
    d = V(to).normalized()
    c = d * dist
    r = math.tan(math.radians(deg / 2)) * dist
    q = d.to_track_quat("Y", "Z")
    m, n = new("Moon")
    P = n("ShaderNodeTexCoord").outputs["Object"]
    u = n.noise(P, 1.5, 7.0, 0.58, 0.5)
    v = n("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 4.2}).outputs["Distance"]
    cr = n.step(v, 0.10, 0.20)
    L = n.m("SQRT", n("ShaderNodeVectorMath", {0: P, 1: P}, operation="DOT_PRODUCT").outputs["Value"])
    b = n.m("ADD", 0.50, n.m("MULTIPLY", n.step(u, 0.36, 0.62), 0.42))
    b = n.m("MULTIPLY", b, n.m("ADD", 0.84, n.m("MULTIPLY", cr, 0.16)))
    b = n.m("MULTIPLY", b, n.m("SUBTRACT", 1.05, n.m("MULTIPLY", n.m("POWER", L, 5.0), 0.28)))
    o = n("ShaderNodeOutputMaterial")
    n.t.links.new(n("ShaderNodeEmission", {0: color, 1: n.m("MULTIPLY", b, n.val("POWER", power))}).outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    a = np.linspace(0, 2 * np.pi, 128, endpoint=False)
    M = mesh(
        "moon", np.concatenate([np.stack([np.cos(a), 0 * a, np.sin(a)], -1), [[0, 0, 0]]]), [(i, (i + 1) % 128, 128) for i in range(128)], m, col=col
    )
    M.location = c
    M.scale = (r,) * 3
    M.rotation_mode = "QUATERNION"
    M.rotation_quaternion = q
    glowing(M)
    if halo:
        H = mesh("halo", CARD[0], CARD[1], light_mat("Halo", "8fd8f0", halo, "soft"), uv=[(0, 0), (1, 0), (1, 1), (0, 1)], col=col)
        H.location = c * 1.01
        H.scale = (r * 7,) * 3
        H.rotation_mode = "QUATERNION"
        H.rotation_quaternion = q
        glowing(H)
    return M


def sundisc(to, deg=6.0, power=9.0, color="fff0c4"):
    """The evening sun as a soft burning disc with a wide glow."""
    d = V(to).normalized()
    q = d.to_track_quat("Y", "Z")
    a = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    r = math.tan(math.radians(deg / 2)) * 1500.0
    o = mesh(
        "sundisc",
        np.concatenate([np.stack([np.cos(a), 0 * a, np.sin(a)], -1), [[0, 0, 0]]]),
        [(i, (i + 1) % 96, 96) for i in range(96)],
        light_mat("SunDisc", color, power),
    )
    o.location = d * 1500.0
    o.scale = (r,) * 3
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = q
    glowing(o)
    for k, c, p in ((9.0, "ffd890", 1.3), (26.0, "ffa860", 0.55)):
        H = mesh("sunhalo", CARD[0], CARD[1], light_mat("SunHalo%d" % k, c, p, "soft"), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        H.location = d * (1480.0 - k)
        H.scale = (r * k,) * 3
        H.rotation_mode = "QUATERNION"
        H.rotation_quaternion = q
        glowing(H)
    return o


def cloudsea(z=-6.5, mood="night", seed=3, n=1100, dark=None, light=None, lift=0.10, center=(0, 0), col=None, top=1.0):
    """A sea of round clouds, made from a thousand half balls melted into one surface."""
    p = SKY[mood]
    r = np.random.default_rng(seed)
    rs = np.concatenate([np.linspace(2, 60, 74), np.geomspace(62, 1400, 62)])
    a = np.linspace(0, 2 * np.pi, 250, endpoint=False)
    A, B = np.meshgrid(rs, a, indexing="ij")
    X, Y = (A * np.cos(B)).ravel(), (A * np.sin(B)).ravel()
    H = np.full(len(X), -3.0)
    D = 3 + 420 * r.random(n) ** 2.2
    th = r.uniform(0, 6.2832, n)
    R_ = (1.6 + 0.075 * D) * r.uniform(0.6, 1.7, n)
    cx, cy = D * np.cos(th), D * np.sin(th)
    for i in range(n):
        q = np.abs(X - cx[i]) < R_[i]
        k = np.where(q)[0]
        d2 = (X[k] - cx[i]) ** 2 + (Y[k] - cy[i]) ** 2
        g = d2 < R_[i] ** 2
        k = k[g]
        h = np.sqrt(R_[i] ** 2 - d2[g]) * 0.78 - R_[i] * 0.20
        H[k] = np.logaddexp(H[k] * 3, h * 3) / 3
    H += 0.16 * fbm(X, Y, 0.9, 3, 2) * np.clip(A.ravel() / 20, 0.5, 3)
    m, nn = new("CloudSea")
    g = nn("ShaderNodeNewGeometry")
    P = g.outputs["Position"]
    zz = nn("ShaderNodeSeparateXYZ", {0: P}).outputs[2]
    f = nn.noise(P, 0.55, 7.0, 0.62)
    hh = nn.step(nn.m("ADD", zz, nn.m("MULTIPLY", nn.m("SUBTRACT", f, 0.5), 2.4)), z - 1.5, z + 4.6 * top)
    c = nn.ramp(hh, ((0, dark or p["cd"]), (0.45, p["mid"]), (1, light or p["cl"])))
    bp = nn(
        "ShaderNodeBump",
        {"Strength": 0.75, "Distance": 0.5, "Height": nn.m("ADD", nn.noise(P, 0.35, 7.0, 0.6), nn.m("MULTIPLY", nn.noise(P, 1.7, 5.0, 0.6), 0.35))},
    ).outputs[0]
    sh = nn("ShaderNodeMixShader", {0: 0.35, 1: nn("ShaderNodeBsdfDiffuse", {0: c, 2: bp}), 2: nn("ShaderNodeBsdfTranslucent", {0: c, 1: bp})})
    finish(nn, nn("ShaderNodeAddShader", {0: sh, 1: nn("ShaderNodeEmission", {0: c, 1: nn.m("MULTIPLY", hh, lift)})}))
    o = mesh("cloudsea", np.stack([X + center[0], Y + center[1], H + z], -1), grid(len(rs), 250, True), m, col=col)
    return o


def drift(
    sh, n=46, box=((-9, 9), (-14, 26), (-2.2, 0.4)), color="8fc8d8", size=(1.6, 4.2), dens=0.16, lift=0.10, v=(0.5, -0.2, 0.05), seed=7, name="mist"
):
    """Slow soft fog cards that never stop."""
    r = np.random.default_rng(seed)
    u = lambda b: r.uniform(b[0], b[1], n)
    D = Dust(
        name,
        np.stack([u(b) for b in box], -1),
        np.array(v) * r.uniform(0.5, 1.5, (n, 1)),
        r.uniform(-7, 3, n),
        9.0,
        u(size),
        grow=0.5,
        mat=puff_mat(name + "M", color, dens, lift, 0.8),
        rise=0.02,
        drag=0.05,
        seed=seed,
    )
    sh.tick(lambda t: D.at(t, sh.cam))
    return D


def flakes(sh, n=900, box=((-5, 5), (-5, 9), (-1, 5)), size=(0.010, 0.028), fall=(0.5, -0.25, -1.0), color="ffffff", seed=4, glow=0.25):
    r = np.random.default_rng(seed)
    lo = np.array([b[0] for b in box])
    sp = np.array([b[1] - b[0] for b in box])
    p0 = r.random((n, 3)) * sp
    ph = r.uniform(0, 6.28, n)
    k = r.uniform(0.6, 1.4, (n, 1))
    m = paint("Flake", color, 0.8, grime=0, glow=(color, glow))
    S_ = Swarm(
        "flakes",
        n,
        (
            np.array([(-0.5, 0, 0), (0, 0, -0.5), (0.5, 0, 0), (0, 0, 0.5), (0, -0.5, 0), (0, 0.5, 0)]),
            [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)],
        ),
        m,
    )
    z = r.uniform(*size, n)
    F_ = np.array(fall)

    def go(t):
        f = lambda t: p0 + F_ * k * t + np.stack([0.14 * np.sin(1.9 * t + ph), 0.12 * np.cos(1.4 * t + ph), 0 * ph], -1)
        S_.at(np.mod(f(t), sp) + lo, z, vel=(f(t + 0.01) - f(t)) / 0.01)

    sh.tick(go)
    return S_


def rainfall(sh, n=900, box=((-4, 4), (-4, 7), (-1, 5)), fall=(1.0, -0.6, -11.0), seed=4, color="cfe4ee", w=0.006, L=0.34):
    r = np.random.default_rng(seed)
    lo = np.array([b[0] for b in box])
    sp = np.array([b[1] - b[0] for b in box])
    p0 = r.random((n, 3)) * sp
    k = r.uniform(0.8, 1.2, (n, 1))
    F_ = np.array(fall)
    q = np.tile(facing(-F_[None], (0, 1, 0)), (n, 1))
    S_ = Swarm("rain", n, (CUBE[0], CUBE[1]), light_mat("RainM", color, 0.55))
    glowing(S_.o)
    sh.tick(lambda t: S_.at(np.mod(p0 + F_ * k * t, sp) + lo, np.tile([w, L, w], (n, 1)), q, vel=np.tile(F_ * 0.4, (n, 1))))
    return S_


# ------------------------------------------------------------------ set A: the Line
def lantern(h=0.30):
    """(iron parts, glowing parts) of a six-sided lamp, hanging from z = 0."""
    a = np.radians(np.arange(6) * 60 + 30)
    r = h * 0.36
    I = [
        blob((r * 1.25, r * 1.25, h * 0.22), (1, 1), 8, 6, lat=(0, 90), c=(0, 0, -h * 0.32)),
        blob((r * 0.9, r * 0.9, h * 0.05), (0.4, 1), 6, 12, c=(0, 0, -h * 1.10)),
        tube([(0, 0, -0.06), (0, 0, 0)], 0.008, 6),
        blob((0.02, 0.02, 0.03), (1, 1), 6, 10, c=(0, 0, -0.06)),
    ] + [tube([(r * math.cos(q), r * math.sin(q), -h * 0.32), (r * 0.86 * math.cos(q), r * 0.86 * math.sin(q), -h * 1.08)], 0.009, 5) for q in a]
    return I, [blob((r * 0.80, r * 0.80, h * 0.34), (0.8, 0.9), 12, 16, c=(0, 0, -h * 0.70))]


class Line:
    """The bridge. It runs along y, the last stop is at y = 0, walkers go towards +y."""

    def __init__(
        s,
        sh,
        y0=-44,
        y1=0,
        lamps=(-9, 9),
        power=26.0,
        color="ffa044",
        strings=True,
        span=(-16, 10),
        wind=1.0,
        wood="4c4a52",
        lit=7.0,
        wet=0.0,
        snow=0.0,
        col=None,
        seed=2,
        snow_y=(-9, 9),
    ):
        s.sh = sh
        r = np.random.default_rng(seed)
        s.c = col = col or collection("Line")
        W = paint("Plank", wood, 0.62 - 0.42 * wet, bump=0.55, bscale=9, grime=0.5, coat=0.5 * wet, vary=0.5)
        St = paint("Curb", "8c8a90", 0.8 - 0.4 * wet, bump=0.6, bscale=5, grime=0.45, coat=0.4 * wet)
        B = paint("Brass", "c9953c", 0.30, 1.0, grime=0.4, bump=0.1)
        Ir = paint("Iron", "1e222c", 0.42, 0.8, grime=0.3, bump=0.2)
        Ro = paint("Rope", "9a7648", 0.9, bump=0.6, bscale=40, grime=0.3)
        G = light_mat("LampGlow", color, lit)
        s.glow = G
        planks = [
            proto(f"plank{i}", [(W, [rbox((2.62 + r.uniform(-0.10, 0.10), 0.262, 0.07), 0.012, (r.uniform(-0.03, 0.03), 0, 0), 1)])])
            for i in range(4)
        ]
        L_ = 4.0
        ny = int(round((y1 - y0) / L_))
        post, pillar = [], []
        for x in (-1, 1):
            post += [
                (St, [rbox((0.30, 4.0, 0.26), 0.03, (x * 1.44, 2.0, -0.01), 2), rbox((0.34, 0.34, 0.34), 0.04, (x * 1.44, 0, 0.12), 2)]),
                (Ir, [tube([(x * 1.44, 0, 0.2), (x * 1.44, 0, 1.06)], 0.035, 8)]),
                (
                    B,
                    [
                        blob((0.06, 0.06, 0.06), (1, 1), 10, 14, c=(x * 1.44, 0, 1.12)),
                        tube(
                            np.stack([x * 1.44 + 0.05 * np.cos(q := np.linspace(0, 6.2832, 15)), 0.05 * np.sin(q), np.full(15, 0.98)], -1), 0.012, 5
                        ),
                    ],
                ),
            ]
            for z, sg in ((0.98, 0.20), (0.56, 0.14)):
                u = np.linspace(0, 1, 14)
                post.append((Ro, [tube(np.stack([np.full(14, x * 1.44), 4 * u, z - sg * 4 * u * (1 - u)], -1), 0.020, 6)]))
        u = np.linspace(-1, 1, 22)
        for x in (-1, 1):
            post.append((St, [tube(np.stack([np.full(22, x * 1.25), 2 + 2 * u, -0.42 - 1.5 * np.abs(u) ** 2.6], -1), 0.16, 6)]))
        post.append((W, [rbox((3.0, 0.18, 0.18), 0.02, (0, y, -0.15), 1) for y in (0.4, 1.4, 2.4, 3.4)]))
        g_ = {}
        for m, P in post:
            g_.setdefault(m.name, (m, []))[1].extend(P)
        sec = proto("section", list(g_.values()))
        pil = proto(
            "pillar",
            [
                (
                    St,
                    [
                        rbox((2.9, 1.0, 0.5), 0.06, (0, 0, -1.9), 2),
                        rbox((2.3, 0.8, 46.0), 0.10, (0, 0, -25.0), 2),
                        rbox((2.9, 1.2, 0.35), 0.06, (0, 0, -5.2), 2),
                    ],
                )
            ],
        )
        I, E = lantern(0.36)
        poles = []
        for sd in (1, -1):
            t = np.linspace(0, 1, 14)
            arm = np.stack([sd * (1.44 - 0.52 * np.sin(t * np.pi / 2)), 0 * t, 2.55 + 0.42 * np.sin(t * np.pi)], -1)
            hang = (sd * 0.92, 0, 2.52)
            poles.append(
                proto(
                    f"pole{sd}",
                    [
                        (Ir, [tube([(sd * 1.44, 0, 0.2), (sd * 1.44, 0, 2.6)], 0.040, 8), tube(arm, 0.024, 7)] + [moved(q, hang) for q in I]),
                        (
                            B,
                            [
                                blob((0.055, 0.055, 0.055), (1, 1), 8, 12, c=(sd * 1.44, 0, 2.66)),
                                tube([(sd * 1.44, 0, 1.3), (sd * 1.44, 0, 1.42)], 0.055, 8),
                            ],
                        ),
                        (G, [moved(q, hang) for q in E]),
                    ],
                )
            )
        s.lamps = []
        H = []
        for i in range(ny):
            y = y0 + i * L_
            obj("sec", sec, col, (0, y, 0))
            sd = 1 if i % 2 else -1
            obj("pole", poles[0 if sd > 0 else 1], col, (0, y, 0))
            H.append((y, sd))
            if i % 3 == 1:
                obj("pil", pil, col, (0, y, 0))
            for k in range(15):
                obj(
                    "plank",
                    planks[r.integers(0, 4)],
                    col,
                    (0, y + (k + 0.5) * L_ / 15, 0.002 + r.uniform(-0.006, 0.006)),
                    r.normal() * 0.010,
                    (1, 1, 1),
                    (r.normal() * 0.004, r.normal() * 0.006),
                )
            if lamps and lamps[0] <= y <= lamps[1]:
                L = lamp("lantern", (sd * 0.92, y, 2.20), color, power, 0.07)
                s.lamps.append(L)
        if strings:
            H = [h for h in H if span[0] <= h[0] <= span[1]]
            sp_ = [((h[1] * 1.40, h[0], 2.62), (k[1] * 1.40, k[0], 2.62)) for h, k in zip(H, H[1:])]
            s.str = Strings(sh, sp_, 6, sag=0.34, wind=wind, col=col, seed=seed + 1)
        if snow:
            P, F = [], []
            X, Y = np.meshgrid(np.linspace(-1.28, 1.28, 30), np.linspace(*snow_y, 150), indexing="ij")
            sn = paint("Snow", "eef4ff", 0.8, bump=0.4, bscale=14, grime=0.05, sheen=0.3)
            mesh(
                "snow",
                np.stack([X, Y, 0.034 + snow * (0.03 + 0.018 * fbm(X, Y, 1.9, 3, 5)) + snow * 0.10 * np.abs(X / 1.28) ** 6], -1).reshape(-1, 3),
                grid(30, 150),
                sn,
                col=col,
            )
            for x in (-1, 1):
                mesh(
                    "snowc",
                    *tube(
                        np.stack([np.full(150, x * 1.44), np.linspace(*snow_y, 150), 0.13 + 0.012 * np.sin(np.linspace(0, 60, 150))], -1),
                        0.13,
                        10,
                        flat=0.5,
                    ),
                    sn,
                    col=col,
                )

    def flick(s, fn):
        """fn(t, y) 0..1: how bright each lantern burns."""
        for L in s.lamps:
            for f in s.sh.frames():
                s.sh.R.put(L.data, f, energy=max(0.0, L.data.energy * fn(s.sh.t(f), L.location.y)))


# ------------------------------------------------------------------ set B: the Last Stop
def disc_half(R_, sd, d, n=40):
    a = np.linspace(-np.pi / 2, np.pi / 2, n)
    return prism([(sd * R_ * math.cos(q), R_ * math.sin(q)) for q in (a if sd > 0 else a[::-1])], d)


class Gate:
    """A round door of brass and iron in a ring of stone. Two halves, a letter slot on the right one. Front looks to -y."""

    R_ = 2.55
    Z = 2.72

    def __init__(
        s,
        sh,
        at=(0, 0, 0),
        wet=0.0,
        red=0.0,
        sign=True,
        col=None,
        lamps=14.0,
        floor=True,
        snow=0.0,
        lit=6.0,
        light="ff3a1c",
        slot=0.0,
        inner="3a0508",
    ):
        s.sh = sh
        s.at = V(at)
        col = s.col = col or collection("Gate")
        R_, Z = s.R_, s.Z
        St = paint("GateStone", "7c8090", 0.78 - 0.35 * wet, bump=0.7, bscale=3.5, grime=0.5, coat=0.4 * wet, vary=0.35)
        St2 = paint("GateStone2", "5a6072", 0.8 - 0.35 * wet, bump=0.7, bscale=3.5, grime=0.5, coat=0.4 * wet)
        B = paint("GateBrass", "c08a34", 0.30, 1.0, grime=0.55, bump=0.35, bscale=6)
        B2 = paint("GateBronze", "4e4a44", 0.44, 0.9, grime=0.5, bump=0.5, bscale=5)
        D = paint("GateDark", "2a3038", 0.48, 0.85, grime=0.5, bump=0.45, bscale=7)
        G = light_mat("GateLamp", "ffa044", lit)
        O = lambda nm, g, m, loc=(0, 0, 0), par=None: s._o(nm, g, m, loc, par)
        n = 26
        for i in range(n):
            a = 2 * math.pi * i / n
            big = i == n // 4
            w = 2 * math.pi * (R_ + 0.46) / n
            v, f = rbox(
                (w * (0.985 if not big else 1.3), 1.0 + 0.16 * (i % 2) + 0.2 * big, 0.74 + 0.14 * (i % 2) + 0.25 * big),
                0.045,
                (0, 0, R_ + 0.44 + 0.05 * (i % 2)),
                2,
                top=1.13,
            )
            v, f = turny((v, f), 90 - math.degrees(a))
            O("vous", (v, f), St if i % 2 else St2, (0, 0.12, Z))
        for r_, w, y, m in ((R_ + 0.05, 0.085, -0.42, B), (R_ + 0.05, 0.05, -0.50, D), (R_ + 0.98, 0.06, -0.40, B)):
            a = np.linspace(0, 2 * np.pi, 121)
            O("ring", tube(np.stack([r_ * np.cos(a), np.full(121, y), r_ * np.sin(a)], -1), w, 10, cap=False), m, (0, 0.0, Z))
        for x in (-1, 1):
            X = x * (R_ + 1.55)
            O("pier", rbox((1.15, 1.45, 5.3), 0.07, (X, 0.15, 2.65), 2, top=0.90), St2)
            O("cap", rbox((1.45, 1.75, 0.34), 0.06, (X, 0.15, 5.40), 2), St)
            O("cap2", rbox((1.05, 1.3, 0.22), 0.05, (X, 0.15, 5.66), 2), St)
            O("base", rbox((1.5, 1.8, 0.6), 0.07, (X, 0.15, 0.30), 2), St)
            for z in (1.2, 3.9):
                O("bandp", rbox((1.24, 1.52, 0.13), 0.02, (X, 0.15, z), 1), B)
            I, E = lantern(0.72)
            P_ = (x * (R_ + 1.55), -1.02, 4.25)
            O("arm", tube([(P_[0], -0.5, 4.5), (P_[0], -0.85, 4.62), (P_[0], -1.02, 4.50), (P_[0], -1.02, 4.25)], 0.035, 8), D)
            O("li", join([moved(q, P_) for q in I]), D)
            O("le", join([moved(q, P_) for q in E]), G)
            s.lm = getattr(s, "lm", [])
            L = lamp("glamp", s.at + V((P_[0], P_[1] - 0.1, P_[2] - 0.5)), "ffa044", lamps * 3, 0.16)
            s.lm.append(L)
        if sign:
            o = O("sign", rbox((2.7, 0.10, 0.74), 0.02, (0, -0.62, Z + R_ + 1.25), 2), D)
            q = mesh(
                "signp",
                [(-1.28, -0.68, Z + R_ + 0.92), (1.28, -0.68, Z + R_ + 0.92), (1.28, -0.68, Z + R_ + 1.58), (-1.28, -0.68, Z + R_ + 1.58)],
                [(0, 1, 2, 3)],
                s.picmat("SignP", "sign.png"),
                uv=[(0, 0), (1, 0), (1, 1), (0, 1)],
                col=col,
            )
            q.location = s.at
            [O("sch", tube([(x, -0.62, Z + R_ + 1.6), (x * 0.92, -0.5, Z + R_ + 1.95)], 0.02, 6), D) for x in (-1.15, 1.15)]
        if floor:
            m, nn = new("Plaza")
            P = nn("ShaderNodeNewGeometry").outputs["Position"]
            ve = nn(
                "ShaderNodeTexVoronoi", {"Vector": P, "Scale": 1.7, "Randomness": 0.55}, feature="DISTANCE_TO_EDGE", voronoi_dimensions="2D"
            ).outputs["Distance"]
            vc = nn("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 1.7, "Randomness": 0.55}, voronoi_dimensions="2D").outputs["Color"]
            ce = nn("ShaderNodeSeparateColor", {0: vc}).outputs[0]
            gp = nn.step(ve, 0.012, 0.06)
            fi = nn.noise(P, 9.0, 5.0)
            c = nn.mix(gp, "1c2028", nn.mix(nn.m("MULTIPLY", fi, 0.6), nn.mix(ce, "8e93a4", "626a80"), "3a4050"))
            finish(
                nn,
                nn(
                    "ShaderNodeBsdfPrincipled",
                    {
                        "Base Color": c,
                        "Roughness": nn.m("SUBTRACT", 0.74 - 0.5 * wet, nn.m("MULTIPLY", ce, 0.25)),
                        "Coat Weight": 0.6 * wet,
                        "Coat Roughness": 0.05,
                        "Normal": nn(
                            "ShaderNodeBump", {"Strength": 0.8, "Distance": 0.03, "Height": nn.m("ADD", gp, nn.m("MULTIPLY", fi, 0.3))}
                        ).outputs[0],
                    },
                ),
            )
            a = np.linspace(0, 2 * np.pi, 97)[:-1]
            P_ = np.concatenate(
                [
                    np.stack([q * np.cos(a), q * np.sin(a) * 0.9, np.full(96, z)], -1)
                    for q, z in ((0, 0.0), (5.9, 0.0), (6.0, -0.05), (6.0, -0.6), (5.2, -1.3), (2.0, -6.0), (0, -9))
                ]
            )
            O("plaza", (P_, grid(7, 96, True)), m, (0, 0.6, 0.02))
            [O("step", rbox((5.0 - 0.5 * k, 1.5 - 0.36 * k, 0.11), 0.025, (0, -0.30 + 0.10 * k, 0.06 + 0.11 * k), 2), St) for k in range(2)]
            for a_ in np.radians(list(range(-62, 245, 18))):
                if abs(math.degrees(a_) - 270) < 28 or abs(math.degrees(a_) + 90) < 28:
                    continue
                c_ = (5.65 * math.cos(a_), 0.6 + 5.05 * math.sin(a_))
                O("bol", tube([(*c_, 0), (*c_, 0.9)], 0.07, 8), D)
                O("bob", blob((0.11, 0.11, 0.11), (1, 1), 10, 14, c=(*c_, 0.98)), B)
        s.half = {}
        for sd in (1, -1):
            e = bpy.data.objects.new(f"half{sd}", None)
            col.objects.link(e)
            e.rotation_mode = "QUATERNION"
            e.location = s.at + V((sd * R_, -0.05, Z))
            s.half[sd] = e
            L = (-sd * R_, 0, 0)
            H = lambda nm, g, m: O(nm, g, m, L, e)
            H("plate", disc_half(R_ - 0.012, sd, 0.20), D)
            H("plate2", disc_half(R_ * 0.80, sd, 0.27), B2)
            a = np.linspace(-np.pi / 2, np.pi / 2, 60) if sd > 0 else np.linspace(np.pi / 2, 3 * np.pi / 2, 60)
            for r_, w, y in ((0.965, 0.055, -0.13), (0.80, 0.040, -0.15), (0.50, 0.040, -0.16)):
                H("rib", tube(np.stack([R_ * r_ * np.cos(a), np.full(60, y), R_ * r_ * np.sin(a)], -1), w, 8), B)
            H("seamr", rbox((0.07, 0.32, 2 * R_ * 0.965), 0.015, (sd * 0.045, -0.02, 0), 1), B)
            for k in range(-3, 4):
                q = math.radians(k * 27.5) + (0 if sd > 0 else math.pi)
                H(
                    "spoke",
                    tube(
                        [(R_ * 0.52 * math.cos(q), -0.15, R_ * 0.52 * math.sin(q)), (R_ * 0.80 * math.cos(q), -0.15, R_ * 0.80 * math.sin(q))],
                        0.028,
                        6,
                    ),
                    B,
                )
            H(
                "riv",
                join(
                    [
                        blob((0.036, 0.030, 0.036), (1, 1), 6, 10, c=(R_ * 0.885 * math.cos(q), -0.13, R_ * 0.885 * math.sin(q)))
                        for q in (np.radians(np.arange(-84, 85, 12)) + (0 if sd > 0 else math.pi))
                    ]
                ),
                B,
            )
            w, h = 0.92, 0.62
            H(
                "env",
                join(
                    [
                        tube([(sd * 0.03, -0.20, h), (sd * w, -0.20, h), (sd * w, -0.20, -h), (sd * 0.03, -0.20, -h)], 0.030, 6),
                        tube([(sd * w, -0.20, h), (sd * 0.22, -0.20, 0.02)], 0.026, 6),
                        tube([(sd * w, -0.20, -h), (sd * 0.30, -0.20, -0.12)], 0.020, 6),
                    ]
                ),
                B,
            )
            H("envp", rbox((w, 0.04, 2 * h), 0.01, (sd * (w / 2 + 0.02), -0.17, 0), 1), D)
            H(
                "han",
                join([tube([(sd * 0.20, -0.17, -1.02), (sd * 0.20, -0.34, -1.05), (sd * 0.20, -0.34, -1.55), (sd * 0.20, -0.17, -1.58)], 0.030, 8)]),
                B,
            )
        q = s.half[1]
        L = (-R_, 0, 0)
        s.seal = O("wax", (lambda g: g)(seal(0.25, (0, -0.20, -0.02), 0.085)), wax_mat("GateWax", 0.0), L, q)
        sz = s.slotz = 1.24 - Z
        sx = s.slotx = 1.08
        B3 = paint("SlotBrass", "d8a648", 0.24, 1.0, grime=0.3, bump=0.2)
        O("slotp", rbox((0.66, 0.07, 0.30), 0.03, (sx, -0.17, sz), 3), B3, L, q)
        O("slotd", rbox((0.46, 0.09, 0.060), 0.012, (sx, -0.172, sz - 0.005), 2), paint("SlotDark", "020202", 1.0), L, q)
        s.sg = light_mat("SlotGlow", "ffb04a", slot)
        O("slotg", rbox((0.43, 0.004, 0.040), 0.002, (sx, -0.220, sz - 0.005), 1), s.sg, L, q)
        [O("slotr", blob((0.016, 0.012, 0.016), (1, 1), 6, 10, c=(sx + x * 0.29, -0.207, sz + z * 0.11)), B, L, q) for x in (-1, 1) for z in (-1, 1)]
        t_ = text("LETTERS", 0.070, 0.006, "Cinzel-wght.ttf")
        O("slott", moved(t_, (sx, -0.208, sz + 0.090)), D, L, q)
        fl = bpy.data.objects.new("flap", None)
        col.objects.link(fl)
        fl.parent = q
        fl.location = V((sx - R_, -0.214, sz + 0.034))
        fl.rotation_mode = "QUATERNION"
        s.flap = fl
        O("flapm", rbox((0.48, 0.012, 0.082), 0.005, (0, -0.004, -0.040), 2), B3, (0, 0, 0), fl)
        O("flapr", tube([(-0.25, 0, 0), (0.25, 0, 0)], 0.012, 8), B, (0, 0, 0), fl)
        m, nn = new("Portal")
        P = nn("ShaderNodeTexCoord").outputs["Object"]
        rr = nn("ShaderNodeVectorMath", {0: P}, operation="LENGTH").outputs["Value"]
        T = nn.val("TIME")
        tw = nn(
            "ShaderNodeVectorRotate",
            {
                "Vector": P,
                "Center": (0, 0, 0),
                "Axis": (0, 1, 0),
                "Angle": nn.m("ADD", nn.m("DIVIDE", 2.4, nn.m("ADD", rr, 0.5)), nn.m("MULTIPLY", T, -1.4)),
            },
            rotation_type="AXIS_ANGLE",
        ).outputs[0]
        k = nn.noise(tw, 1.3, 6.0, 0.6, 0.7)
        c = nn.ramp(
            nn.m("ADD", nn.m("MULTIPLY", k, 0.9), nn.m("MULTIPLY", nn.m("SUBTRACT", 1.6, rr), 0.28)), ((0.28, inner), (0.55, light), (0.85, "ffd0a0"))
        )
        o_ = nn("ShaderNodeOutputMaterial")
        nn.t.links.new(nn("ShaderNodeEmission", {0: c, 1: nn.val("POWER", red)}).outputs[0], o_.inputs[0])
        a = np.linspace(0, 2 * np.pi, 64, endpoint=False)
        s.pm = m
        s.portal = O(
            "portal",
            (np.concatenate([np.stack([R_ * np.cos(a), 0 * a, R_ * np.sin(a)], -1), [[0, 0, 0]]]), [(i, (i + 1) % 64, 64) for i in range(64)]),
            m,
            (0, 0.55, Z),
        )
        s.portal.visible_shadow = False
        sh.value(T, lambda t: t)
        s.out = area("GateLight", s.at + V((0, 0.35, Z)), s.at + V((0, -6, Z - 1.6)), 3.6, light, 0.0)
        s.red = light

    def _o(s, nm, g, m, loc, par):
        o = mesh("g_" + nm, *g, m, col=s.col, parent=par)
        o.location = loc if par else s.at + V(loc)
        return o

    def picmat(s, name, png):
        m, n = new(name)
        c = img(n, png)
        finish(n, n("ShaderNodeBsdfPrincipled", {"Base Color": c, "Roughness": 0.5, "Emission Color": c, "Emission Strength": 0.25}))
        return m

    def move(s, fn, light=None, flap=None):
        """fn(t) -> opening in degrees (0 closed, 100 open). light(t) -> watts of the light behind the door."""
        for f in s.sh.frames():
            t = s.sh.t(f)
            a = fn(t)
            [s.sh.R.put(e, f, None, QZ(sd * a)) for sd, e in s.half.items()]
            if light:
                s.sh.R.put(s.out.data, f, energy=float(light(t)))
            if flap:
                s.sh.R.put(s.flap, f, None, QX(-flap(t)))

    def slot(s):
        return s.at + V((s.slotx, -0.28, s.Z + s.slotz))
