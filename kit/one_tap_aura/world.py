"""The set: a small town square, a desk with a very big keyboard, a wide field and mountains. All built from code."""
from look import *
RNG = np.random.default_rng(5)
def _obj(name, me, col, loc=(0, 0, 0), rz=0., s=1., tilt=(0, 0)):
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = loc; o.rotation_euler = (tilt[0], tilt[1], rz); o.scale = (s,) * 3 if isinstance(s, (int, float)) else s; return o
def collection(n): c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c); return c
def multi(name, groups, col=None):
    """groups: [(material, [parts])]: one object, several materials."""
    P, F, MI, c = [], [], [], 0
    for i, (m, L) in enumerate(groups):
        for v, f in L: P.append(np.asarray(v)); F += [tuple(q + c for q in g) for g in f]; MI += [i] * len(f); c += len(v)
    o = mesh(name, np.concatenate(P), F, [m for m, _ in groups], col=col); o.data.polygons.foreach_set('material_index', MI); o.data.update(); return o
def proto(name, groups): o = multi(name, groups); me = o.data; bpy.data.objects.remove(o); return me
def text(s, size=.1, depth=.004, m=None, col=None, name='text', align='CENTER', font=None):
    """Letters standing up in x,z, readable from -Y."""
    t = bpy.data.curves.new(name, 'FONT'); t.body = s; t.size = size; t.extrude = depth; t.align_x = align; t.align_y = 'CENTER'
    if font: t.font = bpy.data.fonts.load(os.path.join(HERE, font), check_existing=True)
    o = bpy.data.objects.new(name, t); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    G = np.array([v.co for v in me.vertices]) if len(me.vertices) else np.zeros((0, 3)); return np.stack([G[:, 0], -G[:, 2], G[:, 1]], -1), [tuple(p.vertices) for p in me.polygons]

# ------------------------------------------------------------------ ground
def fbm(x, y, s=1., o=4, seed=0):
    v = 0.
    for k in range(o): f = s * 2 ** k; a = seed * 1.7 + k * 2.3; v = v + .5 ** k * np.sin(x * f + 1.7 * np.sin(y * f * .8 + a) + a) * np.cos(y * f * 1.1 + 1.3 * np.sin(x * f * .7 - a) - a)
    return v
def hill(x, y):
    r = np.hypot(x, y); t = np.clip((r - 150) / 260, 0, 1); t = t * t * (3 - 2 * t); return t * (26 + 20 * fbm(x, y, .011, 4, 3)) + .10 * np.clip((r - 14) / 20, 0, 1) * fbm(x, y, .35, 3, 1)
def ground(col, R=10., grass=('7f9a3c', '3f6a2c'), path='b99a78', stone=('d8c6b4', '9c8890')):
    m, n = new('Ground'); P = n('ShaderNodeNewGeometry').outputs['Position']; xy = n.vm('MULTIPLY', P, (1, 1, 0)); r = n('ShaderNodeVectorMath', {0: xy}, operation='LENGTH').outputs['Value']
    warp = n.noise(P, .55, 3.); rr = n.m('ADD', r, n.m('MULTIPLY', n.m('SUBTRACT', warp, .5), 3.2)); plaza = n.m('SUBTRACT', 1., n.step(rr, R - .25, R + .25))
    q = n.vm('ADD', P, n.vm('SCALE', n('ShaderNodeCombineXYZ', {0: warp}).outputs[0])); n.t.nodes[-2].inputs['Scale'].default_value = .15 if hasattr(n.t.nodes[-2].inputs, 'Scale') else .15
    ve = n('ShaderNodeTexVoronoi', {'Vector': P, 'Scale': 2.6, 'Randomness': .72}, feature='DISTANCE_TO_EDGE', voronoi_dimensions='2D').outputs['Distance']; vc = n('ShaderNodeTexVoronoi', {'Vector': P, 'Scale': 2.6, 'Randomness': .72}, voronoi_dimensions='2D').outputs['Color']; cell = n('ShaderNodeSeparateColor', {0: vc}).outputs[0]
    gap = n.step(ve, .015, .075); sc = n.mix(cell, stone[0], stone[1]); fine = n.noise(P, 14., 4.); sc = n.mix(n.m('MULTIPLY', n.step(fine, .4, .7), .3), sc, '55464e'); sc = n.mix(gap, '3b3030', sc)
    big = n.noise(P, .045, 4., .55); mid = n.noise(P, .9, 4.); blade = n.noise(n.vm('MULTIPLY', P, (1, 1, 1)), 26., 2.); gc = n.mix(n.step(big, .38, .64), grass[0], grass[1]); gc = n.mix(n.m('MULTIPLY', n.step(mid, .42, .66), .45), gc, 'b8a84a'); gc = n.mix(n.m('MULTIPLY', n.step(blade, .35, .7), .45), gc, '24401c')
    sx = n('ShaderNodeSeparateXYZ', {0: P}); px = n.m('ABSOLUTE', n.m('ADD', sx.outputs[0], n.m('MULTIPLY', n.m('SUBTRACT', n.noise(P, .12, 2.), .5), 6.))); pa = n.m('MULTIPLY', n.m('SUBTRACT', 1., n.step(px, 1.6, 2.8)), n.m('SUBTRACT', 1., n.step(sx.outputs[1], -60., 0.))); gc = n.mix(n.m('MULTIPLY', n.step(px, 2.6, 1.6), .85), gc, path)
    c = n.mix(plaza, gc, sc); h = n.m('ADD', n.m('MULTIPLY', plaza, n.m('ADD', n.m('MULTIPLY', gap, 1.), n.m('MULTIPLY', fine, .18))), n.m('MULTIPLY', blade, .5))
    finish(n, n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': n.m('SUBTRACT', .86, n.m('MULTIPLY', n.m('MULTIPLY', plaza, cell), .30)), 'Normal': n('ShaderNodeBump', {'Strength': .7, 'Distance': .035, 'Height': h}).outputs[0]}))
    rs = np.concatenate([[0, 4, 9, 14], np.geomspace(20, 1100, 60)]); a = np.linspace(0, 2 * np.pi, 128, endpoint=False); A, B = np.meshgrid(rs, a, indexing='ij'); X, Y = A * np.cos(B), A * np.sin(B); return mesh('Ground', np.stack([X, Y, hill(X, Y)], -1).reshape(-1, 3), grid(len(rs), 128, True), m, col=col)
def mountains(col, rock='6a5a86', snow='fff2e6'):
    m, n = new('Mountain'); g = n('ShaderNodeNewGeometry'); z = n('ShaderNodeSeparateXYZ', {0: g.outputs['Position']}).outputs[2]; nz = n('ShaderNodeSeparateXYZ', {0: g.outputs['Normal']}).outputs[2]; ns = n.noise(g.outputs['Position'], .02, 6.); k = n.step(n.m('ADD', n.m('ADD', n.m('MULTIPLY', z, .006), n.m('MULTIPLY', ns, .9)), n.m('MULTIPLY', nz, .5)), 1.35, 1.55)
    finish(n, n('ShaderNodeBsdfPrincipled', {'Base Color': n.mix(k, rock, snow), 'Roughness': .85, 'Normal': n('ShaderNodeBump', {'Strength': .8, 'Distance': 6., 'Height': n.noise(g.outputs['Position'], .05, 6.)}).outputs[0]}))
    na, nr = 260, 22; a = np.linspace(0, 2 * np.pi, na, endpoint=False); r = np.linspace(560, 1050, nr); A, B = np.meshgrid(r, a, indexing='ij'); X, Y = A * np.cos(B), A * np.sin(B); e = np.sin(np.clip((A - 560) / 490, 0, 1) * np.pi) ** .8
    rg = 1 - np.abs(fbm(X, Y, .0075, 5, 7)); pk = .55 + .45 * np.sin(B * 5 + 1.) * np.sin(B * 3 + .4); return mesh('Mountains', np.stack([X, Y, 14 + e * (60 + 190 * np.clip(rg, 0, 1.2) ** 1.6 * pk) + e * 14 * fbm(X, Y, .05, 3, 2)], -1).reshape(-1, 3), grid(nr, na, True), m, col=col, smooth=False)
def tufts(col, n=4200, r0=9., r1=46., color=('86a03e', '4a7a30', 'c9b04c')):
    """Grass clumps. Dense near the square, thin further out."""
    V_ = []
    for k in range(3):
        P, F = [], []
        for b in range(16):
            a = RNG.uniform(0, 6.28); r = RNG.uniform(0, .13); h = RNG.uniform(.07, .19); lx, ly = .07 * math.cos(a), .07 * math.sin(a); x, y = r * math.cos(a * 1.7), r * math.sin(a * 1.7); w = .010; t = a + 1.57; c = len(P)
            P += [(x - w * math.cos(t), y - w * math.sin(t), 0), (x + w * math.cos(t), y + w * math.sin(t), 0), (x + lx * .4 + w * .8 * math.cos(t), y + ly * .4 + w * .8 * math.sin(t), h * .6), (x + lx * .4 - w * .8 * math.cos(t), y + ly * .4 - w * .8 * math.sin(t), h * .6), (x + lx, y + ly, h)]; F += [(c, c + 1, c + 2, c + 3), (c + 3, c + 2, c + 4)]
        V_.append(proto(f'tuft{k}', [(paint(f'Tuft{k}', color[k], .7, grime=0, vary=.5), [(np.array(P), F)])]))
    r = r0 + (r1 - r0) * RNG.random(n) ** 1.7; a = RNG.uniform(0, 2 * np.pi, n)
    for i in range(n):
        x, y = r[i] * math.cos(a[i]), r[i] * math.sin(a[i])
        if abs(x) < 2. and y < 0: continue
        _obj('tuft', V_[i % 3], col, (x, y, float(hill(np.array(x), np.array(y)))), a[i] * 7, 1.1 + 1.3 * RNG.random())

# ------------------------------------------------------------------ houses, trees, small things
def houses(col):
    pl = [paint(f'Plaster{i}', c, .85, bump=.35, bscale=5, grime=.3) for i, c in enumerate(('f1dcc0', 'e9b9a8', 'cfc0ea'))]; wood = paint('Beam', '4a2c22', .7, bump=.4, grime=.4); stone = paint('HouseStone', '8a7c80', .85, bump=.6, bscale=4, grime=.4); win = light_mat('Window', 'ffb24a', 4.5); door = paint('Door', '6a3a2a', .6, bump=.3); roofs = []
    for i, c in enumerate(('8c3a52', '5a3a8c', 'a8503a')):
        m, n = new(f'Roof{i}'); tc = n('ShaderNodeTexCoord').outputs['Object']; b = n('ShaderNodeTexBrick', {'Vector': n('ShaderNodeMapping', {0: tc, 'Rotation': (math.pi / 2, 0, 0)}).outputs[0], 'Color1': c, 'Color2': tuple(q * .55 for q in lin(c)) + (1,), 'Mortar': tuple(q * .16 for q in lin(c)) + (1,), 'Scale': 3.2, 'Mortar Size': .035, 'Brick Width': .5, 'Row Height': .42}); finish(n, n('ShaderNodeBsdfPrincipled', {'Base Color': b.outputs[0], 'Roughness': .6, 'Normal': n('ShaderNodeBump', {'Strength': 1., 'Distance': .06, 'Height': b.outputs[1]}, invert=True).outputs[0]})); roofs.append(m)
    L = []
    for i, (w, d, h1, h2) in enumerate(((5.2, 4.6, 2.6, 2.4), (4.4, 5., 2.8, 2.9), (6.2, 4.4, 2.5, 2.2))):
        B, S_, P_, W_, D_, R_ = [], [], [], [], [], []; S_.append(rbox((w + .2, d + .2, .7), .05, (0, 0, .35), 2)); P_.append(rbox((w, d, h1), .02, (0, 0, h1 / 2 + .1), 1)); o = .30; P_.append(rbox((w + 2 * o, d + 2 * o, h2), .02, (0, 0, h1 + h2 / 2 + .1), 1)); top = h1 + h2 + .1; hr = w * .62
        for x in (-w / 2, 0, w / 2): B.append(rbox((.20, .20, h1), .03, (x, -d / 2 - .02, h1 / 2 + .1), 1))
        for x in np.linspace(-w / 2 - o, w / 2 + o, 4): B.append(rbox((.20, .20, h2), .03, (x, -d / 2 - o - .02, h1 + h2 / 2 + .1), 1))
        for z, oo in ((h1 + .12, o), (top - .08, o)): B.append(rbox((w + 2 * oo + .3, .24, .24), .03, (0, -d / 2 - oo - .03, z), 1))
        for x, s in ((-w * .33, 1), (w * .33, -1)): B.append(rbox((.15, .15, h2 * 1.10), .03, (x, -d / 2 - o - .02, h1 + h2 / 2 + .1), 1, ry=s * 32))
        for sx in (-1, 1):
            for y in np.linspace(-d / 2, d / 2, 3): B.append(rbox((.18, .18, h2), .03, (sx * (w / 2 + o + .02), y, h1 + h2 / 2 + .1), 1))
        for x, z, ww, hh, y in ((-w * .27, 1.55, .95, 1.0, -d / 2), (0, h1 + h2 * .55, 1.0, 1.1, -d / 2 - o), (w * .36, h1 + h2 * .55, .55, .9, -d / 2 - o)):
            W_.append(rbox((ww, .06, hh), .01, (x, y - .03, z), 1)); B += [rbox((ww + .2, .14, .12), .02, (x, y - .06, z + k * hh / 2), 1) for k in (-1, 1)] + [rbox((.12, .14, hh + .1), .02, (x + k * ww / 2, y - .06, z), 1) for k in (-1, 0, 1)] + [rbox((ww, .11, .07), .01, (x, y - .06, z), 1)]
        D_.append(rbox((1.1, .16, 1.95), .06, (w * .24, -d / 2 - .06, 1.05), 2)); B.append(rbox((1.4, .22, .16), .03, (w * .24, -d / 2 - .06, 2.1), 1))
        e = .55; yy = d / 2 + o + .45
        for s in (-1, 1): a = math.degrees(math.atan2(hr, w / 2 + o + e)); ln = math.hypot(hr, w / 2 + o + e) + .1; R_.append(rbox((ln, 2 * yy, .20), .03, (s * (w / 2 + o + e) / 2, 0, top + hr / 2 + .04), 1, ry=s * a))
        P_.append(prism([(-w / 2 - o, top), (w / 2 + o, top), (0, top + hr * .92)], d + 2 * o)); B += [rbox((.2, .2, hr * .8), .03, (0, -d / 2 - o - .03, top + hr * .4), 1), rbox((w * .5, .2, .18), .03, (0, -d / 2 - o - .03, top + hr * .42), 1)]; S_.append(rbox((.8, .8, 2.2), .05, (w * .28, .6, top + hr * .75), 2)); W_.append(rbox((.55, .05, .55), .1, (0, -d / 2 - o - .12, top + hr * .22), 2))
        L.append(proto(f'house{i}', [(pl[i], P_), (wood, B), (stone, S_), (win, W_), (door, D_), (roofs[i], R_)]))
    for k, (x, y, a, s) in enumerate(((-6.6, 14.2, 20, 1.), (0.6, 17.6, -3, 1.08), (7.2, 14.6, -22, 1.), (-12.8, 8.2, 52, 1.), (13.2, 8.6, -52, 1.05), (-13.5, 19., 28, 1.15), (13.6, 20, -26, 1.2), (6.4, 25, -8, 1.3), (-5.2, 25.5, 8, 1.25), (-16.8, .8, 82, 1.), (17.2, 1.2, -82, 1.), (0, 34, 0, 1.5), (-20, 28, 30, 1.4), (21, 29, -30, 1.4))): _obj('house', L[(k * 2 + (k > 4)) % 3], col, (x, y, 0), math.radians(a), s).visible_shadow = False
def trees(col, spots, leaf=('ff7ac8', 'e0409a', 'ffc2e6')):
    m, n = new('Blossom'); r = n('ShaderNodeAttribute', attribute_name='r').outputs['Fac']; c = n.ramp(r, ((0, leaf[1]), (.45, leaf[0]), (1, leaf[2]))); finish(n, n('ShaderNodeMixShader', {0: .45, 1: n('ShaderNodeBsdfDiffuse', {0: c}), 2: n('ShaderNodeBsdfTranslucent', {0: c})})); bark = paint('Bark', '4a3340', .85, bump=.8, bscale=6, grime=.5); T = []
    for k in range(3):
        rg = np.random.default_rng(40 + k); trunk = [tube([(0, 0, -.2), (.08, .02, .9), (-.05, .06, 1.8), (.1, 0, 2.7)], [.30, .21, .17, .12], 10)]; bl = []
        for i in range(7): a = i * .9 + k; q = np.array([math.cos(a) * rg.uniform(.7, 1.5), math.sin(a) * rg.uniform(.7, 1.5), rg.uniform(2.7, 4.2)]); trunk.append(tube([(0, .03, 1.7 + .1 * i), q * [.5, .5, 1] - [0, 0, .55], q], [.10, .06, .02], 7)); bl.append((q, rg.uniform(.75, 1.15)))
        bl.append((np.array([0, 0, 4.4]), 1.1)); P, F, RR = [], [], []
        for q, s in bl:
            N = 230; d = rg.normal(size=(N, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; p = q + d * s * rg.uniform(.72, 1.05, N)[:, None] * [1, 1, .72]
            for j in range(N):
                u = np.cross(d[j], rg.normal(size=3)); u /= np.linalg.norm(u); v = np.cross(d[j], u); w = rg.uniform(.10, .19); c0 = len(P); o_ = d[j] * w * .35; P += [p[j] - u * w - o_, p[j] - v * w * .7, p[j] + u * w - o_, p[j] + v * w * .7]; F.append((c0, c0 + 1, c0 + 2, c0 + 3)); RR += [np.clip(.5 + .35 * d[j][2] + rg.uniform(-.25, .25), 0, 1)] * 4
        o = mesh('leaves', np.array(P), F, m, smooth=False, r=np.array(RR)); me = o.data; bpy.data.objects.remove(o); T.append((proto(f'trunk{k}', [(bark, trunk)]), me))
    for i, (x, y, s) in enumerate(spots): z = float(hill(np.array(float(x)), np.array(float(y)))); t, l = T[i % 3]; _obj('trunk', t, col, (x, y, z), i * 1.3, s); _obj('leaves', l, col, (x, y, z), i * 1.3, s)
def props(col):
    wood = paint('PropWood', '7a4c30', .7, bump=.5, bscale=7, grime=.4); dark = paint('PropIron', '2a2430', .4, .7); glow = light_mat('Lantern', 'ffb45a', 14.); cloth = [paint(f'Flag{i}', c, .8, cloth=.4, weave=.4) for i, c in enumerate(('ff2bd6', '7b2bff', 'ffc24a'))]
    P, F = blob((.36, .36, .46), (.45, 1.), 12, 24, c=(0, 0, .44)); bar = proto('barrel', [(wood, [(P, F)]), (dark, [tube(np.stack([.375 * np.cos(a := np.linspace(0, 6.2832, 25)), .375 * np.sin(a), np.full(25, z)], -1), .018, 6, cap=False) for z in (.18, .70)])]); crate = proto('crate', [(wood, [rbox((.8, .8, .8), .03, (0, 0, .4), 2)] + [rbox((.86, .12, .12), .02, (0, y, z), 1) for y in (-.37, .37) for z in (.08, .72)] + [rbox((.12, .86, .12), .02, (x, 0, z), 1) for x in (-.37, .37) for z in (.08, .72)] + [rbox((.12, .12, .86), .02, (x, y, .42), 1) for x in (-.37, .37) for y in (-.37, .37)])])
    for x, y, a, s, me in ((-4.6, 4.8, .2, 1., bar), (-5.3, 5.3, 0, 1.05, bar), (-4.9, 5.9, .4, 1., crate), (5.2, 5.0, .3, 1., crate), (5.3, 5.1, .9, .75, crate), (4.3, 5.8, 0, 1., bar), (6.6, 3.2, 0, 1., bar), (-6.9, 2.6, .5, 1.1, crate)): _obj('prop', me, col, (x, y, .8 if (me is crate and s == .75) else 0), a, s)
    lam = proto('lamp', [(dark, [tube([(0, 0, 0), (0, 0, 2.6)], .05, 8), rbox((.34, .34, .06), .02, (0, 0, 2.62), 1), rbox((.36, .36, .10), .03, (0, 0, 3.12), 1, top=.4), rbox((.3, .3, .3), .04, (0, 0, .15), 1)] + [rbox((.03, .03, .45), .005, (x, y, 2.86), 1) for x in (-.13, .13) for y in (-.13, .13)]), (glow, [rbox((.17, .17, .30), .05, (0, 0, 2.84), 2)])]); LP = [(-3.6, 3.4), (3.7, 3.5), (-6.2, -2.2), (6.2, -2.4)]
    for x, y in LP: _obj('lamp', lam, col, (x, y, 0))
    for (x0, y0, z0), (x1, y1, z1), nn in (((-5.6, 11.4, 4.6), (5.8, 11.8, 4.6), 17), ((-10.8, 7.2, 4.4), (-3.6, 3.4, 3.1), 11), ((3.7, 3.5, 3.1), (11., 7.6, 4.4), 11)):
        t = np.linspace(0, 1, nn); Pp = np.stack([lerp(x0, x1, t), lerp(y0, y1, t), lerp(z0, z1, t) - .9 * np.sin(np.pi * t)], -1); mesh('rope', *tube(Pp, .012, 5), dark, col=col); g = [[], [], []]; dx = (Pp[-1] - Pp[0]); dx = dx / np.linalg.norm(dx)
        for i in range(1, nn - 1): c = Pp[i]; w = .19; g[i % 3].append((np.array([c - dx * w, c + dx * w, c + [0, .03, -.48], c - dx * w + [0, .02, 0], c + dx * w + [0, .02, 0], c + [0, .05, -.48]]), [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]))
        multi('flags', [(cloth[i], g[i]) for i in range(3) if g[i]], col)

# ------------------------------------------------------------------ the desk
KEYTOP = .795
class Desk:
    """Desk, stool, monitor, PC, rubber duck and the keyboard. desk.key['ENTER'] is a joint, desk.press(rec, frame, name, 0..1) moves it."""
    def __init__(s, screen='screen1.png'):
        s.col = c = collection('Desk'); wood = paint('DeskWood', '6b4030', .5, bump=.25, bscale=5, grime=.35, coat=.25); blk = paint('DeskBlack', '15121c', .38, .2, grime=.05, coat=.2); leg = paint('DeskLeg', '2c2636', .4, .6)
        multi('desk', [(wood, [rbox((2.05, .92, .065), .02, (0, 0, .728), 3)]), (leg, [rbox((.08, .08, .70), .015, (x, y, .35), 1) for x in (-.92, .92) for y in (-.36, .36)] + [rbox((1.8, .05, .05), .01, (0, .36, .25), 1)])], c)
        multi('stool', [(wood, [rbox((.52, .46, .07), .03, (0, .80, .475), 3)]), (leg, [rbox((.05, .05, .46), .01, (x, y, .23), 1) for x in (-.2, .2) for y in (.62, .98)])], c)
        s.mat = paint('DeskMat', '241540', .85, weave=.8, grime=.05); multi('mat', [(s.mat, [rbox((1.55, .62, .008), .003, (-.10, .03, .764), 1)])], c)
        # monitor on the hero's left, turned to the hero
        im = new('Screen'); m, n = im; t = n('ShaderNodeTexImage', {0: n('ShaderNodeTexCoord').outputs['UV']}); t.image = bpy.data.images.load(os.path.join(HERE, screen), check_existing=True); finish(n, n('ShaderNodeEmission', {0: t.outputs[0], 1: 1.9})); s.screen = m
        M = Matrix.Translation((.80, -.10, 0)) @ Matrix.Rotation(math.radians(128), 4, 'Z'); T = lambda g: (np.asarray(g[0]) @ np.array(M.to_3x3()).T + np.array(M.translation), g[1])
        multi('monitor', [(blk, [T(rbox((.76, .05, .50), .02, (0, .03, 1.16), 2)), T(rbox((.10, .04, .24), .01, (0, .06, .86), 1)), T(rbox((.34, .22, .02), .01, (0, .05, .772), 1))])], c)
        v, f = T((np.array([(-.36, .002, .93), (.36, .002, .93), (.36, .002, 1.385), (-.36, .002, 1.385)]), [(0, 1, 2, 3)])); mesh('screen', v, f, m, uv=[(0, 0), (1, 0), (1, 1), (0, 1)], col=c, smooth=False)
        g1 = light_mat('RGB1', '9a3bff', 9.); g2 = light_mat('RGB2', 'ff2bd6', 9.); a = np.linspace(0, 6.2832, 33)
        s.pc = multi('pc', [(blk, [rbox((.28, .62, .62), .03, (-1.32, .05, .31), 2)]), (g1, [tube(np.stack([-1.32 + .10 * np.cos(a), np.full(33, -.265), .44 + .10 * np.sin(a)], -1), .010, 6, cap=False)]), (g2, [tube(np.stack([-1.32 + .10 * np.cos(a), np.full(33, -.265), .18 + .10 * np.sin(a)], -1), .010, 6, cap=False)])], c)
        can = paint('Can', 'ff2bd6', .28, .6, grime=0, coat=.5); tin = paint('Tin', 'd8d4e4', .25, .95, grime=0); r = np.array([.027, .034, .034, .034, .027]); z = np.array([0, .008, .06, .112, .122]); s.can = multi('can', [(can, [tube(np.stack([0 * z, 0 * z, z], -1), r, 24)]), (tin, [tube([(0, 0, .120), (0, 0, .126)], .028, 24)])], c); s.can.location = (-.86, -.16, .762)
        s.duck(); s.keyboard(blk)
    def duck(s):
        y = paint('Duck', 'ffd21a', .28, grime=0, coat=.6); o = paint('Beak', 'ff7a1a', .35, grime=0, coat=.4); k = paint('DuckEye', '0c0810', .15, grime=0, coat=1.); w = paint('DuckGlint', 'ffffff', .3, grime=0)
        s.duck_ = multi('duck', [(y, [blob((.075, .095, .058), (.9, .9), 16, 26, c=(0, 0, .055)), blob((.054, .054, .052), (1, 1), 14, 22, c=(0, -.045, .137)), tube([(0, .07, .075), (0, .105, .10), (0, .118, .128)], [.035, .022, .004], 10)] + [blob((.022, .055, .034), (.9, .9), 10, 16, c=(x * .068, .012, .068)) for x in (1, -1)]), (o, [blob((.026, .030, .010), (.8, .8), 10, 16, c=(0, -.10, .128))]), (k, [blob((.0085,) * 3, (1, 1), 8, 12, c=(x * .026, -.089, .150)) for x in (1, -1)]), (w, [blob((.003,) * 3, (1, 1), 6, 8, c=(x * .029, -.0965, .154)) for x in (1, -1)])], s.col); s.duck_.location = (.62, .22, .762); s.duck_.rotation_mode = 'QUATERNION'; s.duckhome = V((.62, .22, .762))
    def keyboard(s, blk):
        u = .062; x0 = -.12; y0 = .10; top = KEYTOP; s.key = {}; s.keyrest = {}; cap1 = paint('Cap1', '262036', .42, grime=.04, coat=.1, bump=.05); cap2 = paint('Cap2', '3d2f66', .42, grime=.04, coat=.1); ink = light_mat('Ink', 'c9a8ff', 1.8)
        def cap(w, h=u): return [rbox((w - .004, h - .004, .030), .006, (0, 0, -.006), 3, top=.86), rbox(((w - .004) * .86, (h - .004) * .86, .006), .0025, (0, 0, .0095), 2)]
        W = 15 * u; multi('kb', [(blk, [rbox((W + .05, 5 * u + .05, .022), .009, (x0, y0, .772), 3)])], s.col); g = light_mat('Under', '8a2bff', 2.2); s.under = multi('kbglow', [(g, [rbox((W + .066, 5 * u + .066, .006), .003, (x0, y0, .7655), 1), rbox((W + .0, 5 * u, .004), .001, (x0, y0, .783), 1)])], s.col); s.underm = g
        A, B, T_ = [], [], []; mv = lambda G, p: [(np.asarray(v) + p, f) for v, f in G]
        rows = [('`1234567890-=', [(1, None)] * 13 + [(2, 'DELETE')]), ('QWERTYUIOP[]', [(1.5, 'TAB')] + [(1, None)] * 12 + [(1.5, '\\')]), ("ASDFGHJKL;'", [(1.75, 'CAPS')] + [(1, None)] * 11 + [(2.25, 'ENTER')]), ('ZXCVBNM,./', [(2.25, 'SHIFT')] + [(1, None)] * 10 + [(2.75, 'SHIFT ')]), ('', [(1.25, 'CTRL'), (1.25, 'OS'), (1.25, 'ALT'), (6.25, 'SPACE'), (1.25, 'ALT '), (1.25, 'FN'), (2.5, 'CTRL ')])]
        for r, (letters, ks) in enumerate(rows):
            # rows run away from the hero: row 0 is the far one (-Y). The hero sits at +Y, so letters read from +Y and x is mirrored
            cx = 0.; li = 0; yy = y0 + (r - 2) * u
            for w, nm in ks:
                p = np.array([x0 + W / 2 - (cx + w / 2) * u, yy, top - .006]); cx += w
                if nm in ('ENTER', 'SPACE', 'DELETE'):
                    c = {'ENTER': 'ff2bd6', 'SPACE': '7b2bff', 'DELETE': 'e8203a'}[nm]; e = bpy.data.objects.new('KEY.' + nm, None); s.col.objects.link(e); e.location = p; s.key[nm] = e; s.keyrest[nm] = V(p); K = multi('key' + nm, [(paint('Key' + nm, c, .36, grime=0, coat=.35, glow=(c, .35)), cap(w * u))], s.col); K.parent = e
                    tx, tf = text(nm, .021 if nm != 'SPACE' else .026, .0004); tx = np.stack([-tx[:, 0], tx[:, 2] * -1, .0131 + tx[:, 1] * -.5], -1) if len(tx) else tx; L = mesh('lab' + nm, tx, tf, light_mat('Lab' + nm, 'ffffff', 2.2), col=s.col, parent=e, smooth=False)
                else:
                    (B if nm else A).extend(mv(cap(w * u), p)); ch = nm.strip() if nm else letters[li]; li += 0 if nm else 1
                    if nm == 'OS': continue
                    tx, tf = text(ch, .013 if nm and len(nm) > 1 else .019, .0004); T_.append((np.stack([-tx[:, 0] + p[0], -tx[:, 2] + p[1], .0131 + p[2] - tx[:, 1] * .5], -1), tf))
        multi('caps', [(cap1, A), (cap2, B)], s.col); o = multi('capsink', [(ink, T_)], s.col); o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
    def press(s, R, f, nm, k): R.put(s.key[nm], f, s.keyrest[nm] + V((0, 0, -.013 * k)))
    def duckat(s, R, f, p=(0, 0, 0), q=(0, 0, 0)): R.put(s.duck_, f, s.duckhome + V(p), rot(*q))

TREES = [(-8.6, 6.2, 1.1), (8.8, 6.0, 1.15), (-3.4, 12.6, 1.), (3.8, 13.2, .95), (-10.6, -3.6, 1.25), (10.8, -4.2, 1.2), (-12, -9, 1.4), (13, -10, 1.35), (-18, -4, 1.5), (18.5, -5, 1.5), (-9.5, 11.8, 1.2), (10.2, 12., 1.2), (-30, -30, 1.8), (32, -26, 1.8), (-38, -48, 2.), (40, -52, 2.), (-24, 12, 1.6), (25, 13, 1.7), (-34, -75, 2.2), (36, -82, 2.2), (0, 22, 1.5), (-46, -20, 2.), (47, -16, 2.)]
class Town:
    def __init__(s, grass=True, screen='screen1.png', desk=True, far=True):
        s.col = collection('Town'); s.ground = ground(s.col); s.mount = mountains(s.col) if far else None; houses(s.col); trees(s.col, TREES); props(s.col)
        if grass: tufts(s.col)
        s.desk = Desk(screen) if desk else None
