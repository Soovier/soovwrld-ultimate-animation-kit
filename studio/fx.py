"""Effects: thousands of small pieces as one mesh, dust, shock rings, light beams, a selection box, a planet."""

from look import *


def quats(ax, an):
    ax = ax / (np.linalg.norm(ax, axis=1)[:, None] + 1e-9)
    return np.concatenate([np.cos(an / 2)[:, None], ax * np.sin(an / 2)[:, None]], 1)


def spin(q, v):
    """Turn points v (N,k,3) by quaternions q (N,4)."""
    w, u = q[:, None, :1], q[:, None, 1:]
    t = 2 * np.cross(np.broadcast_to(u, v.shape), v)
    return v + w * t + np.cross(np.broadcast_to(u, v.shape), t)


CUBE = (
    np.array([(x, y, z) for x in (-0.5, 0.5) for y in (-0.5, 0.5) for z in (-0.5, 0.5)]),
    [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)],
)
PETAL = (
    np.array([(0, -0.5, 0), (0.26, -0.12, 0.07), (0.30, 0.22, 0.12), (0, 0.46, 0.16), (-0.30, 0.22, 0.12), (-0.26, -0.12, 0.07), (0, 0.05, -0.02)]),
    [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)],
)
CARD = (np.array([(-0.5, 0, -0.5), (0.5, 0, -0.5), (0.5, 0, 0.5), (-0.5, 0, 0.5)]), [(0, 1, 2, 3)])


class Swarm:
    """N copies of one little shape in a single mesh. Call at(f, dt, ...) every frame; the velocity attribute gives real motion blur."""

    def __init__(s, name, n, shape=CUBE, mat=None, col=None, facing=False, **attr):
        P, F = shape
        s.n, s.k, s.P, s.facing = n, len(P), P, facing
        uv = None
        if shape is CARD:
            uv = np.tile([(0, 0), (1, 0), (1, 1), (0, 1)], (n, 1))
        FF = (np.concatenate([np.array(f) for f in F]).reshape(len(F), -1)[None] + (np.arange(n) * s.k)[:, None, None]).reshape(-1, len(F[0]))
        s.o = mesh(name, np.zeros((n * s.k, 3)), FF, mat, smooth=False, uv=uv, col=col, **{k: np.repeat(v, s.k) for k, v in attr.items()})
        s.v = s.o.data.attributes.new("velocity", "FLOAT_VECTOR", "POINT")
        s.fade = s.o.data.attributes.new("fade", "FLOAT", "POINT")
        s.last = None

    def at(s, pos, size, q=None, vel=None, fade=None, cam=None, stretch=None):
        """pos (N,3), size (N,) or (N,3), vel in metres per second."""
        z = np.asarray(size, float)
        z = np.broadcast_to(z, s.n)[:, None, None] if z.ndim < 2 else z[:, None, :]
        v = np.broadcast_to(s.P, (s.n, s.k, 3)) * z
        if s.facing and cam is not None:
            M = np.array(cam.matrix_world.to_3x3() if hasattr(cam, "matrix_world") else cam)
            v = v[:, :, 0:1] * M[:, 0] + v[:, :, 2:3] * M[:, 1] + v[:, :, 1:2] * M[:, 2]
        elif q is not None:
            v = spin(np.asarray(q, float), v)
        v = v + pos[:, None, :]
        me = s.o.data
        me.vertices.foreach_set("co", v.ravel())
        s.o.data.attributes["velocity"].data.foreach_set("vector", np.repeat(vel if vel is not None else np.zeros((s.n, 3)), s.k, 0).ravel())
        me.attributes["fade"].data.foreach_set("value", np.repeat(np.broadcast_to(1.0 if fade is None else fade, s.n), s.k).astype(float))
        me.update()


def puff_mat(name="Puff", color="ffe2c0", dens=0.55, lift=0.25, scale=1.0):
    """Dust card: soft edge, broken up by noise, lit by the scene. Uses the fade attribute."""
    m, n = new(name)
    uv = n("ShaderNodeTexCoord").outputs["UV"]
    x = n("ShaderNodeSeparateXYZ", {0: uv})
    dx, dy = (n.m("SUBTRACT", x.outputs[i], 0.5) for i in (0, 1))
    r = n.m("SQRT", n.m("ADD", n.m("MULTIPLY", dx, dx), n.m("MULTIPLY", dy, dy)))
    rnd = n("ShaderNodeAttribute", attribute_name="seed").outputs["Fac"]
    q = n.vm("ADD", uv, n("ShaderNodeCombineXYZ", {0: n.m("MULTIPLY", rnd, 17.0), 1: n.m("MULTIPLY", rnd, 31.0)}).outputs[0])
    nz = n.noise(q, 3.2 * scale, 4.0, 0.6, 0.4)
    a = n.step(n.m("ADD", n.m("MULTIPLY", r, 2.0), n.m("MULTIPLY", n.m("SUBTRACT", 0.5, nz), 1.5)), 1.0, 0.15)
    a = n.m("MULTIPLY", a, n.step(r, 0.5, 0.30))
    a = n.m("MULTIPLY", n.m("MULTIPLY", a, dens), n("ShaderNodeAttribute", attribute_name="fade").outputs["Fac"])
    sh = n(
        "ShaderNodeAddShader",
        {
            0: n("ShaderNodeMixShader", {0: 0.5, 1: n("ShaderNodeBsdfDiffuse", {0: color}), 2: n("ShaderNodeBsdfTranslucent", {0: color})}),
            1: n("ShaderNodeEmission", {0: color, 1: lift}),
        },
    )
    finish(n, sh, alpha=a)
    return m


class Dust:
    """Puffs with a life of their own: born at t0, drift with v, grow and fade. No simulation, so any frame can be rendered alone."""

    def __init__(s, name, p0, v0, t0, life, size, grow=2.2, mat=None, rise=0.4, drag=1.6, seed=0, col=None):
        n = len(p0)
        r = np.random.default_rng(seed)
        s.p, s.v = np.asarray(p0, float), np.asarray(v0, float)
        s.t0, s.life, s.size = (np.broadcast_to(x, n).astype(float) for x in (t0, life, size))
        s.grow, s.rise, s.drag = grow, rise, drag
        s.sw = Swarm(name, n, CARD, mat or puff_mat(name + "M"), facing=True, seed=r.random(n), col=col)
        s.sw.o.visible_shadow = False

    def at(s, t, cam):
        a = t - s.t0
        k = np.clip(a / s.life, 0, 1)
        on = (a >= 0) & (a < s.life)
        d = (1 - np.exp(-s.drag * np.maximum(a, 0))) / s.drag
        p = s.p + s.v * d[:, None]
        p[:, 2] += s.rise * np.maximum(a, 0)
        vel = s.v * np.exp(-s.drag * np.maximum(a, 0))[:, None]
        s.sw.at(
            p,
            np.where(on, s.size * (1 + s.grow * (1 - (1 - k) ** 2)), 0),
            vel=vel,
            fade=np.where(on, np.clip(k * 9, 0, 1) * (1 - k) ** 1.3, 0),
            cam=cam,
        )


def shell_mat(name, color, power=6.0, rim=3.0):
    """Force field: bright where you look along the surface, clear in the middle."""
    m, n = new(name)
    f = n.m("POWER", n("ShaderNodeLayerWeight", {"Blend": 0.5}).outputs["Facing"], rim)
    z = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeTexCoord").outputs["Object"]}).outputs[2]
    f = n.m("MULTIPLY", f, n.m("ADD", 0.15, n.step(z, 0.55, 0.0)))
    nz = n.noise(n("ShaderNodeTexCoord").outputs["Object"], 9.0, 4.0)
    e = n("ShaderNodeEmission", {0: color, 1: n.m("MULTIPLY", n.m("MULTIPLY", f, n.m("ADD", 0.5, nz)), n.val("POWER", power))})
    o = n("ShaderNodeOutputMaterial")
    n.t.links.new(n("ShaderNodeAddShader", {0: e, 1: n("ShaderNodeBsdfTransparent")}).outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


class Shock:
    """One tap: a dome and three rings that race over the ground. at(rec, f, radius, power 0..1)."""

    def __init__(s, at=(0, 0, 0.9), color="ff6ae0", core="ffffff", col=None):
        s.c = V(at)
        P, F = blob((1, 1, 1), (1, 1), 24, 72, lat=(0, 90))
        s.dm = shell_mat("Dome", color, 9.0)
        s.dome = glowing(mesh("dome", P, F, s.dm, col=col))
        s.rings = []
        a = np.linspace(0, 2 * np.pi, 97)[:-1]
        for i, (w, c, p, z) in enumerate(((0.16, core, 22.0, 0.0), (0.55, color, 9.0, 0.02), (1.0, "7b2bff", 3.0, 0.01))):
            o_, i_ = np.stack([np.cos(a), np.sin(a), 0 * a], -1), np.stack([np.cos(a) * (1 - w), np.sin(a) * (1 - w), 0 * a], -1)
            s.rings.append(
                (
                    glowing(
                        mesh(
                            f"ring{i}",
                            np.concatenate([o_, i_]),
                            grid(2, 96, True),
                            light_mat(f"Ring{i}", c, p, "edge"),
                            uv=np.concatenate([np.stack([a * 0, a * 0], -1), np.stack([a * 0, a * 0 + 1], -1)]),
                            col=col,
                            smooth=False,
                        )
                    ),
                    z,
                )
            )
        P, F = tube(np.stack([np.cos(np.linspace(0, 2 * np.pi, 97)), np.sin(np.linspace(0, 2 * np.pi, 97)), np.zeros(97)], -1), 0.012, 6, cap=False)
        s.hoop = glowing(mesh("hoop", P, F, light_mat("Hoop", core, 30.0), col=col))

    def put(s, R, f, r, k=1.0):
        r = max(r, 0.0001)
        R.put(s.dome, f, (s.c.x, s.c.y, 0), scale=r if k > 0.01 else 0.0001)
        for o, z in s.rings:
            R.put(o, f, (s.c.x, s.c.y, 0.06 + z * 3), scale=(r, r, 1) if k > 0.01 else 0.0001)
        R.put(s.hoop, f, (s.c.x, s.c.y, s.c.z), scale=(r * 0.97, r * 0.97, min(r, 12)) if k > 0.01 else 0.0001)

    def power(s, f, k):
        for m, p in [(s.dm, 9.0)] + [(o.data.materials[0], q) for (o, _), q in zip(s.rings, (22.0, 9.0, 3.0))] + [(s.hoop.data.materials[0], 30.0)]:
            x = m.node_tree.nodes["POWER"].outputs[0]
            x.default_value = p * k
            x.keyframe_insert("default_value", frame=f)


def beam(name, a, b, ra, rb, color="ffd8a0", power=1.2, col=None):
    """A soft shaft of light between two points."""
    m, n = new(name + "M")
    f = n.m("POWER", n.m("SUBTRACT", 1.0, n("ShaderNodeLayerWeight", {"Blend": 0.5}).outputs["Facing"], clamp=True), 2.2)
    v = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeTexCoord").outputs["UV"]}).outputs[1]
    e = n(
        "ShaderNodeEmission",
        {0: color, 1: n.m("MULTIPLY", n.m("MULTIPLY", f, n.m("MULTIPLY", n.step(v, 0.0, 0.25), n.step(v, 1.0, 0.55))), n.val("POWER", power))},
    )
    o = n("ShaderNodeOutputMaterial")
    n.t.links.new(n("ShaderNodeAddShader", {0: e, 1: n("ShaderNodeBsdfTransparent")}).outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE"
    t = np.linspace(0, 1, 12)
    P, F = tube(np.outer(1 - t, a) + np.outer(t, b), lerp(ra, rb, t), 40, cap=False)
    return glowing(mesh(name, P, F, m, uv=np.stack([np.tile(np.linspace(0, 1, 40), 12), np.repeat(t, 40)], -1), col=col))


def selection(name, lo, hi, color="38b6ff", w=0.012, col=None):
    """The box you see around a thing you clicked: twelve glowing edges and round handles."""
    lo, hi = np.array(lo, float), np.array(hi, float)
    L = np.linalg.norm(hi - lo) * w
    parts = []
    c = [(lo[0] if i & 1 else hi[0], lo[1] if i & 2 else hi[1], lo[2] if i & 4 else hi[2]) for i in range(8)]
    for i in range(8):
        for b in (1, 2, 4):
            if not i & b:
                parts.append(tube([c[i], c[i | b]], L * 0.38, 6))
    for ax in range(3):
        for e in (lo, hi):
            p = (lo + hi) / 2
            p[ax] = e[ax]
            parts.append(blob((L * 1.7,) * 3, (1, 1), 10, 16, c=p))
    return glowing(mesh(name, *join(parts), light_mat(name + "M", color, 7.0), col=col))


# ------------------------------------------------------------------ a planet for the "it went around the world" shot
def planet(col=None, ring="ff6ae0"):
    """Radius 1. Value nodes: RING (angle of the wave, 0 to pi)."""
    m, n = new("Planet")
    g = n("ShaderNodeNewGeometry")
    P = n("ShaderNodeTexCoord").outputs["Object"]
    c = n.noise(P, 1.5, 9.0, 0.58, 0.3)
    land = n.step(c, 0.50, 0.515)
    d = n.noise(P, 6.0, 6.0)
    z = n.m("ABSOLUTE", n("ShaderNodeSeparateXYZ", {0: P}).outputs[2])
    lc = n.ramp(n.m("ADD", n.m("MULTIPLY", d, 0.5), n.m("MULTIPLY", c, 0.55)), ((0.30, "d8b878"), (0.5, "6a9a4a"), (0.72, "35682e"), (0.9, "e8e4ea")))
    lc = n.mix(n.step(n.m("ADD", z, n.m("MULTIPLY", d, 0.15)), 0.88, 0.96), lc, "f4f6ff")
    sea = n.mix(n.step(c, 0.36, 0.50), "0a2a78", "2a7ad0")
    b = n.mix(land, sea, lc)
    cl = n.step(n.noise(n("ShaderNodeMapping", {0: P, "Scale": (1, 1, 1.9)}).outputs[0], 2.6, 9.0, 0.6, 0.8), 0.53, 0.68)
    b = n.mix(n.m("MULTIPLY", cl, 0.92), b, "ffffff")
    fr = n.m("POWER", n("ShaderNodeLayerWeight", {"Blend": 0.5}).outputs["Facing"], 3.0)
    an = n.m(
        "ARCCOSINE",
        n.m(
            "MINIMUM",
            n(
                "ShaderNodeVectorMath",
                {0: n("ShaderNodeVectorMath", {0: P}, operation="NORMALIZE").outputs[0], 1: tuple(V((-0.10, -0.80, 0.58)).normalized())},
                operation="DOT_PRODUCT",
            ).outputs["Value"],
            0.99999,
        ),
    )
    R_ = n.val("RING", 0.1)
    x = n.m("SUBTRACT", R_, an)
    wv = n.m(
        "ADD",
        n.m("MULTIPLY", n.m("EXPONENT", n.m("MULTIPLY", n.m("ABSOLUTE", x), -70.0)), 26.0),
        n.m("MULTIPLY", n.m("MULTIPLY", n.m("EXPONENT", n.m("MULTIPLY", x, -5.0)), n.m("GREATER_THAN", x, 0.0)), 1.1),
    )
    city = n.m("MULTIPLY", n.m("MULTIPLY", n.step(n.noise(P, 60.0, 2.0), 0.62, 0.70), land), n.step(n.noise(P, 7.0, 2.0), 0.5, 0.6))
    sh = n(
        "ShaderNodeBsdfPrincipled",
        {
            "Base Color": b,
            "Roughness": n.mix(n.m("MAXIMUM", land, cl), 0.22, 0.8, "FLOAT"),
            "Normal": n(
                "ShaderNodeBump", {"Strength": 0.5, "Distance": 0.02, "Height": n.m("ADD", n.m("MULTIPLY", c, land), n.m("MULTIPLY", cl, 0.4))}
            ).outputs[0],
        },
    )
    e = n("ShaderNodeEmission", {0: ring, 1: wv})
    e2 = n("ShaderNodeEmission", {0: "6ab8ff", 1: n.m("MULTIPLY", fr, 1.4)})
    o = n("ShaderNodeOutputMaterial")
    n.t.links.new(n("ShaderNodeAddShader", {0: n("ShaderNodeAddShader", {0: sh, 1: e}), 1: e2}).outputs[0], o.inputs[0])
    pl = mesh("planet", *blob((1, 1, 1), (1, 1), 64, 128), m, col=col)
    a = np.linspace(0, 2 * np.pi, 97)
    am = light_mat("Atmo", "5aa8ff", 1.5, "edge")
    return pl, m.node_tree.nodes["RING"].outputs[0]


def stars(density=140.0, neb=("050312", "34146e", "8a2a8a"), power=1.0):
    W = bpy.data.worlds.new("Space")
    bpy.context.scene.world = W
    W.use_nodes = True
    n = NT(W.node_tree)
    d = n("ShaderNodeTexCoord").outputs["Generated"]
    L = n.ramp(n.m("ADD", n.m("MULTIPLY", n.noise(d, 2.2, 7.0, 0.6, 0.6), 1.5), -0.28), ((0.30, neb[0]), (0.62, neb[1]), (0.95, neb[2])))
    for s, r in ((density, 0.10), (density * 2.3, 0.08)):
        v = n("ShaderNodeTexVoronoi", {"Vector": d, "Scale": s})
        k = n.m(
            "MULTIPLY", n.step(v.outputs["Distance"], r, r * 0.3), n.m("POWER", n("ShaderNodeSeparateColor", {0: v.outputs["Color"]}).outputs[0], 5.0)
        )
        L = n(
            "ShaderNodeVectorMath", {0: L, 1: n("ShaderNodeVectorMath", {0: (5, 4.8, 5.6), 3: k}, operation="SCALE").outputs[0]}, operation="ADD"
        ).outputs[0]
    n.put(n("ShaderNodeOutputWorld").inputs[0], n("ShaderNodeBackground", {0: L, 1: power}))
    W.cycles.sampling_method = "NONE"
    haze("000000", 1e6, 1e6, 0.0)
