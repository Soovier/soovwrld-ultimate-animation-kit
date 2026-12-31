"""Never Wake The Scripter: 33 shots, 1,836 pictures, 61 seconds at 30 a second.

python reel.py list                              every shot and its length
python reel.py s09 25 8 20 20                    one small test picture (size 25 %, 8 samples, picture 20)
python reel.py s09 75 32                         one finished shot, 810 x 1440
python reel.py all 75 32                         the whole film, one shot after the other (faster: colab_job.py)

SHOT [size %] [samples] [first] [last] [every] [folder]. Finished pictures are skipped. AGAIN=1 before the command
makes them again, CLAY=1 shows only grey shapes. Works with "pip install bpy" or with Blender itself:
blender -b --python-exit-code 1 -P reel.py -- s09 75 32
"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from look import *; from cast import *; from world import *; from fx import *; from foes import *
B4 = bool(os.environ.get('BEFORE')); FPS = 30; OUT = os.environ.get('OUT', 'frames'); QZ = lambda a: Q((0, 0, 1), math.radians(a)); QY = lambda a: Q((0, 1, 0), math.radians(a)); QX = lambda a: Q((1, 0, 0), math.radians(a))
SEAT = V((0, .80, 0)); PRESS = {'ENTER': 0, 'SPACE': 0, 'DELETE': 0}
def chain(P, *b):
    q = Q()
    for k in b: q = q @ bend(k, P.get(k, (0, 0, 0)))
    return q
def headto(P, q): """Turn the head to a direction in the body's own space, whatever the back is doing."""; P['Head'] = chain(P, 'Hips', 'Chest', 'Neck').inverted() @ q; return P
def handto(P, side, tip, q, pole=(0, .6, -1), finger=True):
    """Put the index fingertip (or the palm) on a point given in body space. q turns the hand, rest is fingers down."""
    o = V((0, -.072, -.250)) if finger else V((0, 0, -.13)); w = V(tip) - q @ o; P.update(reach(P, side, w, pole)); fore = chain(P, 'Hips', 'Chest') @ P.pop(f'_{side}_Wrist'); P[f'{side}_Wrist'] = fore.inverted() @ q; return P
UPR = rot(-30, 0, 0) @ QZ(-78) @ rot(180, 0, 0)  # right index finger up, inside of the hand to the camera (seen from the side, one raised finger looks rude)
def sit(lean=6, **k): P = dict(drop=(0, 0, -.08), Chest=(lean, 0, 0)); [P.update({f'{s}_Hip': (84, x * 5, 0), f'{s}_Knee': (-74, 0, 0)}) for s, x in (('L', -1), ('R', 1))]; P.update(k); return P
def sleep(t, roll=68, lift=0.):
    """Head on the arms, breathing."""
    b = math.sin(t * 2.4); P = sit(39 + 1.2 * b - 26 * lift); headto(P, QY(-roll * (1 - lift)) @ nod(4 + 6 * lift, 0, 0)); L = (1 - lift)
    for s, x in (('L', 1), ('R', -1)): handto(P, s, (x * -.02 - (.06 if x < 0 else -.10), -.44 - (.09 if x > 0 else 0), .865), QZ(x * 78) @ rot(88, 0, 0), pole=(x * 1., .2, -.5), finger=False)
    P.update(FIST('L', .35), **FIST('R', .35)); return P
def hair(P, t, wind=0., side=0.): P['Hair'] = (-14 * wind + 5 * wind * wob(t * 3.1) + 1.5 * wob(t, 3), side + 6 * wind * wob(t * 2.6, 5), 0); return P
def stand(t, **k): P = dict(Chest=(1.2 * math.sin(t * 2), 0, 0), L_Shoulder=(0, -9, 0), R_Shoulder=(0, 9, 0), L_Elbow=(12, 0, 0), R_Elbow=(12, 0, 0)); P.update(FIST('L', .5), **FIST('R', .5)); P.update(k); return P
def walk(t, hz=1.7, big=1., **k):
    a = 6.2832 * hz * t; s = math.sin(a); c = math.cos(a); P = dict(drop=(0, 0, -.03 + .035 * abs(c) * big), Hips=(0, 0, 5 * s), Chest=(5, 0, -9 * s))
    P.update(L_Hip=(30 * s * big, 0, 0), R_Hip=(-30 * s * big, 0, 0), L_Knee=(-38 * max(0, c) * big - 5, 0, 0), R_Knee=(-38 * max(0, -c) * big - 5, 0, 0), L_Shoulder=(-26 * s * big, -10, 0), R_Shoulder=(26 * s * big, 10, 0), L_Elbow=(24, 0, 0), R_Elbow=(24, 0, 0)); P.update(FIST('L'), **FIST('R')); P.update(k); return P

def clay():
    """Every surface plain grey, one soft sky: shows what is only shape and motion."""
    for o in bpy.data.objects:
        if o.type == 'MESH' and any(m and m.use_nodes and 'DISSOLVE' not in m.node_tree.nodes and any(n.type in ('BSDF_TRANSPARENT', 'HOLDOUT') for n in m.node_tree.nodes) for m in o.data.materials): o.hide_render = True
        if o.type == 'LIGHT': o.data.color = (1, 1, 1); o.data.energy *= 1. if o.data.type == 'SUN' else .0
    m = bpy.data.materials.new('Clay'); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.42, .42, .45, 1); b.inputs['Roughness'].default_value = .8; bpy.context.view_layer.material_override = m
    W = bpy.data.worlds.new('ClaySky'); W.use_nodes = True; g = next(n for n in W.node_tree.nodes if n.type == 'BACKGROUND'); g.inputs[0].default_value = (.36, .37, .42, 1); g.inputs[1].default_value = .9; bpy.context.scene.world = W

class Shot:
    def __init__(s, name, n, pct, spp, blur=.5): s.S = scene(1080, 1920, pct, spp, FPS, blur); s.name, s.n = name, n; s.cam = camera(); s.R = Rec(); s.ticks = []; s.cast = []; s.val = []; s.T = []
    def t(s, f): return (f - 1) / FPS
    def frames(s): return range(0, s.n + 2)
    def shot(s, path, lens=40, shake=.006, dof=None, fstop=2.):
        """path(t, k) -> at, to[, roll[, lens]]; k runs 0..1 over the shot. Adds a small hand-held drift."""
        c = s.cam.data; c.lens = lens
        for f in s.frames():
            t = s.t(f); r = path(t, clamp((f - 1) / (s.n - 1))); at, to = V(r[0]), V(r[1]); d = (to - at).length; at = at + V((wob(t, 1), wob(t, 2), wob(t, 3))) * shake * d; to = to + V((wob(t, 4), wob(t, 5), wob(t, 6))) * shake * d * .7; s.R.put(s.cam, f, at, look(at, to, r[2] if len(r) > 2 else 0)); s.T.append((f, at.copy()))
            if len(r) > 3: s.R.put(c, f, lens=r[3])
            if dof: s.R.put(c, f, **{'dof.focus_distance': (V(dof(t)) - at).length})
        if dof: c.dof.use_dof = True; c.dof.aperture_fstop = fstop
    def play(s, b, fn, at=(0, 0, 0), turn=0.):
        """fn(t, k) -> pose dict; may hold _at, _turn, _tilt."""
        s.cast.append(b)
        for f in s.frames():
            t = s.t(f); P = fn(t, clamp((f - 1) / (s.n - 1))); a = P.pop('_at', at); u = P.pop('_turn', turn); tl = P.pop('_tilt', None); [P.pop(k) for k in list(P) if k[0] == '_']; b.pose(s.R, f, a, u, tilt=tl, **P)
    def value(s, sock, fn): s.val.append((sock, fn))
    def tick(s, fn): s.ticks.append(fn)
    def render(s, first, last, step, out):
        for b in s.cast:
            if hasattr(b, 'keys'): b.bakeface()
        for so, fn in s.val:
            for f in s.frames(): so.default_value = fn(s.t(f)); so.keyframe_insert('default_value', frame=f)
        if os.environ.get('CLAY'): clay()
        s.R.write(); os.makedirs(out, exist_ok=True); t0 = time.time(); k = 0
        for f in range(first, min(last, s.n) + 1, step):
            p = os.path.join(out, f'{s.name}_{f:04d}.png')
            if os.path.exists(p) and not os.environ.get('AGAIN'): continue
            s.S.frame_set(f); [fn(s.t(f)) for fn in s.ticks]; s.S.render.filepath = p; bpy.ops.render.render(write_still=True); k += 1
        print(f'DONE {s.name} {k} frames {time.time() - t0:.1f}s', flush=True)

# ------------------------------------------------------------------ pieces used by many shots
def gold(az=62, el=26, hz=(30, 260, .85), **k): p = world('gold', **k); haze(p['haze'], *hz); return sun(az, el, p['sun'], p['power'], 1.2)
def storm(eye, hole=0., az=200, el=45, hz=(40, 420, .75), pw=1.8, **k): p = world('storm', eye=eye, hole=hole, **k); haze(p['haze'], *hz); return sun(az, el, p['sun'], pw, 4)
def doom(eye, az=180, el=14, hz=(40, 420, .8), pw=2.4, **k): p = world('doom', eye=eye, **k); haze(p['haze'], *hz); return sun(az, el, p['sun'], pw, 3)
def sky(sh, k): W = bpy.context.scene.world.node_tree.nodes; sh.value(W['TIME'].outputs[0], lambda t: t * k); return W
def petals(sh, n=260, box=((-7, 7), (-9, 9), (0, 6)), wind=(.7, -.5, -.35), size=(.05, .11), still=None, color=('ff7ac8', 'ffc2e6', 'e0409a'), seed=2, fast=1.):
    m, nn = new('PetalM'); c = nn.ramp(nn('ShaderNodeAttribute', attribute_name='seed').outputs['Fac'], ((0, color[2]), (.5, color[0]), (1, color[1]))); finish(nn, nn('ShaderNodeMixShader', {0: .4, 1: nn('ShaderNodeBsdfDiffuse', {0: c}), 2: nn('ShaderNodeBsdfTranslucent', {0: c})}))
    r = np.random.default_rng(seed); lo = np.array([b[0] for b in box]); sp = np.array([b[1] - b[0] for b in box]); p0 = r.random((n, 3)) * sp; sw = Swarm('petals', n, PETAL, m, seed=r.random(n)); ax = r.normal(size=(n, 3)); w = r.uniform(1.5, 5, n); ph = r.uniform(0, 6.28, n); z = r.uniform(*size, n); W_ = np.array(wind) * fast; fr = r.uniform(.6, 1.4, n)[:, None]
    def go(t):
        if still is not None: t = min(t, still) if still >= 0 else -still
        q = lambda t: np.mod(p0 + W_ * fr * t, sp) + lo + np.stack([.18 * np.sin(1.7 * t + ph), .18 * np.cos(1.3 * t + ph), .08 * np.sin(2.3 * t + ph)], -1); p = q(t); v = (q(t + .01) - p) / .01; v[np.abs(v).max(1) > 60] = 0; v = v * (0 if still is not None else 1); sw.at(p, z, quats(ax, w * t + ph), vel=v)
    sh.tick(go); return sw
class Army:
    """Hundreds of soldiers as copies of one mesh. at(i) decides where each one is."""
    def __init__(s, sh, cols=30, rows=28, gap=1.35, y0=-20., seed=1):
        s.sh = sh; so = soldier(); s.me = so.data; bpy.data.objects.remove(so); s.col = collection('Army'); r = np.random.default_rng(seed); X, Y = np.meshgrid((np.arange(cols) - (cols - 1) / 2) * gap, y0 - np.arange(rows) * gap * 1.25); s.p = np.stack([X.ravel(), Y.ravel(), 0 * X.ravel()], -1) + np.concatenate([r.uniform(-.14, .14, (cols * rows, 2)), np.zeros((cols * rows, 1))], 1); s.n = len(s.p); s.r = r.random((s.n, 6)); s.p[:, 2] = hill(s.p[:, 0], s.p[:, 1]); s.o = [_new(s.me, s.col) for _ in range(s.n)]; s.s = r.uniform(.94, 1.08, s.n)
    def march(s, speed=1.1, hz=1.7):
        for i, o in enumerate(s.o):
            for f in s.sh.frames(): t = s.sh.t(f); a = 6.2832 * hz * t + (int(s.r[i, 0] * 3) * .25); s.sh.R.put(o, f, (s.p[i, 0] + .02 * math.sin(a), s.p[i, 1] + speed * t, s.p[i, 2] + .055 * abs(math.sin(a))), rot(2.5 * math.sin(2 * a), 4 * math.sin(a), 180 + 3 * math.sin(a)), s.s[i])
    def still(s):
        for i, o in enumerate(s.o): o.location = s.p[i]; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = rot(0, 0, 180 + 6 * (s.r[i, 0] - .5)); o.scale = (s.s[i],) * 3
    def blast(s, c, t0, speed, power=17., up=11., keep=lambda i, p: False):
        c = np.array(c)
        for i, o in enumerate(s.o):
            p = s.p[i]; d = p - c; L = np.hypot(d[0], d[1]); ti = t0 + L / speed; k = 1.25 - .5 * min(1, L / 60) + .5 * s.r[i, 1]; v = np.array([d[0] / L * power * k + (s.r[i, 2] - .5) * 5, d[1] / L * power * k, up * (.55 + .9 * s.r[i, 3])]); ax = V((s.r[i, 4] - .5, s.r[i, 5] - .5, .3 * (s.r[i, 0] - .5))).normalized(); w = 5 + 11 * s.r[i, 1]
            for f in s.sh.frames():
                t = s.sh.t(f) - ti
                if t < 0 or keep(i, p): q = rot(0, 0, 180 + 6 * (s.r[i, 0] - .5)); l = p
                else: l = p + v * t + np.array([0, 0, 1.]) - np.array([0, 0, 1.]) * (1 if t == 0 else 1) + np.array([0, 0, -9.8]) * .5 * t * t * .8; l[2] = max(l[2], hill(l[0], l[1]) + .1); q = Q(ax, w * t) @ rot(0, 0, 180)
                s.sh.R.put(o, f, l, q, s.s[i])
def _new(me, col): o = bpy.data.objects.new('sol', me); col.objects.link(o); return o
def dustline(sh, name, n, x, y, v, t0, life=2.4, size=(1.2, 2.6), z=(.1, .8), color='f2d2a4', seed=0, dens=.42, lift=.12, rise=.35):
    r = np.random.default_rng(seed); u = lambda a: r.uniform(a[0], a[1], n); D = Dust(name, np.stack([u(x), u(y), u(z)], -1), np.stack([u(v[0]), u(v[1]), u(v[2])], -1), u(t0), life, u(size), mat=puff_mat(name + 'M', color, dens, lift), rise=rise, seed=seed); sh.tick(lambda t: D.at(t, sh.cam)); return D
def ringdust(sh, name, n, c, speed, t0, r0=1.5, life=1.7, size=(.8, 2.), color='f2d2a4', push=5., span=1.2, seed=0, dens=.45):
    """Dust that is born where the ring passes."""
    r = np.random.default_rng(seed); a = r.uniform(0, 6.2832, n); R0 = r0 + speed * r.random(n) * span; D = Dust(name, np.stack([c[0] + R0 * np.cos(a), c[1] + R0 * np.sin(a), r.uniform(.1, .6, n)], -1), np.stack([push * np.cos(a), push * np.sin(a), r.uniform(.6, 3., n)], -1), t0 + (R0 - r0) / speed, life, r.uniform(size[0], size[1], n) * (1 + R0 / 40), mat=puff_mat(name + 'M', color, dens, .15), rise=.3, seed=seed); sh.tick(lambda t: D.at(t, sh.cam)); return D
def desk_life(sh, D, duck=None):
    for f in sh.frames(): t = sh.t(f); D.duckat(sh.R, f, *(duck(t) if duck else ()))
def zzz(sh, at=(-.36, .02, 1.30)):
    m = light_mat('ZZZ', 'fff2d8', 1.6)
    for i in range(4):
        P, F = text('Z', .16, .016, font='logo.ttf'); o = mesh(f'z{i}', P, F, m, smooth=False)
        for f in sh.frames(): u = ((sh.t(f) + 1.) * .42 + i / 4) % 1; sh.R.put(o, f, V(at) + V((-.16 * u + .06 * math.sin(6 * u + i), -.05, .62 * u)), rot(0, 14 * math.sin(5 * u + i), 0), max(.001, 1.15 * ss(u, 0, .2) * ss(u, 1., .72)))
def key(sh, at, to, size=1.2, color='ffd9b0', power=30.): return area('Key', at, to, size, color, power)

SHOTS = {}
def shot(sec, blur=.5):
    def d(fn): SHOTS[fn.__name__] = (round(sec * FPS), fn, blur); return fn
    return d
# ==================================================================  1. The nap
@shot(1.60)
def s01(sh):
    gold(58, 24); W = Town(); h = Scripter(); sh.play(h, lambda t, k: hair(sleep(t), t), SEAT); h.face(0, 'shut', 'smile'); desk_life(sh, W.desk); zzz(sh); petals(sh, 90, ((-2.5, 2.5), (-1.2, 3), (.2, 2.6))); key(sh, (-1.6, -2.2, 2.2), (0, .3, 1.), 1.4, 'ffd9b0', 45)
    sh.shot(lambda t, k: ((.30 - .10 * k, -1.62 + .22 * ss(k), 1.22), (-.13, .35, 1.02)), 50, dof=lambda t: (-.15, .1, 1.05), fstop=2.2)
@shot(2.30)
def s02(sh):
    gold(300, 22); W = Town(); h = Scripter(); sh.play(h, lambda t, k: hair(sleep(t), t), SEAT); h.face(0, 'shut', 'smile'); desk_life(sh, W.desk); A = Army(sh, 34, 30, 1.35, -17.); A.march(1.1); petals(sh, 120, ((-4, 4), (-6, 4), (.2, 5)))
    dustline(sh, 'dl', 170, (-26, 26), (-60, -17), ((-1, 1), (.5, 2), (.2, .9)), (-3, 2), 3., (1.6, 3.6)); area('Rim', (1.5, 3.4, 3.), (0, .6, 1.), 1.2, 'ffc890', 50)
    sh.shot(lambda t, k: ((lerp(-.28, -.12, k), lerp(2.5, 5.0, ss(k)), lerp(1.55, 4.3, ss(k))), (lerp(-.16, 0, k), -9, lerp(1.2, .4, k))), 30)
@shot(2.70)
def s03(sh):
    gold(310, 20); W = Town(desk=False); K = Knight(); sp = 1.35; z0 = lambda t: -13.5 + sp * t
    def kn(t, k): K_ = walk(t, 1.55, 1.05, Head=(6, 0, 8 * wob(t, 2)), Chest=(3, 0, -8 * math.sin(9.7 * t))); K_['_at'] = (0, z0(t), 0); return K_
    sh.play(K, kn, turn=180); A = Army(sh, 26, 26, 1.35, -16.6); A.march(sp, 1.55); sh.tick(lambda t: K.cape(t, .62)); dustline(sh, 'dl', 200, (-12, 12), (-30, -12), ((-1.4, 1.4), (1, 2.6), (.2, 1.)), (-3, 2.6), 2.6, (1., 2.6)); petals(sh, 90, ((-3, 3), (-14, -6), (.1, 3.5)), (1.4, .8, -.3)); key(sh, (2.6, -7.5, 3), (0, -12, 1), 2., 'ffc890', 160)
    sh.shot(lambda t, k: ((lerp(.9, -.35, ss(k)), z0(t) + lerp(3.0, 2.25, k), lerp(.30, .85, ss(k))), (0, z0(t) - .4, lerp(1.15, 1.22, k)), lerp(-4, 2, k)), 30, .010)
@shot(2.20)
def s04(sh):
    gold(305, 24); W = Town(); K = Knight(); A = Army(sh, 26, 20, 1.35, -8.5); A.still()
    def kn(t, k):
        y = out(t, .10, .45); sh_ = jolt(t - .15, 2.2, 7) * 5; sh2 = 3 * math.sin(t * 41) * ss(t, .1, .3) * ss(t, 2.1, 1.7); P = stand(t, Chest=(-8 + 22 * y + sh2 * .3, 0, 8 * y), Head=(-6 - 10 * y + sh2, 0, sh_), Hips=(0, 0, 6 * y)); P.update(R_Shoulder=(lerp(10, 46, y), lerp(10, 58, y), 0), R_Elbow=(lerp(20, 44, y), 0, 0), L_Shoulder=(lerp(10, 46, y), lerp(-10, -58, y), 0), L_Elbow=(lerp(20, 44, y), 0, 0), L_Grip=(20, 0, 0), R_Grip=(20, 0, 0)); return P
    sh.play(K, kn, (0, -2.7, 0), 180); sh.tick(lambda t: K.cape(t, .5, side=.05)); sh.value(K.eye.node_tree.nodes['POWER'].outputs[0], lambda t: 7 + 9 * ss(t, .1, .2) * (.6 + .4 * math.sin(t * 38))); dustline(sh, 'dl', 70, (-9, 9), (-16, -5), ((-1, 1), (.4, 1.4), (.1, .6)), (-3, 1), 3., (1.2, 2.6)); petals(sh, 60, ((-2, 2), (-4, 0), (.4, 2.8)), (1.6, .3, -.2)); key(sh, (-1.8, .6, 2.6), (0, -2.6, 1.3), 1.2, 'ffd0a0', 80)
    sh.shot(lambda t, k: ((lerp(-.50, -.24, k), lerp(-.40, -.86, out(t, 0, .6)), .98), (.0, -2.7, 1.40), 5 - 8 * k), 33, .012, lambda t: (0, -2.5, 1.5), 2.5)
@shot(2.20)
def s05(sh):
    gold(62, 26); W = Town(); h = Scripter(); v = Villager(); K = Knight(); sh.play(h, lambda t, k: hair(sleep(t), t), SEAT); h.face(0, 'shut', 'smile'); desk_life(sh, W.desk); zzz(sh); petals(sh, 60, ((-2.5, 2.5), (-1.2, 3), (.2, 2.6)))
    def vi(t, k):
        u = out(t, .0, .26); b = jolt(t - .20, 6, 3.4) * .06; w = math.sin(t * 13) * ss(t, .9, 1.) * ss(t, 1.9, 1.7); P = dict(drop=(0, 0, 0), Chest=(14, 0, 6), L_Hip=(12, -6, 0), R_Hip=(-8, 6, 0), L_Knee=(-14, 0, 0), R_Knee=(-10, 0, 0)); headto(P, QZ(4) @ nod(6 + 3 * w, 0, -5 * w)); handto(P, 'R', (.10, -.44, 1.435), rot(150, 0, 6), pole=(-1, 0, -.7)); P.update(POINT('R')); P.update(L_Shoulder=(58 + 8 * w, -34, 0), L_Elbow=(40, 0, 0), L_Wrist=(30, 0, 0)); P['_at'] = (-.98, -.62, lerp(-1.75, 0, u) + b); return P
    sh.play(v, vi, turn=8); v.face(0, 'fear', 'dot'); [v.face(f, None, m) for f, m in ((3, 'o'), (16, 'dot'), (24, 'talk1'), (30, 'talk3'), (36, 'talk1'), (44, 'talk2'), (50, 'talk1'), (58, 'wobble'))]; v.face(24, 'wide'); v.face(40, 'fear'); key(sh, (-1.8, -2.8, 2.4), (-.7, -.4, 1.2), 1.4, 'ffdcb8', 60)
    sh.play(K, lambda t, k: stand(t, Head=(8, 0, -6)), (-1.75, -2.45, 0), 200); sh.shot(lambda t, k: ((lerp(-.10, -.32, ss(k)), lerp(-2.95, -2.65, k), 1.42), (-.78, 0, 1.18)), 34, .008, lambda t: (-.9, -.6, 1.4), 2.8)
@shot(1.10)
def s06(sh):
    gold(62, 26); W = Town(); W.desk.pc.hide_render = True; h = Scripter(); K = Knight(); hit = .30; b = lambda t: jolt(t - hit, 5, 4.5) if t > hit else 0
    def he(t, k): P = hair(sleep(t), t); u = t - hit; z = max(0, .9 * u - 4.9 * u * u) if u > 0 else 0; P['drop'] = (0, 0, -.08 + z * 1.6); P['Hair'] = (-26 * b(t), 0, 0); return P
    sh.play(h, he, SEAT); h.face(0, 'shut', 'smile'); h.face(1 + round((hit + .03) * FPS), 'squeeze', 'wobble')
    def kn(t, k):
        a = ss(t, 0, .18); d = inn(t, .18, hit, 2); P = dict(Chest=(lerp(-12, 40, d) + 4 * b(t), 0, 0), Hips=(6 * d, 0, 0), L_Hip=(14 * d, 0, 0), R_Hip=(-18 * d, 0, 0)); headto(P, nod(lerp(-10, 14, d) + 2.5 * math.sin(t * 45) * ss(t, hit, hit + .1), 0, 0)); tgt = lambda x: V((x * .34, lerp(-.10, -.55, d), lerp(1.92, .90, d) + .02 * b(t)))
        for s, x in (('L', 1), ('R', -1)): handto(P, s, tgt(x), rot(lerp(170, 62, d), 0, 0), pole=(x, .3, 0), finger=False)
        P.update(FIST('L'), **FIST('R')); return P
    sh.play(K, kn, (0, -.98, 0), 180); sh.tick(lambda t: K.cape(t, .35 + .4 * abs(b(t)), lift=.1 * b(t)))
    def du(t): u = t - hit; z = max(0, 1.9 * u - 4.9 * u * u) if u > 0 else 0; return (0, 0, z), (40 * z / .18, 0, 160 * min(max(u, 0), .39))
    desk_life(sh, W.desk, du); can = W.desk.can; c0 = V(can.location); [sh.R.put(can, f, c0 + V((0, 0, max(0, 1.4 * (sh.t(f) - hit) - 4.9 * (sh.t(f) - hit) ** 2) if sh.t(f) > hit else 0)), rot(0, 8 * b(sh.t(f)), 0)) for f in sh.frames()]
    D = Dust('hit', np.random.default_rng(0).uniform((-.6, -.5, .8), (.6, -.3, .85), (26, 3)), np.random.default_rng(1).uniform((-1.6, -1.2, .4), (1.6, .8, 1.8), (26, 3)), hit, .8, .16, mat=puff_mat('hitM', 'f2d2a4', .5, .2)); sh.tick(lambda t: D.at(t, sh.cam)); petals(sh, 50, ((-2.5, 1), (-1.2, 2), (.4, 2.6))); key(sh, (-2.6, -1.8, 2.8), (0, -.2, 1.), 1.4, 'ffdcb8', 70)
    sh.shot(lambda t, k: (V((-3.05, -.42, 1.36)) + V((.0, .03, .05)) * b(t) * 1.6, (0, -.10, 1.08), -4 + 4 * b(t)), 30, .01)
@shot(.60)
def s07(sh):
    gold(58, 24); W = Town(grass=False); h = Scripter(); sh.play(h, lambda t, k: hair(sleep(t), t), SEAT); h.face(0, 'shut', 'line'); h.face(8, 'tired'); h.face(10, 'flat'); key(sh, (-1.2, -1.8, 1.7), (0, .3, 1.), 1., 'ffd9b0', 32)
    sh.shot(lambda t, k: ((-.20, lerp(-.66, -.54, k), 1.13), (-.27, .3, 1.09), -8), 62, .004, lambda t: (-.25, .14, 1.08), 3.)
@shot(1.50)
def s08(sh):
    gold(58, 24); W = Town(); h = Scripter(); K = Knight(); desk_life(sh, W.desk)
    def he(t, k):
        L = .55 * ss(t, 0, .35) * ss(t, 1.5, 1.15); P = hair(sleep(t, lift=L), t); u = ss(t, .0, .3) * ss(t, 1.45, 1.2); handto(P, 'L', V((.30, -.50, .90)).lerp(V((.44, -.52, 1.36)), u), (QZ(78) @ rot(88, 0, 0)).slerp(QY(14 * math.sin(t * 10) * u - 6) @ rot(-14, 0, 0) @ QZ(82) @ rot(180, 0, 0), u), pole=(1, .2, -.8), finger=False); [P.update({f'L_{q}': (0, 0, 0)}) for q in ('Grip', 'Index', 'Tip')] if u > .3 else 0; return P
    sh.play(h, he, SEAT); h.face(0, 'flat', 'line'); [h.face(f, None, m) for f, m in ((4, 'talk1'), (8, 'talk3'), (12, 'line'), (15, 'talk2'), (19, 'talk1'), (23, 'talk3'), (28, 'o'), (32, 'line'), (38, 'smile'))]; h.face(36, 'shut'); sh.play(K, lambda t, k: stand(t, Head=(14, 0, 4 * wob(t * 2)), Chest=(10, 0, 0)), (.75, -1.55, 0), 158); sh.tick(lambda t: K.cape(t, .1)); petals(sh, 50, ((-2, 2), (-1, 3), (.4, 2.6))); key(sh, (-1.7, -1.9, 2.1), (0, .3, 1.1), 1.2, 'ffd9b0', 42)
    sh.shot(lambda t, k: ((lerp(-.52, -.38, k), -1.75, 1.42), (.02, .35, 1.12)), 40, .007, lambda t: (0, .2, 1.1), 2.6)
def tap(sh, nm, hit, rest=.16, start=(.05, .28, .42), lean=44, up=None):
    """The one tap. The finger waits above the key, then drops."""
    h = Scripter(); D = sh.desk; kp = D.keyrest[nm] + V((0, 0, .0135))
    def he(t, k):
        d = inn(t, hit - .10, hit, 2.2); r = 0 if up is None else ss(t, up, up + .25); z = lerp(rest + .012 * math.sin(t * 5), 0, d) + .25 * r; a = 1 - ss(t, 0, hit * .55); P = sit(lean); P['Chest'] = (lean, 0, 22); headto(P, nod(24, 0, -4)); w = V(kp) - SEAT + V(start) * a + V((0, .05 * (1 - d), z - .013 * (1 if t >= hit else 0) * (1 - r))); handto(P, 'R', w, rot(38 - 10 * d, 0, -4), pole=(-1, .5, -.1)); P.update(POINT('R')); P['R_Index'] = (10 * (1 - d), 0, 0); P['R_Tip'] = (12 * (1 - d) - 6 * d, 0, 0); P.update(L_Shoulder=(-6, -10, 0), L_Elbow=(30, 0, 0)); return hair(P, t)
    sh.play(h, he, SEAT); h.face(0, 'flat', 'line'); [D.press(sh.R, f, nm, clamp((sh.t(f) - hit + .035) / .035) * (1 if up is None else 1 - ss(sh.t(f), up, up + .06))) for f in sh.frames()]; g = D.key[nm].children[0].data.materials[0].node_tree.nodes; b = next(q for q in g if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength']; sh.value(b, lambda t: .35 + .5 * ss(t, 0, hit) + (9 * math.exp(-5 * (t - hit)) if t >= hit else 0)); return h
@shot(2.00)
def s09(sh):
    gold(58, 24); W = Town(grass=False); sh.desk = W.desk; hit = 1.80; tap(sh, 'ENTER', hit, rest=.055); desk_life(sh, W.desk); kp = W.desk.keyrest['ENTER']; petals(sh, 26, ((-1.4, .4), (-.6, .6), (.8, 1.5)), size=(.02, .04)); key(sh, (-1.7, -1.1, 1.7), kp, .7, 'ffd9b0', 14); area('Rim', (.3, -1.6, 1.5), kp, .8, '9a5cff', 14)
    sh.shot(lambda t, k: (kp + V((lerp(.44, .30, ss(k)), lerp(.10, .06, ss(k)), lerp(.38, .23, ss(k)))), kp + V((-.01, .02, lerp(.09, .055, ss(k)))), lerp(-6, 0, k)), 40, .004, lambda t: kp + V((0, 0, .02)), 2.2)
# ==================================================================  2. One key
RS = 26.
@shot(1.30)
def s10(sh):
    gold(58, 24); W = Town(); h = Scripter(); K = Knight(); S_ = Shock((-.5, .1, .82))
    def he(t, k): w = ss(t, 0, .08) * (1 - .45 * ss(t, .7, 1.3)); P = sit(16); headto(P, nod(6, 0, 0)); handto(P, 'R', W.desk.keyrest['ENTER'] + V((0, 0, .002)) - SEAT, rot(28, 0, -4), pole=(-1, .5, -.1)); P.update(POINT('R')); handto(P, 'L', (.27, -.42, 1.17), rot(150, 0, 28), pole=(1, -.3, -1), finger=False); P.update(FIST('L', .9)); return hair(P, t, 1.7 * w)
    sh.play(h, he, SEAT); h.face(0, 'flat', 'line'); v0 = V((.35, -6.6, 5.4))
    def kn(t, k):
        P = dict(Chest=(-20, 0, 0), L_Shoulder=(120 + 50 * math.sin(t * 17), -40, 0), R_Shoulder=(120 + 50 * math.cos(t * 15), 40, 0), L_Elbow=(20, 0, 0), R_Elbow=(20, 0, 0), L_Hip=(50 + 30 * math.sin(t * 13), 0, 0), R_Hip=(50 - 30 * math.sin(t * 13), 0, 0), L_Knee=(-40, 0, 0), R_Knee=(-40, 0, 0)); u = max(0, t - .04); p = V((.45, -1.0, 0)) + v0 * u * .8 + V((0, 0, -4.9 * u * u)); P['_at'] = p; P['_tilt'] = QX(-240 * u) @ QY(40 * u); return P
    sh.play(K, kn, turn=180); sh.tick(lambda t: K.cape(t, .9, lift=.3)); [S_.put(sh.R, f, .15 + 15 * out(sh.t(f), 0, 1.4, 2)) for f in sh.frames()]; [S_.power(f, math.exp(-1.4 * max(0, sh.t(f)))) for f in sh.frames()]; desk_life(sh, W.desk, lambda t: ((.03 * math.sin(30 * t) * math.exp(-3 * t), 0, 0), (0, 14 * math.sin(24 * t) * math.exp(-2.5 * t), 0)))
    ringdust(sh, 'rd', 170, (0, 0), 13., 0., .8, 1.1, (.3, 1.), push=6., span=.8); petals(sh, 160, ((-3, 3), (-4, 3), (.1, 3)), (.4, -9, 1.5), fast=1.); lamp('Flash', (-.5, .0, 1.1), 'ff6ae0', 0, .2); fl = bpy.data.objects['Flash'].data; [sh.R.put(fl, f, energy=240 * math.exp(-5 * max(0, sh.t(f)))) for f in sh.frames()]; key(sh, (-1.7, -2.4, 2.2), (0, .3, 1.1), 1.2, 'ffd9b0', 45)
    sh.shot(lambda t, k: (V((lerp(.05, -.1, k), lerp(-2.6, -3.0, out(t, 0, .5)), .98)) + V((wob(t * 9), 0, wob(t * 9, 2))) * .05 * math.exp(-2 * t), (.02, .3, 1.12), 2), 30, .006)
@shot(1.80)
def s11(sh):
    gold(300, 22); W = Town(); h = Scripter(); A = Army(sh, 32, 30, 1.35, -15.); A.blast((0, 0, 0), .05, RS, 19., 10.); S_ = Shock((0, 0, .8)); [S_.put(sh.R, f, 2.5 + RS * max(0, sh.t(f))) for f in sh.frames()]; [S_.power(f, .9 * math.exp(-.7 * max(0, sh.t(f)))) for f in sh.frames()]
    def he(t, k): P = sit(14); headto(P, nod(4, 0, 0)); handto(P, 'R', W.desk.keyrest['ENTER'] - SEAT, rot(28, 0, -4), pole=(-1, .5, -.1)); P.update(POINT('R')); handto(P, 'L', (.27, -.42, 1.17), rot(150, 0, 28), pole=(1, -.3, -1), finger=False); return hair(P, t, -1.1 * ss(t, 1.8, 0))
    sh.play(h, he, SEAT); h.face(0, 'flat', 'line'); desk_life(sh, W.desk); ringdust(sh, 'rd', 420, (0, 0), RS, .05, 2.5, 1.9, (1., 2.8), push=11., span=2.0, dens=.38); petals(sh, 200, ((-5, 5), (-12, 4), (.1, 5)), (0, -11, 1.)); area('Rim', (1.5, 3.4, 3.), (0, .6, 1.), 1.2, 'ffc890', 40)
    sh.shot(lambda t, k: ((.15, lerp(3.6, 5.2, out(t, 0, 1.4)), lerp(2.0, 3.0, out(t, 0, 1.4))), (0, -12, lerp(1.6, 3.2, ss(k)))), 27, .012)
@shot(1.30)
def s12(sh):
    gold(300, 22, eye=(0, -1, 1)); W = Town(grass=False, desk=False); A = Army(sh, 22, 30, 1.35, -26.); A.blast((0, 0, 0), -.95, RS, 15., 13.); S_ = Shock((0, 0, .8)); [S_.put(sh.R, f, RS * (.95 + sh.t(f))) for f in sh.frames()]; [S_.power(f, .55) for f in sh.frames()]; ringdust(sh, 'rd', 420, (0, 0), RS, -.95, 2.5, 1.8, (1., 3.), push=11., span=2.6, dens=.34)
    sh.shot(lambda t, k: ((lerp(9, 7.5, k), lerp(-58, -61, k), lerp(5.5, 7.5, k)), (lerp(1.5, 0, k), lerp(-34, -44, k), lerp(3, 6.5, k)), lerp(7, 2, k)), 26, .012)
@shot(1.60)
def s13(sh):
    stars(); P, r = planet(); so = soldier(); ex = _new(so.data, sh.S.collection); so.hide_render = True; sun(150, 16, 'fff2e0', 5., 1); sh.value(r, lambda t: .05 + 2.6 * (max(0, t) / 1.6) ** 1.15)
    for f in sh.frames(): t = sh.t(f); sh.R.put(P, f, (0, 0, 0), rot(-8, 12, 40 + 5 * t)); sh.R.put(ex, f, (lerp(-.60, .62, t / 1.6), -2.35, lerp(-.55, .30, t / 1.6)), rot(200 * t, 90 * t, 140 * t), .11)
    key(sh, (1.6, -3.6, .6), (0, -2.35, 0), .6, 'fff0dc', 9); sh.shot(lambda t, k: ((0, lerp(-3.25, -3.75, ss(k)), .32), (0, 0, .02), 6 - 8 * k), 40, .002)
@shot(2.60)
def s14(sh):
    gold(300, 20); W = Town(desk=False); K = Knight(); so = soldier(); me = so.data; so.hide_render = True; r = np.random.default_rng(4)
    def kn(t, k): lk = ss(t, .25, .55) - ss(t, 1.35, 1.6); P = stand(t, Chest=(6 + 2 * math.sin(t * 9), 0, -24 * lk), Hips=(0, 0, -10 * lk), Head=(10 - 8 * lk, 0, -58 * lk + 3 * math.sin(t * 24) * ss(t, 1.4, 1.6)), L_Shoulder=(8, -14, 0), R_Shoulder=(10, 14, 0)); P['drop'] = (.006 * math.sin(t * 40), 0, 0); return P
    sh.play(K, kn, (0, -14, 0), 180); sh.tick(lambda t: K.cape(t, .12)); sh.value(K.eye.node_tree.nodes['POWER'].outputs[0], lambda t: 7 if not 1.12 < t < 1.2 else .2)
    for i in range(26):
        o = _new(me, sh.S.collection); a, d = r.uniform(-.8, .8), r.uniform(4, 34); p = (d * math.sin(a) + (1.6 if a > 0 else -1.6), -16 - d, .22); q = rot(r.uniform(70, 110) * r.choice((-1, 1)), r.uniform(-20, 20), r.uniform(0, 360)); 
        if i > 2: o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
        else:
            td, x, y = ((.62, 1.55, -17.2), (1.0, -2.3, -21), (2.05, 1.0, -19.6))[i]
            for f in sh.frames(): u = td - sh.t(f); b = max(0, .9 * -u - 4.9 * u * u) if u < 0 else 0; sh.R.put(o, f, (x, y, .22 + max(0, 17 * u) + b), (Q((1, 0, 0), 9 * max(0, u)) @ q))
    dustline(sh, 'dl', 120, (-14, 14), (-44, -15), ((-.6, .6), (-.4, .4), (.1, .5)), (-2.5, 1.5), 4., (1.4, 3.2), dens=.16); ringdust(sh, 'th', 24, (1.55, -17.2), 5, .62, .3, .9, (.3, .6), push=2.4, span=.12); petals(sh, 70, ((-3, 3), (-18, -9), (.1, 3.2)), (.5, -.3, -.4)); key(sh, (-2, -10.6, 2.6), (0, -14, 1.2), 1.2, 'ffd0a0', 60)
    sh.shot(lambda t, k: ((lerp(.55, .30, k), lerp(-11.2, -11.7, ss(k)), 1.05), (.05, -14, 1.24)), 34, .008, lambda t: (0, -13.8, 1.4), 3.)
# ==================================================================  3. The sword
SKYEYE = (0, -78, 112)
def sword_at(sh, W, fn, turn=16):
    for f in sh.frames(): t = sh.t(f); x, y, z = fn(t); sh.R.put(W.o, f, (x, y, z), rot(0, 0, turn))
@shot(2.50)
def s15(sh):
    sn = storm((0, -62, 96), .05, az=25, el=38, pw=4.2, neb='6a3ae0'); W = Town(); w = sky(sh, 2.6); sh.value(w['HOLE'].outputs[0], lambda t: .02 + .40 * ss(t, .1, 1.7)); h = Scripter(); sh.play(h, lambda t, k: hair(sleep(t), t, .5), SEAT); h.face(0, 'shut', 'smile'); K = Knight(); sh.play(K, lambda t, k: stand(t, Head=(lerp(6, -40, ss(t, .3, .9)), 0, 0), Chest=(-10 * ss(t, .3, .9), 0, 0)), (1.35, -2.4, 0), 6); sh.tick(lambda t: K.cape(t, .55)); desk_life(sh, W.desk)
    B = Sword(190.); sword_at(sh, B, lambda t: (0, -48, 200 - 176 * out(t, .5, 2.9, 2))); petals(sh, 200, ((-5, 5), (-9, 4), (0, 6)), (3.4, 1.2, .8)); area('SkyL', (0, -14, 26), (0, 0, 0), 12, 'a070ff', 3800)
    sh.shot(lambda t, k: ((.35, lerp(4.3, 3.9, k), .62), (lerp(.2, 0, k), -40, lerp(12, 44, ss(t, .15, 1.6)))), 18, .010)
@shot(1.40)
def s16(sh):
    storm((0, 1, .8), .0, 170, 55, pw=1.2); sky(sh, 2.6); W = Town(); v = Villager()
    def vi(t, k):
        u = out(t, .0, .35); w = math.sin(t * 34) * .8; P = dict(Chest=(-14 * u, 0, w * .6), Hips=(0, 0, 0), L_Hip=(-6, -8, 0), R_Hip=(8, 8, 0), R_Knee=(-10, 0, 0), L_Shoulder=(lerp(20, 128, u), -30, 0), L_Elbow=(70 * u, 0, 0), R_Shoulder=(lerp(20, 152, u), 16, 0), R_Elbow=(8, 0, 0)); P.update(POINT('R')); headto(P, nod(-24 * u + w, 0, w)); P['Hair'] = (0, 6 * wob(t * 5), 0); return P
    sh.play(v, vi, (0, -.9, 0), 4); v.face(0, 'fear', 'scream'); [v.face(f, None, m) for f, m in ((5, 'talk1'), (8, 'laugh'), (12, 'talk2'), (15, 'talk1'), (19, 'scream'), (30, 'laugh'), (36, 'scream'))]
    petals(sh, 140, ((-3, 3), (-3, 4), (0, 4)), (3.4, 1.6, .8)); L = area('SkyL', (1.0, -5, 6), (0, -.9, 1.4), 3, 'b080ff', 700); [sh.R.put(L.data, f, energy=lerp(900, 330, ss(sh.t(f), .2, 1.2))) for f in sh.frames()]; desk_life(sh, W.desk)
    sh.shot(lambda t, k: ((lerp(.55, .35, k), lerp(-2.75, -2.35, ss(k)), .78), (-.04, -.9, 1.46), 5), 30, .012, lambda t: (0, -1.1, 1.5), 3.)
@shot(1.60)
def s17(sh):
    storm((95, 175, 130), .30, 130, 35, hz=(120, 900, .55)); sky(sh, 2.); W = Town(grass=False, desk=False); B = Sword(210.); sword_at(sh, B, lambda t: (0, -4, 48 - 15 * t), -14); petals(sh, 200, ((-100, -40), (-150, -90), (20, 90)), (12, 6, 1), size=(.5, 1.2)); ringdust(sh, 'rd', 90, (0, 0), 26, -1.2, 34, 3.4, (5, 10), color='9a7ce0', push=5, span=1.6, dens=.13); area('Glow', (0, -30, 60), (0, 0, 0), 30, 'c8a0ff', 90000)
    sh.shot(lambda t, k: ((lerp(-70, -64, k), lerp(-128, -120, k), lerp(30, 24, k)), (0, 0, lerp(72, 62, ss(k))), -3), 21, .002)
@shot(1.70)
def s18(sh):
    storm((0, 1, .7), 0., 170, 60, pw=.9); sky(sh, 3.); W = Town(); h = Scripter(); desk_life(sh, W.desk, lambda t: ((.004 * wob(t * 12), 0, 0), (0, 3 * wob(t * 8), 0)))
    def he(t, k): L = .62 * ss(t, .75, 1.35); return hair(sleep(t, lift=L), t, 1.1)
    sh.play(h, he, SEAT); h.face(0, 'shut', 'line'); h.face(14, 'tired'); h.face(17, 'flat', 'talk3'); [h.face(f, None, m) for f, m in ((20, 'talk1'), (26, 'o'), (34, 'talk2'), (42, 'line'))]; h.face(38, 'up'); petals(sh, 120, ((-2.5, 2.5), (-1.2, 3), (.2, 2.8)), (4., 1., .5)); area('Top', (.3, -.2, 3.4), (0, .3, 1.), .8, 'b48cff', 60); key(sh, (-1.6, -2.0, 1.9), (0, .3, 1.), 1.2, 'cbb4ff', 34)
    sh.shot(lambda t, k: ((.22, lerp(-1.60, -1.42, k), 1.28), (-.09, .35, lerp(1.04, 1.16, ss(k)))), 48, .010, lambda t: (-.12, .15, 1.1), 2.4)
@shot(.80)
def s19(sh):
    storm((0, 1, .7), 0., 170, 60, pw=.9); W = Town(grass=False, screen='screen2.png'); sh.desk = W.desk; tap(sh, 'SPACE', .40, .14, (.02, .12, .20)); desk_life(sh, W.desk); kp = W.desk.keyrest['SPACE'] + V((.0, 0, 0)); petals(sh, 26, ((-.9, .7), (-.6, .6), (.8, 1.5)), (2., .5, .2), size=(.02, .04), still=.40); key(sh, (1.4, -1.0, 1.7), kp, .7, 'd8c0ff', 16); area('Rim', (-.9, -1.4, 1.5), kp, .8, '7a4cff', 14)
    sh.shot(lambda t, k: (kp + V((.40, lerp(.02, -.02, k), lerp(.27, .22, k))), kp + V((.0, .0, .045)), 4), 40, .003, lambda t: kp + V((0, 0, .02)), 2.4)
TIP = V((-.02, .24, 1.33))
def frozen(sh, W, tm=1.2):
    v = Villager(); sh.play(v, lambda t, k: dict(headto(dict(Chest=(-14, 0, 0), L_Shoulder=(128, -30, 0), L_Elbow=(70, 0, 0), R_Shoulder=(150, 20, 0), L_Hip=(24, -8, 0), L_Knee=(-30, 0, 0), drop=(0, 0, .10)), nod(-22, 0, 0))), (-2.15, 1.5, .10), 14); v.face(0, 'fear', 'scream'); K = Knight(); sh.play(K, lambda t, k: dict(Chest=(-16, 0, 0), Head=(-30, 0, 0), L_Shoulder=(100, -50, 0), R_Shoulder=(110, 50, 0), L_Elbow=(30, 0, 0), R_Elbow=(30, 0, 0), L_Hip=(30, 0, 0), L_Knee=(-40, 0, 0)), (1.75, -1.5, .06), 150); K.cape(1.3, .8, .1); petals(sh, 420, ((-4, 4), (-4, 4), (.1, 5)), (3.4, 1.2, .5), still=-tm, size=(.05, .10)); B = Sword(190.); [sh.R.put(B.o, f, TIP, rot(0, 0, 20)) for f in sh.frames()]; return B
@shot(2.40)
def s20(sh):
    storm((0, 1, 1.4), .0, 170, 60, pw=1.1); W = Town(screen='screen2.png'); h = Scripter(); desk_life(sh, W.desk); B = frozen(sh, W)
    def he(t, k): u = ss(t, .55, 1.15); P = sit(4); headto(P, nod(lerp(12, 2, u) - 18 * ss(t, 1.3, 1.6) * ss(t, 2.1, 1.85), 0, 0)); handto(P, 'R', (-.10, -.60, .815), rot(40, 0, -4), pole=(-1, .5, -.1)); P.update(POINT('R')); handto(P, 'L', (.36, -.50, .86), QZ(30) @ rot(80, 0, 0), pole=(1, .2, -.3), finger=False); return P
    sh.play(h, he, SEAT); h.face(0, 'flat', 'line'); h.face(20, 'open'); h.face(40, 'up'); h.face(62, 'raise', 'smirk'); area('Top', (.5, -.9, 3.6), (0, .4, 1.2), 1., 'c8a4ff', 90); key(sh, (-1.6, -2.4, 1.8), (0, .3, 1.2), 1.4, 'cbb4ff', 50)
    def p(t, k): a = math.radians(lerp(-52, 34, ss(k) * .75 + .25 * k)); r = lerp(3.4, 2.1, ss(k)); return (r * math.sin(a), .4 - r * math.cos(a), lerp(.85, 1.25, k)), (0, .4, lerp(1.50, 1.42, k)), lerp(-6, 4, k)
    sh.shot(p, 27, .002)
@shot(1.20)
def s21(sh):
    storm((0, 1, 1.4), .0, 170, 60, pw=1.1); W = Town(grass=False, screen='screen2.png'); h = Scripter(); desk_life(sh, W.desk); B = frozen(sh, W); tp = TIP + V((0, 0, .004))
    def he(t, k): u = ss(t, .0, .55); d = inn(t, .60, .80, 2); P = sit(4); P['Chest'] = (4, 0, 12); headto(P, nod(2, 0, 0)); handto(P, 'R', tp - SEAT + V((-.05 * (1 - d) - .12 * (1 - u), .02, -.05 * (1 - d) - .40 * (1 - u))), UPR, pole=(-1, .2, -.6)); P.update(POINT('R')); handto(P, 'L', (.36, -.50, .86), QZ(30) @ rot(80, 0, 0), pole=(1, .2, -.3), finger=False); return P
    sh.play(h, he, SEAT); h.face(0, 'raise', 'smirk'); g = light_mat('Spark', 'ffffff', 0.); s_ = glowing(mesh('spark', *blob((1, 1, 1), (1, 1), 10, 16), g)); sh.value(g.node_tree.nodes['POWER'].outputs[0], lambda t: 60. if t >= .78 else 0.); [sh.R.put(s_, f, tp, scale=.0001 if sh.t(f) < .78 else .012 + .30 * inn(sh.t(f), .78, 1.2, 2)) for f in sh.frames()]; lamp('SL', tp + V((.1, -.25, -.05)), 'd8a0ff', 0, .05); [sh.R.put(bpy.data.objects['SL'].data, f, energy=0 if sh.t(f) < .78 else 16 + 60 * inn(sh.t(f), .78, 1.2)) for f in sh.frames()]
    area('Top', (.5, -1.4, 2.6), (0, .4, 1.6), .8, 'c8a4ff', 32); key(sh, (-1.6, -1.8, 1.6), (0, .3, 1.5), 1., 'e0d0ff', 32); sh.shot(lambda t, k: ((lerp(.72, .58, k), lerp(-.62, -.46, ss(k)), 1.36), (lerp(-.02, -.06, k), .34, lerp(1.28, 1.34, ss(t, 0, .6))), 4), 38, .003, lambda t: tp, 2.8)
@shot(2.40)
def s22(sh):
    storm((0, 1, 1.0), .0, 170, 40, hz=(60, 500, .6), low='ff8ad0', cl='ffb0ea', mid='7a3ad0'); w = sky(sh, 1.6); W = Town(); h = Scripter(); desk_life(sh, W.desk); B = Sword(190.); [sh.R.put(B.o, f, TIP, rot(0, 0, 20)) for f in sh.frames()]; z = lambda t: -14 + 230 * inn(t, .06, 1.45, 1.6); [B.dissolve(f, z(sh.t(f))) for f in sh.frames()]; [[sh.R.put(o, f, scale=1. if sh.t(f) < .20 else .0001) for f in sh.frames()] for o in B.parts if o.name.split('.')[0] in ('sword_runes', 'sword_gem')]; sh.value(B.R.node_tree.nodes['POWER'].outputs[0], lambda t: 6 * ss(t, .5, .1))
    def he(t, k): P = sit(4); headto(P, nod(-6 - 14 * ss(k), 0, 0)); handto(P, 'R', TIP - SEAT + V((0, .0, -.02 - .25 * ss(t, .6, 1.4))), UPR, pole=(-1, .2, -.6)); P.update(POINT('R')); return hair(P, t, .9 * ss(t, .1, .3) * ss(t, 2., 1.))
    sh.play(h, he, SEAT); h.face(0, 'up', 'grin'); n = 9000; r = np.random.default_rng(8); p0 = B.points(n, 4); p0 = p0 @ np.array(rot(0, 0, 20).to_matrix()).T + np.array(TIP); tb = np.interp(p0[:, 2], [z(q) for q in np.linspace(.06, 1.45, 40)], np.linspace(.06, 1.45, 40)) - .02; a = r.uniform(0, 6.28, n); v = np.stack([np.cos(a) * r.uniform(1, 17, n), np.sin(a) * r.uniform(1, 17, n), r.uniform(-14, 5, n)], -1) * (.35 + p0[:, 2:3] / 150)
    m, nn = new('PM'); c = nn.ramp(nn('ShaderNodeAttribute', attribute_name='seed').outputs['Fac'], ((0, 'b03aff'), (.5, 'ff5ad0'), (1, 'ffc8f0'))); finish(nn, nn('ShaderNodeAddShader', {0: nn('ShaderNodeMixShader', {0: .5, 1: nn('ShaderNodeBsdfDiffuse', {0: c}), 2: nn('ShaderNodeBsdfTranslucent', {0: c})}), 1: nn('ShaderNodeEmission', {0: c, 1: .6})})); sw = Swarm('burst', n, PETAL, m, seed=r.random(n)); ax = r.normal(size=(n, 3)); wz = r.uniform(2, 8, n); sz = r.uniform(.5, 1.5, n) * (.14 + p0[:, 2] / 42)
    def go(t): u = np.maximum(t - tb, 0); k_ = (1 - np.exp(-1.1 * u)) / 1.1; p = p0 + v * k_[:, None]; p[:, 2] -= 1.4 * u; p[:, 2] = np.maximum(p[:, 2], .05); ve = v * np.exp(-1.1 * u)[:, None] * (u > 0)[:, None]; sw.at(p, sz * np.clip(u * 9, 0, 1), quats(ax, wz * u), vel=ve)
    sh.tick(go); petals(sh, 420, ((-6, 6), (-9, 5), (.1, 7)), (.6, -.6, -1.2), size=(.08, .17), color=('ff5ad0', 'ffc8f0', 'b03aff')); L = beam('bm', (0, 10, 90), (0, .5, 0), 16, 5, 'ffc0f0', 0.); sh.value(L.data.materials[0].node_tree.nodes['POWER'].outputs[0], lambda t: 1.1 * ss(t, .4, 1.5)); key(sh, (-3, -7, 4), (0, .3, 1.2), 2.5, 'ffd0f0', 500)
    sh.shot(lambda t, k: ((lerp(1.1, .4, k), lerp(-4.6, -8.2, out(t, 0, 2.4, 2)), lerp(.75, 1.0, k)), (0, 1, lerp(4.4, 5.6, ss(k)))), 20, .008)
# ==================================================================  4. The boss
def titan(sh, y=-150, z=lambda t: 0., scale=60., turn=180, **fn): T = Titan(); f_ = fn['pose']; y_ = y if callable(y) else lambda t: y; [T.pose(sh.R, f, (0, y_(sh.t(f)), z(sh.t(f))), turn, scale, **f_(sh.t(f))) for f in sh.frames()]; return T
MENACE = lambda t: dict(Chest=(6, 0, 3 * wob(t * .5)), Head=(26 + 3 * wob(t * .6), 0, 4 * wob(t * .5, 2)), L_Shoulder=(22, -30, 0), R_Shoulder=(22, 30, 0), L_Elbow=(46, 0, 0), R_Elbow=(46, 0, 0), L_Claw=(20, 0, 0), R_Claw=(20, 0, 0), L_Hip=(0, -8, 0), R_Hip=(0, 8, 0))
def boss_light(): area('Fire', (0, -60, 14), (0, 0, 0), 40, 'ff6a2a', 26000)
def embers(sh, n=260, box=((-7, 7), (-16, 4), (0, 8))): return petals(sh, n, box, (.5, .8, 1.6), size=(.02, .05), color=('ff7a2a', 'ffd08a', 'ff3a1a'))
@shot(2.90)
def s23(sh):
    doom((0, -150, 74)); w = sky(sh, 2.2); W = Town(); h = Scripter(); z = lambda t: lerp(-118, 0, out(t, .35, 2.9, 2.4)); q = lambda t: math.exp(-1.2 * max(0, t - .35)) * ss(t, .3, .4); T = titan(sh, -150, z, pose=lambda t: dict(MENACE(t), L_Shoulder=(22, lerp(-12, -34, ss(t, 1.3, 2.6)), 0), R_Shoulder=(22, lerp(12, 34, ss(t, 1.3, 2.6)), 0))); boss_light()
    sh.play(h, lambda t, k: hair(headto(sit(8, **reachkeys(W)), nod(lerp(8, -10, ss(t, .8, 1.6)), 0, 0)), t, -.5), SEAT); h.face(0, 'flat', 'line'); desk_life(sh, W.desk, lambda t: ((0, 0, abs(.01 * wob(t * 20))), (0, 6 * wob(t * 9), 0))); embers(sh); petals(sh, 90, ((-5, 5), (-9, 4), (0, 5)), (1.2, 2., -.4)); dustline(sh, 'dl', 240, (-95, 95), (-150, -105), ((-9, 9), (2, 11), (2, 9)), (.2, 2.4), 3., (16, 34), color='c0502a', dens=.5, lift=.5, rise=2.)
    sh.shot(lambda t, k: (V((lerp(.35, 0, k), lerp(4.0, 3.5, k), lerp(1.65, 1.35, k))) + V((wob(t * 11), 0, wob(t * 13, 2))) * .035 * q(t), (0, -60, lerp(8, 25, ss(t, .4, 2.2)))), 23, .006)
def reachkeys(W):
    P = sit(8); handto(P, 'R', V((-.30, -.62, .86)), rot(55, 0, 0), pole=(-1, .5, -.1), finger=False); handto(P, 'L', V((.22, -.62, .86)), rot(55, 0, 0), pole=(1, .5, -.1), finger=False); return {k: v for k, v in P.items() if k[:2] in ('L_', 'R_') and k[2:] in ('Shoulder', 'Elbow', 'Wrist')}
@shot(2.70)
def s24(sh):
    doom((0, -1, .45), 165, 25, hz=(70, 500, .55)); sky(sh, 2.6); ground(collection('g')); op = lambda t: max(ss(t, .10, .22) * ss(t, .62, .5), ss(t, .78, .9) * ss(t, 1.2, 1.08), ss(t, 1.25, 1.38) * ss(t, 2.62, 2.35)); T = titan(sh, 0, scale=60, turn=180, pose=lambda t: dict(MENACE(t), Jaw=(-26 * op(t), 0, 0), Head=(16 - 16 * op(t) + 1.2 * math.sin(t * 50) * op(t), 0, 6 * wob(t * .7)), Chest=(4 - 9 * op(t), 0, 0), L_Shoulder=(40, -46, 0), R_Shoulder=(40, 46, 0), L_Elbow=(70, 0, 0), R_Elbow=(70, 0, 0), L_Claw=(40, 0, 0), R_Claw=(40, 0, 0)))
    sh.value(T.E.node_tree.nodes['POWER'].outputs[0], lambda t: 7 + 10 * op(t)); sh.value(T.G.node_tree.nodes['POWER'].outputs[0], lambda t: 1.4 + 2.2 * op(t)); embers(sh, 420, ((-40, 40), (-10, 60), (55, 120)), ).o.scale = (1, 1, 1); area('F', (-25, 70, 40), (0, 0, 80), 40, 'ff7a3a', 90000); area('V', (60, 30, 110), (0, 0, 85), 30, '8a4cff', 120000)
    sh.shot(lambda t, k: ((lerp(20, 9, k), lerp(92, 72, ss(k)), lerp(58, 64, k)), (0, 0, lerp(95, 97, k)), lerp(-5, 3, k)), 34, .004 )
@shot(1.60)
def s25(sh):
    doom((0, -95, 85)); sky(sh, 3.); W = Town(); h = Scripter(); v = Villager(); d = lambda t: inn(t, .62, 1.48, 2.4); T = titan(sh, lambda t: lerp(-84, -66, ss(t, .45, 1.48)), pose=lambda t: dict(MENACE(t), Hips=(lerp(2, 29, d(t)), 0, 0), Chest=(lerp(-12, 36, d(t)), 0, lerp(-20, 45, d(t))), Head=(lerp(28, -30, d(t)), 0, 0), Jaw=(-20, 0, 0), R_Shoulder=(lerp(188, 101, d(t)), lerp(20, -10, d(t)), 0), R_Elbow=(lerp(62, 6, d(t)), 0, 0), R_Claw=(lerp(20, 80, ss(t, .1, .5)), 0, 0), L_Shoulder=(-10, -40, 0))); boss_light()
    sh.play(h, lambda t, k: hair(headto(sit(8, **reachkeys(W)), nod(-14, 0, 0)), t, -.9), SEAT); h.face(0, 'flat', 'line'); desk_life(sh, W.desk, lambda t: ((0, 0, abs(.012 * wob(t * 20))), (0, 8 * wob(t * 9), 0)))
    def run(t, k): P = walk(t, 2.6, 1.3, L_Shoulder=(165 + 14 * math.sin(t * 30), -20, 0), R_Shoulder=(165 - 14 * math.sin(t * 30), 20, 0), L_Elbow=(10, 0, 0), R_Elbow=(10, 0, 0)); P.update(L_Grip=(0, 0, 0), R_Grip=(0, 0, 0)); P['_at'] = (lerp(-1.6, -.9, k), lerp(-3.4, 2.6, k), 0); return P
    sh.play(v, run, turn=172); v.face(0, 'squeeze', 'scream'); embers(sh, 300); petals(sh, 160, ((-5, 5), (-9, 4), (0, 6)), (.6, 7., .4)); dustline(sh, 'dl', 120, (-70, 70), (-90, -60), ((-6, 6), (6, 16), (1, 5)), (-2, 1), 3., (9, 20), color='c0502a', dens=.42, lift=.4, rise=1.)
    sh.shot(lambda t, k: (V((.25, lerp(3.5, 3.9, k), lerp(1.15, .95, k))) + V((wob(t * 11), 0, wob(t * 13, 2))) * .03 + V((wob(t * 47), 0, wob(t * 53, 1))) * .07 * ss(t, 1.36, 1.46), (0, -50, lerp(40, 33, k)), 3), 18, .006)
@shot(1.60)
def s26(sh):
    doom((0, 1, .5), 185, 12, pw=1.6); sky(sh, 2.); W = Town(screen='screen3.png'); h = Scripter(); desk_life(sh, W.desk, lambda t: ((0, 0, 0), (0, 3 * wob(t * 7), 0)))
    def he(t, k): P = sit(17); headto(P, nod(-7 + 2 * math.sin(t * 9) * ss(t, .3, .4) * ss(t, 1.4, 1.3), 11, 0)); handto(P, 'L', (.245, -.375, 1.155), rot(152, 0, 26), pole=(1, -.3, -1), finger=False); P.update(FIST('L', .9)); handto(P, 'R', (-.38, -.62, .83), rot(50, 0, 0), pole=(-1, .5, -.1), finger=False); P['R_Index'] = (0 if int(t * 9) % 2 else 14, 0, 0); return hair(P, t, .55)
    sh.play(h, he, SEAT); h.face(0, 'flat', 'line'); [h.face(f, None, m) for f, m in ((9, 'talk3'), (13, 'talk1'), (18, 'talk3'), (22, 'talk2'), (27, 'talk1'), (33, 'talk3'), (42, 'line'))]; h.face(4, 'up'); h.face(36, 'flat'); embers(sh, 120, ((-2, 2), (-1.4, 3), (.4, 2.6))); area('Shade', (0, -4, 5.5), (0, .3, 1.1), 1.5, 'ff7a3a', 170); area('Cool', (2.2, 1.6, 2.2), (0, .5, 1.2), .8, '8a5cff', 60)
    sh.shot(lambda t, k: ((lerp(-.38, -.28, k), lerp(-1.62, -1.46, k), 1.24), (.0, .35, 1.20)), 46, .007, lambda t: (0, .12, 1.25), 2.4)
@shot(.80)
def s27(sh):
    doom((0, 1, .5), 185, 12, pw=1.6); W = Town(grass=False, screen='screen3.png'); sh.desk = W.desk; tap(sh, 'DELETE', .40, .10, (.02, .10, .14), lean=52); desk_life(sh, W.desk); kp = W.desk.keyrest['DELETE']; embers(sh, 40, ((-1.4, .4), (-.6, .6), (.8, 1.5))); key(sh, (.7, -1.1, 1.7), kp, .7, 'ff9a5a', 16); area('Rim', (-1.7, -.9, 1.4), kp, .8, '8a5cff', 14)
    sh.shot(lambda t, k: (kp + V((lerp(.38, .33, k), lerp(.06, .03, k), lerp(.27, .22, k))), kp + V((-.005, .02, .045)), 4), 42, .003, lambda t: kp + V((0, 0, .02)), 2.4)
POSE_X = lambda t: dict(Hips=(10, 0, 0), Chest=(14 - 8 * ss(t, .5, .9), 0, -4), Head=(lerp(14, 44, ss(t, .45, .8)), 14 * ss(t, .9, 1.2), 0), Jaw=(-20 * ss(t, .6, .3) - 9 * ss(t, .9, 1.1), 0, 0), R_Shoulder=(lerp(140, 118, ss(t, 0, .2)), 14, 0), R_Elbow=(40, 0, 0), L_Shoulder=(24, -34, 0), L_Elbow=(46, 0, 0), L_Hip=(0, -8, 0), R_Hip=(0, 8, 0))
BOX = ((-70, -192, 1), (70, -112, 150))
@shot(1.50)
def s28(sh):
    doom((0, -150, 74)); sky(sh, 1.6); W = Town(); h = Scripter(); T = titan(sh, -150, pose=POSE_X); boss_light(); c = V([(a + b) / 2 for a, b in zip(*BOX)]); s_ = selection('sel', V(BOX[0]) - c, V(BOX[1]) - c, w=.009); [sh.R.put(s_, f, c, scale=max(.001, out(sh.t(f), .06, .22) * (1 + .16 * jolt(sh.t(f) - .2, 9, 3)))) for f in sh.frames()]; P, F = text('FinalBoss', 24, .4); lb = glowing(mesh('lb', -P * [1, 1, -1], F, light_mat('lbm', '38b6ff', 3.), smooth=False)); [sh.R.put(lb, f, (0, -112, 164), QZ(0), scale=max(.001, out(sh.t(f), .2, .36))) for f in sh.frames()]
    sh.play(h, lambda t, k: hair(headto(sit(8, **reachkeys(W)), nod(-10, 0, 0)), t, -.3), SEAT); h.face(0, 'flat', 'line'); desk_life(sh, W.desk); embers(sh)
    sh.shot(lambda t, k: ((.1, 3.6, 1.35), (0, -60, lerp(31, 34, k))), lerp(23, 24, 0), .004)
@shot(2.60)
def s29(sh):
    doom((0, -150, 74), low='ff9a50', core='ff9a50'); w = sky(sh, 1.2); sh.value(w['SKY'].outputs[0], lambda t: 1 + .5 * ss(t, .7, 2.2)); sh.value(w['CORE'].outputs[0], lambda t: 1 + 5 * ss(t, .6, 2.3)); W = Town(); h = Scripter(); T = titan(sh, -150, pose=lambda t: POSE_X(1.5)); boss_light(); z = lambda t: 158 - 185 * ss(t, .10, 1.75); [T.dissolve(f, z(sh.t(f))) for f in sh.frames()]
    for m in (T.E, T.G): sh.value(m.node_tree.nodes['POWER'].outputs[0], lambda t: 1.7 * ss(t, .7, .35))
    for o in T.parts:
        if o.data.materials[0] in (T.E, T.G):
            for f in sh.frames(): sh.R.put(o, f, scale=1. if z(sh.t(f)) > (95 if o.data.materials[0] is T.E or 'mouth' in o.name else 66) else .0001)
    dg = bpy.context.evaluated_depsgraph_get(); n = 5200; r = np.random.default_rng(5); sh.R2 = Rec(); T.pose(sh.R2, 1, (0, -150, 0), 180, 60., **POSE_X(1.5))
    for o, D in sh.R2.d.items():
        for k_, L in D.items(): (setattr(o, 'rotation_mode', 'QUATERNION') if k_ == 'rotation_quaternion' else 0); setattr(o, k_, L[0][1])
    bpy.context.view_layer.update(); pts = []
    for o in T.parts: M = np.array(o.matrix_world); v = np.array([q.co for q in o.data.vertices]); lo, hi = v.min(0), v.max(0); vol = np.prod(hi - lo); u = r.uniform(lo, hi, (max(4, int(vol * 9000)), 3)) * .96 + .02 * (lo + hi); pts.append(u @ M[:3, :3].T + M[:3, 3])
    pts = np.concatenate(pts); p0 = pts[r.permutation(len(pts))[:n]]; n = len(p0); tb = np.interp(-p0[:, 2], [-z(q) for q in np.linspace(.1, 1.75, 40)], np.linspace(.1, 1.75, 40)) - .05; v = np.stack([r.normal(0, 9, n) + p0[:, 0] * .12, r.uniform(-4, 22, n), r.uniform(4, 34, n)], -1); m, nn = new('Vox'); sd = nn('ShaderNodeAttribute', attribute_name='seed').outputs['Fac']; fd = nn('ShaderNodeAttribute', attribute_name='fade').outputs['Fac']; finish(nn, nn('ShaderNodeBsdfPrincipled', {'Base Color': '2a1626', 'Roughness': .5, 'Emission Color': nn.mix(fd, 'ff4a0c', 'c04aff'), 'Emission Strength': nn.m('MULTIPLY', nn.step(sd, .5, .55), 1.5)})); sw = Swarm('vox', n, CUBE, m, seed=r.random(n)); ax = r.normal(size=(n, 3)); wz = r.uniform(.5, 4, n); sz = r.uniform(1.6, 5.4, n)
    def go(t): u = np.maximum(t - tb, 0); L = 1.5; k_ = (1 - np.exp(-.9 * u)) / .9; sw.at(p0 + v * k_[:, None] + np.stack([0 * u, 0 * u, 5 * u * u], -1), sz * np.where(t > tb, np.clip(1 - u / L, 0, 1) ** .7, 0), quats(ax, wz * u), vel=v * np.exp(-.9 * u)[:, None] * (u > 0)[:, None], fade=np.clip(u / L, 0, 1))
    sh.tick(go); m2 = light_mat('SunD', 'ff9a48', 0., 'soft'); d = glowing(mesh('sd', np.array([(-230, -520, -110), (230, -520, -110), (230, -520, 350), (-230, -520, 350)]), [(0, 1, 2, 3)], m2, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], smooth=False)); sh.value(m2.node_tree.nodes['POWER'].outputs[0], lambda t: 4 * ss(t, .6, 2.3)); B = beam('bm', (0, -300, 150), (0, 1., -1.), 34, 7, 'ffd8a0', 0.); sh.value(B.data.materials[0].node_tree.nodes['POWER'].outputs[0], lambda t: .55 * ss(t, .9, 2.3)); L_ = sun(180, 24, 'ffc890', 0, 1.5, 'S2'); [sh.R.put(L_.data, f, energy=5 * ss(sh.t(f), .7, 2.)) for f in sh.frames()]
    sh.play(h, lambda t, k: hair(headto(sit(8, **reachkeys(W)), nod(-10, 0, 0)), t, -.4), SEAT); h.face(0, 'flat', 'line'); desk_life(sh, W.desk); petals(sh, 160, ((-5, 5), (-9, 4), (0, 6)), (.6, 1.2, -.4)); sh.shot(lambda t, k: ((lerp(.1, -.1, k), lerp(3.6, 4.4, ss(k)), lerp(1.35, 1.7, k)), (0, -60, lerp(34, 27, ss(k)))), 23, .005)
# ==================================================================  5. Good night
@shot(1.20)
def s30(sh):
    gold(150, 20); W = Town(); h = Scripter(); desk_life(sh, W.desk); L = bpy.data.objects['Sun'].data
    def he(t, k): P = sit(8 - 5 * ss(k)); headto(P, nod(-9 - 5 * ss(k), 3 * wob(t), 0)); P.update(reachkeys(W)); return hair(P, t, .12)
    sh.play(h, he, SEAT); h.face(0, 'open', 'line'); h.face(13, 'joy', 'smile'); [sh.R.put(L, f, energy=lerp(.6, 6.4, ss(sh.t(f), .0, .7))) for f in sh.frames()]; petals(sh, 120, ((-2.5, 2.5), (-1.2, 3), (.2, 2.8)), (.6, .3, -.4)); key(sh, (-1.2, -2.6, 1.9), (0, .3, 1.2), 1.4, 'ffe0b8', 34); sh.shot(lambda t, k: ((lerp(.42, .26, k), lerp(-1.42, -1.2, ss(k)), 1.32), (0, .4, 1.28)), 46, .006, lambda t: (0, .22, 1.35), 2.2)
def pillow(col='f4eaff'): P, F = blob((.33, .115, .23), (.55, .45), 20, 40); m = paint('Pillow', col, .85, cloth=.8, weave=.4, sheen=.4); t = paint('PillowT', 'ff2bd6', .7, weave=.4); a = np.linspace(0, 6.2832, 60); return multi('pillow', [(m, [(P, F)]), (t, [tube(np.stack([.335 * spow(np.cos(a), .45), 0 * a, .235 * spow(np.sin(a), .55)], -1), .009, 6, cap=False)] + [blob((.028,) * 3, (1, 1), 8, 12, c=(x * .30, 0, z * .20)) for x in (1, -1) for z in (1, -1)])])
@shot(1.70)
def s31(sh):
    gold(58, 24); W = Town(); h = Scripter(); K = Knight(); PI = pillow(); W.desk.pc.hide_render = True; desk_life(sh, W.desk); kp = V((-1.42, .42, 0))
    def kn(t, k):
        u = ss(t, .15, .6); w = math.sin(t * 40) * .5; P = dict(drop=(0, 0, -.285), Hips=(0, 0, 0), Chest=(10 + 8 * u, 0, 0), L_Hip=(88, 0, 0), L_Knee=(-88, 0, 0), R_Hip=(-4, 0, 0), R_Knee=(-84, 0, 0), R_Ankle=(-40, 0, 0)); headto(P, nod(6 + 16 * u + w, 0, 0)); c = V((0, -.50 - .14 * u, .92 + .05 * u))
        for s, x in (('L', 1), ('R', -1)): handto(P, s, c + V((x * .30, .06, -.02)), rot(88, 0, x * -14), pole=(x, .2, -1), finger=False)
        P['_c'] = c; f = round(t * FPS) + 1; M = Matrix.Translation(kp) @ QZ(70).to_matrix().to_4x4(); sh.R.put(PI, f, M @ (c + V((0, 0, .10))), QZ(70) @ rot(-62 + w, 0, 0)); return P
    sh.play(K, kn, kp, 70); sh.tick(lambda t: K.cape(t, .04))
    def he(t, k): u = ss(t, .55, .95); P = sit(8); headto(P, QZ(-46 * u) @ nod(2 + 6 * u, 0, 0)); P.update(reachkeys(W)); return hair(P, t)
    sh.play(h, he, SEAT); h.face(0, 'joy', 'smile'); h.face(18, 'open', 'line'); h.face(34, 'raise', 'o'); petals(sh, 60, ((-2.5, 2.5), (-1.2, 3), (.2, 2.6))); key(sh, (-1.4, -2.6, 2.4), (-.7, .4, 1.1), 1.4, 'ffdcb8', 70)
    sh.shot(lambda t, k: ((lerp(-1.05, -.95, k), lerp(-2.95, -2.65, k), 1.32), (-.72, .5, 1.12)), 32, .007, lambda t: (-.6, .35, 1.2), 3.2)
@shot(1.60)
def s32(sh):
    gold(58, 24); W = Town(); h = Scripter(); PI = pillow(); W.desk.under.hide_render = False; hit = .92; pp = V((-.06, .14, .895))
    def he(t, k):
        d = inn(t, .62, hit, 2.2); b = jolt(t - hit, 6, 3) * .02 if t > hit else 0; P = sit(lerp(6, 42, d)); headto(P, Q(nod(4 + 8 * ss(t, .1, .3) * ss(t, .6, .4), 0, 0)).slerp(QY(-70) @ nod(4, 0, 0), d)); P['drop'] = (0, 0, -.08 + b)
        for s, x in (('L', 1), ('R', -1)): handto(P, s, V((x * .30 - .05, -.56, .90)), QZ(x * -20) @ rot(70, 0, 0), pole=(x, .3, -.4), finger=False)
        return hair(P, t, 0)
    sh.play(h, he, SEAT); h.face(0, 'joy', 'smile'); [h.face(f, None, m) for f, m in ((6, 'talk1'), (12, 'talk3'), (17, 'smile'))]; h.face(20, 'shut'); [sh.R.put(PI, f, pp + V((0, 0, .10 * ss(sh.t(f), .30, .0))), rot(-84, 0, 0), (1 + .10 * jolt(sh.t(f) - hit, 5, 3), 1 - .22 * ss(sh.t(f), hit - .03, hit + .05), 1)) for f in sh.frames()]; desk_life(sh, W.desk, lambda t: ((0, 0, max(0, .8 * (t - hit) - 4.9 * (t - hit) ** 2) if t > hit else 0), (0, 0, 0))); m = paint('Feather', 'ffffff', .8); r = np.random.default_rng(6); n = 46; sw = Swarm('fe', n, PETAL, m); v = r.uniform((-1.6, -1.6, .8), (1.6, .8, 2.6), (n, 3)); ax = r.normal(size=(n, 3)); c = np.array(pp)
    def go(t): u = max(0, t - hit); k = (1 - math.exp(-3 * u)) / 3; p = c + v * k; p[:, 2] -= .25 * u; sw.at(p, .055 if u > 0 else 0, quats(ax, np.full(n, 3 * u)), vel=v * math.exp(-3 * u))
    sh.tick(go); petals(sh, 60, ((-2.5, 2.5), (-1.2, 3), (.2, 2.6))); key(sh, (-1.6, -2.2, 2.2), (0, .3, 1.), 1.4, 'ffd9b0', 45); sh.shot(lambda t, k: ((lerp(-.20, .18, ss(k)), lerp(-1.70, -1.60, k), 1.30), (-.05, .35, lerp(1.20, 1.04, ss(t, .7, 1.1)))), 44, .006, lambda t: (-.05, .2, 1.1), 2.4)
@shot(4.20)
def s33(sh):
    gold(48, 17); W = Town(); h = Scripter(); K = Knight(); v = Villager(); PI = pillow(); PI.location = (-.06, .14, .895); PI.rotation_mode = 'QUATERNION'; PI.rotation_quaternion = rot(-84, 0, 0); PI.scale = (1, .8, 1)
    def he(t, k): P = hair(sleep(t), t); return P
    sh.play(h, he, SEAT); h.face(0, 'shut', 'smile'); zzz(sh, (-.30, .02, 1.36)); desk_life(sh, W.desk); hm = []
    wood = paint('SignW', 'b98a5a', .7, bump=.4, bscale=6); ink = paint('SignI', '2a1626', .6); P, F = text('SHHH', .33, .006); sg = multi('sign', [(wood, [rbox((.86, .05, .42), .02, (0, 0, 0), 2)]), (ink, [(P + [0, -.030, 0], F)])])
    def kn(t, k): w = wob(t * 1.3) * 4; P = stand(t, Head=(0, 0, 26 * math.sin(t * 1.5)), Neck=(4, 0, 0)); c = V((0, -.46, .98)); [handto(P, s_, c + V((x * .40, .02, -.06)), rot(88, 0, x * -6), pole=(x, .3, -.8), finger=False) for s_, x in (('L', 1), ('R', -1))]; P.update(FIST('R', .8), **FIST('L', .8)); M = Matrix.Translation((-1.28, -.75, 0)) @ QZ(-10).to_matrix().to_4x4(); sh.R.put(sg, round(t * FPS) + 1, M @ c, QZ(-10) @ rot(0, w * .5, 0)); return P
    sh.play(K, kn, (-1.28, -.75, 0), -10); sh.tick(lambda t: K.cape(t, .12))
    def vi(t, k): P = walk(t, 1.1, .6, Chest=(16, 0, 0), drop=(0, 0, -.05)); headto(P, QZ(-30) @ nod(4, 0, 0)); handto(P, 'R', (-.03, -.33, 1.42), rot(140, 0, 8), pole=(-1, 0, -.7)); P.update(POINT('R')); P['_at'] = (lerp(2.3, 1.22, k), lerp(-.75, -1.05, k), 0); return P
    sh.play(v, vi, turn=-64); v.face(0, 'open', 'dot'); v.face(60, 'joy', 'dot'); petals(sh, 240, ((-5, 5), (-7, 5), (.1, 5)), (.5, -.4, -.4)); key(sh, (-2.2, -4.2, 3.2), (0, .2, 1.), 2., 'ffd9b0', 170)
    sh.shot(lambda t, k: ((lerp(.12, 0, k), lerp(-2.3, -6.0, ss(k)), lerp(1.25, 1.95, ss(k))), (lerp(-.05, 0, k), .5, lerp(1.08, 1.55, ss(k)))), 30, .005)

def run(name, pct=75, spp=24, first=1, last=9999, step=1, out=OUT):
    n, fn, blur = SHOTS[name]; t = time.time(); sh = Shot(name, n, pct, spp, blur); fn(sh); print(f'BUILT {name} {time.time() - t:.1f}s', flush=True); sh.render(first, last, step, out)
def main():
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if not a: print(__doc__); return
    if a[0] == 'list': print(sum(v[0] for v in SHOTS.values()), {k: v[0] for k, v in SHOTS.items()}); return
    for nm in (list(SHOTS) if a[0] == 'all' else a[0].split(',')): run(nm, *(int(x) for x in a[1:6]), *(a[6:7]))
if __name__ == '__main__': main()
