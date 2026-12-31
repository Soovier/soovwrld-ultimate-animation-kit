"""The cast: blocky people made of separate rounded parts, joined like a toy. No skin weights, nothing to break."""
import bpy, math, os
import numpy as np
from mathutils import Matrix, Vector as V, Quaternion as Q
from look import *
EYES = ['cool', 'flat', 'open', 'wide', 'fear', 'mad', 'shut', 'joy', 'squeeze', 'up', 'left', 'right', 'down', 'tired', 'lock', 'raise']
MOUTHS = ['grin', 'big', 'line', 'smirk', 'sad', 'o', 'scream', 'talk1', 'talk2', 'talk3', 'wobble', 'grit', 'smile', 'dot', 'laugh', 'none']
J = {'Hips': (0, 0, .66), 'Chest': (0, 0, .84), 'Neck': (0, 0, 1.25), 'Head': (0, 0, 1.28), 'L_Shoulder': (.415, 0, 1.13), 'L_Elbow': (.43, 0, .905), 'L_Wrist': (.435, 0, .70), 'L_Hip': (.152, 0, .64), 'L_Knee': (.156, 0, .36), 'L_Ankle': (.158, 0, .09)}
for k in list(J):
    if k[:2] == 'L_': J['R_' + k[2:]] = (-J[k][0],) + J[k][1:]
PAR = {'Chest': 'Hips', 'Neck': 'Chest', 'Head': 'Neck'}
for s in 'LR': PAR.update({f'{s}_Shoulder': 'Chest', f'{s}_Elbow': f'{s}_Shoulder', f'{s}_Wrist': f'{s}_Elbow', f'{s}_Hip': 'Hips', f'{s}_Knee': f'{s}_Hip', f'{s}_Ankle': f'{s}_Knee'})
ORDER = ['Hips', 'Chest', 'Neck', 'Head'] + [f'{s}_{b}' for s in 'LR' for b in ('Shoulder', 'Elbow', 'Wrist', 'Hip', 'Knee', 'Ankle')]
HC = np.array([0, 0, .235]); HR = np.array([.262, .235, .232]); HE = (.42, .55)          # head centre above the Head joint, half size, roundness

SPINE = ('Hips', 'Chest', 'Neck', 'Head', 'Hair')
def bend(b, v):
    """Degrees to a rotation. x is always 'forward': arms swing forward, the back and the head bow forward."""
    return v if isinstance(v, Q) else rot(-v[0] if b in SPINE else v[0], v[1], v[2])
def nod(x=0, y=0, z=0): return rot(-x, y, z)
def reach(pose, side, target, pole=(0, .4, -1), legs=False):
    """Puts a wrist (or ankle) on a point given in the body's own space. Merge the result into the pose."""
    a, b, c = (('Hip', 'Knee', 'Ankle') if legs else ('Shoulder', 'Elbow', 'Wrist')); A, B, C = (V(J[f'{side}_{k}']) for k in (a, b, c)); q = lambda k: bend(k, pose.get(k, (0, 0, 0)))
    H = V(J['Hips']); M = Matrix.Translation(H + V(pose.get('drop', (0, 0, 0)))) @ q('Hips').to_matrix().to_4x4() @ Matrix.Translation(-H)
    if not legs: Cc = V(J['Chest']); M = M @ Matrix.Translation(Cc) @ q('Chest').to_matrix().to_4x4() @ Matrix.Translation(-Cc)
    T = M.inverted() @ V(target); po = (M.to_3x3().inverted() @ V(pole)).normalized(); l1, l2 = (B - A).length, (C - B).length; D = T - A; dist = min(max(D.length, abs(l1 - l2) + 1e-3), (l1 + l2) * .999); D = D.normalized()
    po = (po - D * po.dot(D)).normalized(); ca = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist); el = A + D * l1 * ca + po * l1 * math.sqrt(max(0, 1 - ca * ca)); wr = A + D * dist
    n = (el - A).cross(wr - el); n = n.normalized() if n.length > 1e-5 else V((1, 0, 0)); hinge = V((1, 0, 0))
    def fr(y, ref): y = y.normalized(); x = (ref - y * ref.dot(y)).normalized(); return Matrix((x, y, x.cross(y))).transposed()
    n = n * (-1 if n.dot(hinge) < 0 else 1); q1 = (fr(el - A, n) @ fr(B - A, hinge).transposed()).to_quaternion(); g2 = (fr(wr - el, n) @ fr(C - B, hinge).transposed()).to_quaternion()
    return {f'{side}_{a}': q1, f'{side}_{b}': q1.inverted() @ g2, f'_{side}_{c}': g2}

class Body:
    """Joints, posing, faces. Subclasses only add parts."""
    def __init__(s, name):
        s.name = name; s.col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(s.col); s.j = {}
        s.root = bpy.data.objects.new(name, None); s.col.objects.link(s.root); s.root.rotation_mode = 'QUATERNION'; s.parts = []
        for b in ORDER: s.joint(b, PAR.get(b), J[b])
    def joint(s, b, par, at):
        e = bpy.data.objects.new(f'{s.name}.{b}', None); s.col.objects.link(e); e.rotation_mode = 'QUATERNION'; e.parent = s.j[par] if par else s.root; p0 = s.at[par] if par else (0, 0, 0)
        s.at = getattr(s, 'at', {}); s.at[b] = at; e.location = V(at) - V(p0); e['rest'] = tuple(e.location); s.j[b] = e; return e
    def add(s, n, geo, m, b, **k):
        """Geometry in standing world space, glued to joint b."""
        P, F = geo; o = mesh(f'{s.name}_{n}', np.asarray(P) - np.array(s.at[b]), F, m, col=s.col, parent=s.j[b], **k); s.parts.append(o); return o
    def limbs(s, arm, leg, hand, shoe, sole=None, aw=.235, lw=.255, cuff=None):
        for d, x in (('L', 1), ('R', -1)):
            S_, E_, W_ = (np.array(J[f'{d}_{b}']) for b in ('Shoulder', 'Elbow', 'Wrist'))
            s.add('arm1', rbox((aw, aw * 1.08, .385), .055, S_ + [0, 0, -.085], 4, top=.96), arm, f'{d}_Shoulder'); s.add('arm2', rbox((aw * .97, aw * 1.03, .285), .05, E_ + [0, 0, -.095], 4), arm, f'{d}_Elbow')
            if cuff: s.add('cuff', rbox((aw * 1.05, aw * 1.12, .05), .02, W_ + [0, 0, -.012]), cuff, f'{d}_Elbow')
            s.hand(d, x, W_, hand, aw)
            H_, K_, A_ = (np.array(J[f'{d}_{b}']) for b in ('Hip', 'Knee', 'Ankle')); s.add('leg1', rbox((lw, lw * 1.05, .36), .045, H_ + [0, 0, -.12], 4), leg, f'{d}_Hip'); s.add('leg2', rbox((lw * .96, lw * 1.0, .32), .045, K_ + [0, 0, -.13], 4), leg, f'{d}_Knee')
            s.add('shoe', rbox((lw * 1.04, lw * 1.42, .15), .05, A_ + [0, -.05, .005], 4), shoe, f'{d}_Ankle')
            if sole: s.add('sole', rbox((lw * 1.10, lw * 1.48, .05), .018, A_ + [0, -.05, -.065]), sole, f'{d}_Ankle')
    def hand(s, d, x, W_, m, aw):
        w = aw * .86; s.add('palm', rbox((w, w * .95, .13), .035, W_ + [0, 0, -.075], 4), m, f'{d}_Wrist')
        s.joint(f'{d}_Grip', f'{d}_Wrist', tuple(W_ + [0, .02, -.13])); s.joint(f'{d}_Index', f'{d}_Wrist', tuple(W_ + [0, -.072, -.128])); s.joint(f'{d}_Tip', f'{d}_Index', tuple(W_ + [0, -.072, -.185]))
        for i, y in enumerate((-.012, .044, .092)): s.add('finger', rbox((w * .42, .05, .10), .021, W_ + [-x * .012, y - .006, -.170], 4), m, f'{d}_Grip')
        s.add('index1', rbox((w * .40, .052, .078), .021, W_ + [0, -.072, -.155], 4), m, f'{d}_Index'); s.add('index2', rbox((w * .37, .048, .074), .021, W_ + [0, -.072, -.212], 4), m, f'{d}_Tip')
        s.add('thumb', rbox((.052, .055, .10), .023, W_ + [-x * .085, -.075, -.095], 4, rx=24, ry=-x * 12), m, f'{d}_Wrist')
    # ---- faces: two painted sheets, a cell each for eyes and mouth
    def facemat(s, n_, png, rough=.55):
        m, n = new(f'{s.name}_{n_}'); mp = n('ShaderNodeMapping', {0: n('ShaderNodeTexCoord').outputs['UV'], 'Scale': (.25, .25, 1)}); mp.name = 'CELL'; im = n('ShaderNodeTexImage', {0: mp}, extension='CLIP'); im.image = bpy.data.images.load(os.path.join(HERE, png), check_existing=True)
        finish(n, n('ShaderNodeBsdfPrincipled', {'Base Color': im.outputs[0], 'Roughness': rough, 'Emission Color': im.outputs[0], 'Emission Strength': n.val('LIFT', .10)}), alpha=im.outputs[1]); return m
    def decal(s, n_, m, cx, cz, w, h, push, out_=1.0):
        k = 27; gx, gz = np.meshgrid(np.linspace(-1, 1, k), np.linspace(-1, 1, k), indexing='ij'); X, Z = gx * w, gz * h + cz; a, b, c = HR * out_
        y = -b * np.clip(np.clip(1 - np.abs(np.clip(Z, -c * .97, c * .97) / c) ** (2 / HE[0]), 0, 1) ** (HE[0] / HE[1]) - np.abs(np.clip(X, -a * .97, a * .97) / a) ** (2 / HE[1]), 0, 1) ** (HE[1] / 2) - push
        o = s.add(n_, (np.stack([X + cx, y, Z], -1).reshape(-1, 3) + HC + np.array(J['Head']), grid(k, k)), m, 'Head', uv=np.stack([(gx + 1) / 2, (gz + 1) / 2], -1).reshape(-1, 2)); o.visible_shadow = False; return o
    def head(s, skin, eyes=True, mouth_out=1.0, mouth_z=-.105, eye_z=.045):
        s.add('neck', rbox((.17, .16, .12), .03, (0, 0, 1.27)), skin, 'Neck'); P, F = blob(HR, HE, 30, 56, c=HC + np.array(J['Head'])); s.add('head', (P, F), skin, 'Head')
        s.em = s.facemat('eyes', 'eyes.png'); s.mm = s.facemat('mouth', 'mouths.png'); s.decal('eyesd', s.em, 0, eye_z, .228, .228, .004); s.decal('mouthd', s.mm, 0, mouth_z, .185, .185, .004, mouth_out); s.keys = []
    def face(s, f, eyes=None, mouth=None): s.keys.append((f, eyes, mouth))
    def bakeface(s):
        for m, L, i in ((getattr(s, 'em', None), EYES, 1), (getattr(s, 'mm', None), MOUTHS, 2)):
            if not m: continue
            inp = m.node_tree.nodes['CELL'].inputs['Location']
            for k in s.keys:
                if k[i]: q = L.index(k[i]); inp.default_value = (q % 4 / 4, 1 - (q // 4 + 1) / 4, 0); inp.keyframe_insert('default_value', frame=k[0])
            a = m.node_tree.animation_data
            if a and a.action:
                for c in [c for l in a.action.layers for st in l.strips for b in st.channelbags for c in b.fcurves]:
                    for kp in c.keyframe_points: kp.interpolation = 'CONSTANT'
    # ---- posing
    def pose(s, R, f, at=(0, 0, 0), turn=0., scale=1., tilt=None, **B):
        """body.pose(rec, frame, at, turn, Head=(10,0,5), L_Shoulder=(80,0,0), drop=(0,0,-.1)). Degrees: x forward, y sideways, z twist."""
        q = Q((0, 0, 1), math.radians(turn)); R.put(s.root, f, at, (q @ tilt) if tilt else q, scale); d = B.get('drop', (0, 0, 0))
        for b, e in s.j.items():
            v = B.get(b, (0, 0, 0)); R.put(e, f, V(e['rest']) + V(d) if b == 'Hips' else None, bend(b, v))
    def show(s, on=True):
        for o in s.col.all_objects: o.hide_render = not on
FIST = lambda d, k=1.: {f'{d}_Grip': (78 * k, 0, 0), f'{d}_Index': (60 * k, 0, 0), f'{d}_Tip': (62 * k, 0, 0)}
POINT = lambda d: {f'{d}_Grip': (85, 0, 0), f'{d}_Index': (4, 0, 0), f'{d}_Tip': (0, 0, 0)}

class Scripter(Body):
    """The SxS Scripting host. Practice with it, then swap in your own hero (see starter.py)."""
    def __init__(s, name='SxS', skin='d8c4b6', hoodie='15131b', lining='efeaf4', mask='f4f2f8', pants='23212c', shoes='f1eff6', sole='ff2bd6', hair=('2a0d0b', 'e2530c', 'ff8420', 'ffd8a4')):
        super().__init__(name); H = paint(name + 'Hoodie', hoodie, .42, cloth=1.1, weave=.35, coat=.12, sheen=.15); L = paint(name + 'Lining', lining, .7, cloth=.5, weave=.5); K = paint(name + 'Skin', skin, .5, grime=.05); M = paint(name + 'Mask', mask, .55, cloth=.12, weave=.18, grime=.04)
        P = paint(name + 'Pants', pants, .7, cloth=.9, weave=.5); W = paint(name + 'Shoe', shoes, .4, grime=.1); O = paint(name + 'Sole', sole, .4, grime=0., glow=(sole, .25))
        s.add('chest', rbox((.60, .335, .44), .065, (0, 0, 1.045), 4, top=.97), H, 'Chest'); s.add('waist', rbox((.565, .315, .26), .05, (0, 0, .78), 4), H, 'Hips'); s.add('hem', rbox((.59, .335, .07), .025, (0, 0, .665)), H, 'Hips'); s.add('belt', rbox((.55, .30, .10), .03, (0, 0, .64)), P, 'Hips')
        s.add('pocket', rbox((.34, .05, .15), .022, (0, -.158, .80), 4, top=.72), H, 'Hips')
        th = np.radians(np.linspace(-35, 215, 30)); C = np.stack([.235 * np.cos(th), .015 + .185 * np.sin(th), 1.255 + .045 * np.sin(th)], -1); u = np.linspace(0, 1, 30); s.add('hood', tube(C, np.interp(u, [0, .12, .5, .88, 1], [.03, .065, .10, .065, .03]), 16), H, 'Chest'); s.add('hoodback', blob((.20, .10, .13), (.7, .7), 16, 24, c=(0, .205, 1.17)), H, 'Chest')
        s.add('hoodin', tube(C * [.93, .93, 1] + [0, -.004, .045], np.interp(u, [0, .12, .5, .88, 1], [.02, .045, .062, .045, .02]), 14), L, 'Chest')
        for x in (1, -1):
            s.add('collar', tube([(x * .20, -.07, 1.30), (x * .135, -.155, 1.235), (x * .055, -.185, 1.13), (x * .008, -.182, 1.055)], [.05, .05, .036, .014], 12, flat=.7), L, 'Chest'); s.add('string', tube([(x * .075, -.195, 1.12), (x * .082, -.20, 1.02), (x * .076, -.192, .945)], [.010, .010, .014], 10), L, 'Chest')
            s.add('pipe', rbox((.020, .345, .30), .008, (x * .292, 0, 1.10)), L, 'Chest')
        s.add('throat', blob((.095, .03, .085), (.7, .7), 12, 18, c=(0, -.150, 1.20)), K, 'Chest'); s.limbs(H, P, K, W, O, cuff=L); s.head(K, mouth_out=1.05, mouth_z=-.108)
        s.add('mask', blob(HR * 1.05, HE, 20, 56, lat=(-88, -2), c=HC + np.array(J['Head'])), M, 'Head'); a = np.linspace(0, 2 * np.pi, 80); e = HR * 1.05; k = math.cos(math.radians(2)) ** HE[0]
        s.add('maskrim', tube(np.stack([e[0] * k * spow(np.cos(a), HE[1]), e[1] * k * spow(np.sin(a), HE[1]), np.full(80, -e[2] * math.sin(math.radians(2)) ** HE[0])], -1) + HC + np.array(J['Head']), np.full(80, .007), 8, cap=False), M, 'Head')
        s.joint('Hair', 'Head', (0, 0, 1.60)); s.hair(name, hair); s.logo(L, O)
    def hair(s, name, cols):
        m, n = new(name + 'Hair'); t = n('ShaderNodeAttribute', attribute_name='t').outputs['Fac']; r = n('ShaderNodeAttribute', attribute_name='r').outputs['Fac']; w = n('ShaderNodeAttribute', attribute_name='w').outputs['Fac']
        st = n.noise(n('ShaderNodeCombineXYZ', {0: n.m('MULTIPLY', w, 9.), 1: n.m('MULTIPLY', t, 1.4), 2: n.m('MULTIPLY', r, 40.)}).outputs[0], 2.2, 3., .6); tt = n.m('ADD', t, n.m('MULTIPLY', n.m('SUBTRACT', st, .5), .34)); c = n.ramp(tt, ((.0, cols[0]), (.20, cols[1]), (.52, cols[2]), (.84, cols[3])))
        c = n('ShaderNodeHueSaturation', {'Value': n.m('ADD', .82, n.m('MULTIPLY', r, .34)), 'Color': c}).outputs[0]
        finish(n, n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': .40, 'Coat Weight': .25, 'Coat Roughness': .25, 'Subsurface Weight': .0, 'Normal': n('ShaderNodeBump', {'Strength': .5, 'Distance': .012, 'Height': st}).outputs[0]}))
        rng = np.random.default_rng(11); parts, T, R_, W_ = [], [], [], []; c0 = HC + np.array(J['Head'])
        def lock(p, d, L, w, droop, bend=0., k=11, seg=10):
            d = np.array(d, float); d /= np.linalg.norm(d); P = [np.array(p, float)]; side = np.cross(d, [0, 0, 1.]); side /= np.linalg.norm(side) + 1e-6
            for i in range(k): d = d + np.array([0, 0, -droop / k]) + side * bend / k; d /= np.linalg.norm(d); P.append(P[-1] + d * L / k)
            P = np.array(P); u = np.linspace(0, 1, k + 1); R = w * np.interp(u, [0, .18, .42, .72, 1], [.72, 1, .80, .40, .015]); Tn = np.gradient(P, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]; ou = P - c0; ou /= np.linalg.norm(ou, axis=1)[:, None]; G = []; a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
            prof = np.abs(np.cos(a)) ** 1.6 * np.sign(np.cos(a)), np.where(np.sin(a) > 0, np.sin(a) ** 1.3 if False else np.abs(np.sin(a)) ** 1.5, -np.abs(np.sin(a)) * .5)          # a ridge on the outside, flat inside
            for i in range(k + 1): nx = ou[i] - Tn[i] * ou[i].dot(Tn[i]); nx /= np.linalg.norm(nx) + 1e-6; sx = np.cross(Tn[i], nx); G.append(P[i] + R[i] * (prof[0][:, None] * sx + .70 * prof[1][:, None] * nx))
            parts.append((np.concatenate(G), grid(k + 1, seg, True) + [tuple(range(seg))[::-1], tuple(range(k * seg, (k + 1) * seg))])); T.append(np.repeat(u, seg)); R_.append(np.full(len(T[-1]), rng.random())); W_.append(np.tile(np.cos(a), k + 1))
        def on(az, el, r=1.02):
            a, e = math.radians(az), math.radians(el); q = np.array([math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)]); g = (np.abs(q[0] / HR[0]) ** (2 / HE[1]) + np.abs(q[1] / HR[1]) ** (2 / HE[1])) ** (HE[1] / HE[0]) + np.abs(q[2] / HR[2]) ** (2 / HE[0]); return c0 + q * r * g ** (-HE[0] / 2), q
        cap = blob(HR * 1.06, HE, 14, 44, lat=(22, 90), c=c0); parts.append(cap); T.append(np.full(len(cap[0]), .12)); R_.append(np.full(len(cap[0]), .5)); W_.append(np.zeros(len(cap[0])))
        for az, el, L, w, dr, b in ((-70, 40, .33, .055, 1.9, .1), (-57, 47, .27, .058, 2.0, .3), (-45, 50, .31, .062, 2.1, .5), (-31, 55, .24, .058, 2.3, .75), (-19, 55, .29, .060, 2.3, .6), (-7, 57, .20, .055, 2.5, .7), (5, 56, .29, .062, 2.4, -.35), (15, 56, .20, .055, 2.5, -.5), (26, 55, .28, .060, 2.3, -.7), (38, 53, .22, .058, 2.3, -.6), (50, 49, .31, .060, 2.0, -.4), (63, 44, .27, .056, 2.0, -.2), (74, 40, .33, .055, 1.9, -.1)): p, q = on(az, el, 1.05); lock(p, (q[0], q[1] * 1.3, .22), L, w, dr, b)
        for el, L, n_, dr, o_, w in ((-18, .19, 13, .9, .5, .052), (-4, .22, 15, 1.1, .6, .058), (14, .25, 16, 1.2, .8, .060), (32, .28, 16, 1.4, .9, .062), (50, .30, 13, 1.5, 1.1, .064)):
            for az in (np.linspace(72, 288, n_) if el > -10 else np.linspace(108, 252, n_)): p, q = on(az + rng.uniform(-6, 6), el, 1.03); lock(p, (q[0] * o_ * 1.5, q[1] * o_ * 1.5, .16), L * rng.uniform(.72, 1.35), w * rng.uniform(.8, 1.2), dr * rng.uniform(.7, 1.2), rng.uniform(-.9, .9))
        for k, az in enumerate(np.linspace(-36, 324, 17)[:-1]): p, q = on(az + rng.uniform(-6, 6), 66, 1.06); lock(p, (q[0] * 1.7, q[1] * 1.7, .95 + .3 * (k % 2)), .27 * rng.uniform(.85, 1.25), .060, 2.2, (1 if k % 2 else -1) * rng.uniform(.3, 1.))
        for k, az in enumerate(np.linspace(-20, 340, 10)[:-1]): p, q = on(az + rng.uniform(-9, 9), 81, 1.06); lock(p, (q[0] * 4.5, q[1] * 4.5, 1.7), .23 * rng.uniform(.8, 1.25), .052, 1.7, (1 if k % 2 else -1) * rng.uniform(.4, 1.1))
        G, F = join(parts); s.add('hair', (G, F), m, 'Hair', t=np.concatenate(T), r=np.concatenate(R_), w=np.concatenate(W_))
    def logo(s, white, pink):
        f = bpy.data.fonts.load(os.path.join(HERE, 'logo.ttf'))
        for ch, m, x in (('S', pink, .145), ('X', white, 0), ('S', pink, -.145)):
            t = bpy.data.curves.new('logo', 'FONT'); t.body = ch; t.size = .30; t.extrude = .004; t.align_x = 'CENTER'; t.shear = .25; t.font = f; o = bpy.data.objects.new('logo', t); s.col.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
            G = np.array([v.co for v in me.vertices]); s.add('logo' + ch, (np.stack([-G[:, 0] + x, .172 + G[:, 2], .845 + G[:, 1] * .9], -1), [tuple(p.vertices) for p in me.polygons]), m, 'Chest')

class Knight(Body):
    """Helmet and armor from the SxS logo."""
    def __init__(s, name='Knight', plate='3b1a86', gold='e8a52a', red='c41420', dark='120f18', eyes='ffffff', cape='4a0d5c'):
        super().__init__(name); A = paint(name + 'Plate', plate, .32, .55, grime=.35, bump=.25, coat=.3); G = paint(name + 'Gold', gold, .26, .95, grime=.25, bump=.1); R = paint(name + 'Red', red, .28, .35, grime=.25, coat=.6); D = paint(name + 'Dark', dark, .36, .6, grime=.1); E = light_mat(name + 'Eye', eyes, 7.); C = s.capem = paint(name + 'Cape', cape, .75, cloth=.8, weave=.4, sheen=.4); s.eye = E
        s.add('chest', rbox((.64, .38, .45), .07, (0, 0, 1.045), 2, top=1.06), A, 'Chest'); s.add('plate', rbox((.46, .10, .32), .045, (0, -.185, 1.08), 2, top=1.1), D, 'Chest'); s.add('gem', rbox((.10, .05, .10), .02, (0, -.245, 1.10), 2, ry=45), R, 'Chest'); s.add('waist', rbox((.54, .32, .26), .05, (0, 0, .79), 2), D, 'Hips'); s.add('belt', rbox((.58, .36, .075), .02, (0, 0, .70)), G, 'Hips')
        for x in (-.18, 0, .18): s.add('tasset', rbox((.17, .05, .24), .02, (x, -.17, .58), 2, rx=-8), A, 'Hips'); s.add('tassetg', rbox((.175, .052, .03), .01, (x, -.186, .47), 2, rx=-8), G, 'Hips')
        s.add('collar', rbox((.42, .34, .10), .035, (0, 0, 1.285), 2), G, 'Chest'); s.limbs(D, D, D, A, G, cuff=G)
        for d, x in (('L', 1), ('R', -1)):
            c = np.array(J[f'{d}_Shoulder']); s.add('paul', rbox((.36, .40, .24), .08, c + [x * .05, 0, .085], 2, top=.72, ry=x * 14), A, f'{d}_Shoulder'); s.add('paul2', rbox((.31, .36, .12), .04, c + [x * .045, 0, -.045], 2, ry=x * 10), A, f'{d}_Shoulder')
            s.add('trim', rbox((.375, .415, .035), .012, c + [x * .062, 0, -.015], 2, ry=x * 14), G, f'{d}_Shoulder'); s.add('trim2', rbox((.05, .42, .20), .018, c + [x * .04, 0, .115], 2, ry=x * 10), G, f'{d}_Shoulder'); s.add('brace', rbox((.27, .28, .16), .04, np.array(J[f'{d}_Elbow']) + [0, 0, -.12], 2, top=1.1), A, f'{d}_Elbow'); s.add('knee', rbox((.28, .30, .16), .05, np.array(J[f'{d}_Knee']) + [0, -.02, .0], 2), A, f'{d}_Knee')
        h = np.array(J['Head']) + HC; B = lambda n, z, c, m, **k: s.add(n, rbox(z, k.pop('r', .03), h + np.array(c), 3, **k), m, 'Head')
        s.add('helm', blob((.285, .275, .275), (.5, .6), 26, 48, c=h + [0, 0, .015]), D, 'Head'); s.add('neckg', rbox((.40, .36, .10), .03, h + [0, 0, -.235], 2), D, 'Head')
        B('ridge', (.105, .60, .10), (0, 0, .262), R, r=.035); B('ridgef', (.105, .10, .34), (0, -.268, .16), R, r=.03); B('ridgeb', (.105, .08, .42), (0, .262, .05), R, r=.03); B('brow', (.52, .10, .075), (0, -.262, .085), R, r=.025); B('jaw', (.47, .13, .20), (0, -.245, -.135), R, r=.045, top=1.05); B('nose', (.085, .12, .21), (0, -.275, -.03), R, r=.025)
        for x in (1, -1):
            B('slit', (.165, .05, .048), (x * .135, -.262, .018), E, r=.015, ry=x * -7); B('cheek', (.10, .30, .22), (x * .255, -.10, -.10), R, r=.03); B('bolt', (.05, .05, .05), (x * .315, -.13, -.09), G, r=.02); B('vent', (.13, .03, .018), (x * .12, -.318, -.12), D, r=.006, ry=x * 18); B('vent2', (.11, .03, .018), (x * .11, -.318, -.165), D, r=.006, ry=x * 18)
            P = np.array([[x * .285, -.17, -.10], [x * .325, -.13, .08], [x * .34, -.05, .24], [x * .315, .06, .40], [x * .27, .13, .52]]) + h; s.add('horn', tube(P, [.055, .06, .052, .034, .004], 8, flat=.55), G, 'Head')
        s.add('plume0', rbox((.07, .10, .10), .025, h + [0, .16, .31]), G, 'Head'); s.capeo = None; s.C = C
        nu, nv = 15, 9; s.cn = (nu, nv); s.capeo = mesh(name + '_cape', np.zeros((nu * nv, 3)), grid(nu, nv), C, col=s.col, parent=s.j['Chest']); s.capeo.modifiers.new('t', 'SOLIDIFY').thickness = .018; s.cape(0, 0)
    def cape(s, t, wind=0., lift=0., side=0.):
        """Call every frame. wind 0 hangs, 1 streams out behind."""
        nu, nv = s.cn; u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); w = .26 + .20 * u; L = 1.08; a = wind * 1.35 * u ** .6
        z = .36 - np.cumsum(np.vstack([np.zeros(nv), np.cos((a[1:] + a[:-1]) / 2) * L / (nu - 1)]), 0) + lift * u; y = .22 + np.cumsum(np.vstack([np.zeros(nv), np.sin((a[1:] + a[:-1]) / 2) * L / (nu - 1)]), 0) + .05 * u
        y += (.025 + .07 * wind) * u * np.sin(u * 7 - t * (5 + 9 * wind) + v * 1.3) + .035 * u * np.cos(v * 9 + t * 2) ; x = v * w + side * u + .02 * u * np.sin(t * 3 + u * 5); s.capeo.data.vertices.foreach_set('co', np.stack([x, y, z], -1).ravel()); s.capeo.data.update()

class Villager(Body):
    def __init__(s, name='Vil', skin='e8b48c', shirt='3f8f6a', apron='f3e7d0', pants='5a4634', shoes='3a2a22', hair='6b3416', hat=None, bun=True, eyes='open', mouth='smile'):
        super().__init__(name); K = paint(name + 'Skin', skin, .5, grime=.05); H = paint(name + 'Shirt', shirt, .75, cloth=.7, weave=.6); P = paint(name + 'Pants', pants, .75, cloth=.6, weave=.4); W = paint(name + 'Shoe', shoes, .5); X = paint(name + 'Hair', hair, .45, bump=.6, bscale=14, coat=.2)
        s.add('chest', rbox((.58, .32, .44), .06, (0, 0, 1.045), 4, top=.97), H, 'Chest'); s.add('waist', rbox((.55, .30, .30), .05, (0, 0, .76), 4), P if not apron else H, 'Hips')
        if apron: A = paint(name + 'Apron', apron, .8, cloth=.6, weave=.5); s.add('apron', rbox((.44, .04, .34), .018, (0, -.17, 1.0)), A, 'Chest'); s.add('apron2', rbox((.54, .05, .42), .02, (0, -.175, .64)), A, 'Hips'); s.add('tie', rbox((.59, .335, .045), .015, (0, 0, .84)), A, 'Hips')
        s.limbs(H, P, K, W); s.head(K); h = np.array(J['Head']) + HC; s.joint('Hair', 'Head', (0, 0, 1.60))
        s.add('hair', blob(HR * 1.10, HE, 18, 48, lat=(16, 90), c=h + [0, .012, 0]), X, 'Head'); s.add('hairb', rbox((.56, .20, .40), .08, h + [0, .16, .03], 4), X, 'Head')
        for x in (1, -1): s.add('side', rbox((.09, .20, .30), .035, h + [x * .262, -.03, .02], 4), X, 'Head'); s.add('bang', rbox((.27, .07, .10), .03, h + [x * .12, -.235, .175], 4, ry=x * 16), X, 'Head')
        if bun: s.add('bun', blob((.13, .13, .12), (.9, .9), 14, 20, c=h + [0, .08, .33]), X, 'Hair')
        if hat: M = paint(name + 'Hat', hat, .8, cloth=.6, weave=.5); s.add('hat', blob((.30, .28, .20), (.7, .8), 14, 36, lat=(-10, 90), c=h + [0, .02, .20]), M, 'Hair'); s.add('band', rbox((.60, .55, .08), .035, h + [0, .01, .17], 4), M, 'Hair')
        s.face(0, eyes, mouth)

def soldier(rng=0):
    """One light mesh for a whole army: about 1,300 points, copied by reference."""
    A = paint('SolPlate', '2a2440', .36, .7, grime=.3, coat=.2, vary=.5); D = paint('SolDark', '0e0c14', .45, .4); G = paint('SolGold', 'c98a24', .3, .9); R = paint('SolRed', 'a3121c', .5, .1, vary=.4); E = light_mat('SolEye', 'fff2d8', 5.)
    k = lambda *a, **q: rbox(*a, seg=1, **q); X = {0: [], 1: [], 2: [], 3: [], 4: []}; add = lambda i, *a, **q: X[i].append(k(*a, **q))
    add(0, (.62, .38, .46), .05, (0, 0, 1.04)); add(3, (.30, .40, .70), .02, (0, 0, .86)); add(1, (.54, .32, .28), .03, (0, 0, .76)); h = J['Head'][2] + HC[2]
    for x in (1, -1):
        add(0, (.32, .36, .24), .06, (x * .45, 0, 1.20), top=.7); add(1, (.22, .24, .40), .04, (x * .43, 0, 1.02)); add(0, (.24, .26, .22), .04, (x * .435, -.10 if x < 0 else 0, .80)); add(1, (.25, .27, .62), .04, (x * .155, 0, .36)); add(0, (.27, .36, .14), .04, (x * .155, -.05, .075)); add(4, (.15, .04, .045), .01, (x * .125, -.285, h + .01))
    add(0, (.56, .54, .50), .12, (0, 0, h)); add(3, (.09, .58, .10), .03, (0, 0, h + .26)); add(2, (.58, .56, .05), .02, (0, 0, h + .09)); add(2, (.05, .05, 2.5), .01, (-.44, -.24, 1.25)); add(0, (.13, .04, .34), .015, (-.44, -.24, 2.62), top=.1)
    P, F, MI, c = [], [], [], 0
    for i, L in X.items():
        for v, f in L: P.append(v); F += [tuple(q + c for q in g) for g in f]; MI += [i] * len(f); c += len(v)
    o = mesh('Soldier', np.concatenate(P), F, [A, D, G, R, E]); o.data.polygons.foreach_set('material_index', MI); o.data.update(); return o
