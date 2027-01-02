"""Cameras, poses and the recorder for one shot. Every shot is a function that fills a Shot and nothing is simulated twice: any picture can be rendered alone."""

import sys, os, time
from look import *
from fx import *
from hero import *

FPS = 24


def chain(P, *b):
    q = Q()
    for k in b:
        q = q @ bend(k, P.get(k, (0, 0, 0)))
    return q


def headto(P, q):
    """Turn the head to a direction in the body's own space, whatever the back is doing."""
    P["Head"] = chain(P, "Hips", "Chest", "Neck").inverted() @ q
    return P


def handto(P, side, at, q=None, pole=(0, 0.6, -1)):
    """Put the middle of a hand on a point given in the body's own space. q turns the hand, without q the hand follows the arm."""
    o = V((0, 0, -0.06))
    w = V(at) - (q @ o if q else V((0, 0, 0)))
    P.update(reach(P, side, w, pole))
    if q:
        fore = chain(P, "Hips", "Chest") @ P[f"{side}_Shoulder"] @ P[f"{side}_Elbow"]
        P[f"{side}_Wrist"] = fore.inverted() @ q
    return P


def footto(P, side, at, pole=(0, -1, 0.1), flat=True):
    P.update(reach(P, side, at, pole, True))
    if flat:
        P[f"{side}_Ankle"] = (chain(P, "Hips") @ P[f"{side}_Hip"] @ P[f"{side}_Knee"]).inverted()
    return P


def stand(t, **k):
    b = math.sin(t * 2.1)
    P = dict(
        drop=(0, 0, -0.004 + 0.004 * b),
        Chest=(1.4 * b, 0, 0),
        Head=(-1.2 * b, 0, 0),
        L_Shoulder=(-2 + b, -7, 0),
        R_Shoulder=(-2 + b, 7, 0),
        L_Elbow=(14, 0, 0),
        R_Elbow=(14, 0, 0),
    )
    P.update(k)
    return P


def past(a, b, k):
    """slerp that may shoot over the goal."""
    if 0 <= k <= 1:
        return a.slerp(b, k)
    x, g = (a.inverted() @ b).to_axis_angle()
    g = (g + math.pi) % (2 * math.pi) - math.pi
    return a @ Q(x, g * k)


def mixp(a, b, k):
    """Blend two poses, 0..1."""
    O = {}
    for n in set(a) | set(b):
        x, y = a.get(n, (0, 0, 0)), b.get(n, (0, 0, 0))
        if n[0] == "_" or n == "drop":
            O[n] = tuple(lerp(p, q, k) for p, q in zip(x, y)) if hasattr(x, "__len__") else lerp(x, y, k)
        else:
            O[n] = past(bend(n, x), bend(n, y), k)
    return O


def walk(t, hz=0.95, big=1.0, heavy=0.0, **k):
    """One full step cycle per 1/hz seconds. Feet are placed on the ground, so they never slide: speed = stride(...) m/s."""
    a = 6.2832 * hz * t
    P = dict(
        drop=(0, 0, -0.035 - 0.03 * heavy + 0.022 * abs(math.cos(a)) * big),
        Hips=(0, 1.5 * math.sin(a), 6 * math.sin(a) * big),
        Chest=(5 + 5 * heavy, -1.5 * math.sin(a), -10 * math.sin(a) * big),
    )
    L = 0.21 * big
    for s, ph, x in (("L", 0, 1), ("R", 0.5, -1)):
        u = (hz * t + ph) % 1
        if u < 0.5:
            y = -L + 4 * L * u
            z = 0.085
            pitch = -14 * ss(u, 0.09, 0) + 24 * ss(u, 0.40, 0.5)
        else:
            v = (u - 0.5) * 2
            y = L - 2 * L * ss(v)
            z = 0.085 + 0.13 * math.sin(v * math.pi) * big
            pitch = lerp(24, -14, ss(v))
        footto(P, s, (x * 0.148, y, z))
        P[f"{s}_Ankle"] = P[f"{s}_Ankle"] @ rot(-pitch * 1.0, 0, 0)
    s = math.sin(a)
    P.update(
        L_Shoulder=(-24 * s * big * 1.0 * -1, -7, 0),
        R_Shoulder=(-24 * s * big, 7, 0),
        L_Elbow=(18 - 8 * s, 0, 0),
        R_Elbow=(18 + 8 * s, 0, 0),
        Head=(-5 - 4 * heavy, 0, 4 * s * big),
    )
    P.update(k)
    return P


def stride(hz=0.95, big=1.0):
    return 4 * 0.21 * big * hz  # metres per second that fit the walk above


def run(t, hz=2.1, **k):
    """Big anime run: long flight, arms pumping, body forward."""
    a = 6.2832 * hz * t
    P = dict(
        drop=(0, 0, -0.05 + 0.09 * abs(math.sin(a))), Hips=(10, 0, 9 * math.sin(a)), Chest=(16, 0, -18 * math.sin(a)), Head=(-20, 0, 8 * math.sin(a))
    )
    for s, ph in (("L", 0.0), ("R", math.pi)):
        c = math.cos(a + ph)
        d = math.sin(a + ph)
        P[f"{s}_Hip"] = (18 + 52 * c, 0, 0)
        P[f"{s}_Knee"] = (-12 - 88 * ss(d, -0.2, 1.0) * 1.0 - 10 * max(0, -c), 0, 0)
        P[f"{s}_Ankle"] = (-10 + 24 * max(0, -c), 0, 0)
        P[f"{s}_Shoulder"] = (-62 * c, (-12 if s == "L" else 12), 0)
        P[f"{s}_Elbow"] = (78 + 14 * c, 0, 0)
    P.update(k)
    return P


def springs(b, M, st, dt):
    """Hair and bag lag behind."""
    H = np.array(M["Head"])
    o = H[:3, 3] + H[:3, :3] @ np.array([0, 0, 0.30])
    B_ = np.array(M["Hips"])
    ob = B_[:3, 3] + B_[:3, :3] @ np.array([-0.3, 0, 0.1])
    O = {}
    if "o" not in st:
        st.update(o=o, v=np.zeros(3), ob=ob, vb=np.zeros(3), R=H[:3, :3].copy())
    v = (o - st["o"]) / dt
    a = np.clip((v - st["v"]) / dt, -60, 60)
    vb = (ob - st["ob"]) / dt
    ab = np.clip((vb - st["vb"]) / dt, -60, 60)
    st.update(o=o, v=v, ob=ob, vb=vb)
    al = H[:3, :3].T @ a
    vl = H[:3, :3].T @ (v - st.get("wind", np.zeros(3)))
    dR = st["R"].T @ H[:3, :3]
    w = np.array([dR[2, 1], dR[0, 2], dR[1, 0]]) / dt
    st["R"] = H[:3, :3].copy()
    rest = H[:3, :3].T @ np.array([0, 0, -1.0])
    for n, s in b.springs.items():
        if n == "Bag":
            x = s.step(B_[:3, :3].T @ ab, dt)
            O["Bag"] = (-x[0], x[1] * 0.6, 0)
        else:
            x = s.step(
                al * 0.55,
                dt,
                (
                    np.clip(vl[1] * 2.2 - w[0] * 1.3 - rest[1] * (9 if n != "HBack" else 3), -24, 24),
                    np.clip(-vl[0] * 2.2 - w[1] * 1.3 + rest[0] * 9 - w[2] * (1.6 if n in ("HBack",) else -0.9 if n == "HFront" else 0), -24, 24),
                ),
            )
            O[n] = (float(np.clip(-x[0], -9, 16)) if n == "HBack" else float(-x[0]), float(x[1]), 0)
    return O


class Shot:
    def __init__(s, name, n, pct=75, spp=24, blur=0.5, size=(1080, 1920)):
        s.S = scene(size[0], size[1], pct, spp, FPS, blur)
        s.name, s.n = name, n
        s.cam = camera()
        s.R = Rec()
        s.ticks = []
        s.cast = []
        s.val = []
        s.T = []
        s.wind = V((0, 0, 0))

    def t(s, f):
        return (f - 1) / FPS

    def frames(s):
        return range(0, s.n + 2)

    def shot(s, path, lens=40, shake=0.004, dof=None, fstop=2.0, speed=1.0):
        """path(t, k) -> at, to[, roll[, lens]]; k runs 0..1 over the shot. Adds a small hand-held drift."""
        c = s.cam.data
        c.lens = lens
        if getattr(s, "plain", False):
            shake, dof = 0.0, None
        for f in s.frames():
            t = s.t(f)
            r = path(t, clamp((f - 1) / (s.n - 1)))
            at, to = V(r[0]), V(r[1])
            d = (to - at).length
            u = t * speed + sum(map(ord, s.name)) * 1.7
            at = at + V((wob(u, 1), wob(u, 2), wob(u, 3))) * shake * d
            to = to + V((wob(u, 4), wob(u, 5), wob(u, 6))) * shake * d * 0.8
            s.R.put(s.cam, f, at, look(at, to, (r[2] if len(r) > 2 else 0) + wob(u, 7) * shake * 60))
            s.T.append((f, at.copy()))
            if len(r) > 3:
                s.R.put(c, f, lens=r[3])
            if dof:
                s.R.put(c, f, **{"dof.focus_distance": (V(dof(t) if callable(dof) else dof) - at).length})
        if dof:
            c.dof.use_dof = True
            c.dof.aperture_fstop = fstop

    def play(s, b, fn, at=(0, 0, 0), turn=0.0, wind=None, pre=26):
        """fn(t, k) -> pose dict; may hold _at, _turn, _tilt, _scale. Starts a second early so cloth and hair are already moving."""
        s.cast.append(b)
        st = dict(wind=np.array(wind if wind is not None else s.wind, float))
        W = np.array(wind if wind is not None else s.wind, float)
        b.now = {}
        for f in range(-pre, s.n + 2):
            t = s.t(f)
            P = fn(t, clamp((f - 1) / (s.n - 1)))
            a = P.pop("_at", at)
            u = P.pop("_turn", turn)
            tl = P.pop("_tilt", None)
            sc = P.pop("_scale", 1.0)
            [P.pop(k) for k in list(P) if k[0] == "_"]
            q = QZ(u) @ tl if tl else QZ(u)
            M = b.fk(a, q, P)
            if hasattr(b, "skirt"):
                for k, v in springs(b, M, st, 1 / FPS).items():
                    P.setdefault(k, v)
                M = b.fk(a, q, P)
                b.dress(f, M, t, 1 / FPS, W)
            if f >= 0:
                b.pose(s.R, f, a, u, tilt=tl, scale=sc, **P)
                b.now[f] = M
        return b

    def hold(s, b, hand, o, loc=(0, 0, 0), q=None):
        """Glue a thing into a hand."""
        o.parent = b.j[f"{hand}_Hold"]
        o.location = loc
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = q or Q()

    def value(s, sock, fn):
        s.val.append((sock, fn))

    def tick(s, fn):
        s.ticks.append(fn)

    def render(s, frames=None, out="frames"):
        for b in s.cast:
            if hasattr(b, "keys"):
                b.bakeface()
        for so, fn in s.val:
            for f in s.frames():
                so.default_value = fn(s.t(f))
                so.keyframe_insert("default_value", frame=f)
        s.R.write()
        os.makedirs(out, exist_ok=True)
        t0 = time.time()
        k = 0
        for f in frames or range(1, s.n + 1):
            s.S.frame_set(f)
            [fn(s.t(f)) for fn in s.ticks]
            [b.wear(f) for b in s.cast if hasattr(b, "skirt")]
            s.S.render.filepath = os.path.join(out, f"{s.name}_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
            k += 1
        print(f"DONE {s.name} {k} frames {time.time() - t0:.1f}s", flush=True)
