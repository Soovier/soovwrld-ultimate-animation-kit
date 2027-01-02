"""MY SHADOW CAME HOME BEFORE I DID: seven shots, about 15 seconds. This is the film you copy to make your own.

python render.py starter --test       look at every shot first
python render.py starter              render it
python cut.py starter                 color, captions, sound, one finished video
"""

from director import *

open_film(__file__)

# ------------------------------------------------------------------ the cast: one body, your colors
MILO = dict(
    coat="1f6b52", trim="e9f2dc", accent="ffd24a", pants="22303a", boots="4a2c1e", skin="f0cdb2", hair=("07130f", "12392b", "2c7d5f", "9fe0b8")
)


def milo(shadow=False):
    """The hero. shadow=False: nothing of him darkens the floor. That is the secret of the film, and it is there from the first picture."""
    a = Courier("rook", "Milo", cap=False, bag=False, **MILO)
    for o in a.col.objects:
        if o.type == "MESH":
            o.visible_shadow = shadow
    return a


def shade():
    """His shadow: the same body, painted black, only the face shines."""
    b = Courier("rook", "Shade", cap=False, bag=False)
    black = light_mat("Black", "040208", 1.0)  # a material that shines almost nothing: no light in the scene can brighten it
    for o in b.col.objects:
        if o.type == "MESH" and "eyesd" not in o.name and "mouthd" not in o.name:
            for s in o.material_slots:
                s.material = black
    b.em.node_tree.nodes["LIFT"].outputs[0].default_value = 3.0  # the eyes glow
    b.mm.node_tree.nodes["LIFT"].outputs[0].default_value = 1.2
    return b


# ------------------------------------------------------------------ the place: one street, one light
DOOR = V((-4.6, -1.55, 0))  # where the shadow waits


def street(sh, sun=9.0, sky=0.42, door=1.0):
    """One place for the whole film. sun = strength of the low evening sun, sky = how much light comes from everywhere (little sky makes dark shadows), door = the lamps at the door."""
    heaven("sunset", toward=(0.3, 1, 0.3), sun_at=(25, 24), power=sun, fill=sky)
    cloudsea(-7, "sunset")
    Yard(sh, crates=False)
    lamp("door", (-4.9, -1.3, 2.5), "ffb860", 150 * door, 0.3)
    lamp("door2", (-5.2, -2.2, 1.2), "ffb860", 60 * door, 0.3)


def key(name="key", size=1.0):
    """The object of the story."""
    return mesh(
        name,
        *join(
            [
                tube([(0.055 * math.cos(a), 0, 0.055 * math.sin(a) + 0.10) for a in np.linspace(0, 6.2832, 25)], 0.013, 8, cap=False),
                rbox((0.022, 0.018, 0.17), 0.005, (0, 0, -0.03)),
                rbox((0.06, 0.016, 0.022), 0.004, (0.03, 0, -0.10)),
                rbox((0.045, 0.016, 0.022), 0.004, (0.022, 0, -0.065)),
            ]
        ),
        paint("Gold", "ffc23a", 0.22, 1.0, grime=0.2)
    )


def walk_home(sh, who):
    """The same walk and the same camera for the first and the last shot. That is why the film loops."""
    at = lambda t: V((2.6 - VW * t, -0.9, 0))
    sh.play(who, lambda t, k: dict(walk(t, Head=(2, 0, 3 * math.sin(t * 0.9))), _at=at(t)), turn=270, wind=(0.4, 0.2, 0.05))
    keyl(sh, (3.4, -2.6, 2.6), (1.8, -0.9, 1.1), 1.0, "ffd0a0", 60)
    sh.shot(
        lambda t, k: (
            at(t) + V((lerp(2.9, 2.5, k), lerp(-0.75, -0.35, ss(k)), lerp(0.55, 0.95, ss(k)))),
            at(t) + V((-2.6, lerp(0.0, -0.1, k), lerp(1.45, 1.35, k))),
        ),
        27,
        0.005,
        dof=lambda t: at(t) + V((0, 0, 1.1)),
        fstop=3.5,
    )


# ------------------------------------------------------------------ the shots
@shot
def s01(sh):
    """The sentence that can't be true. Follow him home."""
    street(sh)
    walk_home(sh, milo())


@shot
def s02(sh):
    """There it is, at my door. Waving."""
    street(sh)
    a, b = milo(), shade()
    b.face(0, "joy", "smile")
    b.face(int(1.1 * FPS), "fierce", "grin")
    sh.play(b, lambda t, k: handto(stand(t, Head=(0, 6, 0)), "R", (-0.62 - 0.09 * math.sin(t * 11), -0.16, 1.36), QY(165), (-1, 0.2, -0.4)), DOOR, 80)
    sh.play(a, lambda t, k: stand(t, Head=(-4, 0, 6), L_Shoulder=(-6, -16, 0), R_Shoulder=(-6, 16, 0)), (-1.7, -0.35, 0), 262)
    keyl(sh, (0.6, 1.4, 2.4), (-1.7, -0.35, 1.2), 1.0, "ffd0a0", 70)
    sh.shot(
        lambda t, k: ((lerp(2.2, 1.5, ss(k)), lerp(-1.25, -1.15, k), 1.25), (-4, -1.02, lerp(1.25, 1.32, k))),
        32,
        0.005,
        dof=lambda t: (lerp(-1.8, -4.4, ss(t, 0.4, 1.0)), -1, 1.2),
        fstop=3.2,
    )


@shot
def s03(sh):
    """The object: my key, in its hand."""
    street(sh)
    b = shade()
    b.face(0, "fierce", "smirk")
    b.face(int(0.9 * FPS), "joy", "grin")
    hand = lambda t: V((-0.20, -0.50, lerp(0.86, 1.13, out(t, 0.05, 0.45)) + 0.01 * math.sin(t * 5)))
    sh.play(b, lambda t, k: handto(stand(t, Head=(3, 0, lerp(-10, -4, k)), Chest=(4, 0, 0)), "R", hand(t), QY(172), (-1, 0.1, -0.7)), DOOR, 90)
    gold = key()
    follow(sh, gold, lambda t: (DOOR + QZ(90) @ (hand(t) + V((0, 0.0, 0.17))), QZ(90) @ QY(14 * math.sin(t * 7) * math.exp(-t)), 1.25))
    keyl(sh, (-2.9, -2.9, 2.1), (-4.5, -1.5, 1.2), 0.7, "ffd9a0", 46)
    sh.shot(
        lambda t, k: (DOOR + V((lerp(2.45, 2.05, ss(k)), lerp(0.30, 0.12, k), lerp(1.12, 1.20, k))), DOOR + V((0, 0.04, 1.20))),
        44,
        0.007,
        dof=DOOR + V((0.45, 0, 1.15)),
        fstop=2.2,
    )


@shot
def s04(sh):
    """The joke. Nobody moves."""
    street(sh)
    a = milo()
    a.face(0, "open", "line")
    lips(sh, a, "m3", "line")
    blink(a, sh, 1.25, eyes="calm")
    sh.play(a, lambda t, k: stand(t, Head=(0, lerp(0, 5, ss(t, 0.9, 1.3)), 0)), (-1.7, -0.9, 0), 264)
    keyl(sh, (-3.4, -2.6, 2.3), (-1.7, -0.9, 1.3), 0.9, "ffc890", 70)
    sh.shot(lambda t, k: ((-4.25 + 0.10 * k, -1.10, 1.28), (-1.7, -0.90, 1.24)), 52, 0.004, dof=(-1.95, -0.9, 1.3), fstop=2.4)


@shot
def s05(sh):
    """Whip down to the floor: every post has a shadow. He has none."""
    street(sh, sun=0.6, sky=0.16, door=0.0)
    spot(
        sh, (3.0, -0.95, 2.0), (-2.2, -0.95, 0), "ffb878", 1900, 52, 0.3, 0.02
    )  # one small, hard, low light behind him: long shadows towards the camera
    keyl(sh, (-3.1, -1.7, 1.9), (-1.7, -0.9, 1.3), 0.5, "ffd8b0", 7)
    a = milo()
    a.face(0, "down", "small")
    sh.play(a, lambda t, k: stand(t, Head=(lerp(4, 34, ss(t, 0.05, 0.5)), 0, 0)), (-1.7, -0.9, 0), 264)
    parts = []
    for y in (-2.05, -1.55, -0.33, 0.20):  # posts left and right of him, so that everybody sees what is missing
        parts += [rbox((0.13, 0.13, 0.80), 0.02, (-1.35, y, 0.40)), blob((0.10, 0.10, 0.10), (1, 1), 12, 18, c=(-1.35, y, 0.86))]
    mesh("posts", *join(parts), paint("Post", "8a4a2c", 0.7, bump=0.5))
    down = lambda t: out(t, 0.30, 0.62)  # the whip: 0.3 seconds
    sh.shot(
        lambda t, k: ((lerp(-4.3, -4.1, k), -0.95, lerp(1.45, 2.2, down(t))), (-1.75, -0.9, lerp(1.32, 0.16, down(t)) + 0.03 * jolt(t - 0.62))),
        34,
        0.006,
        dof=lambda t: (-1.8, -0.9, lerp(1.3, 0.1, down(t))),
        fstop=4.0,
    )


@shot
def s06(sh):
    """Far too close."""
    street(sh)
    b = shade()
    b.face(0, "wide", "grin")
    lips(sh, b, "m5", "smirk")
    sh.play(
        b,
        lambda t, k: stand(t, Chest=(lerp(2, 16, out(t, 0, 0.3)), 0, 0), Head=(lerp(0, -12, out(t, 0, 0.3)), 8 * ss(t, 0.5, 1.3), 0)),
        DOOR + V((1.2, 0, 0)),
        90,
    )
    lamp("red", DOOR + V((0.2, 0.9, 1.9)), "ff3a2a", 90, 0.2)
    lamp("red2", DOOR + V((0.3, -1.0, 1.4)), "ff3a2a", 60, 0.2)
    sh.shot(
        lambda t, k: (DOOR + V((lerp(3.0, 2.45, out(t, 0, 0.35)) - 0.1 * k, 0.05, 1.22)), DOOR + V((1.2, 0.0, 1.30)), 4 * jolt(t - 0.10)),
        40,
        0.012,
        dof=DOOR + V((1.55, 0, 1.3)),
        fstop=2.0,
    )


@shot
def s07(sh):
    """The first shot again. Look who is walking now."""
    street(sh)
    walk_home(sh, shade())


if __name__ == "__main__":
    main()
