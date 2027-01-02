"""The cast of Return To Sender: two night couriers made of separate rounded blocks, like toys. Nothing is skinned, so nothing can melt.
Hair, scarf, coat and bag swing by themselves: springs and chains look at how the head and the body move."""

import bpy, math, os
import numpy as np
from mathutils import Matrix, Vector as V, Quaternion as Q
from look import *
from faces import EYES, MOUTHS

J = {
    "Hips": (0, 0, 0.50),
    "Chest": (0, 0, 0.67),
    "Neck": (0, 0, 1.06),
    "Head": (0, 0, 1.08),
    "L_Shoulder": (0.375, 0, 0.975),
    "L_Elbow": (0.39, 0, 0.775),
    "L_Wrist": (0.395, 0, 0.585),
    "L_Hip": (0.142, 0, 0.50),
    "L_Knee": (0.146, 0, 0.285),
    "L_Ankle": (0.148, 0, 0.085),
}
for k in list(J):
    if k[:2] == "L_":
        J["R_" + k[2:]] = (-J[k][0],) + J[k][1:]
PAR = {"Chest": "Hips", "Neck": "Chest", "Head": "Neck"}
for s in "LR":
    PAR.update(
        {
            f"{s}_Shoulder": "Chest",
            f"{s}_Elbow": f"{s}_Shoulder",
            f"{s}_Wrist": f"{s}_Elbow",
            f"{s}_Hip": "Hips",
            f"{s}_Knee": f"{s}_Hip",
            f"{s}_Ankle": f"{s}_Knee",
        }
    )
ORDER = ["Hips", "Chest", "Neck", "Head"] + [f"{s}_{b}" for s in "LR" for b in ("Shoulder", "Elbow", "Wrist", "Hip", "Knee", "Ankle")]
HC = np.array([0, 0, 0.262])
HR = np.array([0.290, 0.262, 0.262])
HE = (0.42, 0.56)
H0 = HC + np.array(J["Head"])  # head centre, half size, roundness
SPINE = ("Hips", "Chest", "Neck", "Head")


def bend(b, v):
    return v if isinstance(v, Q) else rot(-v[0] if b in SPINE else v[0], v[1], v[2])  # x = forward for every joint


QZ = lambda a: Q((0, 0, 1), math.radians(a))
QY = lambda a: Q((0, 1, 0), math.radians(a))
QX = lambda a: Q((1, 0, 0), math.radians(a))


def reach(pose, side, target, pole=(0, 0.4, -1), legs=False):
    """Puts a wrist (or ankle) on a point given in the body's own space and returns the two joint turns for it."""
    a, b, c = ("Hip", "Knee", "Ankle") if legs else ("Shoulder", "Elbow", "Wrist")
    A, B, C = (V(J[f"{side}_{k}"]) for k in (a, b, c))
    q = lambda k: bend(k, pose.get(k, (0, 0, 0)))
    H = V(J["Hips"])
    M = Matrix.Translation(H + V(pose.get("drop", (0, 0, 0)))) @ q("Hips").to_matrix().to_4x4() @ Matrix.Translation(-H)
    if not legs:
        Cc = V(J["Chest"])
        M = M @ Matrix.Translation(Cc) @ q("Chest").to_matrix().to_4x4() @ Matrix.Translation(-Cc)
    T = M.inverted() @ V(target)
    po = (M.to_3x3().inverted() @ V(pole)).normalized()
    l1, l2 = (B - A).length, (C - B).length
    D = T - A
    dist = min(max(D.length, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.999)
    D = D.normalized()
    po = (po - D * po.dot(D)).normalized()
    ca = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    el = A + D * l1 * ca + po * l1 * math.sqrt(max(0, 1 - ca * ca))
    wr = A + D * dist
    n = (el - A).cross(wr - el)
    n = n.normalized() if n.length > 1e-5 else V((1, 0, 0))
    hinge = V((1, 0, 0))

    def fr(y, ref):
        y = y.normalized()
        x = (ref - y * ref.dot(y)).normalized()
        return Matrix((x, y, x.cross(y))).transposed()

    n = n * (-1 if n.dot(hinge) < 0 else 1)
    q1 = (fr(el - A, n) @ fr(B - A, hinge).transposed()).to_quaternion()
    g2 = (fr(wr - el, n) @ fr(C - B, hinge).transposed()).to_quaternion()
    return {f"{side}_{a}": q1, f"{side}_{b}": q1.inverted() @ g2}


class Soft:
    """A sheet whose points are written every frame (coat, skirt, scarf, cape). Keeps the speed of every point, so fast cloth blurs."""

    def __init__(s, name, nu, nv, mats, col, wrap=False, thick=0.014, edge=None, uv=False):
        s.n = (nu, nv)
        F = grid(nu, nv, wrap)
        u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij")
        s.o = mesh(
            name,
            np.stack([u.ravel(), v.ravel(), 0 * u.ravel()], -1),
            F,
            mats,
            col=col,
            uv=np.stack([v.ravel(), 1 - u.ravel()], -1),
            u=u.ravel(),
            v=v.ravel(),
        )
        if edge:
            s.o.data.polygons.foreach_set(
                "material_index", [edge(k // (nv if wrap else nv - 1), k % (nv if wrap else nv - 1)) for k in range(len(F))]
            )
        if thick:
            m = s.o.modifiers.new("t", "SOLIDIFY")
            m.thickness = thick
            m.offset = 0
            m.use_even_offset = False
        s.vel = s.o.data.attributes.new("velocity", "FLOAT_VECTOR", "POINT")

    def at(s, P, vel=None):
        me = s.o.data
        me.vertices.foreach_set("co", np.asarray(P, float).ravel())
        me.attributes["velocity"].data.foreach_set("vector", (np.zeros(len(me.vertices) * 3) if vel is None else np.asarray(vel, float).ravel()))
        me.update()


class Chain:
    """Points that hang from one point and fall behind when it moves."""

    def __init__(s, n, L, drag=3.0, grav=5.0, stiff=0.0):
        s.n, s.l, s.drag, s.g, s.k = n, L / (n - 1), drag, grav, stiff
        s.p = None

    def step(s, a, d, wind, dt, sub=6, floor=None):
        """a = where it is held, d = direction it leaves the body, wind = m/s in the world."""
        a, d = np.array(a, float), np.array(d, float)
        d /= np.linalg.norm(d) + 1e-9
        if s.p is None:
            s.p = a + np.arange(s.n)[:, None] * s.l * (d * 0.6 + np.array([0, 0, -0.4]))
            s.v = np.zeros((s.n, 3))
            s.a = a
        h = dt / sub
        a0 = s.a
        for i in range(sub):
            s.v[1:] += h * (np.array([0, 0, -s.g]) + s.drag * (np.array(wind) - s.v[1:]))
            q = s.p + h * s.v
            q[0] = a0 + (a - a0) * (i + 1) / sub
            q[1] = q[0] + (q[1] - q[0]) * 0.35 + d * s.l * 0.65 * 1.0
            for _ in range(5):
                for j in range(1, s.n):
                    e = q[j] - q[j - 1]
                    q[j] = q[j - 1] + e * (s.l / (np.linalg.norm(e) + 1e-9))
                if s.k:
                    q[2:] += s.k * ((2 * q[1:-1] - q[:-2]) - q[2:])
            if floor is not None:
                q[:, 2] = np.maximum(q[:, 2], floor)
            s.v = (q - s.p) / h
            s.p = q
        s.a = a
        return s.p.copy()


class Swing:
    """One springy joint: give it the speed-up of its parent, get two angles back."""

    def __init__(s, k=70.0, c=8.0, gain=1.6, lim=38.0):
        s.k, s.c, s.g, s.lim = k, c, gain, lim
        s.x = np.zeros(2)
        s.v = np.zeros(2)

    def step(s, acc, dt, push=(0.0, 0.0)):
        """acc in the parent's own axes. Returns (forward-back, sideways) in degrees."""
        for _ in range(4):
            f = np.array([acc[1], -acc[0]]) * s.g * 6 + np.array(push) * s.k - s.k * s.x - s.c * s.v
            s.v += f * dt / 4
            s.x = np.clip(s.x + s.v * dt / 4, -s.lim, s.lim)
        return s.x


def on(az, el, r=1.02):
    """A point on the head: az 0 = front, 90 = the hero's left."""
    a, e = math.radians(az), math.radians(el)
    q = np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)])
    g = (np.abs(q[0] / HR[0]) ** (2 / HE[1]) + np.abs(q[1] / HR[1]) ** (2 / HE[1])) ** (HE[1] / HE[0]) + np.abs(q[2] / HR[2]) ** (2 / HE[0])
    return H0 + q * r * g ** (-HE[0] / 2), q


class Locks:
    """Hair: thick shiny strands with a ridge, every strand grows out of the head and falls."""

    def __init__(s, seed=3):
        s.G = {}
        s.r = np.random.default_rng(seed)

    def add(s, grp, p, d, L, w, droop, bend=0.0, k=11, seg=8, flat=0.55, lean=None, tip=0.02):
        d = np.array(d, float)
        d /= np.linalg.norm(d)
        P = [np.array(p, float)]
        side = np.cross(d, [0, 0, 1.0])
        side /= np.linalg.norm(side) + 1e-6
        c = H0 + np.array([0, 0, -0.06])
        for i in range(k):
            d = d + np.array([0, 0, -droop / k]) + side * bend / k * (1 + i / k)
            d /= np.linalg.norm(d)
            q = P[-1] + d * L / k
            e = (q - c) / (HR * 1.07)
            m = (abs(e[0]) ** (2 / HE[1]) + abs(e[1]) ** (2 / HE[1])) ** (HE[1] / HE[0]) + abs(e[2]) ** (2 / HE[0]) if q[2] > H0[2] - 0.16 else 2
            if m < 1:
                q = c + (q - c) * m ** (-HE[0] / 2)  # strands lie on the head, never inside it
            P.append(q)
        P = np.array(P)
        u = np.linspace(0, 1, k + 1)
        R = w * np.interp(u, [0, 0.15, 0.45, 0.75, 1], [0.70, 1, 0.90, 0.52, tip])
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        ou = P - c
        ou /= np.linalg.norm(ou, axis=1)[:, None]
        a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        O = []
        pu, pv = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 1.25, np.where(np.sin(a) > 0, np.abs(np.sin(a)) ** 1.4, -np.abs(np.sin(a)) * 0.45)
        for i in range(k + 1):
            n = ou[i] - T[i] * ou[i].dot(T[i])
            n /= np.linalg.norm(n) + 1e-6
            x = np.cross(T[i], n)
            O.append(P[i] + R[i] * (pu[:, None] * x + flat * pv[:, None] * n))
        s.G.setdefault(grp, []).append(
            (
                np.concatenate(O),
                grid(k + 1, seg, True) + [tuple(range(seg))[::-1], tuple(range(k * seg, (k + 1) * seg))],
                np.repeat(u, seg),
                np.full((k + 1) * seg, s.r.random()),
                np.tile(np.cos(a), k + 1),
            )
        )

    def build(s, body, m, joints):
        for g, L in s.G.items():
            P, F = join([(a, b) for a, b, *_ in L])
            body.add(
                "hair_" + g,
                (P, F),
                m,
                joints[g],
                t=np.concatenate([q[2] for q in L]),
                r=np.concatenate([q[3] for q in L]),
                w=np.concatenate([q[4] for q in L]),
            )


def hair_mat(name, cols, rough=0.34):
    """Dark roots, bright middle, thin darker lines along each strand and a clear coat for the shiny ring."""
    m, n = new(name)
    A = lambda k: n("ShaderNodeAttribute", attribute_name=k).outputs["Fac"]
    t, r, w = A("t"), A("r"), A("w")
    st = n.noise(
        n("ShaderNodeCombineXYZ", {0: n.m("MULTIPLY", w, 7.0), 1: n.m("MULTIPLY", t, 0.9), 2: n.m("MULTIPLY", r, 40.0)}).outputs[0], 2.4, 3.0, 0.62
    )
    tt = n.m("ADD", t, n.m("MULTIPLY", n.m("SUBTRACT", st, 0.5), 0.55))
    c = n.ramp(tt, tuple((p, h) for p, h in zip((0.0, 0.22, 0.55, 0.95), cols)))
    c = n("ShaderNodeHueSaturation", {"Value": n.m("ADD", 0.78, n.m("MULTIPLY", r, 0.42)), "Color": c}).outputs[0]
    finish(
        n,
        n(
            "ShaderNodeBsdfPrincipled",
            {
                "Base Color": c,
                "Roughness": rough,
                "Anisotropic": 0.6,
                "Coat Weight": 0.35,
                "Coat Roughness": 0.22,
                "Sheen Weight": 0.1,
                "Normal": n("ShaderNodeBump", {"Strength": 0.55, "Distance": 0.010, "Height": st}).outputs[0],
            },
        ),
    )
    return m


class Body:
    """Joints, posing, faces."""

    def __init__(s, name):
        s.name = name
        s.col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(s.col)
        s.j = {}
        s.at = {}
        s.par = {}
        s.root = bpy.data.objects.new(name, None)
        s.col.objects.link(s.root)
        s.root.rotation_mode = "QUATERNION"
        s.keys = []
        s.springs = {}
        s.soft = []
        for b in ORDER:
            s.joint(b, PAR.get(b), J[b])

    def joint(s, b, par, at):
        e = bpy.data.objects.new(f"{s.name}.{b}", None)
        s.col.objects.link(e)
        e.rotation_mode = "QUATERNION"
        e.parent = s.j[par] if par else s.root
        p0 = s.at[par] if par else (0, 0, 0)
        s.at[b] = at
        s.par[b] = par
        e.location = V(at) - V(p0)
        e["rest"] = tuple(e.location)
        s.j[b] = e
        return e

    def add(s, n, geo, m, b, **k):
        """Geometry in standing space, glued to joint b."""
        P, F = geo
        return mesh(f"{s.name}_{n}", np.asarray(P) - np.array(s.at[b]), F, m, col=s.col, parent=s.j[b], **k)

    def facemat(s, n_, png, rough=0.5):
        m, n = new(f"{s.name}_{n_}")
        mp = n("ShaderNodeMapping", {0: n("ShaderNodeTexCoord").outputs["UV"], "Scale": (0.25, 0.25, 1)})
        mp.name = "CELL"
        im = n("ShaderNodeTexImage", {0: mp}, extension="CLIP")
        im.image = bpy.data.images.load(pic(png), check_existing=True)
        finish(
            n,
            n(
                "ShaderNodeBsdfPrincipled",
                {
                    "Base Color": im.outputs[0],
                    "Roughness": rough,
                    "Coat Weight": 0.3,
                    "Coat Roughness": 0.12,
                    "Emission Color": im.outputs[0],
                    "Emission Strength": n.val("LIFT", 0.16 if n_ == "eyes" else 0.06),
                },
            ),
            alpha=im.outputs[1],
        )
        return m

    def decal(s, n_, m, cz, w, h, push):
        k = 33
        gx, gz = np.meshgrid(np.linspace(-1, 1, k), np.linspace(-1, 1, k), indexing="ij")
        X, Z = gx * w, gz * h + cz
        a, b, c = HR
        y = (
            -b
            * np.clip(
                np.clip(1 - np.abs(np.clip(Z, -c * 0.97, c * 0.97) / c) ** (2 / HE[0]), 0, 1) ** (HE[0] / HE[1])
                - np.abs(np.clip(X, -a * 0.97, a * 0.97) / a) ** (2 / HE[1]),
                0,
                1,
            )
            ** (HE[1] / 2)
            - push
        )
        o = s.add(
            n_, (np.stack([X, y, Z], -1).reshape(-1, 3) + H0, grid(k, k)), m, "Head", uv=np.stack([(gx + 1) / 2, (gz + 1) / 2], -1).reshape(-1, 2)
        )
        o.visible_shadow = False

    def head(s, skin, eyes):
        s.add("neck", rbox((0.19, 0.17, 0.12), 0.03, (0, 0, 1.07)), skin, "Neck")
        s.add("head", blob(HR, HE, 34, 60, c=H0), skin, "Head")
        s.em = s.facemat("eyes", eyes + "_eyes.png")
        s.mm = s.facemat("mouth", "mouths.png")
        s.decal("eyesd", s.em, 0.008, 0.252, 0.252, 0.004)
        s.decal("mouthd", s.mm, -0.148, 0.20, 0.20, 0.004)

    def face(s, f, eyes=None, mouth=None):
        s.keys.append((f, eyes, mouth))

    def bakeface(s):
        for m, L, i in ((getattr(s, "em", None), EYES, 1), (getattr(s, "mm", None), MOUTHS, 2)):
            if not m:
                continue
            inp = m.node_tree.nodes["CELL"].inputs["Location"]
            for k in sorted(s.keys, key=lambda k: k[0]):
                if k[i]:
                    q = L.index(k[i])
                    inp.default_value = (q % 4 / 4, 1 - (q // 4 + 1) / 4, 0)
                    inp.keyframe_insert("default_value", frame=k[0])
            a = m.node_tree.animation_data
            if a and a.action:
                for c in [c for l in a.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves]:
                    for kp in c.keyframe_points:
                        kp.interpolation = "CONSTANT"

    def fk(s, at, q, B):
        """World matrices of all joints for a pose, without asking Blender."""
        M = {None: Matrix.Translation(V(at)) @ q.to_matrix().to_4x4()}
        d = V(B.get("drop", (0, 0, 0)))
        for b, e in s.j.items():
            M[b] = (
                M[s.par[b]]
                @ Matrix.Translation(V(e["rest"]) + (d if b == "Hips" else V((0, 0, 0))))
                @ bend(b, B.get(b, (0, 0, 0))).to_matrix().to_4x4()
            )
        return M

    def pose(s, R, f, at=(0, 0, 0), turn=0.0, tilt=None, scale=1.0, **B):
        q = QZ(turn) @ tilt if tilt else QZ(turn)
        R.put(s.root, f, at, q, scale)
        d = B.get("drop", (0, 0, 0))
        for b, e in s.j.items():
            lo = B.get("loc_" + b)
            R.put(e, f, V(e["rest"]) + V(d) if b == "Hips" else V(e["rest"]) + V(lo) if lo else None, bend(b, B.get(b, (0, 0, 0))))
        return q


def ring(n, rx, ry, z0, z1=None, a0=0.0, a1=360.0, c=(0, 0)):
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack([c[0] + rx * np.sin(a), c[1] - ry * np.cos(a), np.full(n, z0) if z1 is None else np.linspace(z0, z1, n)], -1)


def band(P, N, w, t=0.012):
    """A flat strap along points P; N points away from the body."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9)
    S_ = np.cross(T, N)
    S_ /= np.linalg.norm(S_, axis=1)[:, None] + 1e-9
    O = []
    for a, b in ((-0.5, 0), (-0.46, 1), (0.46, 1), (0.5, 0)):
        O.append(P + S_ * w * a + N * t * b)
    O = np.stack(O, 1)
    n = len(P)
    return O.reshape(-1, 3), grid(n, 4, True) + [(0, 1, 2, 3), tuple((n - 1) * 4 + k for k in (3, 2, 1, 0))]


class Courier(Body):
    """kind = 'rook' or 'lark'. Change the colors here to make your own courier."""

    LOOK = {
        "rook": dict(
            skin="f0cdb2",
            coat="15384f",
            trim="ecdfc4",
            accent="d8982a",
            pants="23283a",
            boots="4a2c1e",
            hair=("3c4a66", "8ea2bd", "dbe6f0", "ffffff"),
            cap="122c40",
            bag="8a3a22",
        ),
        "lark": dict(
            skin="efbf9a",
            coat="d9502e",
            trim="f4e8d0",
            accent="f0b040",
            pants="2c2136",
            boots="5a3018",
            hair=("1e0a22", "4a1c4c", "7c3470", "c070a4"),
            cap="c2452a",
            bag="a5622c",
            skirt="1f3350",
        ),
    }

    def __init__(s, kind="rook", name=None, cap=True, bag=True, wear=0.0, scarf=None, **over):
        name = name or kind.capitalize()
        super().__init__(name)
        s.kind = kind
        C = dict(s.LOOK[kind])
        C.update(over)
        s.C = C
        n_ = lambda k: name + k
        g = 0.18 + 0.5 * wear
        coat = paint(n_("Coat"), C["coat"], 0.72, cloth=1.0, weave=0.8, grime=g, sheen=0.35, vary=0)
        trim = paint(n_("Trim"), C["trim"], 0.7, cloth=0.5, weave=0.7, grime=g)
        brass = paint(n_("Brass"), "d9a441", 0.26, 1.0, grime=0.35, bump=0.1)
        gold = paint(n_("Thread"), C["accent"], 0.5, 0.35, grime=0.1, weave=0.5)
        pants = paint(n_("Pants"), C["pants"], 0.8, cloth=0.8, weave=0.7, grime=g)
        boot = paint(n_("Boot"), C["boots"], 0.42, bump=0.5, bscale=12, grime=0.45, coat=0.25)
        sole = paint(n_("Sole"), "1c1512", 0.7)
        skin = paint(n_("Skin"), C["skin"], 0.48, grime=0.04, sheen=0.1)
        leather = paint(n_("Bag"), C["bag"], 0.42, bump=0.45, bscale=10, grime=0.45, coat=0.2)
        paper = paint(n_("Paper"), "f6ecd6", 0.85, bump=0.15, grime=0.1)
        wax = paint(n_("Wax"), "b3121c", 0.25, grime=0.1, coat=0.7)
        s.m = dict(coat=coat, trim=trim, brass=brass, gold=gold, paper=paper, wax=wax, leather=leather, skin=skin)
        lady = kind == "lark"
        A = s.add
        # ---- legs and boots
        A("hips", rbox((0.47, 0.28, 0.17), 0.05, (0, 0, 0.555), 4), pants, "Hips")
        for d, x in (("L", 1), ("R", -1)):
            H_, K_, F_ = (np.array(J[f"{d}_{b}"]) for b in ("Hip", "Knee", "Ankle"))
            A("leg1", rbox((0.225, 0.245, 0.27), 0.045, H_ + [0, 0, -0.095], 4), pants, f"{d}_Hip")
            A("leg2", rbox((0.215, 0.235, 0.17), 0.04, K_ + [0, 0, -0.045], 4), pants, f"{d}_Knee")
            A("bootleg", rbox((0.240, 0.260, 0.15), 0.035, K_ + [0, 0, -0.120], 4, top=1.06), boot, f"{d}_Knee")
            A("bootcuff", rbox((0.262, 0.282, 0.045), 0.018, K_ + [0, 0, -0.045], 3), leather, f"{d}_Knee")
            A("shoe", rbox((0.235, 0.335, 0.125), 0.05, F_ + [0, -0.045, -0.012], 4, top=0.94), boot, f"{d}_Ankle")
            A("sole", rbox((0.250, 0.350, 0.035), 0.012, F_ + [0, -0.045, -0.072], 2), sole, f"{d}_Ankle")
            for z in (0.0, 0.05):
                A("strap", rbox((0.246, 0.05, 0.018), 0.006, F_ + [0, -0.11 + z * 0.6, 0.030 + z], 2), leather, f"{d}_Ankle")
            A("buckle", rbox((0.04, 0.02, 0.035), 0.006, F_ + [x * 0.09, -0.14, 0.035], 2), brass, f"{d}_Ankle")
        # ---- body
        A("chest", rbox((0.50, 0.29, 0.37), 0.065, (0, 0, 0.865), 5, top=0.97), coat if not lady else trim, "Chest")
        A("waist", rbox((0.475, 0.275, 0.18), 0.05, (0, 0, 0.655), 4), coat if not lady else trim, "Hips")
        A("belt", rbox((0.50, 0.302, 0.055), 0.02, (0, 0, 0.665), 3), leather, "Hips")
        A("bucklebelt", rbox((0.085, 0.03, 0.075), 0.012, (0, -0.155, 0.665), 3), brass, "Hips")
        A("bucklein", rbox((0.050, 0.034, 0.040), 0.008, (0, -0.157, 0.665), 2), leather, "Hips")
        if not lady:
            A("front", rbox((0.30, 0.03, 0.34), 0.014, (0.025, -0.146, 0.865), 3, top=1.1), coat, "Chest")
            for x in (-0.128, 0.178):
                A("piping", rbox((0.014, 0.036, 0.34), 0.006, (x, -0.147, 0.865), 2), gold, "Chest")
            for x in (-0.085, 0.135):
                for z in (0.76, 0.86, 0.96):
                    A("button", blob((0.021, 0.012, 0.021), (1, 1), 10, 16, c=(x, -0.166, z)), brass, "Chest")
            for x in (1, -1):
                A("lapel", rbox((0.105, 0.03, 0.15), 0.012, (x * 0.115, -0.157, 1.005), 2, ry=x * 24), trim, "Chest")
        else:
            for i, z in enumerate((0.74, 0.80, 0.86)):
                A("pearl", blob((0.014, 0.010, 0.014), (1, 1), 8, 12, c=(0, -0.150, z)), brass, "Chest")
            A("bib", rbox((0.16, 0.02, 0.22), 0.008, (0, -0.142, 0.80), 2), trim, "Chest")
        # ---- arms
        for d, x in (("L", 1), ("R", -1)):
            S_, E_, W_ = (np.array(J[f"{d}_{b}"]) for b in ("Shoulder", "Elbow", "Wrist"))
            if lady:
                A("arm1", rbox((0.250, 0.270, 0.285), 0.085, S_ + [x * 0.008, 0, -0.060], 5, top=0.94), trim, f"{d}_Shoulder")
                A("puff", rbox((0.262, 0.282, 0.04), 0.018, S_ + [x * 0.008, 0, -0.195], 3), gold, f"{d}_Shoulder")
                A("arm2", rbox((0.255, 0.275, 0.215), 0.07, E_ + [0, 0, -0.070], 5, top=0.88), trim, f"{d}_Elbow")
            else:
                A("arm1", rbox((0.225, 0.245, 0.31), 0.06, S_ + [0, 0, -0.070], 5, top=0.96), coat, f"{d}_Shoulder")
                A("arm2", rbox((0.235, 0.255, 0.225), 0.05, E_ + [0, 0, -0.070], 4, top=0.92), coat, f"{d}_Elbow")
                A("epau", rbox((0.15, 0.11, 0.022), 0.008, S_ + [-x * 0.02, 0, 0.092], 2, ry=x * 5), coat, f"{d}_Shoulder")
                A("epaub", blob((0.018, 0.018, 0.010), (1, 1), 8, 12, c=S_ + [-x * 0.07, 0, 0.105]), brass, f"{d}_Shoulder")
            A("cuff", rbox((0.262, 0.282, 0.058), 0.022, W_ + [0, 0, 0.038], 4), trim if not lady else coat, f"{d}_Elbow")
            A("cuffline", rbox((0.266, 0.286, 0.012), 0.005, W_ + [0, 0, 0.060], 2), gold, f"{d}_Elbow")
            A("cuffbtn", blob((0.012, 0.014, 0.014), (1, 1), 8, 12, c=W_ + [x * 0.134, -0.04, 0.038]), brass, f"{d}_Elbow")
            A("hand", rbox((0.178, 0.192, 0.150), 0.05, W_ + [0, 0, -0.055], 5, top=0.96), skin, f"{d}_Wrist")
            A("thumb", rbox((0.06, 0.065, 0.095), 0.026, W_ + [-x * 0.05, -0.100, -0.045], 4, rx=12), skin, f"{d}_Wrist")
            s.joint(f"{d}_Hold", f"{d}_Wrist", tuple(W_ + [0, 0, -0.11]))
        # ---- coat or skirt, written every frame
        if lady:
            s.skirt = Soft(
                n_("Skirt"),
                13,
                72,
                [paint(n_("Skirt"), C["skirt"], 0.78, cloth=0.5, weave=0.8, grime=g, sheen=0.3), trim, gold],
                s.col,
                wrap=True,
                edge=lambda i, j: 1 if i == 9 else 2 if i == 11 else 0,
            )
            s.cap_ = Soft(
                n_("Capelet"), 11, 60, [coat, trim, gold], s.col, wrap=True, thick=0.018, edge=lambda i, j: 1 if i == 9 else 2 if i == 8 else 0
            )
            A("clasp", blob((0.040, 0.020, 0.040), (1, 1), 12, 20, c=(0, -0.178, 1.000)), brass, "Chest")
            A(
                "collar",
                tube(ring(41, 0.165, 0.150, 1.075, a0=180, a1=540.5) + np.array([0, 0.004, 0]), np.full(41, 0.034), 12, cap=False),
                trim,
                "Chest",
            )
        else:
            s.skirt = Soft(
                n_("Tails"), 11, 46, [coat, trim, gold], s.col, thick=0.016, edge=lambda i, j: 1 if (i == 9 or j in (0, 44)) else 2 if i == 8 else 0
            )
            s.cap_ = None
        # ---- scarf: a thick roll and a tail that flies
        if not lady or scarf:
            sc = paint(n_("Scarf"), scarf or C["accent"], 0.85, cloth=0.8, weave=1.0, grime=0.2, sheen=0.4)
            u = np.linspace(0, 1.002, 50)
            th = u * 2 * np.pi + np.pi
            A(
                "scarf1",
                tube(
                    np.stack([0.190 * np.sin(th), -0.175 * np.cos(th) + 0.008, 1.045 + 0.020 * np.sin(th * 2 + 1)], -1),
                    0.062 + 0.010 * np.sin(th * 3),
                    16,
                    cap=False,
                    flat=0.9,
                ),
                sc,
                "Chest",
            )
            A(
                "scarf2",
                tube(
                    np.stack([0.170 * np.sin(th), -0.160 * np.cos(th) + 0.002, 1.098 + 0.014 * np.cos(th * 2)], -1),
                    0.050 + 0.008 * np.cos(th * 2 + 2),
                    16,
                    cap=False,
                    flat=0.9,
                ),
                sc,
                "Chest",
            )
            A("knot", blob((0.072, 0.055, 0.070), (0.9, 0.9), 14, 20, c=(0.10, -0.185, 1.03)), sc, "Chest")
            s.tails = [
                (
                    Chain(11, 0.62, 2.6, 5.0),
                    Soft(n_("ScarfA"), 11, 5, [sc, trim], s.col, thick=0.022, edge=lambda i, j: 1 if i >= 9 else 0),
                    (0.13, 0.17, 1.05),
                    (0.25, 1.0, -0.1),
                    0.15,
                ),
                (
                    Chain(9, 0.44, 3.2, 6.0),
                    Soft(n_("ScarfB"), 9, 5, [sc, trim], s.col, thick=0.022, edge=lambda i, j: 1 if i >= 7 else 0),
                    (0.03, 0.18, 1.04),
                    (-0.25, 1.0, -0.1),
                    0.13,
                ),
            ]
        else:
            s.tails = []
        # ---- bag
        s.joint("Bag", "Hips", (-0.30, 0, 0.70))
        s.bag = []
        if bag:
            k0 = len(s.col.objects)
            c = np.array([-0.345, 0.01, 0.535])
            b_ = lambda n, z, p, m, r=0.02, **q: s.bag.append(A(n, rbox(z, r, c + np.array(p), 4, **q), m, "Bag"))
            b_("bag", (0.135, 0.35, 0.25), (0, 0, 0), leather, 0.035)
            b_("flap", (0.030, 0.365, 0.165), (-0.070, 0, 0.052), leather, 0.014, ry=-3)
            b_("flaptop", (0.150, 0.365, 0.030), (0, 0, 0.130), leather, 0.012)
            for y in (-0.10, 0.10):
                b_("bstrap", (0.012, 0.034, 0.19), (-0.090, y, 0.015), s.m["trim"], 0.005)
                b_("bbuck", (0.014, 0.046, 0.040), (-0.096, y, -0.035), brass, 0.006)
            b_("seal", (0.012, 0.07, 0.07), (-0.090, 0, 0.030), brass, 0.005)
            for i, (y, t_, h) in enumerate(((-0.10, 6, 0.07), (-0.03, -5, 0.095), (0.05, 9, 0.08), (0.12, -8, 0.06))):
                b_("letter", (0.012, 0.125, 0.11), (0.03 - 0.015 * i, y, 0.13 + h * 0.5), paper, 0.003, rx=t_)
            a = np.linspace(0, 1, 26)
            P1 = np.stack([lerp(0.215, -0.285, a), -0.150 - 0.020 * np.sin(a * np.pi), lerp(1.045, 0.665, a)], -1)
            P2 = np.stack([lerp(0.215, -0.285, a), 0.150 + 0.020 * np.sin(a * np.pi), lerp(1.045, 0.665, a)], -1)
            top = np.stack(
                [0.215 + 0.018 * np.sin(np.linspace(0, np.pi, 9)), np.linspace(-0.150, 0.150, 9), 1.045 + 0.018 * np.sin(np.linspace(0, np.pi, 9))],
                -1,
            )
            Pz = np.concatenate([P1[::-1], top[1:-1], P2])
            Nz = np.concatenate([np.tile([0, -1.0, 0], (26, 1)), np.tile([0.3, 0, 1.0], (7, 1)), np.tile([0, 1.0, 0], (26, 1))])
            s.bag.append(A("belt2", band(Pz, Nz, 0.052, 0.014), leather, "Chest"))
        # ---- head
        s.head(skin, kind)
        s.joint("Cap", "Head", tuple(H0 + np.array([0, 0.02, 0.17])))
        HJ = {"front": "HFront", "left": "HLeft", "right": "HRight", "back": "HBack"}
        for g_, (b, p) in dict(
            front=("HFront", (0, -0.20, 0.16)), left=("HLeft", (0.25, 0, 0.14)), right=("HRight", (-0.25, 0, 0.14)), back=("HBack", (0, 0.22, 0.14))
        ).items():
            s.joint(b, "Head", tuple(H0 + np.array(p)))
            s.springs[b] = Swing(95 if g_ == "front" else 70, 8.5, 0.9 if g_ == "front" else 1.3, 26)
        s.springs["Bag"] = Swing(60, 6, 0.8, 30)
        s.hairdo(lady, hair_mat(n_("Hair"), C["hair"]), HJ, cap)
        if cap:
            s.hat(C, lady, paint(n_("Cap"), C["cap"], 0.74, cloth=0.6, weave=0.8, grime=g, sheen=0.3), trim, brass, leather, gold, paper)
        s.hist = None

    def hairdo(s, lady, m, HJ, cap=True):
        L = Locks(7 if lady else 3)
        r = L.r
        u = r.uniform
        grp = lambda az: "front" if abs(az) < 62 else "back" if abs(az) > 118 else "left" if az > 0 else "right"
        wrapa = lambda a: (a + 180) % 360 - 180
        s.add("scalp", blob(HR * 1.045, HE, 18, 52, lat=(8, 90), c=H0 + [0, 0.006, 0]), m, "Head", t=0.10, r=0.45, w=0.0)
        s.add("scalpb", blob(HR * 1.04, HE, 22, 52, lat=(-42, 90), c=H0 + [0, 0.030, 0]), m, "Head", t=0.08, r=0.4, w=0.0)
        if not lady:  # messy, pushed up by the cap, falls over the forehead
            for az, L_, w, dr, b in (
                (-64, 0.30, 0.058, 1.5, 0.25),
                (-50, 0.25, 0.060, 1.7, 0.5),
                (-37, 0.27, 0.064, 1.9, 0.8),
                (-24, 0.21, 0.060, 2.0, 0.7),
                (-11, 0.25, 0.064, 2.0, 0.45),
                (3, 0.20, 0.060, 2.1, -0.3),
                (15, 0.25, 0.066, 2.0, -0.6),
                (28, 0.20, 0.060, 2.0, -0.8),
                (40, 0.26, 0.062, 1.8, -0.7),
                (53, 0.24, 0.060, 1.7, -0.4),
                (66, 0.30, 0.058, 1.5, -0.2),
            ):
                p, q = on(az, 40, 1.03)
                L.add("front", p, (q[0] * 1.05, q[1] * 0.75, -0.18), L_, w, dr, b)
            for az in (-46, -30, -16, -3, 10, 22, 35, 47):
                p, q = on(az + u(-4, 4), 38, 1.05)
                L.add("front", p, (q[0], q[1] * 0.9, -0.05), u(0.15, 0.22), 0.034, 2.2, u(-1, 1), seg=6)
            for el, n_, a0, le in ((30, 15, 64, 0.25), (12, 15, 66, 0.22), (-6, 14, 74, 0.19), (-22, 11, 98, 0.15)):
                for az in np.linspace(a0, 360 - a0, n_):
                    a = wrapa(az + u(-5, 5))
                    p, q = on(a, el, 1.03)
                    L.add(grp(a), p, (q[0] * 1.3, q[1] * 1.3, 0.05), le * u(0.75, 1.3), 0.056 * u(0.8, 1.15), u(0.9, 1.6), u(-0.9, 0.9))
            for az in np.linspace(75, 285, 12):
                a = wrapa(az + u(-6, 6))
                p, q = on(a, 4, 1.05)
                L.add(grp(a), p, (q[0] * 1.5, q[1] * 1.5, 0.25), u(0.14, 0.22), 0.040, 1.5, u(-1.2, 1.2), seg=6)
        else:  # a round bob, soft fringe, two long strands in front of the shoulders
            for az, L_, w, dr, b in (
                (-58, 0.31, 0.062, 1.9, 0.10),
                (-45, 0.27, 0.064, 2.1, 0.22),
                (-32, 0.25, 0.066, 2.2, 0.30),
                (-19, 0.23, 0.064, 2.3, 0.25),
                (-6, 0.215, 0.062, 2.3, 0.15),
                (7, 0.215, 0.062, 2.3, -0.12),
                (20, 0.235, 0.064, 2.3, -0.25),
                (33, 0.25, 0.066, 2.2, -0.3),
                (46, 0.27, 0.064, 2.1, -0.2),
                (59, 0.31, 0.062, 1.9, -0.1),
            ):
                p, q = on(az, 42, 1.05)
                L.add("front", p, (q[0] * 1.05, q[1] * 1.25, 0.05), L_, w, dr, b)
            for az in (-38, -25, -12, 1, 13, 26, 39):
                p, q = on(az + u(-3, 3), 47, 1.075)
                L.add("front", p, (q[0], q[1] * 1.3, 0.15), u(0.17, 0.24), 0.030, 2.3, u(-0.5, 0.5), seg=6)
            for sx in (1, -1):
                for k, (az, L_, w) in enumerate(((70, 0.60, 0.056), (78, 0.64, 0.060), (64, 0.52, 0.038))):
                    p, q = on(sx * az, 26 - 4 * k, 1.06)
                    L.add("left" if sx > 0 else "right", p, (q[0] * 0.9, q[1] * 1.5 - 0.25, -0.25), L_, w, 2.3, sx * (0.45 - 0.2 * k), k=15)
            for sx in (1, -1):
                for az, el, L_, w in (
                    (66, 40, 0.36, 0.058),
                    (76, 36, 0.37, 0.062),
                    (86, 33, 0.38, 0.060),
                    (96, 30, 0.38, 0.062),
                    (72, 18, 0.30, 0.052),
                    (84, 14, 0.28, 0.054),
                    (95, 12, 0.27, 0.054),
                ):
                    p, q = on(sx * az, el, 1.05)
                    L.add("left" if sx > 0 else "right", p, (q[0] * 0.95, q[1] * 1.1, -0.10), L_, w, 2.1, sx * u(-0.5, 0.2))
            for el, n_, a0, le, o_ in ((28, 17, 84, 0.40, 0.9), (12, 17, 88, 0.34, 0.9), (-5, 16, 92, 0.25, 1.0)):
                for az in np.linspace(a0, 360 - a0, n_):
                    a = wrapa(az + u(-4, 4))
                    p, q = on(a, el, 1.04)
                    L.add(
                        grp(a),
                        p,
                        (q[0] * o_, q[1] * o_, -0.15),
                        le * u(0.9, 1.1),
                        0.060 * u(0.85, 1.1),
                        u(1.3, 1.9),
                        u(-0.35, 0.35) - (0.9 if a > 0 else -0.9) * 0.35,
                    )
            for az in np.linspace(96, 264, 9):
                a = wrapa(az + u(-6, 6))
                p, q = on(a, -14, 1.06)
                L.add(grp(a), p, (q[0] * 1.2, q[1] * 1.2, -0.1), u(0.13, 0.19), 0.042, -0.6, u(-1, 1), seg=6)
        if not cap:  # nobody covers it: a full crown, every lock starts near the top and falls outwards
            for el, n_, le, up in (
                ((52, 15, 0.26, 0.30), (66, 11, 0.27, 0.45), (79, 7, 0.26, 0.60))
                if not lady
                else ((52, 17, 0.30, 0.05), (66, 13, 0.30, 0.12), (80, 8, 0.27, 0.25))
            ):
                for az in np.linspace(-180, 180, n_, endpoint=False):
                    a = wrapa(az + u(-9, 9))
                    p, q = on(a, el, 1.02)
                    h = (math.sin(math.radians(a)), -math.cos(math.radians(a)))
                    L.add(grp(a), p, (h[0], h[1], up), le * u(0.8, 1.2), 0.070 * u(0.85, 1.1), u(1.5, 2.1), u(-0.8, 0.8))
        L.build(s, m, HJ)

    def hat(s, C, lady, m, trim, brass, leather, gold, paper):
        t = Matrix.Rotation(math.radians(-17 if lady else -4), 3, "X")
        c = H0 + np.array([0, 0.045 if lady else 0.016, 0.176 if lady else 0.196])
        T = lambda g: (np.asarray(g[0]) @ np.array(t).T + c, g[1])
        A = lambda n, g, mt: s.add("cap_" + n, T(g), mt, "Cap")
        a = np.linspace(0, 2 * np.pi, 64, endpoint=False)
        prof = (
            [
                (0.000, 0.300, 0.0),
                (0.060, 0.306, 0.0),
                (0.085, 0.340, 0.0),
                (0.130, 0.372, 0.0),
                (0.172, 0.360, 0.0),
                (0.196, 0.300, 0.0),
                (0.206, 0.200, 0.0),
                (0.208, 0.0, 0.0),
            ]
            if lady
            else [
                (0.000, 0.300, 0.0),
                (0.060, 0.306, 0.0),
                (0.100, 0.334, 0.0),
                (0.150, 0.368, 0.0),
                (0.168, 0.376, 0.0),
                (0.184, 0.366, 0.0),
                (0.196, 0.300, 0.0),
                (0.204, 0.180, 0.0),
                (0.205, 0.0, 0.0),
            ]
        )
        P = np.concatenate(
            [
                np.stack(
                    [
                        r * np.cos(a) * (1 + 0.010 * np.sin(8 * a) * (r > 0.32)),
                        r * 0.93 * np.sin(a) * (1 + 0.010 * np.cos(7 * a) * (r > 0.32)),
                        np.full(64, z) + (0.018 if lady else -0.030) * np.sin(a) * (z > 0.09),
                    ],
                    -1,
                )
                for z, r, _ in prof
            ]
        )
        A("crown", (P, grid(len(prof), 64, True)), m)
        lp = lambda z, r, w, n: A(
            n,
            tube(np.stack([r * np.cos(b := np.linspace(0, 2 * np.pi, 65)), r * 0.93 * np.sin(b), np.full(65, z)], -1), w, 8, cap=False),
            {"band": trim, "cord": gold}[n.rstrip("12")],
        )
        A(
            "bandb",
            (
                np.concatenate([np.stack([0.312 * np.cos(a), 0.312 * 0.93 * np.sin(a), np.full(64, z)], -1) for z in (-0.004, 0.060)]),
                grid(2, 64, True),
            ),
            trim,
        )
        lp(0.064, 0.313, 0.0075, "cord1")
        lp(-0.004, 0.313, 0.0075, "cord2")
        b = np.radians(np.linspace(-168, -12, 30))
        R0, R1 = [], []
        for k, (ex, dz, th) in enumerate(
            ((0.298, 0.010, 0), (0.385, -0.002, 0), (0.462, -0.036, 0), (0.466, -0.048, 0), (0.385, -0.018, 0), (0.298, -0.006, 0))
        ):
            e = np.sin(-b) ** 0.55
            R0.append(
                np.stack(
                    [0.298 * np.cos(b) + (ex - 0.298) * np.cos(b) * 0.55, 0.93 * 0.298 * np.sin(b) - (ex - 0.298) * e * 1.05, np.full(30, dz) * e], -1
                )
            )
        A("visor", (np.concatenate(R0), grid(6, 30)), leather)
        for x in (1, -1):
            A("wing", rbox((0.075, 0.014, 0.030), 0.006, (x * 0.052, -0.300, 0.040), 2, ry=-x * 18), brass)
            A("wing2", rbox((0.055, 0.014, 0.020), 0.005, (x * 0.050, -0.299, 0.018), 2, ry=-x * 8), brass)
        A("badge", rbox((0.066, 0.020, 0.050), 0.008, (0, -0.303, 0.032), 3), brass)
        A("fold", prism([(-0.028, 0.052), (0.028, 0.052), (0, 0.030)], 0.026), paper)
        s.cn = c
        for x in (1, -1):
            A("rivet", blob((0.012, 0.012, 0.012), (1, 1), 8, 10, c=(x * 0.285, -0.13, 0.006)), brass)
        if lady:
            u_ = np.linspace(0, 1, 14)
            Pf = np.stack([0.275 + 0.16 * u_**1.2, 0.06 + 0.12 * u_, 0.05 + 0.30 * u_ - 0.10 * u_**2], -1)
            w = 0.050 * np.sin(np.pi * np.clip(u_ * 0.92 + 0.08, 0, 1)) ** 0.7
            n_ = np.array([0.5, -0.75, -0.2])
            n_ /= np.linalg.norm(n_)
            d = np.gradient(Pf, axis=0)
            d /= np.linalg.norm(d, axis=1)[:, None]
            e = np.cross(d, n_)
            e /= np.linalg.norm(e, axis=1)[:, None]
            A(
                "feather",
                (np.stack([Pf - e * w[:, None] + n_ * 0.012, Pf, Pf + e * w[:, None] + n_ * 0.012], 1).reshape(-1, 3), grid(14, 3)),
                paint(s.name + "Feather", "f6f2ea", 0.6, sheen=0.5, bump=0.4, bscale=30),
            )
            A("quill", tube(Pf, np.linspace(0.006, 0.002, 14), 6), brass)

    def dress(s, f, M, t, dt, wind):
        """Coat, skirt, capelet and scarf for one frame. Called by Shot.play with the joint matrices of that frame."""
        H, C = np.array(M["Hips"]), np.array(M["Chest"])
        ap = lambda M_, P: P @ M_[:3, :3].T + M_[:3, 3]
        h0, c0 = np.array(J["Hips"]), np.array(J["Chest"])
        o = ap(H, np.zeros((1, 3)))[0]
        W = np.array(wind, float)
        if s.hist is None:
            s.hist = dict(o=o, v=np.zeros(3), c=np.zeros(3), sw=Swing(40, 5.5, 1.0, 55), sc=Swing(60, 7, 1.0, 40), P={})
        h = s.hist
        v = (o - h["o"]) / dt
        a = (v - h["v"]) / dt
        h["o"], h["v"] = o, v
        inv = H[:3, :3].T
        lv = inv @ (W * 0.55 - v)
        sw = h["sw"].step(inv @ a * 0.25, dt, (lv[1] * 9.0, -lv[0] * 7.0))
        legs = [bend("L_Hip", (0, 0, 0))]
        kL, kR = (ap(np.array(M[f"{d}_Knee"]), np.zeros((1, 3)))[0] for d in "LR")
        kL, kR = inv @ (kL - o), inv @ (kR - o)
        out = {}
        lady = s.cap_ is not None
        if lady:
            nu, nv = s.skirt.n
            u, th = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 2 * np.pi, nv, endpoint=False), indexing="ij")
            pl = 1 + 0.055 * np.cos(18 * th) * u**0.6
            r = (0.245 + 0.165 * u**0.85) * pl
            Lz = 0.37
            X, Y, Z = r * np.sin(th), -r * 0.80 * np.cos(th) - 0.0, 0.185 - Lz * u
        else:
            nu, nv = s.skirt.n
            u, th = np.meshgrid(np.linspace(0, 1, nu), np.radians(np.linspace(17, 343, nv)), indexing="ij")
            r = (0.252 + 0.125 * u**0.9) * (1 + 0.030 * np.sin(5 * th + 1) * u)
            Lz = 0.40
            X, Y, Z = r * np.sin(th), -r * 0.74 * np.cos(th), 0.165 - Lz * u
        bx, by = np.radians(sw[1]), np.radians(sw[0])
        k = u**1.35
        X = X - np.sin(bx) * Lz * k * 0.9
        Y = Y + np.sin(by) * Lz * k * 0.95
        Z = Z + (1 - np.cos(np.hypot(bx, by))) * Lz * k
        fl = min(1.4, np.linalg.norm(lv) * 0.25)
        X += 0.020 * fl * u * np.sin(9 * u - 11 * t + 2 * th)
        Y += 0.030 * fl * u * np.sin(8 * u - 12 * t + 3 * th)
        for kn in (kL, kR):  # knees push the cloth forward
            d = np.exp(-((X - kn[0]) ** 2) / 0.018) * np.clip((Z - kn[2] + 0.24) / 0.2, 0, 1) * u
            fy = kn[1] - 0.15
            Y = np.where((Y < 0) & (fy < Y), lerp(Y, fy, np.clip(d, 0, 1)), Y)
            by2 = kn[1] + 0.14
            Y = np.where((Y > 0) & (by2 > Y), lerp(Y, by2, np.clip(d, 0, 1)), Y)
        out[s.skirt] = ap(H, np.stack([X, Y, Z], -1).reshape(-1, 3))
        if lady:
            oc = ap(C, np.zeros((1, 3)))[0]
            ic = C[:3, :3].T
            lc = ic @ (W * 0.6 - v)
            sc = h["sc"].step(ic @ a * 0.2, dt, (lc[1] * 7.0, -lc[0] * 6.0))
            nu, nv = s.cap_.n
            u, th = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 2 * np.pi, nv, endpoint=False), indexing="ij")
            sx = np.abs(np.sin(th))
            r = 0.165 + (0.175 + 0.165 * sx**2) * np.sin(u * 1.45) ** 1.0
            z = 0.405 - 0.245 * u**1.55 - 0.02 * sx * u
            r = r * (1 + 0.018 * np.sin(11 * th) * u)
            z = z - 0.012 * np.abs(np.sin(10 * th)) * (u > 0.95)
            X, Y, Z = r * np.sin(th), -r * (0.80 + 0.05 * u) * np.cos(th), z
            bx, by = np.radians(sc[1]), np.radians(sc[0])
            k = u**1.5
            lift = np.clip(-np.cos(th) * -np.sin(by) * 1.0 + np.sin(th) * -np.sin(bx), 0, 1)
            Y = Y + np.sin(by) * 0.26 * k * (np.cos(th) < 0.2)
            X = X - np.sin(bx) * 0.22 * k
            Z = Z + 0.18 * k * lift + 0.012 * fl * u * np.sin(10 * u - 12 * t + 4 * th)
            out[s.cap_] = ap(C, np.stack([X, Y, Z], -1).reshape(-1, 3))
        for ch, so, p, d, w in s.tails:
            a_ = ap(C, np.array([p]) - c0)[0]
            d_ = C[:3, :3] @ np.array(d)
            gust = W + np.array([math.sin(t * 5 + w * 40) * 0.5, math.cos(t * 4.1 + w * 30) * 0.35, 0.55 * math.sin(t * 6.3 + w * 20)]) * (
                0.35 + 0.25 * np.linalg.norm(W - v)
            )
            Pn = ch.step(a_, d_, gust, dt)
            T = np.gradient(Pn, axis=0)
            T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
            sd = C[:3, 0]
            S_ = sd - T * (T @ sd)[:, None]
            S_ /= np.linalg.norm(S_, axis=1)[:, None] + 1e-9
            N_ = np.cross(T, S_)
            nu, nv = so.n
            vv = np.linspace(-0.5, 0.5, nv)
            u = np.linspace(0, 1, nu)
            ww = w * np.interp(u, [0, 0.2, 1], [0.7, 1, 1.15])
            out[so] = (
                Pn[:, None]
                + S_[:, None] * (vv[None, :, None] * ww[:, None, None])
                + N_[:, None] * (0.016 * np.sin(vv[None, :, None] * 7 + u[:, None, None] * 5))
            ).reshape(-1, 3)
        R = {k_: (P_, (P_ - h["P"][k_]) / dt if k_ in h["P"] else None) for k_, P_ in out.items()}
        h["P"] = out
        s.soft.append((f, R))

    def wear(s, f):
        """Put the cloth of frame f on (called before every picture)."""
        for g, R in s.soft:
            if g == f:
                for so, (P, v) in R.items():
                    so.at(P, v)
                return
