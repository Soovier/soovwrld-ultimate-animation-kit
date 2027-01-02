# Everything a shot can use

Written by a script from the code in `studio/`. `from director import *` brings all of it into a film.

## director.py: cameras, moves and helpers for shots

- `open_film(file)` Call this once at the top of a film. Reads timeline.json next to the film and uses the film's own pictures first.
- `shot(fn)` Put @shot above a function and it becomes a shot of the film. The function has the shot's name.
- `lips(sh, b, line, rest='line', eyes=None, shout=False)` Mouth follows the loudness of the recorded line, picture by picture.
- `blink(b, sh, *ts, eyes='calm')`
- `keyl(sh, at, to, size=1.0, color='ffd9b0', power=40.0)`
- `spot(sh, at, to, color, power, deg=30, blend=0.6, r=0.2)`
- `follow(sh, o, fn)` Move any object: fn(t) -> place, quaternion[, scale].
- `ball(p, v, g=9.8)`
- `sitg(t, **k)`
- `nightline(sh, mood='night', moon_to=(0.02, 1, 0.3), deg=24, lamps=(-18, 0), span=(-16, 0), gate=True, y0=-44, wind=1.0, sun_at=(12, 24), glowc='8fe0f0', gpow=0.5, line=True, clouds=True, power=26.0, **g)` The Line at night with the gate at its end.
- `toward(a, b)`
- `town(sh, sun_at=(140, 44), **k)`
- `rain_letters(sh, n, t0, c, seed=3, up=5.4, spread=2.1, name='burst', size=(0.2, 0.3), grav=5.2, floor=0.02, mat=None)` Letters thrown into the air that come down slowly and lie still.
- `extras(sh, *L)` People of the town: same body, other colors.
- `heroes(sh, y, mood='sunset', **k)`
- `stream(sh, y0, n=70, t0=0.2, src=(1.15, 0, 1.75), seed=2, glow=2.4, name='birds', size=(0.24, 0.4), spread=1.0)` Birds that leave her hands one after another and climb into the evening.
- `dead(L, g)` All lanterns are out.
- `redgate(sh, y_sun=(190, 40), **k)`
- `ringdust_(sh, c, t0, n=90, color='c8d8e0', speed=5.0, life=1.6, size=(0.5, 1.3), seed=3, dens=0.35, lift=0.15, up=1.2, half=False, r0=0.4)`
- `embers(sh, y, n=90, seed=6)`
- `pile(name, n, seed=1, w=0.3, d=0.21, j=0.014, col='f2e6cc')`
- `desk(sh, at)`
- `writing(t, hz=3.2)`
- `hide_head(b)`
- `pov(sh, b, B_, turn, note, flat=46, z0=1.02, shakeit=1.0)` Both hands hold a paper in front of the camera.
- `grey(sh, sun_at=(150, 50), mix=False, hz=(10, 75, 0.72, 200), cover=0.44, **k)`
- `giant(sh, fn, at=(0, 13.5, -1.0), **k)`
- `lerp_(a, b, t)`
- `golden(sh, sun_at=(200, 30), **k)`
- `fall(sh, c=(0, 0), n=150, r=3.2, seed=8, name='soft', h=5.0)`
- `homegate(sh, at, mood='dawn', power=3200.0, close=None, **k)` The gate seen from the grey side: morning light falls through it.
- `satchel(name='satchel')` His bag as a loose thing.
- `main(a=None)` python film.py SHOT [percent] [samples] [first] [last] [step] [outdir]. Normally render.py calls this for you.

## hero.py: the block hero, hair, clothes, face, poses

- `bend(b, v)`
- `reach(pose, side, target, pole=(0, 0.4, -1), legs=False)` Puts a wrist (or ankle) on a point given in the body's own space and returns the two joint turns for it.
- **Soft**`(s, name, nu, nv, mats, col, wrap=False, thick=0.014, edge=None, uv=False)` A sheet whose points are written every frame (coat, skirt, scarf, cape). Keeps the speed of every point, so fast cloth blurs.
  - `.at(s, P, vel=None)`
- **Chain**`(s, n, L, drag=3.0, grav=5.0, stiff=0.0)` Points that hang from one point and fall behind when it moves.
  - `.step(s, a, d, wind, dt, sub=6, floor=None)` a = where it is held, d = direction it leaves the body, wind = m/s in the world.
- **Swing**`(s, k=70.0, c=8.0, gain=1.6, lim=38.0)` One springy joint: give it the speed-up of its parent, get two angles back.
  - `.step(s, acc, dt, push=(0.0, 0.0))` acc in the parent's own axes. Returns (forward-back, sideways) in degrees.
- `on(az, el, r=1.02)` A point on the head: az 0 = front, 90 = the hero's left.
- **Locks**`(s, seed=3)` Hair: thick shiny strands with a ridge, every strand grows out of the head and falls.
  - `.add(s, grp, p, d, L, w, droop, bend=0.0, k=11, seg=8, flat=0.55, lean=None, tip=0.02)`
  - `.build(s, body, m, joints)`
- `hair_mat(name, cols, rough=0.34)` Dark roots, bright middle, thin darker lines along each strand and a clear coat for the shiny ring.
- **Body**`(s, name)` Joints, posing, faces.
  - `.joint(s, b, par, at)`
  - `.add(s, n, geo, m, b, **k)` Geometry in standing space, glued to joint b.
  - `.facemat(s, n_, png, rough=0.5)`
  - `.decal(s, n_, m, cz, w, h, push)`
  - `.head(s, skin, eyes)`
  - `.face(s, f, eyes=None, mouth=None)`
  - `.bakeface(s)`
  - `.fk(s, at, q, B)` World matrices of all joints for a pose, without asking Blender.
  - `.pose(s, R, f, at=(0, 0, 0), turn=0.0, tilt=None, scale=1.0, **B)`
- `ring(n, rx, ry, z0, z1=None, a0=0.0, a1=360.0, c=(0, 0))`
- `band(P, N, w, t=0.012)` A flat strap along points P; N points away from the body.
- **Courier**`(s, kind='rook', name=None, cap=True, bag=True, wear=0.0, scarf=None, **over)` kind = 'rook' or 'lark'. Change the colors here to make your own courier.
  - `.hairdo(s, lady, m, HJ, cap=True)`
  - `.hat(s, C, lady, m, trim, brass, leather, gold, paper)`
  - `.dress(s, f, M, t, dt, wind)` Coat, skirt, capelet and scarf for one frame. Called by Shot.play with the joint matrices of that frame.
  - `.wear(s, f)` Put the cloth of frame f on (called before every picture).

## stage.py: recorder, shot, particles

- `chain(P, *b)`
- `headto(P, q)` Turn the head to a direction in the body's own space, whatever the back is doing.
- `handto(P, side, at, q=None, pole=(0, 0.6, -1))` Put the middle of a hand on a point given in the body's own space. q turns the hand, without q the hand follows the arm.
- `footto(P, side, at, pole=(0, -1, 0.1), flat=True)`
- `stand(t, **k)`
- `past(a, b, k)` slerp that may shoot over the goal.
- `mixp(a, b, k)` Blend two poses, 0..1.
- `walk(t, hz=0.95, big=1.0, heavy=0.0, **k)` One full step cycle per 1/hz seconds. Feet are placed on the ground, so they never slide: speed = stride(...) m/s.
- `stride(hz=0.95, big=1.0)`
- `run(t, hz=2.1, **k)` Big anime run: long flight, arms pumping, body forward.
- `springs(b, M, st, dt)` Hair and bag lag behind.
- **Shot**`(s, name, n, pct=75, spp=24, blur=0.5, size=(1080, 1920))`
  - `.t(s, f)`
  - `.frames(s)`
  - `.shot(s, path, lens=40, shake=0.004, dof=None, fstop=2.0, speed=1.0)` path(t, k) -> at, to[, roll[, lens]]; k runs 0..1 over the shot. Adds a small hand-held drift.
  - `.play(s, b, fn, at=(0, 0, 0), turn=0.0, wind=None, pre=26)` fn(t, k) -> pose dict; may hold _at, _turn, _tilt, _scale. Starts a second early so cloth and hair are already moving.
  - `.hold(s, b, hand, o, loc=(0, 0, 0), q=None)` Glue a thing into a hand.
  - `.value(s, sock, fn)`
  - `.tick(s, fn)`
  - `.render(s, frames=None, out='frames')`

## faces.py: how the stickers are drawn

- `P(**k)`
- `stroke(cv, pts, w, c, a=1.0, taper=(0.0, 0.35))` A brush line through the points that gets thinner at both ends.
- `eye(cv, cx, s, H, op=1.0, look=(0, 0), brow=(0, 0), low=0.0, tear=False, glow=False)` One eye. s = +1 outer corner to the right. op = how far it is open, brow = (height, tilt), low = lower lid pushed up.
- `brows(cv, cx, s, H, b)`
- `arc(cv, cx, s, H, up, brow=(0, 0), w=78, tear=False)`
- `face(cv, name, H)`
- `mouth(cv, n)`
- `sheet(f, names, draw)`

## sets.py: skies, suns, moons, clouds

- `heaven(mood='night', clouds=2.2, hz=(26, 240, 0.88, 90.0), toward=(0, 1, 0.25), glow=None, gpow=0.0, sun_at=None, soft=1.5, mood2=None, **over)` Sky, haze and one big light. mood2 + the value MIX let the whole world change color in one shot.
- `wnode(k)`
- `moon(to=(0, 1, 0.3), deg=20.0, dist=1500.0, color='e8f8ff', power=1.7, halo=0.55, col=None)` A very big moon with seas and craters, and a soft ring of light around it.
- `sundisc(to, deg=6.0, power=9.0, color='fff0c4')` The evening sun as a soft burning disc with a wide glow.
- `cloudsea(z=-6.5, mood='night', seed=3, n=1100, dark=None, light=None, lift=0.1, center=(0, 0), col=None, top=1.0)` A sea of round clouds, made from a thousand half balls melted into one surface.
- `drift(sh, n=46, box=((-9, 9), (-14, 26), (-2.2, 0.4)), color='8fc8d8', size=(1.6, 4.2), dens=0.16, lift=0.1, v=(0.5, -0.2, 0.05), seed=7, name='mist')` Slow soft fog cards that never stop.
- `flakes(sh, n=900, box=((-5, 5), (-5, 9), (-1, 5)), size=(0.01, 0.028), fall=(0.5, -0.25, -1.0), color='ffffff', seed=4, glow=0.25)`
- `rainfall(sh, n=900, box=((-4, 4), (-4, 7), (-1, 5)), fall=(1.0, -0.6, -11.0), seed=4, color='cfe4ee', w=0.006, L=0.34)`
- `lantern(h=0.3)` (iron parts, glowing parts) of a six-sided lamp, hanging from z = 0.
- **Line**`(s, sh, y0=-44, y1=0, lamps=(-9, 9), power=26.0, color='ffa044', strings=True, span=(-16, 10), wind=1.0, wood='4c4a52', lit=7.0, wet=0.0, snow=0.0, col=None, seed=2, snow_y=(-9, 9))` The bridge. It runs along y, the last stop is at y = 0, walkers go towards +y.
  - `.flick(s, fn)` fn(t, y) 0..1: how bright each lantern burns.
- `disc_half(R_, sd, d, n=40)`
- **Gate**`(s, sh, at=(0, 0, 0), wet=0.0, red=0.0, sign=True, col=None, lamps=14.0, floor=True, snow=0.0, lit=6.0, light='ff3a1c', slot=0.0, inner='3a0508')` A round door of brass and iron in a ring of stone. Two halves, a letter slot on the right one. Front looks to -y.
  - `.picmat(s, name, png)`
  - `.move(s, fn, light=None, flap=None)` fn(t) -> opening in degrees (0 closed, 100 open). light(t) -> watts of the light behind the door.
  - `.slot(s)`

## town.py: the sky line, station, gate, the town

- `tiles(w, d, rise, over=0.35, tw=0.3, tl=0.4, seed=1, lift=0.0)` Both slopes of a gable roof (ridge along y), every tile a small half pipe. Returns points, faces, random value per point.
- `roof_mat(name, cols)`
- `house(kind, w, d, h, wall, roofc, seed=1, shop=False)` A tall narrow house. Front looks to -y. Returns (body mesh, roof mesh).
- `crate(sz, m, mk)`
- **Yard**`(s, sh, mood='day', wind=1.0, line=True, strings=True, crates=True)`
  - `.keep(s, k, fn)`

## beyond.py: the grey world of lost letters and the giant

- `dune(x, y)` Height of the paper desert. Flat where the heroes walk.
- **Beyond**`(s, sh, mood2=None, towers=True, n=3400, col=None, far=True, wind=1.0, gate_at=None)`
- `surf_cards(n, seed)`
- **Keeper**`(s, sh, at=(0, 15, 0), face=(0, -1), scale=1.0, col=None, tint='f6f0e4', n=3300)` Fourteen metres of unsent letters with one red seal for an eye. pose(t) -> dict: rise, lean, turn, side, arms {'L': (shoulder->elbow, elbow->hand targets)}, open (mouth), eye (power).
  - `.prof(s, u)`
  - `.place(s, P, B)` Body space -> world: bend forward more with height, sway, rise out of the ground.
  - `.act(s, fn)` fn(t) -> pose. Writes cards, core, head, hands for every frame.
  - `.cards(s, P, out_, dn, j, jit, z)` Cards that hang along dn with their face turned to out_. Returns positions, sizes, quaternions.
  - `.show(s, t)`
- `quat_of(m)`

## paper.py: letters, birds, swarms of paper

- `sheet(w, h, col=(243, 231, 205), dirt=0.5, seed=0)`
- `hand(d, xy, text, f, fill, slant=0.0)`
- `scribble(d, x0, y0, x1, size, fill, seed=0, lw=2)` A line of handwriting nobody can read.
- `stamp(im, x, y, s, col=(178, 58, 48), ang=4)`
- `postmark(im, x, y, r, col=(52, 62, 92), a=150)`
- `front(to=None, sub=None, seed=0, name='front', W=1024, H=720, col=(243, 231, 205))`
- `back(name='back', seed=9, W=1024, H=720, col=(243, 231, 205))`
- `page(name, seed=1, W=768, H=1024, lines=17, col=(240, 232, 214), ink=(52, 52, 74))`
- `note()`
- `sign()`

## things.py: bag, lamp, pen, envelope

- `collection(n)`
- `obj(name, me, col=None, loc=(0, 0, 0), rz=0.0, s=1.0, tilt=(0, 0))`
- `multi(name, groups, col=None, smooth=True)` groups: [(material, [parts])]: one object, several materials.
- `proto(name, groups, smooth=True)`
- `turnz(g, a, c=(0, 0, 0))`
- `turny(g, a, c=(0, 0, 0))`
- `moved(g, c)`
- `text(s, size=0.1, depth=0.004, font=None, align='CENTER')` Letters standing up in x,z, readable from -Y.
- `fbm(x, y, s=1.0, o=4, seed=0)`
- `img(n, png, uv=None, ext='CLIP')`
- `paper_mat(name='Letters', png='letters.png', back='back.png', trans=0.3, glow=None, power=0.0, tint=None, rough=0.85)` Paper with a picture on it. Light shines through a little. glow makes the edges of a letter burn from inside.
- `wax_mat(name='Wax', glow=0.0)`
- `seal(r=0.032, c=(0, 0, 0), d=0.01, seed=0)` A blob of wax with a stamped ring. Lies in x,z and bulges to -Y.
- `envelope(w=0.24, h=0.168, bend=0.006, d=0.003, k=9)` Thin curved envelope in x,z. Front looks to -Y. Returns points, faces, uv and which faces are the back.
- `letter(name='letter', png='front0.png', w=0.24, h=0.168, wax=True, glow=0.0, col=None, bend=0.006, wax_front=False)` One letter for close shots: picture in front, flap and red wax seal on the back. Origin in the middle, front to -Y.
- `flap_letter()`
- **Sheets**`(s, name, n, mat, cells=(2, 2), seed=1, col=None, shape=SHEET, **a)` N flying or lying papers, each with its own piece of the picture.
- `quat_mul(a, b)`
- `axq(ax, deg)`
- `facing(d, up=(0, 0, 1))` Quaternions that turn -Y to the directions d (N,3).
- **Strings**`(s, sh, spans, per=6, size=(0.2, 0.28), sag=0.45, wind=1.0, seed=3, col=None, glow=0.0, name='str')` Strings from pole to pole with letters pegged on them. The wind moves every letter on its own.
  - `.at(s, t, gust=1.0)`
- `flutter(sh, name, n, path, size=(0.16, 0.26), seed=1, mat=None, spin_=(60, 260), col=None, fade=None, cells=(2, 2), shape=SHEET)` Loose papers. path(t, r) -> positions (n,3); r holds random numbers. They tumble and blur on their own.
- **Birds**`(s, sh, name, n, path, size=(0.22, 0.34), glow=3.0, color='ffb648', seed=2, hz=(2.6, 4.2), col=None, fade=None, mat=None, gate=None)` Letters folded into birds. Every one flaps by itself. path(t, K) -> positions.
  - `.at(s, t)`

## fx.py: light, smoke, sparks, portals

- `quats(ax, an)`
- `spin(q, v)` Turn points v (N,k,3) by quaternions q (N,4).
- **Swarm**`(s, name, n, shape=CUBE, mat=None, col=None, facing=False, **attr)` N copies of one little shape in a single mesh. Call at(f, dt, ...) every frame; the velocity attribute gives real motion blur.
  - `.at(s, pos, size, q=None, vel=None, fade=None, cam=None, stretch=None)` pos (N,3), size (N,) or (N,3), vel in metres per second.
- `puff_mat(name='Puff', color='ffe2c0', dens=0.55, lift=0.25, scale=1.0)` Dust card: soft edge, broken up by noise, lit by the scene. Uses the fade attribute.
- **Dust**`(s, name, p0, v0, t0, life, size, grow=2.2, mat=None, rise=0.4, drag=1.6, seed=0, col=None)` Puffs with a life of their own: born at t0, drift with v, grow and fade. No simulation, so any frame can be rendered alone.
  - `.at(s, t, cam)`
- `shell_mat(name, color, power=6.0, rim=3.0)` Force field: bright where you look along the surface, clear in the middle.
- **Shock**`(s, at=(0, 0, 0.9), color='ff6ae0', core='ffffff', col=None)` One tap: a dome and three rings that race over the ground. at(rec, f, radius, power 0..1).
  - `.put(s, R, f, r, k=1.0)`
  - `.power(s, f, k)`
- `beam(name, a, b, ra, rb, color='ffd8a0', power=1.2, col=None)` A soft shaft of light between two points.
- `selection(name, lo, hi, color='38b6ff', w=0.012, col=None)` The box you see around a thing you clicked: twelve glowing edges and round handles.
- `planet(col=None, ring='ff6ae0')` Radius 1. Value nodes: RING (angle of the wave, 0 to pi).
- `stars(density=140.0, neb=('050312', '34146e', '8a2a8a'), power=1.0)`

## look.py: materials, geometry, lights, camera

- `pic(name)` Full path of a picture, no matter which folder it is in.
- `ss(x, a=0.0, b=1.0)`
- `out(x, a=0.0, b=1.0, p=3)`
- `inn(x, a=0.0, b=1.0, p=3)`
- `wob(t, s=0.0)`
- `jolt(t, k=7.0, f=9.0)`
- `lin(h)`
- `rot(x=0, y=0, z=0)`
- `mesh(name, P, F, m=None, smooth=True, uv=None, col=None, parent=None, **attr)`
- `grid(nu, nv, wrap=False)`
- `spow(x, p)`
- `blob(r, e=(0.6, 0.6), nu=22, nv=36, lat=(-90, 90), c=(0, 0, 0))` Rounded box. e near 1 is a ball, near .3 a box.
- `tube(P, R, seg=14, cap=True, flat=1.0)`
- `join(parts)`
- `rbox(size, r=0.04, c=(0, 0, 0), seg=3, top=1.0, rx=0, ry=0, rz=0)` A box with round edges. top < 1 makes the upper end narrower.
- `prism(poly, d, bevel=0, **k)` Flat outline in x,z pushed out along y by d.
- **NT**`(s, tree)` Tiny node writer: n('ShaderNodeTexNoise', {'Scale': 3}) returns the node, sockets can be passed as values.
  - `.put(s, sock, v)`
  - `.m(s, op, a, b=0.0, c=0.0, clamp=False)`
  - `.vm(s, op, a, b=(0, 0, 0))`
  - `.step(s, x, a, b)`
  - `.ramp(s, x, stops, interp='EASE')`
  - `.mix(s, f, a, b, kind='RGBA', blend='MIX')`
  - `.noise(s, vec, scale, detail=3.0, rough=0.5, dist=0.0)`
  - `.val(s, name, v=0.0)`
- `air()` Distance haze, shared by every material. HAZE_D is where it starts, HAZE_L how fast it fills.
- `haze(color, start=12.0, length=90.0, amount=0.9, height=120.0)`
- `new(name)`
- `finish(n, sh, disp=None, alpha=None)`
- `paint(name, color, rough=0.45, metal=0.0, cloth=0.0, weave=0.0, grime=0.12, coat=0.0, glow=None, bump=0.0, bscale=9.0, scale=1.0, sheen=0.0, vary=0.0)` One material for almost everything. cloth = soft folds, weave = knitted threads, grime = darker patches.
- `light_mat(name, color, power=5.0, alpha=None)`
- `glowing(o)`
- `world(mood='gold', eye=(0, -1, 0.35), hole=0.0, clouds=2.3, **over)` Sky painted straight into the world: gradient, two-tone clouds and, for storms, a whirl around the direction 'eye'.
- `sun(az=60, el=20, color='ffbe7a', power=4.5, soft=1.2, name='Sun')` az: 0 is behind the hero (+Y), 90 to the hero's left (+X), 180 behind the camera.
- `area(name, loc, to, size, color, power)`
- `lamp(name, loc, color, power, r=0.1)`
- `camera()`
- `look(at, to, roll=0.0)`
- **Rec**`(s)`
  - `.put(s, o, f, loc=None, q=None, scale=None, **data)`
  - `.write(s)`
- `scene(w=1080, h=1920, pct=75, spp=24, fps=30, blur=0.5)`
