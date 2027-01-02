"""The look. Geometry helpers, materials, sky, light and the key recorder.

Everything is built in metres. Characters face -Y. Colors are sRGB hex, like in any paint program.
"""

import bpy, math, os
import numpy as np
from mathutils import Matrix, Vector as V, Euler, Quaternion as Q

HERE = os.path.dirname(os.path.abspath(__file__))
PICTURES = [os.path.join(HERE, "tex")]  # folders that are searched for pictures, a film puts its own tex/ folder in front


def pic(name):
    """Full path of a picture, no matter which folder it is in."""
    for d in PICTURES:
        if os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    raise FileNotFoundError(f"{name} is in none of these folders: {PICTURES}")


clamp = lambda x, a=0.0, b=1.0: min(b, max(a, x))
lerp = lambda a, b, t: a + (b - a) * t


def ss(x, a=0.0, b=1.0):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)  # smooth step


def out(x, a=0.0, b=1.0, p=3):
    return 1 - (1 - clamp((x - a) / (b - a))) ** p  # fast, then settles


def inn(x, a=0.0, b=1.0, p=3):
    return clamp((x - a) / (b - a)) ** p  # slow, then fast


def wob(t, s=0.0):
    return 0.6 * math.sin(6.2832 * (0.31 * t + s * 0.37)) + 0.4 * math.sin(6.2832 * (0.73 * t + s * 0.81))  # never repeats


def jolt(t, k=7.0, f=9.0):
    return 0.0 if t < 0 else math.exp(-k * t) * math.cos(6.2832 * f * t)  # shake that dies out


def lin(h):
    if not isinstance(h, str):
        return tuple(h)[:3]
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def rot(x=0, y=0, z=0):
    return Euler((-math.radians(x), math.radians(y), math.radians(z)), "XYZ").to_quaternion()


# ------------------------------------------------------------------ geometry
def mesh(name, P, F, m=None, smooth=True, uv=None, col=None, parent=None, **attr):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in P], [], [tuple(map(int, f)) for f in F])
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap")
        idx = np.zeros(len(me.loops), int)
        me.loops.foreach_get("vertex_index", idx)
        lay.data.foreach_set("uv", np.asarray(uv, float)[idx].ravel())
    for k, v in attr.items():
        a = me.attributes.new(k, "FLOAT", "POINT")
        a.data.foreach_set("value", np.broadcast_to(np.asarray(v, float), len(P)).copy())
    o = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(o)
    for q in (m if isinstance(m, (list, tuple)) else [m] if m else []):
        me.materials.append(q)
    if parent:
        o.parent = parent
    return o


def grid(nu, nv, wrap=False):
    return [
        (i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j)
        for i in range(nu - 1)
        for j in range(nv if wrap else nv - 1)
    ]


def spow(x, p):
    return np.sign(x) * np.abs(x) ** p


def blob(r, e=(0.6, 0.6), nu=22, nv=36, lat=(-90, 90), c=(0, 0, 0)):
    """Rounded box. e near 1 is a ball, near .3 a box."""
    u = np.radians(np.linspace(lat[0], lat[1], nu))
    v = np.linspace(0, 2 * np.pi, nv, endpoint=False)
    A, B = np.meshgrid(u, v, indexing="ij")
    return np.stack(
        [r[0] * spow(np.cos(A), e[0]) * spow(np.cos(B), e[1]), r[1] * spow(np.cos(A), e[0]) * spow(np.sin(B), e[1]), r[2] * spow(np.sin(A), e[0])], -1
    ).reshape(-1, 3) + np.array(c), grid(nu, nv, True)


def tube(P, R, seg=14, cap=True, flat=1.0):
    P = np.asarray(P, float)
    n = len(P)
    R = np.broadcast_to(R, n)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    up = np.array([0, 1.0, 0]) if abs(T[0][1]) < 0.9 else np.array([1.0, 0, 0])
    O = []
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    X = np.cross(up, T[0])
    X /= np.linalg.norm(X)
    for i in range(n):
        X = X - T[i] * X.dot(T[i])
        X /= np.linalg.norm(X) + 1e-9
        Y = np.cross(T[i], X)
        O.append(P[i] + R[i] * (np.cos(a)[:, None] * X + flat * np.sin(a)[:, None] * Y))
    F = grid(n, seg, True)
    if cap:
        F += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    return np.concatenate(O), F


def join(parts):
    P, F, k = [], [], 0
    for v, f in parts:
        P.append(np.asarray(v))
        F += [tuple(i + k for i in q) for q in f]
        k += len(v)
    return np.concatenate(P), F


_BOX = {}


def rbox(size, r=0.04, c=(0, 0, 0), seg=3, top=1.0, rx=0, ry=0, rz=0):
    """A box with round edges. top < 1 makes the upper end narrower."""
    k = (tuple(round(q, 4) for q in size), r, seg)
    if k not in _BOX:
        import bmesh

        b = bmesh.new()
        bmesh.ops.create_cube(b, size=1.0)
        for v in b.verts:
            v.co = V([a * s for a, s in zip(v.co, size)])
        if r:
            bmesh.ops.bevel(b, geom=b.edges[:], offset=r, segments=seg, profile=0.5, affect="EDGES")
        b.verts.index_update()
        _BOX[k] = (np.array([v.co for v in b.verts]), [tuple(v.index for v in f.verts) for f in b.faces])
        b.free()
    P, F = _BOX[k]
    P = P.copy()
    t = P[:, 2] / size[2] + 0.5
    P[:, :2] *= (1 + (top - 1) * t)[:, None]
    if rx or ry or rz:
        P = P @ np.array(Euler([math.radians(q) for q in (rx, ry, rz)]).to_matrix()).T
    return P + np.array(c), F


def prism(poly, d, bevel=0, **k):
    """Flat outline in x,z pushed out along y by d."""
    n = len(poly)
    P = [(x, -d / 2, z) for x, z in poly] + [(x, d / 2, z) for x, z in poly]
    F = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    return np.array(P, float), F


# ------------------------------------------------------------------ materials
class NT:
    """Tiny node writer: n('ShaderNodeTexNoise', {'Scale': 3}) returns the node, sockets can be passed as values."""

    def __init__(s, tree):
        s.t = tree
        tree.nodes.clear()

    def __call__(s, kind, _in=None, **kw):
        n = s.t.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        for k, v in (_in or {}).items():
            s.put(n.inputs[k], v)
        return n

    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            s.t.links.new(v, sock)
        elif isinstance(v, bpy.types.Node):
            s.t.links.new(v.outputs[0], sock)
        else:
            sock.default_value = (*lin(v), 1) if isinstance(v, str) else v

    def m(s, op, a, b=0.0, c=0.0, clamp=False):
        return s("ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op, use_clamp=clamp).outputs[0]

    def vm(s, op, a, b=(0, 0, 0)):
        return s("ShaderNodeVectorMath", {0: a, 1: b}, operation=op).outputs[0]

    def step(s, x, a, b):
        return s("ShaderNodeMapRange", {0: x, 1: a, 2: b}, interpolation_type="SMOOTHSTEP").outputs[0]

    def ramp(s, x, stops, interp="EASE"):
        n = s("ShaderNodeValToRGB", {0: x})
        e = n.color_ramp
        e.interpolation = interp
        while len(e.elements) < len(stops):
            e.elements.new(0.5)
        for q, (p, c) in zip(e.elements, stops):
            q.position = p
            q.color = (*lin(c), 1)
        return n.outputs[0]

    def mix(s, f, a, b, kind="RGBA", blend="MIX"):
        n = s("ShaderNodeMix", data_type=kind, blend_type=blend)
        i = {"RGBA": (0, 6, 7, 2), "FLOAT": (0, 2, 3, 0)}[kind]
        for k, v in zip(i[:3], (f, a, b)):
            s.put(n.inputs[k], v)
        return n.outputs[i[3]]

    def noise(s, vec, scale, detail=3.0, rough=0.5, dist=0.0):
        return s("ShaderNodeTexNoise", {"Vector": vec, "Scale": scale, "Detail": detail, "Roughness": rough, "Distortion": dist}).outputs[0]

    def val(s, name, v=0.0):
        n = s("ShaderNodeValue")
        n.name = name
        n.outputs[0].default_value = v
        return n.outputs[0]


def air():
    """Distance haze, shared by every material. HAZE_D is where it starts, HAZE_L how fast it fills."""
    g = bpy.data.node_groups.get("AIR")
    if g:
        return g
    g = bpy.data.node_groups.new("AIR", "ShaderNodeTree")
    g.interface.new_socket("In", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Out", in_out="OUTPUT", socket_type="NodeSocketShader")
    n = NT(g)
    i = n("NodeGroupInput")
    o = n("NodeGroupOutput")
    col = n("ShaderNodeRGB")
    col.name = "HAZE_C"
    col.outputs[0].default_value = (0.6, 0.4, 0.3, 1)
    d = n("ShaderNodeCameraData").outputs["View Distance"]
    lp = n("ShaderNodeLightPath")
    f = n.m(
        "SUBTRACT",
        1.0,
        n.m("EXPONENT", n.m("MULTIPLY", n.m("DIVIDE", n.m("MAXIMUM", n.m("SUBTRACT", d, n.val("HAZE_D", 12.0)), 0.0), n.val("HAZE_L", 90.0)), -1.0)),
    )
    z = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeNewGeometry").outputs["Position"]}).outputs[2]
    low = n.m("SUBTRACT", 1.0, n.m("MULTIPLY", n.step(z, 0.0, n.val("HAZE_H", 120.0)), 0.75))
    f = n.m("MULTIPLY", n.m("MULTIPLY", n.m("MULTIPLY", f, n.val("HAZE_A", 0.9)), low), lp.outputs["Is Camera Ray"])
    x = n("ShaderNodeMixShader", {0: f, 1: i.outputs[0], 2: n("ShaderNodeEmission", {0: col}).outputs[0]})
    g.links.new(x.outputs[0], o.inputs[0])
    return g


def haze(color, start=12.0, length=90.0, amount=0.9, height=120.0):
    N = air().nodes
    N["HAZE_C"].outputs[0].default_value = (*lin(color), 1)
    for k, v in (("HAZE_D", start), ("HAZE_L", length), ("HAZE_A", amount), ("HAZE_H", height)):
        N[k].outputs[0].default_value = v


def new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, NT(m.node_tree)


def finish(n, sh, disp=None, alpha=None):
    if alpha is not None:
        sh = n("ShaderNodeMixShader", {0: alpha, 1: n("ShaderNodeBsdfTransparent"), 2: sh})
    o = n("ShaderNodeOutputMaterial")
    n.t.links.new(n("ShaderNodeGroup", {}, node_tree=air()).outputs[0], o.inputs[0])
    g = [q for q in n.t.nodes if q.type == "GROUP"][-1]
    n.put(g.inputs[0], sh)


def paint(
    name, color, rough=0.45, metal=0.0, cloth=0.0, weave=0.0, grime=0.12, coat=0.0, glow=None, bump=0.0, bscale=9.0, scale=1.0, sheen=0.0, vary=0.0
):
    """One material for almost everything. cloth = soft folds, weave = knitted threads, grime = darker patches."""
    m, n = new(name)
    tc = n("ShaderNodeTexCoord").outputs["Object"]
    tc = n.vm("SCALE", tc) if False else tc
    big = n.noise(tc, 3.2 * scale, 4.0, 0.55)
    c = n.mix(n.m("MULTIPLY", n.step(big, 0.42, 0.68), grime), color, tuple(q * 0.35 for q in lin(color)) + (1,))
    if vary:
        c = n(
            "ShaderNodeHueSaturation",
            {"Hue": 0.5, "Value": n.m("ADD", 1 - vary / 2, n.m("MULTIPLY", n("ShaderNodeObjectInfo").outputs["Random"], vary)), "Color": c},
        ).outputs[0]
    h = None
    if cloth:
        st = n("ShaderNodeMapping", {0: tc, "Rotation": (0.5, 0.3, 0.4), "Scale": (2.2 * scale, 5.5 * scale, 1.4 * scale)}).outputs[0]
        h = n.m("MULTIPLY", n.noise(st, 1.6, 2.5, 0.45, 1.1), cloth)
    if weave:
        w = n("ShaderNodeTexWave", {"Vector": tc, "Scale": 60.0 * scale, "Distortion": 1.2, "Detail": 1.0}, bands_direction="X").outputs[1]
        w2 = n("ShaderNodeTexWave", {"Vector": tc, "Scale": 85.0 * scale, "Distortion": 1.5}, bands_direction="Z").outputs[1]
        k = n.m("MULTIPLY", n.m("MULTIPLY", w, w2), weave * 0.12)
        h = n.m("ADD", h, k) if h is not None else k
        c = n.mix(n.m("MULTIPLY", n.m("SUBTRACT", 1.0, n.m("MULTIPLY", w, w2)), 0.35 * weave), c, tuple(q * 0.45 for q in lin(color)) + (1,))
    if bump:
        k = n.m("MULTIPLY", n.noise(tc, bscale * scale, 5.0, 0.6), bump)
        h = n.m("ADD", h, k) if h is not None else k
    i = {
        "Base Color": c,
        "Roughness": n.m("ADD", rough - 0.08, n.m("MULTIPLY", big, 0.16)),
        "Metallic": metal,
        "Coat Weight": coat,
        "Coat Roughness": 0.15,
        "Sheen Weight": sheen,
    }
    if h is not None:
        i["Normal"] = n("ShaderNodeBump", {"Strength": 0.8, "Distance": 0.02 / scale, "Height": h}).outputs[0]
    if glow:
        i["Emission Color"] = glow[0]
        i["Emission Strength"] = glow[1]
    finish(n, n("ShaderNodeBsdfPrincipled", i))
    return m


def light_mat(name, color, power=5.0, alpha=None):
    m, n = new(name)
    s = n.val("POWER", power)
    e = n("ShaderNodeEmission", {0: color, 1: s})
    o = n("ShaderNodeOutputMaterial")
    if alpha == "soft":  # a card that fades to its border
        uv = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeTexCoord").outputs["UV"]})
        x, y = (n.m("SUBTRACT", uv.outputs[i], 0.5) for i in (0, 1))
        r = n.m("SQRT", n.m("ADD", n.m("MULTIPLY", x, x), n.m("MULTIPLY", y, y)))
        e = n("ShaderNodeEmission", {0: color, 1: n.m("MULTIPLY", n.m("POWER", n.m("SUBTRACT", 1.0, n.m("MULTIPLY", r, 2.0), clamp=True), 2.4), s)})
    if alpha == "edge":  # bright on one side (v=0), gone on the other
        v = n("ShaderNodeSeparateXYZ", {0: n("ShaderNodeTexCoord").outputs["UV"]}).outputs[1]
        e = n("ShaderNodeEmission", {0: color, 1: n.m("MULTIPLY", n.m("POWER", n.m("SUBTRACT", 1.0, v, clamp=True), 2.2), s)})
    n.t.links.new((n("ShaderNodeAddShader", {0: e, 1: n("ShaderNodeBsdfTransparent")}) if alpha else e).outputs[0], o.inputs[0])
    m.cycles.emission_sampling = "NONE" if alpha else "AUTO"
    return m


def glowing(o):
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    return o


# ------------------------------------------------------------------ sky, sun, camera
MOODS = {  # low, mid, high sky, cloud dark, cloud light, haze, sun color, sun power, sky power
    "gold": dict(
        low="ffb070", mid="ff9a6e", high="5a78c8", cd="b06a78", cl="ffd9a8", haze="f0a06c", sun="ffc07c", power=5.2, fill=1.05, cover=0.50, vortex=0.0
    ),
    "storm": dict(
        low="8a5cff", mid="3a1c86", high="120636", cd="1c0c4a", cl="9a6cff", haze="3c2090", sun="c8a8ff", power=2.6, fill=0.42, cover=0.40, vortex=1.0
    ),
    "doom": dict(
        low="ff7a2a", mid="a01c2c", high="1c0618", cd="24060f", cl="ff5a24", haze="8c2418", sun="ff8a4a", power=2.4, fill=0.34, cover=0.36, vortex=1.0
    ),
    "day": dict(
        low="ffe2b8", mid="8fc4f4", high="2f6fd8", cd="b8c4e4", cl="ffffff", haze="c4d8f0", sun="fff0d4", power=5.0, fill=0.75, cover=0.54, vortex=0.0
    ),
}


def world(mood="gold", eye=(0, -1, 0.35), hole=0.0, clouds=2.3, **over):
    """Sky painted straight into the world: gradient, two-tone clouds and, for storms, a whirl around the direction 'eye'."""
    p = dict(MOODS[mood])
    p.update(over)
    W = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = W
    W.use_nodes = True
    n = NT(W.node_tree)
    d = n("ShaderNodeVectorMath", {0: n("ShaderNodeTexCoord").outputs["Generated"]}, operation="NORMALIZE").outputs[0]
    T = n.val("TIME")
    e = V(eye).normalized()
    dot = n("ShaderNodeVectorMath", {0: d, 1: tuple(e)}, operation="DOT_PRODUCT").outputs["Value"]
    r = n.m("ARCCOSINE", n.m("MINIMUM", dot, 0.99999))
    r.node.name = "R"
    q = d
    if p["vortex"]:
        a = n.m("ADD", n.m("DIVIDE", 1.5, n.m("ADD", r, 0.22)), n.m("MULTIPLY", T, 0.10))
        q = n("ShaderNodeVectorRotate", {"Vector": d, "Center": (0, 0, 0), "Axis": tuple(e), "Angle": a}, rotation_type="AXIS_ANGLE").outputs[0]
        q = n.vm("MULTIPLY", q, (1.15, 1.15, 1.15))
    else:
        q = n("ShaderNodeMapping", {0: d, "Location": (0, 0, 0), "Scale": (1, 1, 2.8)}).outputs[0]
        q = n.vm("ADD", q, n("ShaderNodeCombineXYZ", {0: n.m("MULTIPLY", T, 0.006)}).outputs[0])
    z = n("ShaderNodeSeparateXYZ", {0: d}).outputs[2]
    c = n.ramp(n.m("MAXIMUM", z, 0.0), ((0, p["low"]), (0.20, p["mid"]), (0.72, p["high"])))
    nz = n.noise(q, clouds, 7.0, 0.56, 0.35)
    shade = n.noise(n.vm("ADD", q, (0.05, 0.02, 0.09)), clouds, 7.0, 0.56, 0.35)
    k = n.step(nz, p["cover"], p["cover"] + 0.14)
    lit = n.step(n.m("SUBTRACT", nz, shade), -0.035, 0.05)
    cc = n.mix(lit, p["cd"], p["cl"])
    c = n.mix(n.m("MULTIPLY", k, 0.92), c, cc)
    if p["vortex"]:  # light pours out of the middle of the whirl
        core = n.m("EXPONENT", n.m("MULTIPLY", r, -7.0))
        c = n.mix(n.m("MULTIPLY", core, n.val("CORE", 1.0), clamp=True), c, p.get("core", p["cl"]))
        HO = n.val("HOLE", hole)
        edge = n.m("ADD", HO, n.m("MULTIPLY", n.m("SUBTRACT", nz, 0.5), n.m("MULTIPLY", HO, 0.8)))
        inside = n.m("MULTIPLY", n.m("SUBTRACT", 1.0, n.step(r, n.m("MULTIPLY", edge, 0.86), edge)), n.m("GREATER_THAN", HO, 0.001))
        st = n("ShaderNodeTexVoronoi", {"Vector": d, "Scale": 90.0})
        star = n.m("LESS_THAN", st.outputs["Distance"], 0.09)
        neb = n.noise(d, 5.0, 4.0)
        sp = n.mix(star, n.mix(n.step(neb, 0.45, 0.7), "04020e", p.get("neb", "2a1466")), "ffffff")
        c = n.mix(inside, c, sp)
        rim = n.m("EXPONENT", n.m("MULTIPLY", n.m("ABSOLUTE", n.m("SUBTRACT", r, edge)), -60.0))
        c = n(
            "ShaderNodeVectorMath",
            {
                0: c,
                1: n(
                    "ShaderNodeVectorMath",
                    {0: tuple(3 * q for q in lin(p["cl"])), 3: n.m("MULTIPLY", rim, n.m("GREATER_THAN", HO, 0.001))},
                    operation="SCALE",
                ).outputs[0],
            },
            operation="ADD",
        ).outputs[0]
    lp = n("ShaderNodeLightPath").outputs["Is Camera Ray"]
    flat = n.ramp(n.m("MAXIMUM", z, 0.0), ((0, p["low"]), (0.25, p["mid"]), (0.8, p["high"])))
    b1 = n("ShaderNodeBackground", {0: c, 1: n.val("SKY", 1.0)})
    b2 = n("ShaderNodeBackground", {0: flat, 1: n.val("FILL", p["fill"])})
    o = n("ShaderNodeOutputWorld")
    n.put(o.inputs[0], n("ShaderNodeMixShader", {0: lp, 1: b2, 2: b1}))
    W.cycles.sampling_method = "NONE"
    haze(p["haze"])
    return p


def sun(az=60, el=20, color="ffbe7a", power=4.5, soft=1.2, name="Sun"):
    """az: 0 is behind the hero (+Y), 90 to the hero's left (+X), 180 behind the camera."""
    L = bpy.data.lights.new(name, "SUN")
    L.energy = power
    L.color = lin(color)
    L.angle = math.radians(soft)
    o = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(o)
    a, e = math.radians(az), math.radians(el)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = V((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))).to_track_quat("Z", "Y")
    return o


def area(name, loc, to, size, color, power):
    L = bpy.data.lights.new(name, "AREA")
    L.size = size
    L.color = lin(color)
    L.energy = power
    o = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = (V(to) - V(loc)).to_track_quat("-Z", "Y")
    return o


def lamp(name, loc, color, power, r=0.1):
    L = bpy.data.lights.new(name, "POINT")
    L.shadow_soft_size = r
    L.color = lin(color)
    L.energy = power
    o = bpy.data.objects.new(name, L)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def camera():
    c = bpy.data.cameras.new("Cam")
    c.clip_end = 4000
    c.clip_start = 0.02
    c.sensor_fit = "VERTICAL"
    c.sensor_height = 36
    o = bpy.data.objects.new("Cam", c)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    o.rotation_mode = "QUATERNION"
    return o


def look(at, to, roll=0.0):
    d = V(to) - V(at)
    return (d.to_track_quat("-Z", "Y").to_matrix() @ Matrix.Rotation(math.radians(roll), 3, "Z")).to_quaternion()


# ------------------------------------------------------------------ recorder: write whole animations in one go, so motion blur is real
class Rec:
    def __init__(s):
        s.d = {}

    def put(s, o, f, loc=None, q=None, scale=None, **data):
        D = s.d.setdefault(o, {})
        for k, v in (("location", loc), ("rotation_quaternion", q), ("scale", (scale,) * 3 if isinstance(scale, (int, float)) else scale)):
            if v is not None:
                D.setdefault(k, []).append((f, tuple(v)))
        for k, v in data.items():
            D.setdefault(k, []).append((f, (float(v),)))

    def write(s):
        for o, D in s.d.items():
            if "rotation_quaternion" in D:
                o.rotation_mode = "QUATERNION"
                q0 = None
                L = []
                for f, q in D["rotation_quaternion"]:
                    q = Q(q)
                    if q0 is not None and q.dot(q0) < 0:
                        q = -q
                    q0 = q
                    L.append((f, tuple(q)))
                D["rotation_quaternion"] = L
            act = bpy.data.actions.new(o.name)
            sl = act.slots.new(o.id_type, o.name)
            st = act.layers.new("L").strips.new(type="KEYFRAME")
            bag = st.channelbag(sl, ensure=True)
            o.animation_data_create()
            o.animation_data.action = act
            o.animation_data.action_slot = sl
            for k, L in D.items():
                A = np.array([[f, *v] for f, v in L], float)
                n = len(A)
                if n > 2 and np.ptp(A[:, 1:], axis=0).max() < 1e-7:
                    A = A[:1]
                    n = 1
                for i in range(A.shape[1] - 1):
                    c = bag.fcurves.new(k, index=i) if k in ("location", "rotation_quaternion", "scale") else bag.fcurves.new(k)
                    c.keyframe_points.add(n)
                    c.keyframe_points.foreach_set("co", A[:, [0, i + 1]].ravel())
                    c.keyframe_points.foreach_set("interpolation", [1] * n)
                    c.update()
            for k, L in D.items():
                if k in ("location", "rotation_quaternion", "scale"):
                    setattr(o, k, L[0][1])


# ------------------------------------------------------------------ scene and render settings
def scene(w=1080, h=1920, pct=75, spp=24, fps=30, blur=0.5):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    r = S.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = w, h, pct, fps
    r.use_persistent_data = True
    r.use_motion_blur = blur > 0
    r.motion_blur_shutter = max(blur, 0.01)
    r.motion_blur_position = "CENTER"
    c = S.cycles
    c.samples = spp
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.04
    c.adaptive_min_samples = 8
    c.max_bounces = 5
    c.diffuse_bounces = 2
    c.glossy_bounces = 2
    c.transmission_bounces = 3
    c.volume_bounces = 0
    c.transparent_max_bounces = 96
    c.sample_clamp_indirect = 3.0
    c.caustics_reflective = c.caustics_refractive = False
    c.blur_glossy = 1.0
    c.use_denoising = True
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "FAST"
    S.view_settings.view_transform = "AgX"
    S.view_settings.look = "AgX - Medium High Contrast"
    p = bpy.context.preferences.addons["cycles"].preferences
    kind = "CPU"
    for k in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            p.compute_device_type = k
        except TypeError:
            continue
        p.refresh_devices()
        if any(d.type == k for d in p.devices):
            kind = k
            break
    for d in p.devices:
        d.use = d.type == kind
    c.device = "CPU" if kind == "CPU" else "GPU"
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_use_gpu = kind != "CPU"
    print("RENDER DEVICE", kind, [d.name for d in p.devices if d.use], flush=True)
    return S
