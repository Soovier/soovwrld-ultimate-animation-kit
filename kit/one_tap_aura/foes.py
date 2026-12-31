"""The big ones: a sword from the sky and a final boss. Both can come apart into pieces (material value DISSOLVE)."""
from look import *; from cast import Body, J, ORDER
def rune_mat(name, base, crack, power=9., scale=1., metal=.3, rough=.45, width=.05, dis=None, up=False):
    """Dark plates with light in the gaps. DISSOLVE is a world height: everything above it is gone (up=True: everything below it)."""
    m, n = new(name); g = n('ShaderNodeNewGeometry'); tc = n('ShaderNodeTexCoord').outputs['Object']; wp = n.vm('ADD', tc, n.vm('MULTIPLY', n('ShaderNodeTexNoise', {'Vector': tc, 'Scale': 2.4 * scale, 'Detail': 3.}).outputs[1], (.22 / scale,) * 3)); ve = n('ShaderNodeTexVoronoi', {'Vector': wp, 'Scale': 2.1 * scale}, feature='DISTANCE_TO_EDGE').outputs['Distance']; big = n.noise(tc, 1.1 * scale, 3.); w = n.m('MULTIPLY', n.step(big, .40, .66), width); k = n.m('SUBTRACT', 1., n.step(ve, n.m('MULTIPLY', w, .35), w)); k = n.m('MULTIPLY', k, n.step(big, .42, .52)); fine = n.noise(tc, 6. * scale, 6., .62)
    e = n.m('MULTIPLY', k, n.val('POWER', power)); h = n.m('ADD', n.m('MULTIPLY', n.step(ve, 0., .10), .8), n.m('MULTIPLY', fine, .45)); c = n.mix(n.step(fine, .35, .7), base, tuple(q * 2.2 for q in lin(base)) + (1,)); z = n('ShaderNodeSeparateXYZ', {0: g.outputs['Position']}).outputs[2]; H = n.val('DISSOLVE', -1e6 if up else 1e6); zz = n.m('ADD', z, n.m('MULTIPLY', n.m('SUBTRACT', n.noise(g.outputs['Position'], .09 if dis is None else dis, 5.), .5), 22. if dis is None else .7 / dis)); ed = n.m('SUBTRACT', zz, H) if up else n.m('SUBTRACT', H, zz)
    burn = n.m('MULTIPLY', n.m('EXPONENT', n.m('MULTIPLY', n.m('MAXIMUM', ed, 0.), -.7)), 14.); em = n.m('ADD', e, burn); sh = n('ShaderNodeBsdfPrincipled', {'Base Color': c, 'Roughness': rough, 'Metallic': metal, 'Normal': n('ShaderNodeBump', {'Strength': 1., 'Distance': .09 / scale, 'Height': h}).outputs[0], 'Emission Color': crack, 'Emission Strength': em}); finish(n, sh, alpha=n.m('GREATER_THAN', ed, 0.)); return m
class Titan(Body):
    """About 1.9 units tall like everyone else; put it down with scale=60 and it is a mountain."""
    def __init__(s, name='Titan', rock='17111d', lava='ff5a14', eyes='ffd88a'):
        super().__init__(name); A = s.A = rune_mat('TRock', rock, lava, 1.7, 2.2); B = s.B = rune_mat('TPlate', '2a1626', lava, 1.4, 1.3, .6, .38, .035); E = s.E = light_mat('TEye', eyes, 9.); G = s.G = light_mat('TGlow', lava, 1.7); s.mats = [A, B]
        r = lambda z, c, top=1., rd=.05, **k: rbox(z, rd, c, 2, top=top, **k); s.add('chest', r((.98, .60, .60), (0, 0, 1.06), 1.18, .09), A, 'Chest'); s.add('core', blob((.095, .06, .095), (.8, .8), 14, 20, c=(0, -.30, 1.06)), G, 'Chest'); s.add('waist', r((.60, .42, .30), (0, 0, .76), 1.1), A, 'Hips'); s.add('belt', r((.70, .48, .14), (0, 0, .64)), B, 'Hips')
        for x in (1, -1): s.add('pec', r((.40, .16, .26), (x * .24, -.29, 1.20), 1., .05, ry=x * 8), B, 'Chest'); s.add('rib', r((.30, .12, .12), (x * .22, -.28, .96), 1., .04, ry=x * -10), B, 'Chest'); s.add('tass', r((.26, .10, .36), (x * .17, -.22, .48), .7, .03, rx=-6), B, 'Hips')
        spk = lambda p, d, l, w: tube(np.array([p, np.array(p) + np.array(d) * l * .5 + [0, 0, .02], np.array(p) + np.array(d) * l]), [w, w * .7, .004], 6)
        for d, x in (('L', 1), ('R', -1)):
            S_, E_, W_, H_, K_, N_ = (np.array(J[f'{d}_{b}']) for b in ('Shoulder', 'Elbow', 'Wrist', 'Hip', 'Knee', 'Ankle')); o = np.array([x * .16, 0, 0])
            s.add('paul', r((.46, .54, .34), S_ + o + [x * .03, 0, .12], .74, .09, ry=x * 16), B, f'{d}_Shoulder'); s.add('arm1', r((.30, .32, .42), S_ + o + [0, 0, -.10], .95), A, f'{d}_Shoulder'); s.add('arm2', r((.36, .38, .34), E_ + o + [0, 0, -.12], .8, .06), A, f'{d}_Elbow'); s.add('brace', r((.42, .44, .16), E_ + o + [0, 0, -.16], .9, .05), B, f'{d}_Elbow')
            for i in range(4): s.add('sp', spk(S_ + o + [x * (.02 + .055 * i), .16 - .11 * i, .24], (x * .55, .25 - .1 * i, .85), .34 - .04 * i, .055), A, f'{d}_Shoulder')
            s.add('palm', r((.34, .32, .20), W_ + o + [0, 0, -.08], 1., .06), A, f'{d}_Wrist'); s.joint(f'{d}_Claw', f'{d}_Wrist', tuple(W_ + o + [0, 0, -.17]))
            for i, y in enumerate((-.12, -.03, .06, .14)): s.add('claw', spk(W_ + o + [0, y, -.16], (-x * .25, -.05, -1), .27, .055), A, f'{d}_Claw')
            s.add('leg1', r((.36, .40, .40), H_ + [x * .05, 0, -.12], 1.08), A, f'{d}_Hip'); s.add('leg2', r((.38, .42, .34), K_ + [x * .06, 0, -.13], .84), A, f'{d}_Knee'); s.add('knee', r((.30, .16, .22), K_ + [x * .06, -.20, .02], .8, .04), B, f'{d}_Knee'); s.add('foot', r((.42, .62, .17), N_ + [x * .07, -.08, .0], .86, .05), A, f'{d}_Ankle')
        h = np.array(J['Head']) + [0, -.05, .20]; s.joint('Jaw', 'Head', tuple(h + [0, .05, -.10])); H = lambda nm, z, c, m, b='Head', **k: s.add(nm, r(z, h + np.array(c), **k), m, b)
        H('skull', (.44, .42, .34), (0, 0, .05), A, top=.86, rd=.07); H('brow', (.46, .14, .09), (0, -.20, .10), B, rd=.03); H('jaw', (.40, .34, .13), (0, -.04, -.17), A, 'Jaw', rd=.05, top=1.15); s.add('mouth', r((.32, .20, .12), h + [0, -.10, -.09], 1., .03), G, 'Head')
        for x in (1, -1):
            s.add('eye', r((.125, .05, .055), h + [x * .105, -.215, .035], 1., .015, ry=x * 20), E, 'Head'); P = np.array([[x * .20, -.02, .14], [x * .34, .0, .20], [x * .44, -.06, .36], [x * .40, -.16, .56], [x * .30, -.24, .70]]) + h; s.add('horn', tube(P, [.09, .085, .07, .045, .004], 8, flat=.8), B, 'Head')
            for i in range(3): s.add('crown', spk(h + [x * (.05 + .07 * i), .04, .20], (x * .22 * i, .2, 1), .30 - .06 * i, .045), A, 'Head')
            for i in range(4): s.add('tooth', spk(h + [x * (.03 + .045 * i), -.205, -.115], (0, 0, 1), .06, .017), B, 'Jaw'); s.add('tooth2', spk(h + [x * (.03 + .045 * i), -.205, -.03], (0, 0, -1), .055, .017), B, 'Head')
        for i in range(5): s.add('back', spk((0, .26, 1.34 - .14 * i), (0, .8, .55), .40 - .05 * i, .07), A, 'Chest')
    def dissolve(s, f, z):
        for m in s.mats: x = m.node_tree.nodes['DISSOLVE'].outputs[0]; x.default_value = z; x.keyframe_insert('default_value', frame=f)
class Sword:
    """Points down. Tip at the origin of .o, one unit is one metre, L long."""
    def __init__(s, L=190., col=None):
        s.L = L; w = L * .062; t = L * .014; m = s.m = rune_mat('Blade', '3a3358', 'a050ff', 2.4, .035, .85, .24, .02, dis=.03, up=True); G = s.G = rune_mat('Guard', 'c98a24', 'ffb84a', 3., .06, .95, .28, .01, dis=.03, up=True); D = rune_mat('Grip', '1c1230', 'ff2bd6', 2., .09, .3, .6, .02, dis=.03, up=True); R = s.R = light_mat('Rune', 'c47aff', 6.); s.mats = [m, G, D]; bl = L * .76
        z = np.array([0, .002, .006, .016, .035, .07, .13, .22, .5, .9, 1.]) * bl; hw = np.array([.001, .010, .028, .075, .17, .36, .68, .92, 1., 1.06, 1.1]) * w; P = []; F = []
        for zi, a in zip(z, hw): k = min(1, a / w); P += [(-a, 0, zi), (-a * .72, -t * .55 * k, zi), (-a * .20, -t * k, zi), (a * .20, -t * k, zi), (a * .72, -t * .55 * k, zi), (a, 0, zi), (a * .72, t * .55 * k, zi), (a * .20, t * k, zi), (-a * .20, t * k, zi), (-a * .72, t * .55 * k, zi)]
        s.o = bpy.data.objects.new('Sword', None); (col or bpy.context.scene.collection).objects.link(s.o); s.o.rotation_mode = 'QUATERNION'; add = lambda n, g, q, **k: s.parts.append(mesh('sword_' + n, *g, q, col=col, parent=s.o, **k)); s.parts = []; add('blade', (np.array(P), grid(len(z), 10, True) ), m, smooth=False)
        b = [rbox((w * 3.9, t * 3.4, w * .55), w * .12, (0, 0, bl + w * .2), 2)] + [rbox((w * .9, t * 3.0, w * 1.0), w * .12, (x * w * 1.9, 0, bl - w * .15), 2, ry=x * 24) for x in (1, -1)] + [rbox((w * 1.1, t * 4.2, w * 1.1), w * .16, (0, 0, bl + w * .2), 2, ry=45)]; add('guard', join(b), G); add('grip', tube([(0, 0, bl + w * .4), (0, 0, L * .96)], w * .27, 14), D); add('pommel', blob((w * .55, w * .45, w * .55), (.7, .7), 14, 20, c=(0, 0, L * .97)), G); add('gem', blob((w * .34, t * 2.6, w * .34), (.8, .8), 14, 20, c=(0, 0, bl + w * .2)), R)
        rng = np.random.default_rng(3); U = []
        for y in (-1, 1):
            for i in range(11):
                zc = bl * (.16 + .068 * i); q = w * .19
                for (x0, z0), (x1, z1) in (((0, -1), (0, 1)), ((0, rng.uniform(-.6, .8)), (rng.choice((-1, 1)), rng.uniform(-.9, .9))), ((0, rng.uniform(-.8, .4)), (rng.choice((-1, 1)) * .8, rng.uniform(-.9, .9)))): U.append(tube([(x0 * q, y * (t + .02), zc + z0 * q * 1.7), (x1 * q, y * (t + .02), zc + z1 * q * 1.7)], w * .022, 5))
        add('runes', join(U), R)
    def points(s, n, seed=0):
        """Random points on the blade and guard, for the moment it falls apart."""
        r = np.random.default_rng(seed); L = s.L; w = L * .062; bl = L * .76; z = r.random(n) ** .9 * L; hw = np.interp(z, [0, .08 * bl, .2 * bl, bl, bl + .1 * w, bl + .6 * w, bl + .7 * w, L], [.1 * w, .8 * w, .95 * w, 1.1 * w, 2 * w, 2 * w, .3 * w, .3 * w]); return np.stack([r.uniform(-1, 1, n) * hw, r.uniform(-1, 1, n) * L * .012, z], -1)
    def dissolve(s, f, z):
        for m in s.mats: x = m.node_tree.nodes['DISSOLVE'].outputs[0]; x.default_value = z; x.keyframe_insert('default_value', frame=f)
