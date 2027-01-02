"""The other side of the gate: a grey land made of letters that never arrived, and the giant that keeps them."""

from sets import *


def dune(x, y):
    """Height of the paper desert. Flat where the heroes walk."""
    d = np.hypot(x * 1.0, y * 0.35)
    k = np.clip((d - 3.0) / 9.0, 0, 1)
    k = k * k * (3 - 2 * k)
    a = 0.9 * np.sin(x * 0.16 + 1.3 * np.sin(y * 0.07) + 0.5) + 0.7 * np.sin(y * 0.13 + 1.1 * np.sin(x * 0.09) + 2)
    r = 1 - np.abs(np.sin(x * 0.11 + 0.8 * np.sin(y * 0.055 + 1.0) + y * 0.05))
    return k * (1.1 * a + 3.0 * r**2 + 1.2) + 0.05 * fbm(x, y, 0.7, 3, 2)


class Beyond:
    def __init__(s, sh, mood2=None, towers=True, n=3400, col=None, far=True, wind=1.0, gate_at=None):
        s.sh = sh
        col = s.col = col or collection("Beyond")
        r = np.random.default_rng(21)
        m, nn = new("PaperSand")
        P = nn("ShaderNodeNewGeometry").outputs["Position"]
        v = nn("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 3.4, "Randomness": 1.0}, distance="CHEBYCHEV")
        ce = nn("ShaderNodeSeparateColor", {0: v.outputs["Color"]})
        ed = nn.step(v.outputs["Distance"], 0.60, 0.44)
        ln = nn(
            "ShaderNodeTexWave",
            {
                "Vector": nn(
                    "ShaderNodeVectorRotate",
                    {"Vector": P, "Axis": (0, 0, 1), "Angle": nn.m("MULTIPLY", ce.outputs[0], 6.28)},
                    rotation_type="AXIS_ANGLE",
                ).outputs[0],
                "Scale": 9.0,
                "Distortion": 3.0,
                "Detail": 3.0,
                "Detail Scale": 6.0,
            },
        ).outputs[1]
        ink = nn.m("MULTIPLY", nn.step(ln, 0.80, 0.93), nn.m("MULTIPLY", nn.step(nn.noise(P, 34.0, 2.0), 0.44, 0.56), ed))
        base = nn.mix(ce.outputs[1], "c4beb4", "8f8b86")
        c = nn.mix(nn.m("MULTIPLY", ink, 0.55), nn.mix(ed, "55524e", base), "2c2a30")
        finish(
            nn,
            nn(
                "ShaderNodeBsdfPrincipled",
                {
                    "Base Color": c,
                    "Roughness": 0.9,
                    "Normal": nn(
                        "ShaderNodeBump",
                        {
                            "Strength": 0.7,
                            "Distance": 0.05,
                            "Height": nn.m("ADD", nn.m("MULTIPLY", ce.outputs[2], ed), nn.m("MULTIPLY", nn.noise(P, 7.0, 4.0), 0.3)),
                        },
                    ).outputs[0],
                },
            ),
        )
        rs = np.concatenate([np.linspace(0, 40, 130), np.geomspace(41, 900, 50)])
        a = np.linspace(0, 2 * np.pi, 200, endpoint=False)
        A, B = np.meshgrid(rs, a, indexing="ij")
        X, Y = A * np.cos(B), A * np.sin(B)
        Z = dune(X, Y)
        mesh("sand", np.stack([X, Y, Z], -1).reshape(-1, 3), grid(len(rs), 200, True), m, col=col)
        D = 1.0 + 30 * r.random(n) ** 1.6
        th = r.uniform(0, 6.2832, n)
        p = np.stack([D * np.cos(th), D * np.sin(th)], -1)
        z = dune(p[:, 0], p[:, 1]) + 0.02
        q = quat_mul(quat_mul(axq((0, 0, 1), r.uniform(0, 360, n)), axq((1, 0, 0), 90 + r.normal(0, 24, n))), axq((0, 1, 0), r.normal(0, 18, n)))
        G = Sheets("lying", n, paper_mat("GreyLetters", tint="b4b0aa", trans=0.15), seed=4, col=col)
        sz = r.uniform(0.20, 0.34, n) * (1 + D / 40)
        G.at(np.stack([p[:, 0], p[:, 1], z], -1), np.stack([sz, sz, sz * 0.7], -1), q)
        if towers:
            pm = [paint(f"Stack{i}", c, 0.88, bump=0.3, bscale=20, grime=0.35) for i, c in enumerate(("c8c2b6", "aaa59c", "dcd6ca"))]
            T = []
            for k in range(3):
                L = [[], [], []]
                x = y = 0.0
                for i in range(70):
                    x += r.normal() * 0.05
                    y += r.normal() * 0.05
                    L[i % 3].append(rbox((r.uniform(1.3, 1.9), r.uniform(0.9, 1.3), 0.16), 0.02, (x, y, 0.08 + i * 0.165), 1, rz=r.uniform(-16, 16)))
                T.append(proto(f"stack{k}", [(pm[i], L[i]) for i in range(3)], False))
            for i, (x, y, sc) in enumerate(
                (
                    (-7.5, 9, 0.9),
                    (8.2, 7, 1.0),
                    (-11, 1, 1.2),
                    (12, -2, 1.1),
                    (-15, 20, 1.6),
                    (16, 22, 1.5),
                    (-24, 34, 2.2),
                    (26, 38, 2.4),
                    (-9, -9, 0.9),
                    (10, -12, 1.2),
                    (-36, 60, 3.2),
                    (38, 66, 3.0),
                    (3, 74, 2.6),
                    (-20, -16, 1.5),
                    (22, -20, 1.6),
                    (-14, 48, 2.3),
                )
            ):
                obj(
                    "tw",
                    T[i % 3],
                    col,
                    (x, y, float(dune(np.array(float(x)), np.array(float(y)))) - 0.6),
                    r.uniform(0, 6),
                    sc,
                    (r.normal() * 0.05, r.normal() * 0.05),
                )
        lo, sp = np.array([-9, -6, 0.0]), np.array([18, 24, 9.0])
        flutter(
            sh,
            "air",
            130,
            lambda t, K: np.mod(
                np.stack([K["a"], K["b"], K["c"]], -1) * sp
                + np.array([1.3, -0.5, -0.16]) * wind * t * (0.6 + K["d"][:, None])
                + np.stack([0.3 * np.sin(1.3 * t + 6 * K["e"]), 0.2 * np.cos(t + 6 * K["d"]), 0.25 * np.sin(1.1 * t + 9 * K["e"])], -1),
                sp,
            )
            + lo,
            (0.18, 0.32),
            8,
            paper_mat("GreyLetters"),
            (40, 200),
            col,
        )


def surf_cards(n, seed):
    r = np.random.default_rng(seed)
    return r.random(n), r.uniform(0, 2 * np.pi, n), r.normal(size=(n, 3)), r


class Keeper:
    """Fourteen metres of unsent letters with one red seal for an eye. pose(t) -> dict: rise, lean, turn, side, arms {'L': (shoulder->elbow, elbow->hand targets)}, open (mouth), eye (power)."""

    def __init__(s, sh, at=(0, 15, 0), face=(0, -1), scale=1.0, col=None, tint="f6f0e4", n=3300):
        s.sh, s.at_, s.k = sh, np.array(at, float), scale
        col = s.col = col or collection("Keeper")
        s.mat = paper_mat("KeeperPaper", "pages.png", None, 0.28, "fff0d8", 0.05, tint)
        s.mat2 = paper_mat("KeeperLetters", "letters.png", "back.png", 0.28, "fff0d8", 0.05, tint)
        dark = paint("KeeperDark", "17151a", 0.9, cloth=1.0, grime=0.4)
        s.r = np.random.default_rng(31)
        s.N = dict(body=n, hood=1150, L=900, R=900)
        s.sw = {}
        s.rnd = {}
        for i, (k, c) in enumerate(s.N.items()):
            u, th, j, r = surf_cards(c, 40 + i)
            s.rnd[k] = (u, th, j, r.uniform(0.55, 1.15, c), r.uniform(0, 6.28, c), r.random(c))
            s.sw[k] = Sheets("k_" + k, c, s.mat if i % 2 == 0 else s.mat2, (2, 1) if i % 2 == 0 else (2, 2), 50 + i, col, HUNG)
        s.core = Soft("k_core", 26, 40, [dark], col, wrap=True, thick=0)
        s.hoodc = Soft("k_hoodc", 20, 36, [dark], col, wrap=True, thick=0)
        s.armc = {d: Soft("k_arm" + d, 22, 14, [dark], col, wrap=True, thick=0) for d in "LR"}
        red = paint("KeeperString", "c01420", 0.5, weave=0.5, glow=("ff2010", 0.12))
        s.strs = [Soft(f"k_str{i}", 60, 6, [red], col, wrap=True, thick=0) for i in range(7)]
        s.head = bpy.data.objects.new("k_head", None)
        col.objects.link(s.head)
        s.head.rotation_mode = "QUATERNION"
        br = paint("KeeperBrass", "b07a2c", 0.32, 1.0, grime=0.6, bump=0.4, bscale=5)
        s.eye = light_mat("KeeperEye", "ff2a14", 14.0)
        s.maw = light_mat("KeeperMaw", "ff3a1c", 5.0)
        M = lambda nm, g, m, par=None: mesh("k_" + nm, *g, m, col=col, parent=par or s.head)
        M("face", blob((1.05, 0.9, 1.25), (0.9, 0.9), 20, 30, c=(0, 0.25, 0)), paint("KeeperFace", "060507", 1.0))
        a = np.linspace(0, 2 * np.pi, 49)
        M("eyering", tube(np.stack([0.50 * np.cos(a), np.full(49, -0.80), 0.36 + 0.50 * np.sin(a)], -1), 0.085, 10, cap=False), br)
        g = seal(0.44, (0, -0.66, 0.36), 0.20, 3)
        M("eye", g, s.eye)
        M("pupil", blob((0.10, 0.05, 0.25), (1, 1), 10, 16, c=(0, -0.90, 0.36)), paint("KeeperPupil", "0a0000", 0.3))
        M(
            "lips",
            join(
                [
                    rbox((1.25, 0.24, 0.13), 0.04, (0, -0.74, -0.36), 2),
                    rbox((0.13, 0.24, 0.52), 0.04, (-0.60, -0.74, -0.57), 2),
                    rbox((0.13, 0.24, 0.52), 0.04, (0.60, -0.74, -0.57), 2),
                ]
            ),
            br,
        )
        M("mawl", rbox((1.08, 0.05, 0.36), 0.01, (0, -0.60, -0.56), 1), s.maw)
        s.jaw = bpy.data.objects.new("k_jaw", None)
        col.objects.link(s.jaw)
        s.jaw.parent = s.head
        s.jaw.rotation_mode = "QUATERNION"
        s.jaw.location = (0, -0.80, -0.42)
        M("flap", rbox((1.10, 0.05, 0.40), 0.02, (0, 0, -0.20), 2), br, s.jaw)
        M("flapt", moved(text("NO RETURN", 0.145, 0.012, "Cinzel-wght.ttf"), (0, -0.035, -0.20)), paint("KeeperInk", "120a06", 0.6), s.jaw)
        M("riv", join([blob((0.035, 0.03, 0.035), (1, 1), 6, 10, c=(x, -0.87, z)) for x in (-0.6, 0.6) for z in (-0.36, -0.78)]), br)
        s.light = lamp("k_eye", (0, 0, 0), "ff3418", 0.0, 0.4)
        s.light.parent = s.head
        s.light.location = (0, -1.5, 0.36)
        s.hand = {}
        pap = paint("KeeperHand", "c4bdb0", 0.88, bump=0.6, bscale=3, grime=0.5)
        for d in "LR":
            h = bpy.data.objects.new("k_hand" + d, None)
            col.objects.link(h)
            h.rotation_mode = "QUATERNION"
            x = 1 if d == "L" else -1
            M("palm", rbox((1.35, 0.55, 1.25), 0.16, (0, 0, -0.6), 3, top=0.8), pap, h)
            M("wrist", blob((0.47, 0.45, 0.50), (0.9, 0.9), 12, 18, c=(0, 0, 0.06)), pap, h)
            F_ = []
            for i, (fx, L, sp) in enumerate(((-0.50, 1.05, 10), (-0.17, 1.25, 3), (0.17, 1.2, -4), (0.50, 1.0, -12))):
                j = [bpy.data.objects.new(f"k_f{d}{i}{q}", None) for q in range(2)]
                [col.objects.link(q) for q in j]
                j[0].parent = h
                j[0].location = (fx * 1.05, 0, -1.18)
                j[1].parent = j[0]
                j[1].location = (0, 0, -L * 0.55)
                for q in j:
                    q.rotation_mode = "QUATERNION"
                M("fa", rbox((0.27, 0.27, L * 0.6), 0.08, (0, 0, -L * 0.27), 2), pap, j[0])
                M("fb", join([tube([(0, 0, 0), (0, -0.01, -L * 0.34), (0, -0.05, -L * 0.66)], [0.125, 0.10, 0.012], 7)]), pap, j[1])
                M("fr", rbox((0.30, 0.30, 0.07), 0.02, (0, 0, -L * 0.50), 1), red, j[0])
                F_.append((j, sp))
            j = [bpy.data.objects.new(f"k_t{d}{q}", None) for q in range(2)]
            [col.objects.link(q) for q in j]
            j[0].parent = h
            j[0].location = (-x * 0.62, -0.1, -0.35)
            j[1].parent = j[0]
            j[1].location = (0, 0, -0.55)
            [setattr(q, "rotation_mode", "QUATERNION") for q in j]
            M("ta", rbox((0.30, 0.30, 0.62), 0.09, (0, 0, -0.28), 2), pap, j[0])
            M("tb", tube([(0, 0, 0), (0, -0.01, -0.30), (0, -0.05, -0.60)], [0.135, 0.10, 0.012], 7), pap, j[1])
            s.hand[d] = (h, F_, j)
        s.last = {}
        s.rec = []

    # body surface in its own space: u 0 = ground, 1 = neck
    def prof(s, u):
        return np.interp(u, [0, 0.12, 0.35, 0.60, 0.80, 0.90, 1.0], [3.9, 3.3, 2.5, 2.35, 2.75, 2.1, 1.1]), 10.6 * u

    def place(s, P, B):
        """Body space -> world: bend forward more with height, sway, rise out of the ground."""
        z = P[..., 2]
        k = np.clip(z / 10.6, 0, 1.25)
        a = np.radians(B["lean"]) * k**1.5
        b = np.radians(B["side"]) * k**1.5
        X = P[..., 0] + np.sin(b) * z * 0.8
        Y = P[..., 1]
        y2 = Y * np.cos(a) - z * np.sin(a) * 0.85
        z2 = z * (0.3 + 0.7 * np.cos(a)) + Y * np.sin(a) * 0.6
        c, q = math.cos(math.radians(B["turn"])), math.sin(math.radians(B["turn"]))
        return np.stack([X * c - y2 * q, X * q + y2 * c, z2 + B["rise"]], -1) * s.k + s.at_

    def act(s, fn):
        """fn(t) -> pose. Writes cards, core, head, hands for every frame."""
        D0 = dict(
            rise=0.0,
            lean=12.0,
            side=0.0,
            turn=0.0,
            open=0.0,
            eye=14.0,
            nod=0.0,
            look=0.0,
            L=((3.6, -0.6, 5.6), (3.9, -2.6, 2.6), (0, 0, 0)),
            R=((-3.6, -0.6, 5.6), (-3.9, -2.6, 2.6), (0, 0, 0)),
            curl=25.0,
            flow=1.0,
        )
        dt = 1 / FPS
        for f in range(-1, s.sh.n + 2):
            t = s.sh.t(f)
            B = dict(D0)
            B.update(fn(t))
            C = {}
            W = s.place
            # cloak
            u, th, j, z, ph, q = s.rnd["body"]
            u = u**0.85 * 0.98
            rr, h = s.prof(u)
            rr = rr * (1 + 0.07 * np.sin(5 * th + 3 * u + 0.5)) + 0.10
            wv = 0.16 * np.sin(2.1 * t * B["flow"] + ph)
            P = np.stack([rr * np.cos(th) * 1.18, rr * np.sin(th) * 0.86, h], -1)
            E = np.stack([(rr + 0.3) * np.cos(th) * 1.18, (rr + 0.3) * np.sin(th) * 0.86, h - 0.1], -1)
            Dn = np.stack([(rr + 0.16 + wv) * np.cos(th + 0.1 * j[:, 0]) * 1.18, (rr + 0.16 + wv) * np.sin(th + 0.1 * j[:, 0]) * 0.86, h - 1.0], -1)
            C["body"] = s.cards(W(P, B), W(E, B) - W(P, B), W(Dn, B) - W(P, B), j, 0.26, z * 1.15 * s.k)
            uu, tt = np.meshgrid(np.linspace(-0.04, 1, 26), np.linspace(0, 2 * np.pi, 40, endpoint=False), indexing="ij")
            rr, h = s.prof(np.clip(uu, 0, 1))
            h = 10.6 * uu
            C["core"] = W(np.stack([rr * 0.95 * np.cos(tt) * 1.18, rr * 0.95 * np.sin(tt) * 0.86, h], -1), B).reshape(-1, 3)
            # hood: an open egg, the opening looks forward and down
            hc = np.array([0, -0.55, 11.1])
            hr = np.array([1.75, 1.75, 2.15])
            u, th, j, z, ph, q = s.rnd["hood"]
            el = np.radians(-50 + 140 * u)
            az = np.radians(-90) + np.radians(42 + (360 - 84) * (th / 6.2832))
            tip = np.clip(u - 0.55, 0, 1) * 1.1

            def hp(el, az, k=1.0):
                x = np.stack([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)], -1) * hr * k
                x[..., 1] += 0.9 * np.clip(np.sin(el), 0, 1) ** 2
                x[..., 2] += 0.35 * np.clip(np.sin(el), 0, 1) ** 3
                return x + hc

            hq = QZ(B["look"]) @ rot(-B["nod"], 0, 0)
            Mh = np.array(hq.to_matrix())
            HP = lambda p: W((p - hc) @ Mh.T + hc, B)
            P = hp(el, az)
            E = hp(el, az, 1.15)
            Dn = hp(el - 0.35, az, 1.06)
            C["hood"] = s.cards(HP(P), HP(E) - HP(P), HP(Dn) - HP(P), j, 0.22, z * 0.85 * s.k)
            ee, aa = np.meshgrid(np.radians(np.linspace(-58, 90, 20)), np.radians(-90) + np.radians(np.linspace(38, 322, 36)), indexing="ij")
            C["hoodc"] = HP(hp(ee, aa, 0.95)).reshape(-1, 3)
            o = HP((hc + [0, -0.85, -0.42])[None])[0]
            fw = HP((hc + [0, -1.85, -0.52])[None])[0] - o
            qh = V(fw).to_track_quat("-Y", "Z")
            # arms
            A = {}
            for d in "LR":
                x = 1 if d == "L" else -1
                S0 = np.array([x * 2.55, -0.15, 8.9])
                el_, ha, hr_ = B[d]
                sp = W(S0[None], B)[0]
                e_ = s.at_ + (np.array(el_) + [0, 0, B["rise"]]) * s.k if len(el_) == 3 else el_
                h_ = np.array(ha, float) * s.k + s.at_ if B.get("local", True) else np.array(ha, float)
                v_ = np.linspace(0, 1, 23)
                bez = lambda v: (1 - v)[:, None] ** 2 * sp + 2 * ((1 - v) * v)[:, None] * (2 * e_ - (sp + h_) / 2) + v[:, None] ** 2 * h_
                K_ = bez(v_[:22])
                T_ = np.gradient(K_, axis=0)
                T_ /= np.linalg.norm(T_, axis=1)[:, None]
                rad = np.interp(v_[:22], [0, 0.25, 0.6, 0.95], [1.25, 0.85, 0.62, 0.50]) * s.k
                up = np.array([0, 1.0, 0.2])
                X_ = np.cross(up, T_)
                X_ /= np.linalg.norm(X_, axis=1)[:, None]
                Y_ = np.cross(T_, X_)
                aa = np.linspace(0, 2 * np.pi, 14, endpoint=False)
                C["arm" + d] = (
                    K_[:, None] + rad[:, None, None] * 0.92 * (np.cos(aa)[None, :, None] * X_[:, None] + np.sin(aa)[None, :, None] * Y_[:, None])
                ).reshape(-1, 3)
                u, th, j, z, ph, q = s.rnd[d]
                ix = u * 20.9
                i0 = ix.astype(int)
                fr = (ix - i0)[:, None]
                mixv = lambda a: a[i0] * (1 - fr) + a[i0 + 1] * fr
                c_, t_, x_, y_ = (mixv(a) for a in (K_, T_, X_, Y_))
                ra = np.interp(u, [0, 0.25, 0.6, 0.95], [1.25, 0.85, 0.62, 0.50])[:, None] * s.k
                nr = np.cos(th)[:, None] * x_ + np.sin(th)[:, None] * y_
                P = c_ + nr * (ra + 0.05)
                dn = t_ * 0.9 + nr * (0.25 + 0.12 * np.sin(2.6 * t + ph))[:, None] + np.array([0, 0, -0.35])
                C[d] = s.cards(P, nr, dn, j, 0.30, z * 0.72 * s.k)
                A[d] = (h_, T_[-1], hr_)
            if B.get("burst") is not None and B["burst"] > 0:
                ub = B["burst"]
                ce = W(np.array([[0.0, 0.0, 5.8]]), B)[0]
                for k_ in ("body", "hood", "L", "R"):
                    P, z_, q_ = C[k_]
                    u_, th_, j_, zz, ph_, rq = s.rnd[k_]
                    d_ = P - ce
                    L_ = np.linalg.norm(d_, axis=1)[:, None] + 0.5
                    w_ = np.clip(ub - 0.30 * (L_[:, 0] / 9.0), 0, 9)[:, None]
                    sp_ = (9.5 + 13 * rq)[:, None]
                    dr = (1 - np.exp(-1.35 * w_)) / 1.35
                    P = (
                        P
                        + (d_ / L_ * 1.1 + j_ * 0.45) * sp_ * dr
                        + np.array([0, 0, 1.0]) * (4.5 * dr - 1.1 * w_**1.6)
                        + np.stack([0.5 * np.sin(3 * w_[:, 0] + ph_), 0.5 * np.cos(2.6 * w_[:, 0] + ph_), 0 * ph_], -1) * np.clip(w_, 0, 1)
                    )
                    P[:, 0] += np.where(P[:, 0] < 0, -1, 1) * np.maximum(0, 2.6 - np.abs(P[:, 0])) * np.clip((7.5 - P[:, 1]) / 3.5, 0, 1)
                    a_ = np.radians((220 + 500 * rq) * w_[:, 0])
                    ax_ = j_ / (np.linalg.norm(j_, axis=1)[:, None] + 1e-6)
                    C[k_] = (
                        P,
                        z_ * (1 - 0.45 * np.clip(w_ * 0.5, 0, 1)),
                        quat_mul(np.concatenate([np.cos(a_ / 2)[:, None], ax_ * np.sin(a_ / 2)[:, None]], 1), q_),
                    )
                kk = max(0.0, 1 - ub * 3.2)
                for k_ in ("core", "hoodc", "armL", "armR"):
                    m_ = C[k_].mean(0)
                    C[k_] = m_ + (C[k_] - m_) * kk
            s.rec.append((f, C, o, qh, A, B))
        K = ("body", "hood", "L", "R")
        for i, (f, C, o, qh, A, B) in enumerate(s.rec):
            p = s.rec[max(0, i - 1)][1]
            C["_v"] = {k: (C[k][0] - p[k][0]) / dt for k in K}
            C["_c"] = {k: (C[k] - p[k]) / dt for k in ("core", "hoodc", "armL", "armR")}
            if f < 0:
                continue
            R = s.sh.R
            gone = max(0.0001, 1 - 4 * max(0, B.get("burst") or 0))
            R.put(s.head, f, o, qh, s.k * 1.12 * gone)
            R.put(s.jaw, f, None, QX(78 * B["open"]))
            R.put(s.light.data, f, energy=B["eye"] * 26 * s.k**2)
            for d in "LR":
                h, F_, th_ = s.hand[d]
                h_, T_, hr_ = A[d]
                z_ = -V(T_)
                x_ = V((1, 0, 0))
                x_ = (x_ - z_ * x_.dot(z_)).normalized()
                y_ = z_.cross(x_)
                q = Matrix((x_, y_, z_)).transposed().to_quaternion() @ rot(hr_[0], hr_[1], hr_[2])
                R.put(h, f, h_, q, s.k * gone)
                cu = B["curl"] if not isinstance(B["curl"], dict) else B["curl"][d]
                for j_, sp_ in F_:
                    R.put(j_[0], f, None, rot(cu * 0.8, sp_ * (1 - cu / 90), 0))
                    R.put(j_[1], f, None, rot(cu * 1.1, 0, 0))
                xx = 1 if d == "L" else -1
                R.put(th_[0], f, None, rot(cu * 0.5, xx * (48 - cu * 0.3), 0))
                R.put(th_[1], f, None, rot(cu * 0.6, -xx * 20, 0))
            e = s.eye.node_tree.nodes["POWER"].outputs[0]
            e.default_value = B["eye"]
            e.keyframe_insert("default_value", frame=max(0, f))
            e = s.maw.node_tree.nodes["POWER"].outputs[0]
            e.default_value = 0.5 + 9 * B["open"]
            e.keyframe_insert("default_value", frame=max(0, f))
        s.by = {r[0]: r for r in s.rec}
        s.sh.tick(s.show)

    def cards(s, P, out_, dn, j, jit, z):
        """Cards that hang along dn with their face turned to out_. Returns positions, sizes, quaternions."""
        zc = -dn / (np.linalg.norm(dn, axis=1)[:, None] + 1e-9)
        zc = zc + j * jit * 0.55
        zc /= np.linalg.norm(zc, axis=1)[:, None]
        y = -out_ / (np.linalg.norm(out_, axis=1)[:, None] + 1e-9) + j[:, ::-1] * jit
        y = y - zc * (y * zc).sum(1)[:, None]
        y /= np.linalg.norm(y, axis=1)[:, None]
        x = np.cross(y, zc)
        return P - zc * (-0.15), np.stack([z * 0.78, z, z * 1.05], -1), quat_of(np.stack([x, y, zc], -1))

    def show(s, t):
        f = int(round(t * FPS)) + 1
        C = s.by[f][1]
        for k in ("body", "hood", "L", "R"):
            P, z, q = C[k]
            s.sw[k].at(P, z, q, vel=C["_v"][k])
        for k, so in (("core", s.core), ("hoodc", s.hoodc), ("armL", s.armc["L"]), ("armR", s.armc["R"])):
            so.at(C[k], C["_c"][k])
        B = s.by[f][5]
        r = np.random.default_rng(77)
        for i, so in enumerate(s.strs):
            u0, du, t0, dth = r.uniform(0.25, 0.9), r.uniform(-0.18, 0.18), r.uniform(0, 6.28), r.choice([-1, 1]) * r.uniform(4.5, 7.0)
            v = np.linspace(0, 1, 60)
            uu = np.clip(u0 + du * v, 0.1, 0.98)
            th = t0 + dth * v
            rr, h = s.prof(uu)
            rr = rr * (1 + 0.07 * np.sin(5 * th + 3 * uu + 0.5)) + 0.50
            P = s.place(np.stack([rr * np.cos(th) * 1.18, rr * np.sin(th) * 0.86, h + 0.10 * np.sin(9 * v)], -1), B)
            so.at(tube(P, 0.05 * s.k * max(0.001, 1 - 5 * max(0, B.get("burst") or 0)), 6, cap=False)[0])


def quat_of(m):
    w = np.sqrt(np.maximum(0, 1 + m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2])) / 2
    x = np.copysign(np.sqrt(np.maximum(0, 1 + m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2])) / 2, m[:, 2, 1] - m[:, 1, 2])
    y = np.copysign(np.sqrt(np.maximum(0, 1 - m[:, 0, 0] + m[:, 1, 1] - m[:, 2, 2])) / 2, m[:, 0, 2] - m[:, 2, 0])
    z = np.copysign(np.sqrt(np.maximum(0, 1 - m[:, 0, 0] - m[:, 1, 1] + m[:, 2, 2])) / 2, m[:, 1, 0] - m[:, 0, 1])
    return np.stack([w, x, y, z], -1)
